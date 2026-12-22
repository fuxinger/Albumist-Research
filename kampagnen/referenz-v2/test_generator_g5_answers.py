import copy
import unittest
import generator_g5_answers as g
import reference as ref


class Answers(unittest.TestCase):
    def setUp(self):
        self.raw, self.plan = g.build('a'*40)
        members = [k for e in ref.load(self.raw)['truth']['episodes'] for k in e['members']]
        self.trace = [dict(step=s, target=g.TARGET) for s in g.STEPS]
        self.trace[0]['shown'] = True
        for i in (1, 3, 5):
            self.trace[i]['executed'] = True
        for i in (2, 4):
            self.trace[i].update(visible_no=True, explicit_home_answer=False, travel_members=members[:])
        self.trace[6].update(visible_no=False, explicit_home_answer=False)

    def compare(self, trace=None, **kw):
        flags = dict(context_verified=True, complete=True)
        flags.update(kw)
        return g.compare(self.raw, self.plan, self.trace if trace is None else trace, **flags)

    def test_literal_trace(self):
        self.assertEqual(self.compare(), 'PASS')
        self.assertEqual(len(self.trace[2]['travel_members']), 48)
        self.assertEqual(g.build('a'*40), (self.raw, self.plan))

    def test_no_lost_or_hidden_after_restart(self):
        for step in (2, 4):
            for field in ('visible_no', 'explicit_home_answer', 'travel_members'):
                with self.subTest(step=step, field=field):
                    trace = copy.deepcopy(self.trace)
                    trace[step][field] = {'visible_no': False, 'explicit_home_answer': True,
                                          'travel_members': []}[field]
                    self.assertEqual(self.compare(trace), 'FINDING')

    def test_revocation_does_not_invent_home(self):
        for field in ('visible_no', 'explicit_home_answer'):
            trace = copy.deepcopy(self.trace)
            trace[-1][field] = True
            self.assertEqual(self.compare(trace), 'FINDING')

    def test_missing_context_or_action(self):
        self.assertEqual(self.compare(complete=False), 'UNMEASURED')
        self.assertEqual(self.compare(context_verified=False), 'UNMEASURED')
        self.assertEqual(self.compare(self.trace[:-1]), 'UNMEASURED')
        for step, field in ((0, 'shown'), (1, 'executed'), (3, 'executed'),
                            (5, 'executed'), (4, 'travel_members'), (6, 'visible_no')):
            trace = copy.deepcopy(self.trace)
            trace[step].pop(field)
            self.assertEqual(self.compare(trace), 'UNMEASURED')

    def test_observed_missing_prompt(self):
        self.trace[0]['shown'] = False
        self.assertEqual(self.compare(), 'FINDING')

    def test_wrong_target_or_plan(self):
        self.trace[1]['target'] = 's-other'
        self.assertEqual(self.compare(), 'UNMEASURED')
        self.plan['target'] = 's-other'
        with self.assertRaises(ValueError):
            self.compare()
