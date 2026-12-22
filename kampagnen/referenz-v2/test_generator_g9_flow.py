"""F9 differential oracle. The native harness supplies traces and both outputs."""
import random
import unittest
from collections import Counter

MODES = ('pause', 'lock', 'switch', 'restart', 'limited', 'reorder',
         'delete', 'write-error', 'late')


def plan(seed, ids, mode):
    if mode not in MODES or len(ids) < 3 or len(set(ids)) != len(ids):
        raise ValueError('invalid plan')
    order = list(ids)
    rng = random.Random(seed)
    rng.shuffle(order)
    if order == list(ids):
        order.reverse()
    split = rng.randrange(1, len(ids))
    final = order[:split] if mode == 'delete' else order
    initial = order[:split] if mode in ('limited', 'late') else order
    return dict(mode=mode, seed=seed, checkpoint=split, initial=tuple(initial),
                final=tuple(final), fresh=tuple(sorted(final)), retry_seconds=10800)


def signature(output, allowed):
    groups = Counter()
    for row in output['proposals']:
        ids = row['members']
        if not ids or len(ids) != len(set(ids)) or not set(ids) <= allowed:
            raise ValueError('duplicate, missing or inaccessible member')
        groups[row['kind'], row['folder'], row['name'], tuple(sorted(ids))] += 1
    return groups, Counter(output['placeholders'])


def compare(p, trace, fresh, resumed):
    # now is the pipeline clock, not the test scheduler's wall clock.
    if (any(trace.get(k) != p[k] for k in ('mode','seed','checkpoint','initial','final','fresh'))
            or any(trace.get(k) is not True for k in
                   ('event_observed','same_context','fresh_complete','retry_complete'))
            or trace.get('pipeline_elapsed', 0) < p['retry_seconds']):
        return 'UNMEASURED'
    if p['mode'] == 'restart' and trace.get('restored_checkpoint') != p['checkpoint']:
        return 'UNMEASURED'
    if p['mode'] == 'write-error':
        if trace.get('write_failed') is not True or 'published_partial' not in trace:
            return 'UNMEASURED'
        if trace['published_partial'] is True:
            return 'FINDING'
        if trace['published_partial'] is not False:
            return 'UNMEASURED'
    try:
        if p['mode'] == 'limited':
            signature(trace['limited_output'], set(p['initial']))
        a = signature(fresh, set(p['fresh']))
        b = signature(resumed, set(p['final']))
    except (KeyError, TypeError):
        return 'UNMEASURED'
    except ValueError:
        return 'FINDING'
    return 'PASS' if a == b else 'FINDING'


class Flow(unittest.TestCase):
    def make(self, mode, seed=1):
        p = plan(seed, tuple('abcdefghij'), mode)
        t = dict(p, event_observed=True, same_context=True, fresh_complete=True,
                 retry_complete=True, pipeline_elapsed=10800, restored_checkpoint=p['checkpoint'],
                 write_failed=True, published_partial=False,
                 limited_output=dict(proposals=[], placeholders=[]))
        def out(ids, key):
            return dict(proposals=[dict(id=key, kind='trip', folder='Italy',
                                        name='Rome', members=list(ids))], placeholders=['pending'])
        return p, t, out(p['fresh'], 'new'), out(p['final'], 'old')

    def test_orders_and_identity(self):
        for seed in range(40):
            for mode in MODES:
                with self.subTest(seed=seed, mode=mode):
                    self.assertEqual(compare(*self.make(mode, seed)), 'PASS')

    def test_observation_required(self):
        for key in ('event_observed','same_context','retry_complete','fresh_complete',
                    'pipeline_elapsed','checkpoint','initial','final','fresh','restored_checkpoint'):
            args = self.make('restart')
            del args[1][key]
            self.assertEqual(compare(*args), 'UNMEASURED')

    def test_pause_cooldown(self):
        args = self.make('pause')
        args[3]['proposals'][0]['name'] = 'Lazio'
        args[1]['pipeline_elapsed'] = 3600
        self.assertEqual(compare(*args), 'UNMEASURED')
        args[1]['pipeline_elapsed'] = 10800
        self.assertEqual(compare(*args), 'FINDING')

    def test_differences(self):
        for k in ('kind', 'name', 'folder', 'members', 'placeholders', 'missing', 'extra'):
            args = self.make('late')
            out = args[3]
            rows = out['proposals']
            if k == 'missing':
                rows.clear()
            elif k == 'extra':
                rows.append(rows[0])
            elif k == 'placeholders':
                out[k].clear()
            elif k == 'members':
                rows[0][k].pop()
            else:
                rows[0][k] = 'changed'
            self.assertEqual(compare(*args), 'FINDING')

    def test_limited_and_deleted(self):
        args = self.make('limited')
        args[1]['limited_output'] = args[3]
        self.assertEqual(compare(*args), 'FINDING')
        args = self.make('delete')
        args[3]['proposals'][0]['members'].append(args[0]['initial'][-1])
        self.assertEqual(compare(*args), 'FINDING')

    def test_write_failure(self):
        args = self.make('write-error')
        args[1]['published_partial'] = True
        self.assertEqual(compare(*args), 'FINDING')
        args[1]['write_failed'] = False
        self.assertEqual(compare(*args), 'UNMEASURED')
