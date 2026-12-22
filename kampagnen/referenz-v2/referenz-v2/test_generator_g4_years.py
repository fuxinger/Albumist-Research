import json
from hashlib import sha256
import unittest
import generator_g4_years as g
import rm5_eligibility_witness as base


class MultiYear(unittest.TestCase):
    def test_literal_worlds(self):
        for name, count, question in (('within', 4, True), ('outside', 4, False), ('eight-years', 3, False)):
            with self.subTest(name=name):
                raw, side = g.build('a'*40, name)
                self.assertEqual(g.verify(raw, side), dict(travel_episodes=count,
                    routine_episodes=0, question_required=question, trip_photos=12*count))
                self.assertEqual((raw, side), g.build('a'*40, name))

    def test_window_across_calendar_years(self):
        for name, span in (('within', 364), ('outside', 366)):
            raw, _ = g.build('a'*40, name)
            e = json.loads(raw)['truth']['episodes']
            self.assertEqual((g.date.fromisoformat(e[-1]['start'])-g.date.fromisoformat(e[0]['start'])).days, span)
            self.assertNotEqual(e[0]['start'][:4], e[0]['end'][:4])
            self.assertNotEqual(e[-1]['start'][:4], e[-1]['end'][:4])

    def test_eight_year_weekends_stay_separate(self):
        raw, side = g.build('a'*40, 'eight-years')
        f = json.loads(raw)
        self.assertEqual(side['calendar_years'], [2015, 2024])
        self.assertEqual([e['start'][:4] for e in f['truth']['episodes']], ['2016', '2020', '2024'])
        self.assertEqual(len(f['truth']['confirmed_home_assets']), 30)
        self.assertEqual(side['expected']['routine_episodes'], 0)

    def test_repin_shifted_episode_rejected(self):
        raw, side = g.build('a'*40, 'within')
        f = json.loads(raw)
        f['truth']['episodes'][0]['end'] = '2023-01-03'
        raw = base.canonical(f)
        side['fixture_sha256'] = sha256(raw).hexdigest()
        with self.assertRaises(ValueError):
            g.verify(raw, side)

    def test_mutated_expectation_rejected(self):
        raw, side = g.build('a'*40, 'outside')
        side['expected']['question_required'] = True
        with self.assertRaises(ValueError):
            g.verify(raw, side)

    def test_missing_and_duplicate_events_rejected(self):
        for mutation in ('missing', 'duplicate'):
            raw, side = g.build('a'*40, 'eight-years')
            if mutation == 'missing':
                side['events'].pop()
            else:
                side['events'][1] = side['events'][0].copy()
            with self.assertRaises(ValueError):
                g.verify(raw, side)


if __name__ == '__main__':
    unittest.main()
