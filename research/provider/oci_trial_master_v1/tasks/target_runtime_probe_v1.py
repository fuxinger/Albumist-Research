"""One isolated target-runtime regression; no install, production data or dispatch."""
import concurrent.futures
import datetime as dt
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

SOURCE = 'e7429fd2eedb2e1a6f518938a30e5e8a13c824a6'
EXPECTED = 195
FILES = {
    'controller_core.py': 'ebfd58145e5eb6c4c7670faa0f2e79df74b184c0',
    'evidence_outbox.py': '7b81587b95ee4fb07233e69360274e615f5cb1e2',
    'handover.py': '4b2d46fb56c9382ca0e7ad7a686a2b2b22f0cdb8',
    'host_readiness.py': 'b7c2b27f7f80101ebc350dd168021fed0f66f87e',
    'legacy_import.py': '7ca679a4c47d9b1412a5b6f7009215688748b1be',
    'oracle_receipt_adapter.py': '5e64a10e650dcc6d746b7399ee0246c5ec15b96d',
    'proof_ledger.py': '2ca92900f4270b5de21290ed9a66308da4f8ae40',
    'provider_shadow.py': '54b3291f2f5127ec8e89a4a4c72deb7e2d714176',
    'release_policy.py': '39f4adea6e3056dc53692e58e960d651b7d7fa04',
    'test_controller_core.py': '26bf64124bc19d1ce24d2e573e427f7a85d309e5',
    'test_evidence_outbox.py': '966b5676b1fce89512aff6bc404742a5d5722d9c',
    'test_handover.py': '75c39c150d1f8ff1b60dd947b80e5b97b4000df2',
    'test_host_readiness.py': 'b147ff1a92b235692dbb4e3ae655e0ce98bc4247',
    'test_legacy_import.py': 'ef11a8cae61a63d8c8e1dbec4b6cdf9137dfea5c',
    'test_oracle_receipt_adapter.py': 'f646ab5a252f3667bde703e8a4b70a07c5218261',
    'test_plan_integrity.py': 'da9e68d6cc35ba9217ab81ce0a0b618f9688af51',
    'test_portable_snapshot.py': '85795b075979a6a99cdf04c278e00199054838ba',
    'test_proof_ledger.py': '99590ece12cd11e82219d557864b0f340a794626',
    'test_provider_shadow.py': '703d98e4b035fed89690683ad8849addf5feaf4f',
    'test_release_policy.py': 'cd78b733947ff56f271be0b897566175ddb84f3d',
    'test_unified_archive.py': '41df0c273397c21b6e7b3b4a9341a8565cf96ed8',
    'test_verified_controls.py': '7632c5a93a76e76ab9bd1ff8b475f04b81e7d587',
    'test_versioned_plan.py': 'fb1e3c8892d01dde24a4275cd2dac247cfc75e19',
    'unified_archive.py': 'c7d5df36ca6a1faf7350b76d49ee7f6c1f6364f6',
    'verified_controls.py': 'c174fd540306f2bf616447b80842722946bfc9c2',
    'versioned_plan.py': '500297e4cc9c34a1fc7ceb2bf4f1761465c2fa1e',
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def blob(raw):
    return hashlib.sha1(('blob %d' % len(raw)).encode() + b'\0' + raw).hexdigest()


def check_files(path):
    for name, pin in FILES.items():
        p = path / name
        need(not p.is_symlink() and p.is_file() and p.stat().st_size <= 16384, 'source bounds')
        need(blob(p.read_bytes()) == pin, 'source pin')


def download(path):
    deadline = time.monotonic() + 55
    def one(name):
        need(time.monotonic() < deadline, 'download deadline')
        url = 'https://raw.githubusercontent.com/fuxinger/Albumist-Research/' + SOURCE + '/research/controller_v1/' + name
        with urllib.request.urlopen(url, timeout=5) as response:
            need(response.geturl() == url, 'redirect')
            raw = response.read(16385)
        need(len(raw) <= 16384 and blob(raw) == FILES[name], 'download pin')
        (path / name).write_bytes(raw)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(one, FILES))
    check_files(path)


CHILD = """
import json, sys, unittest
sys.path.insert(0,sys.argv[1])
suite=unittest.defaultTestLoader.discover(sys.argv[1],pattern='test_*.py')
r=unittest.TextTestRunner(stream=sys.stderr,verbosity=0).run(suite)
print(json.dumps(dict(tests=r.testsRun,failures=len(r.failures),errors=len(r.errors),skipped=len(r.skipped),expected_failures=len(r.expectedFailures),unexpected_successes=len(r.unexpectedSuccesses),failed_tests=sorted(t.id() for t,_ in r.failures+r.errors))))
"""


def run_suite(path):
    check_files(path)
    with tempfile.TemporaryDirectory(prefix='albumist-runtime-fixtures-') as tmp:
        fixtures = Path(tmp)
        for name in FILES:
            (fixtures / name).write_bytes((path / name).read_bytes())
        check_files(fixtures)
        env = {'HOME':tmp,'TMPDIR':tmp,'PATH':os.defpath,'LANG':'C.UTF-8'}
        p = subprocess.run([sys.executable,'-I','-B','-W','error::ResourceWarning','-c',CHILD,tmp],
                           cwd=tmp,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=75)
        need(p.returncode == 0 and len(p.stdout) <= 32768, 'suite subprocess')
        result = json.loads(p.stdout)
        result['resource_warning'] = b'ResourceWarning' in p.stderr
    result['passed'] = result['tests'] == EXPECTED and not any(result[k] for k in ('failures','errors','skipped','expected_failures','unexpected_successes','resource_warning'))
    return result


def publish(report, root):
    sys.path.insert(0,str(root))
    import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref=b'refs/heads/oracle-target-runtime-probe-v1-terminal'
    client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'report already exists')
    with tempfile.TemporaryDirectory(prefix='runtime-report-',dir=str(root)) as tmp:
        repo=Path(tmp)/'repo'
        r=porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH);r.close()
        dest=repo/'oracle-target-runtime-probe-v1.json'
        need(not dest.exists() and not dest.is_symlink(),'report path')
        with dest.open('x') as out:
            json.dump(report,out,sort_keys=True,indent=2);out.write('\n')
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit=porcelain.commit(str(repo),message=b'Private target runtime regression',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'report readback')


def main():
    if len(sys.argv)==3 and sys.argv[1]=='--local':
        result=run_suite(Path(sys.argv[2]))
        print(json.dumps(result,sort_keys=True))
        return 0 if result['passed'] else 1
    need(len(sys.argv)==1 and os.getuid()!=0,'unprivileged diagnostic only')
    root=Path.home()/'.albumist-oci'
    start=time.monotonic()
    report=dict(schema='albumist-target-runtime-probe-v1',task='target-runtime-probe-v1',source=SOURCE,source_files=len(FILES),manifest_sha256=hashlib.sha256(json.dumps(FILES,sort_keys=True,separators=(',',':')).encode()).hexdigest(),probe_blob=blob(Path(__file__).read_bytes()),python='.'.join(map(str,sys.version_info[:3])),sqlite=sqlite3.sqlite_version,dispatch_authorized=False,scientific_release=False)
    try:
        with tempfile.TemporaryDirectory(prefix='runtime-probe-',dir=str(root)) as tmp:
            path=Path(tmp);download(path);report['result']=run_suite(path)
        report['status']='PASS' if report['result']['passed'] else 'FAIL'
    except (ValueError,OSError,subprocess.TimeoutExpired) as exc:
        report.update(status='FAIL',error_type=type(exc).__name__)
    report.update(utc=dt.datetime.now(dt.timezone.utc).isoformat(),duration_s=round(time.monotonic()-start,3))
    publish(report,root)
    return 0 if report['status']=='PASS' else 1


if __name__=='__main__':
    sys.exit(main())
