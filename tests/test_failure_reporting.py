"""Failure-reporting regressions with synthetic clients and isolated history."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from backend.history import HistoryRepository, terminal_state
from backend.manager import BenchmarkManager
from backend.metrics import failure_summary


SETTINGS = {
    'models': ['fixture:plain'], 'prompt': 'Pedido sintetico de QA',
    'repetitions': 2, 'num_predict': 8, 'num_ctx': 512, 'timeout': 10,
    'think': True, 'live_token_count': True,
}
SUCCESS = {
    'tokens': 3, 'prompt_tokens': 5, 'total_tokens': 8,
    'prompt_cached_tokens': None, 'output_tokens_observed': None,
    'token_observation_status': 'unavailable', 'tokens_per_s': 3.,
    'wall_s': 1., 'first_content_s': .1, 'first_text_s': .1,
    'response': 'Resposta sintetica',
}
THINK_ERROR = 'Ollama HTTP 400: {"error":"fixture:plain does not support thinking"}'


class SyntheticClient:
    def __init__(self, outcomes):
        self.outcomes = iter(outcomes)
        self.calls = []

    def get(self, path):
        return {'models': [{'name': 'fixture:plain'}] if path == '/api/tags' else []}

    def generate(self, model, settings, _cancel, progress=None):
        self.calls.append((model, copy.deepcopy(settings)))
        outcome = next(self.outcomes)
        if isinstance(outcome, Exception):
            raise outcome
        return copy.deepcopy(outcome)

    def cancel(self):
        pass


class FailureReportingTests(unittest.TestCase):
    def run_comparison(self, outcomes, history=None):
        client = SyntheticClient(outcomes)
        manager = BenchmarkManager(client, history)
        manager.start(SETTINGS)
        manager.thread.join(3)
        self.assertFalse(manager.thread.is_alive())
        return manager.snapshot(), client

    def test_all_failed_is_failed_without_inventing_tokens_or_retrying(self):
        state, client = self.run_comparison([ValueError(THINK_ERROR), ValueError(THINK_ERROR)])
        self.assertEqual(state['status'], 'failed')
        self.assertTrue(state['error'])
        self.assertIn('raciocínio', state['error'])
        self.assertIn('Desative', state['error'])
        self.assertEqual([row['status'] for row in state['rows']], ['failed', 'failed'])
        self.assertEqual(state['usage']['completed_runs'], 0)
        self.assertEqual(state['usage']['excluded_runs'], 2)
        self.assertIsNone(state['usage']['tokens'])
        self.assertIsNone(state['usage']['total_tokens'])
        self.assertEqual(len(client.calls), 2)
        self.assertTrue(all(settings['think'] and settings['live_token_count'] for _, settings in client.calls))

    def test_mixed_failure_keeps_successful_metrics_but_reports_failed_comparison(self):
        state, _client = self.run_comparison([SUCCESS, ValueError(THINK_ERROR)])
        self.assertEqual(state['status'], 'failed')
        self.assertTrue(state['error'])
        self.assertEqual([row['status'] for row in state['rows']], ['completed', 'failed'])
        self.assertEqual(state['usage']['completed_runs'], 1)
        self.assertEqual(state['usage']['excluded_runs'], 1)
        self.assertEqual(state['usage']['tokens'], 3)
        self.assertEqual(state['usage']['total_tokens'], 8)
        self.assertEqual(state['summary'][0]['initial']['tokens'], 3)
        self.assertEqual(state['summary'][0]['repeated_count'], 0)

    def test_optional_observation_unavailable_does_not_hide_authoritative_final_tokens(self):
        state, client = self.run_comparison([SUCCESS, SUCCESS])
        self.assertEqual(state['status'], 'completed')
        self.assertIsNone(state['error'])
        self.assertEqual(state['usage']['tokens'], 6)
        self.assertEqual(state['usage']['total_tokens'], 16)
        self.assertEqual(len(client.calls), 2)
        for row in state['rows']:
            self.assertIsNone(row['output_tokens_observed'])
            self.assertEqual(row['token_observation_status'], 'unavailable')
            self.assertEqual(row['tokens'], 3)
        rejection = failure_summary([{'status': 'failed', 'error': 'Ollama HTTP 400: logprobs unsupported'}])
        self.assertIn('Desative a contagem instrumentada', rejection)

    def test_missing_authoritative_count_is_a_visible_failure_not_zero_tokens(self):
        error = 'Ollama não retornou uma contagem de tokens válida.'
        state, _client = self.run_comparison([ValueError(error), ValueError(error)])
        self.assertEqual(state['status'], 'failed')
        self.assertTrue(state['error'])
        self.assertIsNone(state['usage']['tokens'])
        self.assertTrue(all(error in row['error'] for row in state['rows']))

    def test_legacy_completed_history_with_failed_rows_is_normalized_only_on_read(self):
        identifier = 'a' * 32
        legacy = {
            'status': 'completed', 'settings': copy.deepcopy(SETTINGS),
            'rows': [{'model': 'fixture:plain', 'run': run, 'phase': 'initial' if run == 1 else 'repeated',
                      'status': 'failed', 'error': THINK_ERROR} for run in (1, 2)],
            'started_at': '2026-01-01T00:00:00+00:00', 'current': None,
            'error': None, 'live': None,
        }
        envelope = {'version': 1, 'id': identifier, 'saved_at': '2026-01-01T00:00:01+00:00', 'state': legacy}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'history'
            root.mkdir()
            path = root / (identifier + '.json')
            original = json.dumps(envelope, ensure_ascii=False).encode('utf-8')
            path.write_bytes(original)
            repository = HistoryRepository(root)
            listing = repository.list()
            self.assertEqual(listing['items'][0]['status'], 'failed')
            loaded = repository.load(identifier)['state']
            self.assertEqual(loaded['status'], 'failed')
            self.assertTrue(loaded['error'])
            restored = BenchmarkManager(SyntheticClient([]), repository).snapshot()
            self.assertEqual(restored['status'], 'failed')
            self.assertEqual(restored['usage']['excluded_runs'], 2)
            self.assertIsNone(restored['usage']['tokens'])
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(terminal_state({**legacy, 'status': 'cancelled'})['status'], 'cancelled')
