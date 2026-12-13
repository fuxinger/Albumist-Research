"""Read-only research planning helpers. No dispatch, approval or provider calls."""
import hashlib
import json
import re
import unittest


def pin(value):
    return isinstance(value, str) and re.fullmatch(r'[0-9a-f]{64}', value) is not None


def cache_identity(**fields):
    required = {'manifest', 'split', 'code', 'weights', 'preprocess', 'runtime', 'feature_schema'}
    if set(fields) != required or not all(pin(v) for v in fields.values()):
        raise ValueError('incomplete feature identity')
    return hashlib.sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest()


def terminal_verified(task, receipt):
    return (isinstance(receipt, dict) and receipt.get('kind') == 'worker_terminal'
            and receipt.get('status') == 'SUCCEEDED' and receipt.get('verified') is True
            and pin(task.get('identity')) and receipt.get('identity') == task['identity']
            and pin(receipt.get('evidence_sha256')))


def shadow_plan(tasks, receipts, providers, *, inventory_verified):
    """Only recommend candidates; the existing supervisor must recheck all gates.

    Input flags must come from trusted independently verified evidence, not this
    function. Each provider is existing/free, idle and fresh; one candidate per
    provider and disjoint write scopes. Missing or unknown evidence blocks.
    """
    if len({t['id'] for t in tasks}) != len(tasks):
        raise ValueError('duplicate task id')
    by_id = {t['id']: t for t in tasks}
    done = {k for k, t in by_id.items() if terminal_verified(t, receipts.get(k))}
    used, writers, selected, blocked = set(), set(), [], {}
    for t in tasks:
        k = t['id']
        if k in done:
            continue
        if k in receipts:
            blocked[k] = 'prior attempt requires reconciliation'
            continue
        if not inventory_verified or not pin(t.get('identity')) or t.get('reviewed') is not True:
            blocked[k] = 'inventory or review missing'
            continue
        if not set(t.get('dependencies', ())) <= done:
            blocked[k] = 'dependency terminal evidence missing'
            continue
        if t.get('tier') not in ('technical', 'scientific') or (t['tier'] == 'scientific' and t.get('scientific_gate') is not True):
            blocked[k] = 'scientific or tier gate missing'
            continue
        minutes = t.get('minutes')
        scope = t.get('write_scope')
        if type(minutes) is not int or minutes <= 0 or not isinstance(scope, str) or not scope or scope in writers:
            blocked[k] = 'invalid budget or overlapping writer'
            continue
        for name in t.get('allowed_providers', ()):
            p = providers.get(name, {})
            if (name not in used and all(p.get(f) is True for f in ('existing', 'free_verified', 'idle_verified', 'fresh'))
                    and type(p.get('minutes')) is int and p['minutes'] >= minutes
                    and t.get('data_scope') in p.get('allowed_data_scopes', ())):
                selected.append({'task': k, 'provider': name})
                used.add(name)
                writers.add(scope)
                break
        else:
            blocked[k] = 'no eligible provider'
    return {'verified_terminal': sorted(done), 'candidates': selected, 'blocked': blocked,
            'dispatch_authorized': False}


class Controls(unittest.TestCase):
    def setUp(self):
        self.task = dict(id='a', identity='a'*64, reviewed=True, tier='technical', minutes=10,
                         write_scope='a', data_scope='generated', allowed_providers=['oracle'])
        self.p = dict(existing=True, free_verified=True, idle_verified=True, fresh=True,
                      minutes=20, allowed_data_scopes=['generated'])

    def plan(self, tasks, receipts=None, providers=None, verified=True):
        return shadow_plan(tasks, receipts or {}, providers or {'oracle': self.p}, inventory_verified=verified)

    def test_independent_branch(self):
        a = dict(self.task, tier='scientific', scientific_gate=False)
        b = dict(self.task, id='b', write_scope='b')
        self.assertEqual(self.plan([a, b])['candidates'], [{'task':'b','provider':'oracle'}])

    def test_launcher_not_terminal(self):
        b = dict(self.task, id='b', dependencies=['a'])
        self.assertFalse(self.plan([self.task, b], {'a':{'status':'SUCCEEDED'}})['candidates'])

    def test_verified_dependency(self):
        b = dict(self.task, id='b', dependencies=['a'])
        r = dict(kind='worker_terminal', status='SUCCEEDED', verified=True,
                 identity='a'*64, evidence_sha256='b'*64)
        self.assertEqual(self.plan([self.task, b], {'a':r})['candidates'][0]['task'], 'b')
        r['identity'] = 'c'*64
        self.assertFalse(self.plan([self.task, b], {'a':r})['candidates'])

    def test_parallel_disjoint(self):
        b = dict(self.task, id='b', write_scope='b', allowed_providers=['gpu'])
        providers = {'oracle':self.p, 'gpu':self.p}
        self.assertEqual(len(self.plan([self.task,b], providers=providers)['candidates']), 2)
        b['write_scope'] = 'a'
        self.assertEqual(len(self.plan([self.task,b], providers=providers)['candidates']), 1)

    def test_unknown_cost_or_inventory(self):
        self.assertFalse(self.plan([self.task], verified=False)['candidates'])
        self.p['free_verified'] = False
        self.assertFalse(self.plan([self.task])['candidates'])

    def test_data_locality_and_budget(self):
        self.assertFalse(self.plan([dict(self.task, data_scope='private')])['candidates'])
        self.assertFalse(self.plan([dict(self.task, minutes=21)])['candidates'])
        self.assertFalse(self.plan([self.task])['dispatch_authorized'])

    def test_cache_identity(self):
        fields = dict.fromkeys(('manifest','split','code','weights','preprocess','runtime','feature_schema'), 'a'*64)
        a = cache_identity(**fields)
        fields['split'] = 'b'*64
        self.assertNotEqual(a, cache_identity(**fields))
        del fields['runtime']
        with self.assertRaises(ValueError):
            cache_identity(**fields)


if __name__ == '__main__':
    unittest.main()
