import pathlib
import unittest
import a133_runner_migrate_v2 as a

class MigrationTests(unittest.TestCase):
    def test_schedule_only(self):
        r=pathlib.Path('/home/example/.albumist-oci')
        old='7,22,37,52 * * * * /usr/bin/timeout --kill-after=5 240 '+str(r/'venv/bin/python')+' '+str(r/'private_task_runner.py')+' >'+str(r/'private-task-last.log')+' 2>&1'+a.MARK+'\n'
        before='# unrelated\n'+old+'*/15 * * * * other\n'
        self.assertEqual(a.replace_cron(before,r),before.replace('7,22,37,52','1-59/2',1))
        for bad in [old+old,'# absent\n',old.replace('240','120')]:
            with self.assertRaises(ValueError):a.replace_cron(bad,r)
    def test_hash(self):
        self.assertEqual(a.blob(b''),'e69de29bb2d1d6434b8b29ae775ad8c2e48c5391')

if __name__=='__main__':unittest.main()
