"""OCI Frankfurt trial migration: informational queries only, no deployment/deletion."""
import configparser
import json
import os
import re
import subprocess
from collections import Counter
from datetime import datetime, timezone

REGION = 'eu-frankfurt-1'
SHAPES = [('VM.Standard.A2.Flex', 4, 48), ('VM.Standard.A2.Flex', 8, 96)]
DS_LIMITS = ['ds-standard-e4-core-regional-count', 'ds-standard-e4-memory-count',
             'ds-block-volume-gb', 'ds-block-volume-count', 'project-count', 'job-count']
INVENTORY = {'instances': ('compute', 'instance'), 'stacks': ('resource-manager', 'stack'),
             'stack_jobs': ('resource-manager', 'job'), 'vcns': ('network', 'vcn'),
             'subnets': ('network', 'subnet'), 'nat_gateways': ('network', 'nat-gateway'),
             'service_gateways': ('network', 'service-gateway'),
             'internet_gateways': ('network', 'internet-gateway'),
             'volumes': ('bv', 'volume'), 'ds_projects': ('data-science', 'project'),
             'ds_runs': ('data-science', 'job-run'), 'buckets': ('os', 'bucket')}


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
                            '--no-retry', '--connection-timeout', '8', '--read-timeout', '20'],
                           capture_output=True, text=True, timeout=35, stdin=subprocess.DEVNULL)
        return json.loads(p.stdout)['data'] if p.returncode == 0 else None
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired):
        return None


def items(data):
    if isinstance(data, dict):
        data = data.get('items')
    return data if isinstance(data, list) and all(isinstance(x, dict) for x in data) else None


def number(value):
    return value if type(value) in (int, float) and 0 <= value < float('inf') else None


def counts(data):
    rows = items(data)
    if rows is None:
        return None
    known = {'ACTIVE', 'AVAILABLE', 'RUNNING', 'STOPPED', 'TERMINATED', 'TERMINATING',
             'PROVISIONING', 'CREATING', 'UPDATING', 'DELETING', 'DELETED', 'FAILED',
             'ACCEPTED', 'IN_PROGRESS', 'CANCELING', 'CANCELED', 'SUCCEEDED', 'SUCCEEDING',
             'STARTING', 'STOPPING', 'NEEDS_ATTENTION', 'INACTIVE'}
    return {'count': len(rows), 'states': dict(Counter(x.get('lifecycle-state')
            if x.get('lifecycle-state') in known else 'UNCLASSIFIED' for x in rows))}


def capacity(data, shape, cpu, ram):
    rows = items(data.get('shape-availabilities')) if isinstance(data, dict) else None
    matches = [r for r in rows or [] if r.get('instance-shape') == shape
               and isinstance(r.get('instance-shape-config'), dict)
               and r['instance-shape-config'].get('ocpus') == cpu
               and r['instance-shape-config'].get('memory-in-gbs') == ram]
    if len(matches) != 1:
        return {'status': 'UNKNOWN', 'available_count': None}
    r = matches[0]
    status = r.get('availability-status')
    return {'status': status if status in ('AVAILABLE', 'OUT_OF_HOST_CAPACITY', 'UNAVAILABLE') else 'UNKNOWN',
            'available_count': number(r.get('available-count'))}


def probe(root, call=cli):
    scope = ('--compartment-id', root)
    result = {'schema': 'oci-trial-migration-preflight-v2', 'region': REGION,
              'timestamp_utc': datetime.now(timezone.utc).isoformat(),
              'billing': 'MANUAL_BALANCE_EXPIRY_ACCOUNT_TYPE_REQUIRED',
              'deployment_authorized': False, 'deletion_authorized': False,
              'data_science_capacity': 'NOT_PROVEN_BY_QUOTA', 'domains': [], 'inventory': []}
    regions = items(call('iam', 'region-subscription', 'list', '--tenancy-id', root))
    ads = items(call('iam', 'availability-domain', 'list', *scope))
    result['home_region_confirmed'] = bool(regions) and [r.get('region-name') for r in regions
                                                        if r.get('is-home-region') is True] == [REGION]
    if not result['home_region_confirmed'] or not ads or len(ads) > 3 or any(
            not re.search(r'AD-[1-9][0-9]*$', str(a.get('name', ''))) for a in ads):
        result['status'] = 'BLOCKED_REGION_OR_ADS'
        return result
    def limit(service, name, *extra):
        d = call('limits', 'resource-availability', 'get', *scope, '--service-name', service,
                 '--limit-name', name, *extra)
        return {k: number(d.get(k)) for k in ('available', 'used')} if isinstance(d, dict) else None
    for a in ads:
        ad = a['name']
        adarg = ('--availability-domain', ad)
        row = {'ad': re.search(r'AD-[1-9][0-9]*$', ad).group(), 'capacity': {}, 'limits': {}}
        for shape, cpu, ram in SHAPES:
            payload = json.dumps([{'instanceShape': shape, 'instanceShapeConfig':
                                   {'ocpus': cpu, 'memoryInGBs': ram}}])
            d = call('compute', 'compute-capacity-report', 'create', *scope, *adarg,
                     '--shape-availabilities', payload)
            row['capacity'][f'A2-{cpu}-{ram}'] = capacity(d, shape, cpu, ram)
        for name in ('standard-a2-core-count', 'standard-a2-memory-count'):
            row['limits'][name] = limit('compute', name, *adarg)
        result['domains'].append(row)
    result['block_storage'] = limit('block-storage', 'total-storage-gb')
    result['data_science_limits'] = {name: limit('data-science', name) for name in DS_LIMITS}
    children = items(call('iam', 'compartment', 'list', *scope, '--compartment-id-in-subtree',
                          'true', '--access-level', 'ACCESSIBLE', '--all'))
    active = [r for r in children or [] if r.get('lifecycle-state') == 'ACTIVE']
    valid = [r['id'] for r in active if isinstance(r.get('id'), str)
             and re.fullmatch(r'ocid1\.compartment\.[A-Za-z0-9._-]+', r['id'])]
    result['accessible_active_child_count'] = len(active) if children is not None else None
    result['inventory_scope'] = 'Frankfurt root and up to five accessible active child compartments; not tenancy-wide proof'
    result['inventory_truncated'] = children is None or len(valid) != len(active) or len(valid) > 5
    for index, comp in enumerate([root] + valid[:5]):
        cargs = ('--compartment-id', comp)
        row = {'scope': 'root' if index == 0 else f'child-{index}'}
        for label, command in INVENTORY.items():
            row[label] = counts(call(*command, 'list', *cargs, '--all'))
        row['boot_volumes'] = {re.search(r'AD-[1-9][0-9]*$', a['name']).group():
                               counts(call('bv', 'boot-volume', 'list', *cargs,
                                           '--availability-domain', a['name'], '--all')) for a in ads}
        result['inventory'].append(row)
    result['status'] = 'EVIDENCE_ONLY_REVIEW_REQUIRED'
    return result


if __name__ == '__main__':
    try:
        print(json.dumps(probe(root_id()), indent=2, sort_keys=True))
    except Exception as exc:
        print(json.dumps({'status': 'BLOCKED', 'error_type': type(exc).__name__,
                          'deployment_authorized': False, 'deletion_authorized': False}))
