"""B 功能验收：保存输入、参考答案、真实 stdout/stderr 与逐项检查结果。

可在 Windows/Linux 运行；不设置配额、不采集性能，不替代 openEuler 系统验收。
"""
import argparse
import json
import platform
import subprocess
from subprocess import run as run_command
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from workloads.dataset import generate, reference, sha256, check_output


def verify(output, rows=10000):
    """在全新目录运行正常/异常负载；失败证据也保留，返回功能检查报告。"""
    if type(rows) is not int or not 1 <= rows <= 100000:
        raise ValueError('rows must be an integer in [1,100000]')
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    workload = ROOT / 'workloads/group_aggregate.py'
    version = sha256(workload)
    data = output / 'input.csv'
    metadata = generate(data, rows, min(rows, 29), 42)
    expected = reference(data)
    (output / 'input.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    (output / 'reference.json').write_text(json.dumps(expected, indent=2), encoding='utf-8')

    # 先固定验收场景，再执行，避免根据结果改变预期。
    cases = [('normal', data, [], True),
             ('two-passes', data, ['--passes', '2'], True),
             ('extra-15', data, ['--extra-percent', '15'], True),
             ('extra-100', data, ['--extra-percent', '100'], True)]
    for name, body in [('bad-value', '0,10001'), ('negative-group', '-1,0'),
                       ('bad-columns', '0,1,2')]:
        bad = output / (name + '.csv')
        bad.write_text('group,value\n' + body + '\n', encoding='utf-8', newline='\n')
        cases.append((name, bad, [], False))
    records = []
    for name, input_path, options, should_succeed in cases:
        directory = output / name
        directory.mkdir()
        command = [sys.executable, str(workload), str(input_path), *options]
        (directory / 'argv.json').write_text(json.dumps(command, indent=2), encoding='utf-8')
        error = None
        try:
            # 使用 argv 而非 shell 拼接，含空格/中文的路径也能正确传给子进程。
            run = run_command(command, capture_output=True, timeout=30)
            stdout, stderr, exit_code = run.stdout, run.stderr, run.returncode
        except subprocess.TimeoutExpired as exc:
            stdout, stderr, exit_code = exc.stdout or b'', exc.stderr or b'', None
            error = 'timeout'
        except OSError as exc:
            stdout, stderr, exit_code = b'', b'', None
            error = str(exc)
        (directory / 'stdout.log').write_bytes(stdout)
        (directory / 'stderr.log').write_bytes(stderr)
        exact = check_output(directory / 'stdout.log', expected) if should_succeed else False
        # 异常用例须明确报错且不能输出成功结果；错误用例通过不是负载成功。
        passed = (error is None and
                  ((exit_code == 0 and exact) if should_succeed else
                   (exit_code != 0 and not stdout and bool(stderr))))
        records.append({'case': name, 'expected': 'success' if should_succeed else 'input_rejected',
                        'exit_code': exit_code, 'error': error, 'exact_output': exact,
                        'check_passed': passed, 'stdout_sha256': sha256(directory / 'stdout.log')})

    unchanged = sha256(data) == metadata['sha256'] and sha256(workload) == version
    # 这个独立格式不是 run 1.1；不会被 C 当成性能测量样本。
    result = {'kind': 'member-b-functional-validation-v1',
              'timestamp_utc': datetime.now(timezone.utc).isoformat(),
              'platform': platform.platform(), 'python': platform.python_version(),
              'purpose': 'functional checks only; no performance claims',
              'workload_sha256': version, 'validator_sha256': sha256(Path(__file__)),
              'reference_sha256': sha256(ROOT / 'workloads/dataset.py'),
              'input_unchanged': unchanged, 'checks': records,
              'passed': unchanged and all(row['check_passed'] for row in records)}
    (output / 'validation.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--rows', type=int, default=10000)
    args = parser.parse_args()
    try:
        result = verify(args.output, args.rows)
    except (OSError, ValueError) as exc:
        parser.exit(2, str(exc) + '\n')
    print(json.dumps({'passed': result['passed'], 'checks': len(result['checks']),
                      'report': str(args.output / 'validation.json')}, ensure_ascii=False))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
