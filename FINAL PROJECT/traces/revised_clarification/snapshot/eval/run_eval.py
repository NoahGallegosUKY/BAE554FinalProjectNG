"""Run all cases through real Hermes CLI, three independent sessions per case.

Only the case's request is sent to Hermes. Expected answers remain in the
scorer. Runs execute sequentially because this laptop uses CPU inference.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import urllib.request

from checks import score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from review_report import present

PROFILE = Path(os.environ['LOCALAPPDATA']) / 'hermes/profiles/water-quality'
MODEL = 'bae554-water:4b'
SOURCE_FILES = ['skill/SKILL.md', 'skill/references/protocol.md', 'skill/scripts/check_water.py',
                'tools/hermes_plugin/__init__.py', 'tools/hermes_plugin/plugin.yaml',
                'config/hermes-config.yaml', 'config/Modelfile', 'eval/cases.json',
                'tools/review_report.py', 'eval/checks.py', 'eval/test_checks.py', 'eval/run_eval.py']


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ollama(path, data=None):
    request = urllib.request.Request('http://127.0.0.1:11434' + path,
        data=json.dumps(data).encode() if data is not None else None,
        headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def verify_install():
    pairs = [('skill/SKILL.md', 'skills/water-quality-report-review/SKILL.md'),
             ('skill/scripts/check_water.py', 'plugins/water-quality-checker/check_water.py'),
             ('tools/hermes_plugin/__init__.py', 'plugins/water-quality-checker/__init__.py'),
             ('config/hermes-config.yaml', 'config.yaml')]
    for source, installed in pairs:
        if digest(ROOT / source) != digest(PROFILE / installed):
            raise RuntimeError('Installed/source mismatch: ' + source)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', default='traces/revised_full')
    parser.add_argument('--repeats', type=int, default=3)
    parser.add_argument('--timeout', type=int, default=1200,
                        help='Stop the batch for investigation if a run exceeds this many seconds.')
    parser.add_argument('--cases', nargs='+', help='Optional subset of case IDs')
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error('repeats must be positive')
    destination = (ROOT / args.out).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    raw = destination / 'raw'
    raw.mkdir(exist_ok=True)
    verify_install()
    cases = json.loads((ROOT / 'eval/cases.json').read_text(encoding='utf-8-sig'))
    if args.cases:
        known = {case['id'] for case in cases}
        if set(args.cases) - known:
            parser.error('Unknown case ID')
        cases = [case for case in cases if case['id'] in args.cases]
    fingerprints = {path: digest(ROOT / path) for path in SOURCE_FILES}
    manifest_path = destination / 'manifest.json'
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        if manifest.get('case_ids') != [c['id'] for c in cases] or manifest['source_sha256'] != fingerprints or manifest['repeats'] != args.repeats:
            raise RuntimeError('Sources/settings changed. Use a new output directory for a new experiment.')
    else:
        model_info = ollama('/api/show', {'model': MODEL})
        tags = ollama('/api/tags')
        model_tag = next(m for m in tags['models'] if m['name'] == MODEL)
        if 'temperature' not in model_info.get('parameters', '') or '0.7' not in model_info['parameters']:
            raise RuntimeError('Expected nonzero temperature 0.7 in project model parameters.')
        manifest = dict(started_utc=now(), harness='native Hermes CLI', model=MODEL,
                        model_digest=model_tag['digest'], model_parameters=model_info['parameters'],
                        model_details=model_info['details'], reasoning='none', temperature=0.7,
                        case_ids=[c['id'] for c in cases], seed=None, repeats=args.repeats, planned_runs=len(cases)*args.repeats,
                        max_turns=6, profile='water-quality', source_sha256=fingerprints,
                        hermes_version=subprocess.check_output(['hermes', '--version'], text=True, encoding='utf-8', errors='replace'),
                        status='running')
        snapshot = destination / 'snapshot'
        for path in SOURCE_FILES:
            target = snapshot / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / path, target)
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf-8')

    ledger = destination / 'runs.jsonl'
    completed = set()
    if ledger.exists():
        for line in ledger.read_text(encoding='utf-8').splitlines():
            prior = json.loads(line)
            completed.add((prior['case_id'], prior['repeat']))
    for repeat in range(1, args.repeats+1):
        for case in cases:
            if (case['id'], repeat) in completed:
                continue
            # A resume or concurrent edit must not silently mix experiments.
            verify_install()
            if any(digest(ROOT / p) != h for p, h in fingerprints.items()):
                raise RuntimeError('Source changed during baseline; stopped before next run.')
            run_id = f'{case["id"]}_r{repeat}'
            request_path = raw / f'{run_id}.request.txt'
            request_path.write_text(case['request'], encoding='utf-8')
            stdout_path, stderr_path = raw / f'{run_id}.jsonl', raw / f'{run_id}.stderr.log'
            if stdout_path.exists():
                raise RuntimeError(f'Unrecorded raw run exists: {run_id}. Inspect it before resuming.')
            command = ['hermes', '-p', 'water-quality', 'chat', '--provider', 'custom',
                       '--base-url', 'http://127.0.0.1:11434/v1', '--model', MODEL,
                       '--toolsets', 'water_quality', '--skills', 'water-quality-report-review',
                       '--reasoning', 'none', '--max-turns', '6', '--format', 'stream-json',
                       '--query-file', str(request_path)]
            print(f'START {run_id} ({len(completed)+1}/{manifest["planned_runs"]})', flush=True)
            started, clock = now(), time.monotonic()
            with stdout_path.open('wb') as output, stderr_path.open('wb') as errors:
                process = subprocess.Popen(command, cwd=ROOT, stdout=output, stderr=errors,
                                           env={**os.environ, 'PYTHONUTF8': '1'})
                try:
                    returncode = process.wait(timeout=args.timeout)
                except subprocess.TimeoutExpired:
                    process.terminate()
                    process.wait(timeout=30)
                    manifest['status'] = 'needs_attention_timeout'
                    manifest['timed_out_run'] = run_id
                    manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
                    raise RuntimeError('CLI timeout; inspect gateway session before resuming. No automatic retry.')
            events, parse_errors = [], []
            for line_number, line in enumerate(stdout_path.read_text(encoding='utf-8-sig', errors='replace').splitlines(), 1):
                if not line.strip():
                    continue
                try:
                    events.append(json.loads(line))
                except ValueError:
                    parse_errors.append(line_number)
            if returncode == 0 and events and events[-1].get('type') == 'result' and events[-1].get('exit_code') == 0:
                events[-1] = present(events, case["request"])
            run = dict(run_id=run_id, case_id=case['id'], repeat=repeat, request=case['request'],
                       started_utc=started, ended_utc=now(), duration_seconds=round(time.monotonic()-clock, 3),
                       returncode=returncode, events=events, non_json_stdout_lines=parse_errors,
                       stdout_path=str(stdout_path.relative_to(ROOT)), stderr_path=str(stderr_path.relative_to(ROOT)))
            run.update(score(case, run))
            with ledger.open('a', encoding='utf-8') as stream:
                stream.write(json.dumps(run, ensure_ascii=False) + '\n')
            completed.add((case['id'], repeat))
            manifest.update(completed_runs=len(completed), last_completed=run_id, updated_utc=now())
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
            print(f'END {run_id}: tool={run["checks"]["measurements_and_tool_use"]["pass"]} '
                  f'answer={run["checks"]["decision_and_reporting"]["pass"]} '
                  f'time={run["duration_seconds"]:.1f}s', flush=True)
    manifest.update(status='complete', completed_utc=now())
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(f'COMPLETE: {len(completed)} saved runs at {ledger}', flush=True)


if __name__ == '__main__':
    main()
