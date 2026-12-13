"""Bounded read-only aggregate host measurement via existing private runner.
No process inventory, credentials, workload execution or resource control.
"""
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time
import unittest

TASK = 'resource-sampling-v1'
SAMPLES = 5
INTERVAL = 2.0


def need(ok, message):
    if not ok:
        raise ValueError(message)


def cpu_counters(text):
    row = text.splitlines()[0].split()
    need(row[0] == 'cpu' and len(row) >= 9, 'cpu counters')
    values = tuple(int(x) for x in row[1:9])
    need(all(x >= 0 for x in values), 'negative cpu counter')
    return values


def cpu_delta(first, second):
    delta = [b-a for a,b in zip(first,second)]
    need(len(delta) == 8 and min(delta) >= 0 and sum(delta) > 0, 'counter reset or no elapsed ticks')
    total = sum(delta)
    return dict(cpu_busy_percent=round(100*sum(delta[i] for i in (0,1,2,5,6))/total,2),
                cpu_iowait_percent=round(100*delta[4]/total,2),
                cpu_steal_percent=round(100*delta[7]/total,2))


def memory(text):
    fields = {}
    for line in text.splitlines():
        name, sep, raw = line.partition(':')
        if name in ('MemTotal','MemAvailable'):
            parts = raw.split()
            need(sep and len(parts) == 2 and parts[1] == 'kB' and name not in fields, 'memory fields')
            fields[name] = int(parts[0])
    total, avail = fields['MemTotal'], fields['MemAvailable']
    need(0 <= avail <= total and total > 0, 'memory bounds')
    return dict(memory_total_gib=round(total/2**20,3), memory_available_gib=round(avail/2**20,3),
                memory_used_percent=round(100*(total-avail)/total,2))


def pressure(text):
    for row in text.splitlines():
        parts = row.split()
        if parts and parts[0] == 'some':
            value = float(next(x.split('=',1)[1] for x in parts[1:] if x.startswith('avg10=')))
            need(math.isfinite(value) and 0 <= value <= 100, 'pressure range')
            return value
    raise ValueError('pressure missing')


def read(path):
    with open(path, 'r', encoding='ascii') as f:
        raw = f.read(65537)
    need(len(raw) <= 65536, 'read bound')
    return raw


def optional_pressure(name):
    try:
        return pressure(read('/proc/pressure/'+name))
    except (OSError, ValueError, StopIteration):
        return None


def advisory(samples, root_free_gib):
    """Bottleneck hints only. Never assign threads or approve more jobs."""
    if len(samples) != SAMPLES or root_free_gib < 15:
        return 'DISK_RESERVE_OR_SAMPLE_BLOCK'
    if min(x['memory_available_gib'] for x in samples) < 8:
        return 'MEMORY_HEADROOM_LOW'
    if max(x['cpu_steal_percent'] for x in samples) >= 10:
        return 'POSSIBLE_HOST_CONTENTION'
    if max(x['cpu_iowait_percent'] for x in samples) >= 15:
        return 'POSSIBLE_IO_BOTTLENECK'
    mean = sum(x['cpu_busy_percent'] for x in samples)/len(samples)
    if mean < 35:
        return 'LOW_CPU_BUSY_IN_WINDOW'
    if mean > 85:
        return 'HIGH_CPU_BUSY_IN_WINDOW'
    return 'MODERATE_CPU_BUSY_IN_WINDOW'


def collect():
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    monotonic = time.monotonic()
    first = cpu_counters(read('/proc/stat'))
    samples = []
    for _ in range(SAMPLES):
        time.sleep(INTERVAL)
        second = cpu_counters(read('/proc/stat'))
        row = cpu_delta(first, second)
        first = second
        row.update(memory(read('/proc/meminfo')))
        row.update(cpu_pressure_avg10=optional_pressure('cpu'),
                   io_pressure_avg10=optional_pressure('io'),
                   memory_pressure_avg10=optional_pressure('memory'))
        samples.append(row)
    disk = shutil.disk_usage('/')
    free = round(disk.free/2**30,3)
    try:
        affinity = len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        affinity = None
    keys = ('cpu_busy_percent','cpu_iowait_percent','cpu_steal_percent','memory_used_percent','memory_available_gib')
    return dict(schema='albumist-resource-sampling-v1',status='RESOURCE_WINDOW_MEASURED',
                started_utc=started,utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                elapsed_seconds=round(time.monotonic()-monotonic,3),sample_count=len(samples),
                interval_seconds=INTERVAL,logical_cpus=os.cpu_count(),affinity_cpus=affinity,
                root_total_gib=round(disk.total/2**30,3),root_free_gib=free,
                samples=samples,summary={k:dict(min=min(r[k] for r in samples),
                    mean=round(sum(r[k] for r in samples)/len(samples),3),max=max(r[k] for r in samples)) for k in keys},
                advisory=advisory(samples,free),worker_inventory_verified=False,
                dispatch_authorized=False,retry_authorized=False,shutdown_authorized=False,
                scientific_admission=False,scope='host-wide short observation; not sustained capacity or free worker proof')


def publish(report):
    # Same private aggregate channel used by the installed reviewed runner.
    root = Path.home()/'.albumist-oci'
    sys.path.insert(0,str(root))
    import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)<t.DEADLINE,'execution scope')
    ref = b'refs/heads/oracle-resource-sampling-v1-terminal'
    client,path = get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
    need(ref not in client.get_refs(path),'terminal already exists')
    raw = Path(__file__).read_bytes()
    report['source_blob'] = hashlib.sha1(('blob %d'%len(raw)).encode()+b'\0'+raw).hexdigest()
    with tempfile.TemporaryDirectory(prefix='resource-window-',dir=str(root)) as tmp:
        repo = Path(tmp)/'repo'
        r = porcelain.clone(t.REMOTE,str(repo),branch='main',ssh_command=t.SSH); r.close()
        dest = repo/'oracle-resource-sampling-v1.json'
        need(not dest.exists() and not dest.is_symlink(),'report path')
        with dest.open('x') as out:
            json.dump(report,out,sort_keys=True,indent=2,allow_nan=False); out.write('\n')
        porcelain.add(str(repo),paths=[str(dest)])
        ident = b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit = porcelain.commit(str(repo),message=b'Private bounded resource measurement',author=ident,committer=ident)
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b':'+ref],ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,'receipt readback')


class Controls(unittest.TestCase):
    def test_cpu(self):
        a=cpu_counters('cpu 10 0 0 10 0 0 0 0 99 0\n')
        b=cpu_counters('cpu 16 0 0 12 1 0 0 1 105 0\n')
        self.assertEqual(cpu_delta(a,b),dict(cpu_busy_percent=60.0,cpu_iowait_percent=10.0,cpu_steal_percent=10.0))
    def test_reset(self):
        with self.assertRaises(ValueError): cpu_delta((2,)*8,(1,)*8)
    def test_zero(self):
        with self.assertRaises(ValueError): cpu_delta((2,)*8,(2,)*8)
    def test_memory(self):
        self.assertEqual(memory('MemTotal: 1048576 kB\nMemAvailable: 524288 kB\n')['memory_used_percent'],50)
    def test_invalid_memory(self):
        with self.assertRaises(ValueError): memory('MemTotal: 1 kB\nMemAvailable: 2 kB\n')
    def test_pressure(self):
        self.assertEqual(pressure('some avg10=1.20 avg60=2.00 avg300=0.00 total=12\n'),1.2)
    def test_pressure_invalid(self):
        with self.assertRaises(ValueError): pressure('some avg10=nan\n')
    def test_advisory(self):
        s=dict(memory_available_gib=20,cpu_steal_percent=0,cpu_iowait_percent=0,cpu_busy_percent=10)
        self.assertEqual(advisory([s]*5,20),'LOW_CPU_BUSY_IN_WINDOW')
        self.assertEqual(advisory([s]*5,14),'DISK_RESERVE_OR_SAMPLE_BLOCK')
        self.assertEqual(advisory([dict(s,cpu_iowait_percent=20)]*5,20),'POSSIBLE_IO_BOTTLENECK')
        self.assertEqual(advisory([dict(s,memory_available_gib=5)]*5,20),'MEMORY_HEADROOM_LOW')


if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest']:
        unittest.main(argv=[sys.argv[0]])
    else:
        need(not sys.argv[1:],'unexpected arguments')
        need(os.getuid()!=0,'unprivileged only')
        publish(collect())
