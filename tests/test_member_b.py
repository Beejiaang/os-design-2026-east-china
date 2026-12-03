"""B boundary/cleanup regression fixtures; never performance measurements."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from workloads.dataset import generate, reference, check_output
from workloads.group_aggregate import aggregate
from experiments.compare_tools import native_run, parse_time, quota_matches
from experiments.verify_workload import verify


class MemberBTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_cli_exact_bytes_all_work_controls(self):
        data = self.root / 'input.csv'
        data.write_text('group,value\n2,10000\n0,-10000\n2,-10000\n', encoding='utf-8')
        expected = reference(data)
        for passes in (1, 2, 4):
            for extra in (0, 5, 15, 25, 100):
                with self.subTest(passes=passes, extra=extra):
                    result = subprocess.run([sys.executable, str(ROOT / 'workloads/group_aggregate.py'),
                        str(data), '--passes', str(passes), '--extra-percent', str(extra)],
                        capture_output=True, timeout=10)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    output = self.root / 'stdout.log'
                    output.write_bytes(result.stdout)
                    self.assertTrue(check_output(output, expected), repr(result.stdout))

    def test_input_domain_matches_independent_reference(self):
        for body in ('0,10001', '0,-10001', '-1,0', '9223372036854775808,0',
                     '0,no', '0,1,2', '0', ',1'):
            data = self.root / 'bad.csv'
            data.write_text('group,value\n' + body + '\n', encoding='utf-8')
            for method in (aggregate, reference):
                with self.subTest(body=body, method=method.__name__):
                    with self.assertRaises(ValueError):
                        method(data)

    def test_hand_computed_boundaries_empty_and_reordered(self):
        data = self.root / 'input.csv'
        for body, expected in (
            ('', {'rows': 0, 'groups': []}),
            ('9223372036854775807,10000\n0,-10000\n9223372036854775807,-10000\n',
             {'rows': 3, 'groups': [[0, 1, -10000], [9223372036854775807, 2, 0]]})):
            data.write_text('group,value\n' + body, encoding='utf-8')
            self.assertEqual(aggregate(data), expected)
            self.assertEqual(reference(data), expected)

    def test_generated_matrix_and_no_overwrite(self):
        for seed in (0, 1, 42, 2**32-1):
            for rows, groups in ((1, 1), (31, 1), (31, 31), (1001, 29)):
                with self.subTest(seed=seed, rows=rows, groups=groups):
                    data = self.root / f'{seed}-{rows}-{groups}.csv'
                    generate(data, rows, groups, seed)
                    self.assertEqual(aggregate(data), reference(data))
                    before = data.read_bytes()
                    with self.assertRaises(FileExistsError):
                        generate(data, rows, groups, seed)
                    self.assertEqual(data.read_bytes(), before)

    def test_exact_checker_rejects_corrupted_serializations(self):
        expected = {'rows': 1, 'groups': [[0, 1, 2]]}
        path = self.root / 'stdout.log'
        for body in (b'{"rows":true,"groups":[[0,1,2]]}\n',
                     b'{"rows":9,"rows":1,"groups":[[0,1,2]]}\n',
                     b'{"rows":1,"groups":[[0,1,2]]}\nextra',
                     b'{"rows":1,"groups":[[0,1,3]]}\n', b''):
            path.write_bytes(body)
            self.assertFalse(check_output(path, expected))

    def test_bad_snapshot_still_cleans_and_finalizes(self):
        for index, snapshot in enumerate(('{', '[]', '{}', '{"cgroup_path":null}')):
            directory = self.root / str(index)
            def launch(*args, **kwargs):
                (directory / 'snapshot.json').write_text(snapshot)
                return subprocess.CompletedProcess([], 0, '', '')
            with self.subTest(snapshot=snapshot), patch('experiments.compare_tools.subprocess.run', side_effect=launch), \
                 patch('experiments.compare_tools.cleanup', return_value=(True, {'fixture': True})) as clean:
                result = native_run({'timeout_seconds': 1, 'command': ['fixture']}, 50, directory, Path('time'))
                clean.assert_called_once()
                self.assertEqual(result['status'], 'error')
                self.assertTrue(result['cleanup_ok'])
                self.assertTrue(result['error'])
                self.assertEqual(json.loads((directory / 'native-result.json').read_text()), result)

    def test_failed_cleanup_overrides_execution_and_is_saved(self):
        directory = self.root / 'cleanup'
        with patch('experiments.compare_tools.subprocess.run', side_effect=OSError('fixture launch error')), \
             patch('experiments.compare_tools.cleanup', return_value=(False, {'fixture': True})):
            result = native_run({'timeout_seconds': 1, 'command': ['fixture']}, 50, directory, Path('time'))
        self.assertEqual(result['status'], 'cleanup_failed')
        self.assertFalse(json.loads((directory / 'native-result.json').read_text())['cleanup_ok'])

    def test_quota_rejects_malformed_period_and_negative_budget(self):
        for value in ('max 0', 'max -1', 'max garbage', '-50000 -100000', '50000 0'):
            for quota in (None, 50):
                with self.subTest(value=value, quota=quota):
                    self.assertFalse(quota_matches({'cpu_max': value}, quota))

    def test_time_rejects_overflowing_cpu_sum(self):
        path = self.root / 'time.txt'
        path.write_text('1,1e308,1e308,0\n')
        with self.assertRaises(ValueError):
            parse_time(path)

    def test_timeout_and_cancellation_preserve_cleanup(self):
        for index, failure in enumerate((subprocess.TimeoutExpired('fixture', 1), KeyboardInterrupt())):
            directory = self.root / f'interrupted-{index}'
            with self.subTest(failure=type(failure).__name__), \
                 patch('experiments.compare_tools.subprocess.run', side_effect=failure), \
                 patch('experiments.compare_tools.cleanup', return_value=(True, {})) as clean:
                result = native_run({'timeout_seconds': 1, 'command': ['fixture']}, 50, directory, Path('time'))
                clean.assert_called_once()
                self.assertEqual(result['status'], 'interrupted' if index else 'error')
                self.assertTrue(result['cleanup_ok'])
                self.assertTrue((directory / 'native-result.json').is_file())

    def test_verifier_keeps_failed_checks_and_refuses_overwrite(self):
        output = self.root / 'verify'
        # 返回 0 但答案错误的程序必须让验收失败；不能只检查退出码。
        with patch('experiments.verify_workload.run_command',
                   return_value=subprocess.CompletedProcess([], 0, b'{}\n', b'')):
            report = verify(output, 3)
        self.assertFalse(report['passed'])
        self.assertEqual(len(report['checks']), 7)
        self.assertTrue(all(not row['check_passed'] for row in report['checks']))
        before = (output / 'validation.json').read_bytes()
        with self.assertRaises(FileExistsError):
            verify(output, 3)
        self.assertEqual((output / 'validation.json').read_bytes(), before)

    def test_verifier_records_launch_errors_and_timeouts(self):
        for index, error in enumerate((OSError('fixture missing executable'),
                                       subprocess.TimeoutExpired('fixture', 30, output=b'partial'))):
            with self.subTest(error=type(error).__name__), \
                 patch('experiments.verify_workload.run_command', side_effect=error):
                report = verify(self.root / f'verify-{index}', 3)
                self.assertFalse(report['passed'])
                self.assertTrue(all(row['error'] and not row['check_passed'] for row in report['checks']))


if __name__ == '__main__':
    unittest.main()
