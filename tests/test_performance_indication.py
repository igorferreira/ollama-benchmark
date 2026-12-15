"""Deterministic indication tests; synthetic data only, with no inference calls."""
import copy
import http.client
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

from backend.exports import csv_export
from backend.history import HistoryRepository
from backend.http import AppServer
from backend.manager import BenchmarkManager
from backend.metrics import performance_indication


def comparison(repetitions=3):
    return {
        'status': 'completed',
        'settings': {'models': ['alpha', 'beta'], 'repetitions': repetitions, 'prompt': 'Synthetic'},
        'rows': [{'model': model, 'run': run, 'status': 'completed',
                  'tokens_per_s': 20 if model == 'alpha' else 30,
                  'first_text_s': 0.2 if model == 'alpha' else 0.4}
                 for model in ('alpha', 'beta') for run in range(1, repetitions + 1)],
        'current': None, 'started_at': None, 'error': None, 'live': None,
    }


class PerformanceIndicationTests(unittest.TestCase):
    def assert_unavailable(self, state, reason):
        for indication in performance_indication(state).values():
            self.assertEqual(indication, {'status': 'insufficient_data', 'reason': reason,
                                          'winners': [], 'candidates': []})

    def test_distinct_objectives_without_mutation(self):
        state = comparison()
        original = copy.deepcopy(state)
        result = performance_indication(state)
        self.assertEqual(result['tokens_per_s']['winners'], ['beta'])
        self.assertEqual(result['first_text_s']['winners'], ['alpha'])
        self.assertEqual(result['tokens_per_s']['status'], 'recommended')
        self.assertIsNone(result['tokens_per_s']['reason'])
        self.assertEqual(result['tokens_per_s']['candidates'], [
            {'model': 'alpha', 'median': 20, 'valid_repetitions': 2},
            {'model': 'beta', 'median': 30, 'valid_repetitions': 2},
        ])
        self.assertEqual(state, original)

    def test_median_excludes_first_run_and_outlier_does_not_win(self):
        state = comparison(4)
        for row, speed in zip(state['rows'], [99999, 20, 30, 100, 0.01, 40, 40, 40]):
            row['tokens_per_s'] = speed
        result = performance_indication(state)['tokens_per_s']
        self.assertEqual(result['candidates'][0]['median'], 30)
        self.assertEqual(result['candidates'][0]['valid_repetitions'], 3)
        self.assertEqual(result['winners'], ['beta'])

    def test_exact_ties_preserve_selection_order(self):
        state = comparison()
        state['settings']['models'].reverse()
        for row in state['rows']:
            row['tokens_per_s'] = 20
        result = performance_indication(state)['tokens_per_s']
        self.assertEqual(result['status'], 'tie')
        self.assertEqual(result['winners'], ['beta', 'alpha'])
        self.assertIsNone(result['reason'])

    def test_small_difference_is_not_rounded_to_tie(self):
        state = comparison()
        for row in state['rows']:
            row['tokens_per_s'] = 20 if row['model'] == 'alpha' else 20.000000001
        self.assertEqual(performance_indication(state)['tokens_per_s']['winners'], ['beta'])

    def test_zero_latency_valid_but_zero_speed_missing(self):
        state = comparison()
        for row in state['rows'][:3]:
            row.update(first_text_s=0, tokens_per_s=0)
        result = performance_indication(state)
        self.assertEqual(result['first_text_s']['winners'], ['alpha'])
        self.assertEqual(result['first_text_s']['candidates'][0]['median'], 0)
        self.assertEqual(result['tokens_per_s']['reason'], 'too_few_samples')
        self.assertEqual(result['tokens_per_s']['winners'], [])
        self.assertEqual(result['tokens_per_s']['candidates'][0],
                         {'model': 'alpha', 'median': None, 'valid_repetitions': 0})

    def test_invalid_metric_values_excluded_per_objective(self):
        for value in [None, True, False, float('nan'), float('inf'), -float('inf'), -1, '30', 10 ** 400]:
            with self.subTest(value=repr(value)):
                state = comparison()
                state['rows'][1]['tokens_per_s'] = value
                result = performance_indication(state)
                self.assertEqual(result['tokens_per_s']['reason'], 'too_few_samples')
                self.assertEqual(result['tokens_per_s']['candidates'][0]['valid_repetitions'], 1)
                self.assertEqual(result['tokens_per_s']['candidates'][0]['median'], 20)
                self.assertEqual(result['first_text_s']['winners'], ['alpha'])
                json.dumps(result, allow_nan=False)
        state = comparison()
        del state['rows'][1]['first_text_s']
        self.assertEqual(performance_indication(state)['first_text_s']['reason'], 'too_few_samples')

    def test_valid_subset_sufficient_and_overflow_median_unavailable(self):
        state = comparison(4)
        state['rows'][1]['tokens_per_s'] = None
        result = performance_indication(state)['tokens_per_s']
        self.assertEqual(result['status'], 'recommended')
        self.assertEqual(result['candidates'][0]['valid_repetitions'], 2)
        state = comparison()
        for row in state['rows'][:3]:
            row['tokens_per_s'] = 1e308
        result = performance_indication(state)
        self.assertEqual(result['tokens_per_s']['reason'], 'too_few_samples')
        self.assertIsNone(result['tokens_per_s']['candidates'][0]['median'])
        json.dumps(result, allow_nan=False)

    def test_two_total_runs_are_not_two_repetitions(self):
        result = performance_indication(comparison(2))['tokens_per_s']
        self.assertEqual(result['reason'], 'too_few_samples')
        self.assertEqual([item['valid_repetitions'] for item in result['candidates']], [1, 1])

    def test_nonterminal_and_unsuccessful_comparisons(self):
        for status, reason in [('running', 'active'), ('cancelling', 'active'), ('idle', 'no_comparison'),
                               ('failed', 'unsuccessful'), ('cancelled', 'unsuccessful')]:
            with self.subTest(status=status):
                self.assert_unavailable({**comparison(), 'status': status}, reason)
        self.assert_unavailable({'status': 'completed'}, 'no_comparison')

    def test_one_or_no_model_has_no_ranking(self):
        for models in [[], ['alpha']]:
            state = comparison()
            state['settings']['models'] = models
            self.assert_unavailable(state, 'too_few_models')

    def test_malformed_settings_are_rejected(self):
        for settings in [False, [], {}, {'models': 'alpha', 'repetitions': 3},
                         {'models': ['alpha', 'alpha'], 'repetitions': 3},
                         {'models': ['alpha', ''], 'repetitions': 3},
                         {'models': ['alpha', {}], 'repetitions': 3}]:
            with self.subTest(settings=settings):
                self.assert_unavailable({**comparison(), 'settings': settings}, 'inconsistent_runs')
        for repetitions in [True, 3.0, None, 0, -1]:
            state = comparison()
            state['settings']['repetitions'] = repetitions
            self.assert_unavailable(state, 'inconsistent_runs')

    def test_missing_duplicate_unexpected_and_noncompleted_rows_rejected(self):
        state = comparison()
        for rows in [None, state['rows'][:-1], state['rows'] + [state['rows'][0]],
                     [state['rows'][0]] * 6, [None] + state['rows'][1:]]:
            self.assert_unavailable({**state, 'rows': rows}, 'inconsistent_runs')
        for field, value in [('model', 'outsider'), ('model', []), ('run', True), ('run', 1.0),
                             ('run', 0), ('run', 4), ('status', 'failed'), ('status', 'cancelled')]:
            invalid = comparison()
            invalid['rows'][0][field] = value
            self.assert_unavailable(invalid, 'inconsistent_runs')


class PerformanceIndicationIntegrationTests(unittest.TestCase):
    def test_snapshot_recalculates_outside_lock_and_does_not_persist(self):
        manager = BenchmarkManager(Mock())
        manager.state.update(comparison())
        def checked(state):
            self.assertFalse(manager.lock.locked())
            return performance_indication(state)
        with patch('backend.manager.performance_indication', side_effect=checked):
            snapshot = manager.snapshot()
        self.assertEqual(snapshot['performance_indication']['tokens_per_s']['winners'], ['beta'])
        self.assertNotIn('performance_indication', manager.state)
        snapshot['performance_indication']['tokens_per_s']['winners'].clear()
        self.assertEqual(manager.snapshot()['performance_indication']['tokens_per_s']['winners'], ['beta'])
        manager.state['status'] = 'running'
        self.assertEqual(manager.snapshot()['performance_indication']['tokens_per_s']['reason'], 'active')

    def test_history_load_and_startup_derive_without_changing_disk(self):
        with tempfile.TemporaryDirectory() as directory:
            history = HistoryRepository(Path(directory) / 'history')
            state = comparison()
            state['performance_indication'] = {'obsolete': True}
            saved = history.save(state)
            self.assertTrue(saved['saved'])
            path = history.root / (saved['id'] + '.json')
            original = path.read_bytes()
            self.assertNotIn(b'performance_indication', original)
            manager = BenchmarkManager(Mock(), history)
            self.assertEqual(manager.snapshot()['performance_indication'], performance_indication(state))
            manager.state['status'] = 'idle'
            def checked(loaded):
                self.assertFalse(manager.lock.locked())
                return performance_indication(loaded)
            with patch('backend.manager.performance_indication', side_effect=checked):
                loaded = manager.load_history(saved['id'])
            self.assertEqual(loaded['performance_indication'], performance_indication(state))
            self.assertNotIn('performance_indication', manager.state)
            self.assertEqual(path.read_bytes(), original)

    def test_json_export_includes_indication_without_changing_csv(self):
        manager = BenchmarkManager(Mock())
        manager.state.update(comparison())
        app = AppServer(('127.0.0.1', 0), manager)
        thread = threading.Thread(target=app.serve_forever, daemon=True)
        thread.start()
        try:
            connection = http.client.HTTPConnection('127.0.0.1', app.server_port, timeout=3)
            try:
                connection.request('GET', '/api/export?format=json')
                response = connection.getresponse()
                self.assertEqual(response.status, 200)
                exported = json.loads(response.read())
            finally:
                connection.close()
        finally:
            app.shutdown()
            app.server_close()
            thread.join(3)
        self.assertEqual(exported['performance_indication'], performance_indication(manager.state))
        self.assertEqual(csv_export(exported), csv_export(manager.state))
        contract = json.loads((Path(__file__).resolve().parents[1] / 'docs/openapi.yaml').read_text())
        schemas = contract['components']['schemas']
        self.assertIn('performance_indication', schemas['State']['required'])
        self.assertEqual(set(schemas['PerformanceObjective']['required']),
                         set(exported['performance_indication']['tokens_per_s']))


if __name__ == '__main__':
    unittest.main()
