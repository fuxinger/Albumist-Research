"""Conservative resource budget for reviewed existing jobs. Never dispatch.
Inputs are trusted observations and independently verified inventory/profile flags.
A short CPU window alone does not establish available execution capacity.
"""
from datetime import datetime
import math
import unittest


def number(x, low, high):
    if type(x) not in (int, float) or not math.isfinite(x) or not low <= x <= high:
        raise ValueError('numeric bound')
    return x


def integer(x, low, high):
    if type(x) is not int:
        raise ValueError('integer required')
    return int(number(x, low, high))


def utc(x):
    v = datetime.fromisoformat(x.replace('Z', '+00:00'))
    if v.tzinfo is None or v.utcoffset() is None:
        raise ValueError('timezone required')
    return v


def recommend(report, inventory, job, now):
    """Return a candidate worker limit, not permission to run a task.

    Caller must authenticate report, live lifetime leases and per-job measured
    worst-case profile; no new host, paid resource, or data transfer is allowed.
    Recheck scientific, provider, input and lease gates before any dispatch.
    """
    def result(state, reason, **extra):
        return dict(state=state, reason=reason, dispatch_authorized=False,
                    retry_authorized=False, shutdown_authorized=False, **extra)
    try:
        if report.get('schema') != 'albumist-resource-sampling-v1' or report.get('status') != 'RESOURCE_WINDOW_MEASURED':
            return result('BLOCKED', 'measurement missing')
        wall = utc(now)
        age = (wall-utc(report['utc'])).total_seconds()
        if not 0 <= age <= 300:
            return result('BLOCKED', 'measurement stale or future')
        if any(inventory.get(k) is not True for k in ('verified','lifetime_leases_verified','cost_policy_verified')):
            return result('BLOCKED', 'inventory, lease or cost evidence missing')
        if not 0 <= (wall-utc(inventory['utc'])).total_seconds() <= 300:
            return result('BLOCKED', 'inventory stale or future')
        if any(job.get(k) is not True for k in ('reviewed','profile_verified','data_scope_verified','scientific_gate_satisfied')):
            return result('BLOCKED', 'job review or measured profile missing')
        cpus = min(integer(report['logical_cpus'],1,1024), integer(report['affinity_cpus'],1,1024), integer(inventory['effective_cpu_limit'],1,1024))
        rows = report['samples']
        if not isinstance(rows,list) or len(rows) != 5 or report['sample_count'] != 5:
            return result('BLOCKED', 'five measurements required')
        number(report['elapsed_seconds'],10,30)
        busy = max(number(r['cpu_busy_percent'],0,100) for r in rows)
        iowait = max(number(r['cpu_iowait_percent'],0,100) for r in rows)
        steal = max(number(r['cpu_steal_percent'],0,100) for r in rows)
        memory = min(number(r['memory_available_gib'],0,65536) for r in rows)
        disk = number(report['root_free_gib'],0,10**9)
        if iowait >= 15 or steal >= 10:
            return result('BLOCKED', 'possible I/O or host contention')
        reserved_cpu = integer(inventory['reserved_cpus'],0,cpus)
        reserved_ram = number(inventory['reserved_memory_gib'],0,65536)
        reserved_disk = number(inventory['reserved_scratch_gib'],0,10**9)
        min_workers = integer(job['min_workers'],1,cpus)
        max_workers = integer(job['max_workers'],min_workers,cpus)
        per_cpu = integer(job['cpu_per_worker'],1,cpus)
        per_ram = number(job['memory_gib_per_worker'],0.01,65536)
        base_ram = number(job['base_memory_gib'],0,65536)
        per_disk = number(job['scratch_gib_per_worker'],0.01,10**9)
        base_disk = number(job['base_scratch_gib'],0,10**9)
        # Never extrapolate above the effective limit. Subtracting both observed
        # headroom and committed memory is deliberately conservative.
        free_cpu = min(cpus-reserved_cpu-1, math.floor(cpus*(100-busy)/100)-1)
        free_ram = memory-reserved_ram-8-base_ram
        free_disk = disk-reserved_disk-15-base_disk
        limit = min(max_workers, free_cpu//per_cpu, math.floor(free_ram/per_ram), math.floor(free_disk/per_disk))
        if limit < min_workers:
            return result('BLOCKED', 'insufficient conservative headroom')
        return result('CANDIDATE_ONLY', 'reviewed profile fits conservative measured headroom',
                      workers=limit, cpu_threads=limit*per_cpu,
                      predicted_memory_gib=round(base_ram+limit*per_ram,3),
                      predicted_scratch_gib=round(base_disk+limit*per_disk,3))
    except (AttributeError, KeyError, TypeError, ValueError, OverflowError):
        return result('BLOCKED', 'invalid or missing evidence')


class Controls(unittest.TestCase):
    def setUp(self):
        self.now='2026-01-01T10:00:10Z'
        self.r=dict(schema='albumist-resource-sampling-v1',status='RESOURCE_WINDOW_MEASURED',utc=self.now,logical_cpus=8,affinity_cpus=8,sample_count=5,elapsed_seconds=10.1,root_free_gib=40,samples=[dict(cpu_busy_percent=10,cpu_iowait_percent=0,cpu_steal_percent=0,memory_available_gib=32) for _ in range(5)])
        self.i=dict(verified=True,lifetime_leases_verified=True,cost_policy_verified=True,utc=self.now,effective_cpu_limit=8,reserved_cpus=0,reserved_memory_gib=0,reserved_scratch_gib=0)
        self.j=dict(reviewed=True,profile_verified=True,data_scope_verified=True,scientific_gate_satisfied=True,min_workers=1,max_workers=8,cpu_per_worker=1,memory_gib_per_worker=2,base_memory_gib=2,scratch_gib_per_worker=1,base_scratch_gib=1)
    def run_plan(self):
        p=recommend(self.r,self.i,self.j,self.now)
        self.assertFalse(any(p[k] for k in ('dispatch_authorized','retry_authorized','shutdown_authorized')))
        return p
    def test_candidate(self):
        self.assertEqual(self.run_plan()['workers'],6)
    def test_no_inventory(self):
        self.i['verified']=False
        self.assertEqual(self.run_plan()['state'],'BLOCKED')
    def test_no_lease(self):
        self.i['lifetime_leases_verified']=False
        self.assertEqual(self.run_plan()['state'],'BLOCKED')
    def test_no_profile(self):
        self.j['profile_verified']=False
        self.assertEqual(self.run_plan()['state'],'BLOCKED')
    def test_no_gate(self):
        self.j['scientific_gate_satisfied']=False
        self.assertEqual(self.run_plan()['state'],'BLOCKED')
    def test_stale(self):
        self.r['utc']='2026-01-01T09:00:00Z'
        self.assertEqual(self.run_plan()['state'],'BLOCKED')
    def test_busy(self):
        self.r['samples'][0]['cpu_busy_percent']=99
        self.assertEqual(self.run_plan()['state'],'BLOCKED')
    def test_reserved_cpu(self):
        self.i['reserved_cpus']=5
        self.assertEqual(self.run_plan()['workers'],2)
    def test_memory(self):
        self.r['samples'][0]['memory_available_gib']=14
        self.assertEqual(self.run_plan()['workers'],2)
    def test_disk(self):
        self.r['root_free_gib']=17
        self.assertEqual(self.run_plan()['workers'],1)
    def test_io(self):
        self.r['samples'][0]['cpu_iowait_percent']=20
        self.assertEqual(self.run_plan()['state'],'BLOCKED')
    def test_steal(self):
        self.r['samples'][0]['cpu_steal_percent']=20
        self.assertEqual(self.run_plan()['state'],'BLOCKED')
    def test_missing_cost(self):
        self.i['cost_policy_verified']=False
        self.assertEqual(self.run_plan()['state'],'BLOCKED')
    def test_invalid(self):
        self.r['samples'][0]['memory_available_gib']=float('nan')
        self.assertEqual(self.run_plan()['state'],'BLOCKED')


if __name__ == '__main__':
    unittest.main()
