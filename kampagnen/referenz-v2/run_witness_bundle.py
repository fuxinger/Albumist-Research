"""Pinned, report-only A148 witness bundle. No native App execution."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

V2 = {
    'generator_r4_checks.py': 'a4e482a4bdfb7d75de60e9a85e56e2fca709d237',
    'test_generator_g2_travel.py': 'c7255913a58bb0a89edb185de7a2d3122b842e90',
    'rm5_eligibility_witness.py': '66818b0072b8f1511091ee2ebc1233c46a992b19',
    'test_rm5_eligibility_witness.py': '35f8d89b44fbeff22db94e4a1b08989bdb4ebf5e',
    'rm5_standin_witness.py': '039a7addccc6ad04c99f5a836e2fae4b7c8015f3',
    'test_rm5_standin_witness.py': '1be9935a04907413c8c523d46620c7f8fe9a7d5b',
    'rm5_repeated_city.py': 'cca1363c27b8a13879047f5e63642e06f07264cd',
    'test_rm5_repeated_city.py': '7142e34989080bcfd279d6a84acfdfdbc0d85ddb',
    'rm5_withheld.py': '2bf8d9fd49e12ce67c6f7a1ba5dd9522730edc8b',
    'test_rm5_withheld.py': '254f6220463b4ae790b89ee744485deb34cac09c',
    'generator_g10_dst.py': 'd1a119b13bd75bef6aa965623be2eb14823fb413',
    'test_generator_g10_dst.py': 'f4350e9b62709ec4af60faf0b604774c85a36ecc',
    'generator_g10_sparse_home.py': '389994f940386db19f39e418e4b6eb9841a7d2dc',
    'test_generator_g10_sparse_home.py': 'd121e42f913abaf21624815487d8283bbd30f886',
    'generator_g4_residence.py': 'b5d80296dff4c5cfd421313b53ab625b382ceacd',
    'test_generator_g4_residence.py': '7cbb2b032178f6ed8bb943e7fe156057c750c38c',
    'generator_g1_unnamed.py': 'fcceb80e66d8269518e767764bbf17a55b9a0216',
    'test_generator_g1_unnamed.py': '7343485e338f24213cdf05a4c2c0484ab7057e14',
    'test_generator_g9_flow.py': 'cb2bb4003839615fdbd474816e31a5a4104779a0',
    'test_generator_g8_size.py': '0b051f015c72a01789c3eff5e74c1bc1c718384e',
    'test_generator_g7_metadata.py': '0c8c021bd805e5bdc46f497eb3fe74fa7542f5bc',
    'test_generator_g6_user_albums.py': 'e5bf53c0504587ccb8184a17dc48f3884e658ad3',
    'test_generator_g5_move.py': '7914ae151228ee1cdcce777254fe3314c502fdc2',
    'test_generator_g5_proposal_switches.py': '610c7c4ae306e6d1c829d5cef87b5547a64511f5',
    'test_generator_g5_language.py': '5b40b7aaeca7405cd1f2309e010567d1d768b897',
    'test_generator_g5_settings.py': 'c5cc65f06513b177329edeb524d688021940c3f5',
    'test_generator_g5_album_edits.py': '6757565d0622a4ab77fc15b3fd36a796810daaf0',
    'test_generator_g5_workshop_late.py': '08a435aef0acbd2a3bee26b84deaca8c88d11678',
    'test_generator_g5_workshop.py': 'df787f115b5b772bee5d0315a794df984648e557',
    'test_generator_g5_home.py': '6753d1a95e8d688d0dea862d9d1e54cc4aca4767',
    'test_generator_g5_preferences.py': '4934549ae78928b7d8244560d0b308cec6fbc187',
    'generator_g5_answers.py': 'd33c34880046e66cd182b7ba4534eeae6b59fecd',
    'test_generator_g5_answers.py': '5c82ef66664bac897a8c94c717715c53c2a59fb5',
    'generator_g4_years.py': '983447f79d424e8fd4c74f6336a0e15c2ab5e502',
    'test_generator_g4_years.py': 'b6c8ee8823fa0dc500701dd3d85bb3f808ee9036',
    'generator_g10_boundary.py': 'bbf87e40fbd39aac5717527f5c42a1dd9aefc845',
    'test_generator_g10_boundary.py': 'cb57fdd3f2a123a9fdb4eb91da034e9e07a67522',
}
F12 = {
    'proposal_facts.py': '62f1fd2f1d89cdef211f81dbd33934d4edfdb503',
    'test_proposal_facts.py': '62da3ef8d66aac5a5e5134b6fcd42019987b2e4f',
}
ISOLATED = {
    'contract_policy.py': '94d891abf8603174e3afd1535c52377c3a566856',
    'reference.py': '6eaa6a6046ec93ff173e0c9a20e4f56e862a78c7',
    'properties.py': '24a2752fb6ed50e3fcb2161443cb93858640859f',
}
FULL_V1 = {
    'reference.py': '764244dd9a04a4141ee68c3e513d2b5049c52c11',
    'contract_policy.py': '94d891abf8603174e3afd1535c52377c3a566856',
}
FULL_V2 = {
    'properties_r2.py': '40057f43c193b3852140749a97222cf0737d9990',
    'test_properties_r2.py': '7896669350d3647dcd1a30482cbf38ccda84ef44',
    'test_r2_mutant_boundaries.py': 'e8d06e688cb063877ae5ef9eb56ef15b1d73ff9c',
    'aggregate.py': '56474941cd566520824a43e9e95f3d09c6642a51',
    'boundary_compare.py': '55b3fc2908f6007e5a8d82a3da9ba899972901f2',
    'panel_r4.py': '03a094aa86c1442cefae047e9e50a480789158e0',
    'test_panel_r4.py': '0b386def6f38f4dee543bd3a3a157911de30fe7e',
    'r4_variants.py': 'f1907b9c9ca5539807d9043a1dd373330a6a35f1',
    'test_r4_variants.py': '231cc660b71d2fc41d3552b3aa40a87eca15610b',
    'test_generator_g3_route.py': 'f41ea39ad59e91aa00cf2ce6cadeae4037219744',
    'properties.py': 'ad1a5aca8df8cf21e5a759b939246635e5543777',
    'contract_v2.py': 'ca9daca7223ce4a1bc7d13b1c4ee82af468264c4',
}
GROUPS = {
    'G2': (['test_generator_g2_travel'], 5),
    'F12': (['test_proposal_facts'], 14),
    'R-M5': (['test_rm5_eligibility_witness', 'test_rm5_standin_witness',
              'test_rm5_repeated_city', 'test_rm5_withheld'], 26),
    'G1': (['test_generator_g1_unnamed'], 6),
    'G5': (['test_generator_g5_answers', 'test_generator_g5_preferences', 'test_generator_g5_home', 'test_generator_g5_workshop', 'test_generator_g5_workshop_late', 'test_generator_g5_album_edits', 'test_generator_g5_settings', 'test_generator_g5_language', 'test_generator_g5_proposal_switches', 'test_generator_g5_move'], 60),
    'G9': (['test_generator_g9_flow'], 6),
    'G8': (['test_generator_g8_size'], 6),
    'G7': (['test_generator_g7_metadata'], 6),
    'G6': (['test_generator_g6_user_albums'], 6),
    'G4': (['test_generator_g4_years', 'test_generator_g4_residence'], 12),
    'G10': (['test_generator_g10_dst', 'test_generator_g10_sparse_home',
             'test_generator_g10_boundary'], 18),
}
FULL_GROUPS = {
    'R-M4b-6-7-8': (['test_properties_r2'], 10),
    'mutant-boundaries': (['test_r2_mutant_boundaries'], 4),
    'r4': (['test_panel_r4', 'test_r4_variants'], 14),
    'G3': (['test_generator_g3_route'], 4),
}
CHILD = '''import sys, unittest, json
sys.path.insert(0, sys.argv[1])
suite = unittest.defaultTestLoader.loadTestsFromNames(sys.argv[3:])
planned = suite.countTestCases()
r = unittest.TextTestRunner(verbosity=2).run(suite)
summary = dict(planned=planned, run=r.testsRun, failures=len(r.failures),
               errors=len(r.errors), skipped=len(r.skipped),
               expected_failures=len(r.expectedFailures),
               unexpected_successes=len(r.unexpectedSuccesses))
print(json.dumps(summary, sort_keys=True))
ok = r.wasSuccessful() and planned == r.testsRun == int(sys.argv[2])
ok = ok and not (r.skipped or r.expectedFailures or r.unexpectedSuccesses)
sys.exit(0 if ok else 1)
'''


def blob(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def stage(directory, pins, target, recorded):
    for name, pin in pins.items():
        data = (directory / name).read_bytes()
        actual = blob(data)
        if actual != pin:
            raise ValueError(f'{name}: expected {pin}, got {actual}')
        (target / name).write_bytes(data)
        recorded[name] = dict(git_blob=actual, sha256=hashlib.sha256(data).hexdigest())


def run(args):
    report = dict(schema='a148-witness-bundle/1', profile=args.profile,
                  data_class='synthetic', native=False, not_a_gate=True,
                  status='BLOCKED', python=sys.version.split()[0], pins={}, groups={},
                  runner_blob=blob(Path(__file__).read_bytes()))
    try:
        with tempfile.TemporaryDirectory(prefix='a148-witness-') as tmp:
            target = Path(tmp)
            stage(args.v2_dir, V2, target, report['pins'])
            stage(args.f12_dir or args.v2_dir, F12, target, report['pins'])
            if args.profile == 'isolated':
                stage(args.reference_dir, ISOLATED, target, report['pins'])
            else:
                stage(args.reference_dir, FULL_V1, target, report['pins'])
                stage(args.v2_dir, FULL_V2, target, report['pins'])
            groups = dict(GROUPS)
            if args.profile == 'full':
                groups.update(FULL_GROUPS)
            for name, (modules, expected) in groups.items():
                p = subprocess.run([sys.executable, '-I', '-B', '-c', CHILD,
                                    str(target), str(expected), *modules], cwd=target,
                                   capture_output=True, text=True, timeout=60)
                report['groups'][name] = dict(expected=expected, exit_code=p.returncode,
                                              stdout=p.stdout, stderr=p.stderr)
                try:
                    report['groups'][name]['summary'] = json.loads(p.stdout)
                except ValueError:
                    report['groups'][name]['summary'] = None
            report['status'] = 'PASS' if all(g['exit_code'] == 0 and g['summary'] is not None
                                             for g in report['groups'].values()) else 'FAIL'
    except (OSError, ValueError, subprocess.TimeoutExpired) as e:
        report['blocker'] = str(e)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--profile', required=True, choices=('isolated', 'full'))
    p.add_argument('--v2-dir', required=True, type=Path)
    p.add_argument('--reference-dir', required=True, type=Path)
    p.add_argument('--f12-dir', type=Path)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    with a.output.open('x', encoding='utf-8') as out:
        report = run(a)
        json.dump(report, out, indent=2, sort_keys=True)
        out.write('\n')
    print(report['status'], {k: v['summary'] for k, v in report['groups'].items()})
    return {'PASS': 0, 'FAIL': 1, 'BLOCKED': 2}[report['status']]


if __name__ == '__main__':
    sys.exit(main())
