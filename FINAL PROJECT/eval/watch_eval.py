"""Live read-only console view. Ctrl+C closes the view, not the evaluation."""

import json
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[1]
BATCH = ROOT / 'traces/baseline_2026-11-30'


def display():
    try:
        manifest = json.loads((BATCH / 'manifest.json').read_text(encoding='utf-8'))
        cases = json.loads((BATCH / 'snapshot/eval/cases.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return 'Waiting for evaluation metadata...'
    runs = []
    if (BATCH / 'runs.jsonl').exists():
        for line in (BATCH / 'runs.jsonl').read_text(encoding='utf-8').splitlines():
            try:
                runs.append(json.loads(line))
            except ValueError:
                pass  # The writer may be appending a record during this refresh.
    done = {run['run_id'] for run in runs}
    started = sorted((BATCH / 'raw').glob('*.request.txt'), key=lambda p: p.stat().st_mtime)
    current = [p.name.replace('.request.txt', '') for p in started if p.name.replace('.request.txt', '') not in done]
    lines = ['WATER QUALITY AGENT - LIVE EVALUATION', '',
             f'Completed: {len(runs)}/{manifest["planned_runs"]}  |  State: {manifest["status"]}',
             'Current run: ' + (', '.join(current) or 'between runs / finished'),
             'Tool check: correct numeric inputs and tool evidence',
             'Answer check: JSON format, correct decision/flags, clarification', '',
             f'{"Case":<7} {"Runs":<7} {"Tool pass":<12} {"Answer pass":<13} {"Overall":<9}',
             '-' * 52]
    for case in cases:
        subset = [r for r in runs if r['case_id'] == case['id']]
        n = len(subset)
        tool = sum(r['checks']['measurements_and_tool_use']['pass'] for r in subset)
        answer = sum(r['checks']['decision_and_reporting']['pass'] for r in subset)
        overall = sum(r['overall_pass'] for r in subset)
        lines.append(f'{case["id"]:<7} {str(n)+"/3":<7} {str(tool)+"/"+str(n):<12} {str(answer)+"/"+str(n):<13} {str(overall)+"/"+str(n):<9}')
    if runs:
        last = runs[-1]
        reasons = [reason for check in last['checks'].values() for reason in check['reasons']]
        lines += ['', f'Last completed: {last["run_id"]} ({last["duration_seconds"]:.0f} seconds)',
                  'Result: ' + ('PASS' if last['overall_pass'] else '; '.join(reasons)), '',
                  'Most recent answer:']
        result = next((e for e in reversed(last['events']) if e.get('type') == 'result'), {})
        lines += [result.get('text', '[No final answer]')[:1800]]
    lines += ['', 'Refreshes every 2 seconds. Ctrl+C closes this view only.']
    return '\n'.join(lines)


if __name__ == '__main__':
    try:
        while True:
            print('\033[2J\033[H' + display(), flush=True)
            time.sleep(2)
    except KeyboardInterrupt:
        print('\nProgress view closed. Evaluation is unaffected.')
