"""Read-only Frankfurt A2 preflight. Run with python3 in authenticated OCI Cloud Shell.
No credentials, account identifiers, resource names or raw API errors are printed.
No instance/stack/volume/network changes. Billing evidence remains manual.
"""
import configparser
import json
import os
import re
import subprocess
from collections import Counter
from datetime import datetime, timezone

REGION = 'eu-frankfurt-1'
SHAPE = 'VM.Standard.A2.Flex'
TARGET = {'ocpus': 8, 'memoryInGBs': 96}
LIMITS = [('compute', 'standard-a2-core-count', 8),
          ('compute', 'standard-a2-memory-count', 96),
          ('block-storage', 'total-storage-gb', 200)]


def root_id():
    value = os.getenv('OCI_CLI_TENANCY', '')
    if not value:
        cfg = configparser.ConfigParser(interpolation=None)
        cfg.read(os.path.expanduser(os.getenv('OCI_CLI_CONFIG_FILE', '~/.oci/config')))
        value = cfg.get(os.getenv('OCI_CLI_PROFILE', 'DEFAULT'), 'tenancy', fallback='')
    if not re.fullmatch(r'ocid1\.tenancy\.[A-Za-z0-9._-]+', value):
        raise ValueError('ROOT_TENANCY_NOT_RESOLVED')
    return value


def cli(*args):
    try:
        p = subprocess.run(['oci', *args, '--region', REGION, '--output', 'json',
                            '--no-retry', '--connection-timeout', '10', '--read-timeout', '30'],
                           capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
        if p.returncode:
            return None
        return json.loads(p.stdout)['data']
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired):
        return None


def capacity(data):
    if not isinstance(data, dict):
        return {'status': 'UNKNOWN', 'available_count': None}
    matches = []
    for row in data.get('shape-availabilities') or []:
        conf = row.get('instance-shape-config') or {}
        if row.get('instance-shape') == SHAPE and conf.get('ocpus') == 8 and conf.get('memory-in-gbs') == 96:
            matches.append(row)
    if len(matches) != 1:
        return {'status': 'UNKNOWN', 'available_count': None}
    row = matches[0]
    status = row.get('availability-status')
    count = row.get('available-count')
    return {'status': status if status in ('AVAILABLE', 'OUT_OF_HOST_CAPACITY', 'UNAVAILABLE') else 'UNKNOWN',
            'available_count': count if type(count) is int and count >= 0 else None}


def numeric_limit(data):
    data = data if isinstance(data, dict) else {}
    return {k: data.get(k) if type(data.get(k)) in (int, float) and data[k] >= 0 else None
            for k in ('available', 'used', 'fractional-availability', 'fractional-usage')}


def states(data):
    if not isinstance(data, list):
        return None
    known = {'ACTIVE', 'AVAILABLE', 'RUNNING', 'STOPPED', 'TERMINATED', 'TERMINATING',
             'PROVISIONING', 'CREATING', 'UPDATING', 'DELETING', 'DELETED', 'FAILED',
             'ACCEPTED', 'IN_PROGRESS', 'CANCELING', 'CANCELED', 'SUCCEEDED'}
    return dict(Counter(x.get('lifecycle-state') if x.get('lifecycle-state') in known else 'OTHER'
                        for x in data))


def probe(root, call=cli):
    scope = ('--compartment-id', root)
    regions = call('iam', 'region-subscription', 'list', '--tenancy-id', root)
    ads = call('iam', 'availability-domain', 'list', *scope)
    home = [x.get('region-name') for x in regions or [] if x.get('is-home-region') is True]
    result = {'schema': 'oci-a2-preflight-v1', 'time_utc': datetime.now(timezone.utc).isoformat(),
              'region': REGION, 'home_region_confirmed': home == [REGION], 'target': {'shape': SHAPE, **TARGET, 'storage_gb': 200},
              'billing': 'MANUAL_CONSOLE_EVIDENCE_REQUIRED', 'provisioning_authorized': False,
              'inventory_scope': 'root compartment only; stack state/migration review still required', 'domains': []}
    if not result['home_region_confirmed'] or not isinstance(ads, list):
        result['status'] = 'BLOCKED_HOME_OR_AD_INVENTORY'
        return result
    payload = json.dumps([{'instanceShape': SHAPE, 'instanceShapeConfig': TARGET}])
    for ad in ads:
        name = ad.get('name', '')
        match = re.search(r'AD-([1-9][0-9]*)$', name)
        if not match:
            result['status'] = 'BLOCKED_UNRECOGNIZED_AD'
            return result
        args = ('--availability-domain', name)
        cap = capacity(call('compute', 'compute-capacity-report', 'create', *scope, *args,
                            '--shape-availabilities', payload))
        row = {'ad': 'AD-' + match.group(1), 'capacity': cap, 'limits': {}}
        for service, limit, required in LIMITS:
            data = call('limits', 'resource-availability', 'get', *scope, *args,
                        '--service-name', service, '--limit-name', limit)
            row['limits'][limit] = {'required': required, **numeric_limit(data)}
        result['domains'].append(row)
    for label, command in [('instances', ('compute', 'instance', 'list')),
                           ('stacks', ('resource-manager', 'stack', 'list')),
                           ('jobs', ('resource-manager', 'job', 'list')),
                           ('vcns', ('network', 'vcn', 'list')),
                           ('subnets', ('network', 'subnet', 'list'))]:
        result[label] = states(call(*command, *scope, '--all'))
    result['status'] = 'PREFLIGHT_ONLY_NOT_DEPLOYMENT_APPROVAL'
    return result


if __name__ == '__main__':
    try:
        print(json.dumps(probe(root_id()), indent=2, sort_keys=True))
    except Exception as exc:
        print(json.dumps({'schema': 'oci-a2-preflight-v1', 'status': 'BLOCKED',
                          'error_type': type(exc).__name__, 'provisioning_authorized': False}))
