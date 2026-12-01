"""Capture the project's standard unittest CLI without changing its tests."""
import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
FILES = [
    'test_image.py', 'test_magenta_ink.py', 'test_magenta_color_layers.py',
    'test_color_canvas_alignment.py', 'test_flat_color_regions.py',
    'test_flat_color_reference.py', 'test_flat_color_render.py',
    'test_flat_color_quality.py',
]
temporary = OUT / 'tmp'
temporary.mkdir(exist_ok=False)
environment = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1',
                   GIT_OPTIONAL_LOCKS='0', TEMP=str(temporary), TMP=str(temporary),
                   TMPDIR=str(temporary))
results = []
batch_start = time.perf_counter()
started = datetime.datetime.now(datetime.timezone.utc).isoformat()
for filename in FILES:
    args = [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'tests',
            '-p', filename, '-v']
    command = '.\\.venv\\Scripts\\python.exe -B -m unittest discover -s tests -p ' + filename + ' -v'
    begin = time.perf_counter()
    run = subprocess.run(args, cwd=ROOT, env=environment, capture_output=True,
                         encoding='utf-8', errors='strict', timeout=600)
    elapsed = time.perf_counter() - begin
    stem = Path(filename).stem
    (OUT / (stem + '.stdout.log')).write_text(run.stdout, encoding='utf-8')
    (OUT / (stem + '.stderr.log')).write_text(run.stderr, encoding='utf-8')
    text = run.stdout + '\n' + run.stderr
    summary = re.search(r'Ran (\d+) tests? in ([0-9.]+)s', text)
    collected = re.findall(r'(?m)^test_\S+ \(([^\n]+)\) \.\.\. ', text)
    counts = dict(tests=int(summary.group(1)) if summary else None,
                  failures=0, errors=0, skipped=0, expected_failures=0,
                  unexpected_successes=0)
    endings = re.findall(r'(?m)^(?:OK|FAILED)(?: \(([^\n]+)\))?\s*$', text)
    labels = {'failures': 'failures', 'errors': 'errors', 'skipped': 'skipped',
              'expected failures': 'expected_failures',
              'unexpected successes': 'unexpected_successes'}
    for ending in endings:
        for label, value in re.findall(r'([a-z ]+)=(\d+)', ending):
            if label.strip() in labels:
                counts[labels[label.strip()]] = int(value)
    counts['passed'] = (counts['tests'] - sum(counts[k] for k in
        ('failures', 'errors', 'skipped', 'expected_failures', 'unexpected_successes'))
        if counts['tests'] is not None else None)
    warning_lines = [line for line in text.splitlines() if re.search(
        r'(?:Deprecation|PendingDeprecation|Runtime|User|Future|Resource|Import)Warning:', line)]
    result = dict(file='tests/' + filename, command=command, argv=args,
                  cwd=str(ROOT), exit_code=run.returncode, wall_seconds=elapsed,
                  unittest_seconds=float(summary.group(2)) if summary else None,
                  collected_test_ids=collected, collected_count=len(collected),
                  counts=counts, warning_lines=warning_lines,
                  complete_summary=bool(summary and endings),
                  stdout_log=stem + '.stdout.log', stderr_log=stem + '.stderr.log')
    results.append(result)
    document = dict(started_utc=started, elapsed_wall_seconds=time.perf_counter()-batch_start,
                    commands=results, completed_files=len(results), requested_files=len(FILES),
                    environment_overrides={k: environment[k] for k in
                        ('PYTHONDONTWRITEBYTECODE', 'PYTHONUTF8', 'GIT_OPTIONAL_LOCKS', 'TEMP', 'TMP', 'TMPDIR')})
    (OUT / 'execution-results.json').write_text(
        json.dumps(document, ensure_ascii=True, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ('file', 'exit_code', 'wall_seconds',
        'unittest_seconds', 'counts', 'collected_count')}), flush=True)
print('BATCH_FINISHED', flush=True)
sys.exit(0 if all(r['exit_code'] == 0 and r['complete_summary'] for r in results) else 1)
