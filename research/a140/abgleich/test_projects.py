import unittest
from projects import inventory


def page(n, sector='Private Residential', key=1, total=2, linked=True):
    src = f'media/projects/{key}/thumbs/example.jpg' if linked else 'img/project-no-image-supplied.gif'
    link = f'viewproject.php?id={key}'
    return (f'<div id="topprojectcount"><b>Showing</b> {n} - {n}<span> of {total} projects</span></div>'
            f'<div class="imgcont"><a href="{link}"><img src="{src}"></a></div>'
            f'<h3><a href="{link}">example</a></h3>'
            '<b>Project type</b></td><td>Refurbishment</td>'
            f'<b>Sector</b></td><td>{sector}</td>')


class Projects(unittest.TestCase):
    def test_sectors_and_placeholders(self):
        r = inventory([page(1), page(2, 'Public Residential', 2, linked=False)])
        self.assertEqual((r['residential'], r['residential_with_link']), (2, 1))
        self.assertIsNone(r['qualified_groups'])
        self.assertEqual(inventory([page(1, 'Public', total=1)])['residential'], 0)

    def test_missing_duplicate_or_changed_inventory(self):
        for pages in ([], [page(1)], [page(2)], [page(1), page(2)],
                      [page(1), page(2, key=2, total=3)]):
            with self.assertRaises(ValueError):
                inventory(pages)

    def test_wrong_filter_or_link(self):
        for a, b in [('Refurbishment', 'New Build'), ('projects/1/', 'projects/2/'),
                     ('Private Residential', 'Unknown'), ('id=1', 'id=9')]:
            with self.assertRaises(ValueError):
                inventory([page(1, total=1).replace(a, b, 1)])
