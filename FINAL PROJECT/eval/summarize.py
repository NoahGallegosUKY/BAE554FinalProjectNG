"""Re-score saved Hermes traces and produce per-case results without model calls."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import statistics

from checks import final_event, parse_answer, score

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('batch', nargs='?', default='traces/baseline_2026-11-30')
    args = parser.parse_args()
    batch = ROOT / args.batch
    cases = json.loads((batch / 'snapshot/eval/cases.json').read_text(encoding='utf-8-sig'))
    manifest = json.loads((batch / 'manifest.json').read_text(encoding='utf-8'))
    if 'case_ids' in manifest:
        cases = [case for case in cases if case['id'] in manifest['case_ids']]
    by_id = {case['id']: case for case in cases}
    runs = [json.loads(line) for line in (batch / 'runs.jsonl').read_text(encoding='utf-8').splitlines()]
    scored, rows, reasons = [], [], Counter()
    for run in runs:
        result = score(by_id[run['case_id']], run)
        entry = {**run, **result}
        scored.append(entry)
        row = dict(run_id=run['run_id'], case_id=run['case_id'], repeat=run['repeat'],
                   tool_pass=result['checks']['measurements_and_tool_use']['pass'],
                   answer_pass=result['checks']['decision_and_reporting']['pass'],
                   overall_pass=result['overall_pass'], duration_seconds=run['duration_seconds'],
                   failure_reasons='; '.join(reason for check in result['checks'].values() for reason in check['reasons']))
        rows.append(row)
        reasons.update(reason for check in result['checks'].values() for reason in check['reasons'])
    with (batch / 'scores.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=['run_id','case_id','repeat','tool_pass','answer_pass','overall_pass','duration_seconds','failure_reasons'])
        writer.writeheader()
        writer.writerows(rows)
    (batch / 'scored_runs.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in scored), encoding='utf-8')
    manifest = json.loads((batch / 'manifest.json').read_text(encoding='utf-8'))
    title = 'Revised agent evaluation' if 'case_ids' in manifest else 'Baseline evaluation results'
    lines = ['# ' + title, '',
             f'Completed: {len(runs)}/{manifest["planned_runs"]} planned runs. Batch state: {manifest["status"]}.', '',
             'Native Hermes CLI with a new session per run; local `bae554-water:4b` (Qwen 3.5 4B, Q4_K_M), temperature 0.7, thinking off, up to six tool iterations. No fixed seed. Skill, tool and model were held constant.', '',
             'Both checks must pass for an overall pass. A failed response-format check does not by itself mean the numeric classification was wrong.', '',
             '| Case | Type | Measurements/tool | Decision/reporting | Overall | Reliability |',
             '|---|---|---|---|---|---|']
    for case in cases:
        subset = [r for r in scored if r['case_id'] == case['id']]
        n = len(subset)
        counts = [sum(r['checks'][name]['pass'] for r in subset) for name in ('measurements_and_tool_use','decision_and_reporting')]
        total = sum(r['overall_pass'] for r in subset)
        label = 'single trial' if n == manifest['repeats'] == 1 else 'pending' if n < manifest['repeats'] else ('reliable' if total == n else 'always fails' if total == 0 else 'inconsistent !')
        lines.append(f'| {case["id"]} | {case["type"]} | {counts[0]}/{n} | {counts[1]}/{n} | {total}/{n} | {label} |')
    lines += ['', '## Overall counts', '']
    for name in ('measurements_and_tool_use','decision_and_reporting'):
        n = sum(r['checks'][name]['pass'] for r in scored)
        lines.append(f'- {name}: {n}/{len(runs)} ({100*n/len(runs):.1f}%).' if runs else f'- {name}: pending.')
    if runs:
        total = sum(r['overall_pass'] for r in scored)
        lines += [f'- Overall: {total}/{len(runs)} ({100*total/len(runs):.1f}%).',
                  f'- Median elapsed time: {statistics.median(r["duration_seconds"] for r in runs):.1f} seconds.',
                  f'- Total elapsed run time: {sum(r["duration_seconds"] for r in runs)/60:.1f} minutes.']
    lines += ['', '## Failure reasons', ''] + [f'- `{reason}`: {count} runs.' for reason,count in reasons.most_common()]
    lines += ['', '## Final answers for manual review', '',
              'These original answers are preserved for checking semantic claims that the structural checker does not fully assess.', '']
    for run in runs:
        lines += [f'### {run["run_id"]}', '', f'[Full trace](raw/{run["run_id"]}.jsonl)', '',
                  '```text', final_event(run).get('text','[No final answer]'), '```', '']
    (batch / 'results.md').write_text('\n'.join(lines), encoding='utf-8')
    print('\n'.join(lines[:12+len(cases)]))


if __name__ == '__main__':
    main()
