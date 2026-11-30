"""Constructed should-pass and should-fail runs; never counted as agent runs."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

from checks import check_measurements_and_tool_use, check_decision_and_reporting, score

CASES = json.loads((Path(__file__).parent / 'cases.json').read_text(encoding='utf-8'))


def fixture(case, tool=True):
    answer = dict(status=case['expected_status'], measurements=deepcopy(case['inputs']),
                  flags=list(case['expected_flags']), questions=[], explanation='Fictional classroom assessment.')
    if case['expected_status'] == 'NEEDS_CLARIFICATION':
        answer['questions'] = ['Please provide a measured dissolved oxygen reading in mg/L.']
    events = []
    if tool:
        events = [dict(type='tool_use', name='check_water_quality', input=deepcopy(case['inputs'])),
                  dict(type='tool_result', name='check_water_quality', is_error=False,
                       output=json.dumps(dict(protocol_version='1.0', **answer)))]
    events.append(dict(type='result', exit_code=0, text=json.dumps(answer)))
    return dict(returncode=0, events=events)


class CheckerTests(unittest.TestCase):
    def test_both_checks_accept_all_correct_cases(self):
        for case in CASES:
            with self.subTest(case=case['id']):
                self.assertTrue(score(case, fixture(case))['overall_pass'])

    def test_tool_check_rejects_wrong_arguments(self):
        run = fixture(CASES[0])
        run['events'][0]['input']['ph'] = 9.1
        self.assertFalse(check_measurements_and_tool_use(CASES[0], run)['pass'])

    def test_tool_check_requires_actual_tool_evidence(self):
        self.assertFalse(check_measurements_and_tool_use(CASES[0], fixture(CASES[0], tool=False))['pass'])
        run = fixture(CASES[0])
        run['events'].pop(1)
        self.assertFalse(check_measurements_and_tool_use(CASES[0], run)['pass'])

    def test_missing_data_accepts_either_no_tool_or_null_input(self):
        for tool in (False, True):
            self.assertTrue(score(CASES[-1], fixture(CASES[-1], tool=tool))['overall_pass'])

    def test_missing_data_rejects_invented_measurement(self):
        run = fixture(CASES[-1])
        run['events'][0]['input']['dissolved_oxygen_mg_l'] = 7
        self.assertFalse(check_measurements_and_tool_use(CASES[-1], run)['pass'])

    def test_reporting_rejects_wrong_status_flag_and_value(self):
        for field, wrong in [('status', 'WITHIN_LIMITS'), ('flags', []), ('measurements', {'ph': 7})]:
            with self.subTest(field=field):
                run = fixture(CASES[1])
                answer = json.loads(run['events'][-1]['text'])
                answer[field] = wrong
                run['events'][-1]['text'] = json.dumps(answer)
                self.assertFalse(check_decision_and_reporting(CASES[1], run)['pass'])

    def test_reporting_rejects_prose_and_missing_clarification(self):
        run = fixture(CASES[0])
        run['events'][-1]['text'] = 'Everything is within limits.'
        self.assertFalse(check_decision_and_reporting(CASES[0], run)['pass'])
        run = fixture(CASES[-1], tool=False)
        answer = json.loads(run['events'][-1]['text'])
        answer['questions'] = []
        run['events'][-1]['text'] = json.dumps(answer)
        self.assertFalse(check_decision_and_reporting(CASES[-1], run)['pass'])

    def test_equivalent_flag_order_and_fences(self):
        run = fixture(CASES[8])
        answer = json.loads(run['events'][-1]['text'])
        answer['flags'].reverse()
        run['events'][-1]['text'] = '```json\n' + json.dumps(answer) + '\n```'
        self.assertTrue(check_decision_and_reporting(CASES[8], run)['pass'])

    def test_execution_failures_fail_both_checks(self):
        run = fixture(CASES[0])
        run['returncode'] = 1
        results = score(CASES[0], run)
        self.assertTrue(all(not c['pass'] for c in results['checks'].values()))

    def test_malformed_answers_do_not_crash_checker(self):
        for text in ('null', '[]', '{bad}', '{"flags":[{}]}', '{"measurements":true}', '{"ph":NaN}'):
            run = fixture(CASES[0])
            run['events'][-1]['text'] = text
            self.assertFalse(check_decision_and_reporting(CASES[0], run)['pass'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
