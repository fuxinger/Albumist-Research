"""Z266: R1 counts distinct destination stays, independent of album grouping.

Policy-level synthetic witnesses only. The caller must independently establish
stay identities, matching place, chronological feasibility and applicability.
No inference of stay boundaries from photo groups or App output.
"""
from r1_r2_soll import question
import unittest


def destination_question(fragments, target, *, verified, has_trip=True, answered=False):
    """Rows: (stay_id, place_id, stay_start_day, album_id).

    Multiple fragments of the same independently established stay count once.
    Album IDs are immaterial. None means unmeasured, not a negative result.
    """
    if verified is not True:
        return None
    stays = {}
    for stay, place, start, album in fragments:
        if any(type(x) is not str or not x for x in (stay, place, album)) or type(start) is not int:
            raise ValueError('invalid stay fragment')
        fact = (place, start)
        if stay in stays and stays[stay] != fact:
            raise ValueError('conflicting stay identity')
        stays[stay] = fact
    return question([day for place, day in stays.values() if place == target],
                    has_trip=has_trip, answered=answered)


def scenario(home_days, home_photo):
    """Six conditional policy witnesses, not raw GPS fixtures.

    B fourth arrival at day 308; A is a distinct 5-day stay. A home photo
    is assumed feasible, even with zero full intervening home days.
    With a home witness, both grouping alternatives are tested independently;
    E30-69 does not mandate splitting just because a home witness exists.
    """
    if type(home_days) is not int or home_days not in (0, 1, 2) or type(home_photo) is not bool:
        raise ValueError('unknown scenario')
    rows = [('b1', 'B', 0, 'old1'), ('b2', 'B', 100, 'old2'),
            ('b3', 'B', 200, 'old3'), ('a1', 'A', 303-home_days, 'combined'),
            ('b4', 'B', 308, 'combined')]
    yield rows
    if home_photo:
        yield [(*row[:3], 'separate-b') if row[0] == 'b4' else row for row in rows]


class Z266Tests(unittest.TestCase):
    def check(self, rows, expected, **kwargs):
        context = dict(verified=True)
        context.update(kwargs)
        self.assertIs(destination_question(rows, 'B', **context), expected)
        self.assertIs(destination_question(list(reversed(rows)), 'B', **context), expected)

    def test_six_neighbours(self):
        for days in (0, 1, 2):
            for photo in (False, True):
                with self.subTest(days=days, photo=photo):
                    for rows in scenario(days, photo):
                        self.check(rows, True)
                        self.assertIs(destination_question(rows, 'A', verified=True), False)
                        # Main-place-only mutation drops B from the combined album.
                        if rows[-1][3] == 'combined':
                            self.check(rows[:-1], False)

    def test_fragments_count_once(self):
        rows = [('b1', 'B', 0, 'part'+str(i)) for i in range(4)]
        self.check(rows, False)
        rows += [('b2', 'B', 100, 'old2'), ('b3', 'B', 200, 'old3')]
        self.check(rows, False)
        self.check(rows + [('b4', 'B', 308, 'new')], True)

    def test_window_and_existing_preconditions(self):
        rows = next(scenario(2, False))
        self.check(rows[:-1] + [('b4', 'B', 366, 'combined')], False)
        self.check(rows[:-1] + [('b4', 'B', 365, 'combined')], True)
        self.check(rows, False, answered=True)
        self.check(rows, False, has_trip=False)

    def test_unverified_is_unmeasured(self):
        self.check(next(scenario(2, False)), None, verified=False)

    def test_conflicting_stay_id(self):
        with self.assertRaises(ValueError):
            destination_question([('s', 'A', 0, 'x'), ('s', 'B', 0, 'x')], 'B', verified=True)


if __name__ == '__main__':
    unittest.main(verbosity=2)
