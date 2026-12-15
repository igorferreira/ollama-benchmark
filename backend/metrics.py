"""Pure metric conversion and result summaries."""
from __future__ import annotations

import math
import statistics


def seconds(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        return None
    return value / 1e9


def token_count(value):
    return value if type(value) is int and value >= 0 else None


def failure_summary(rows):
    failed = [row for row in rows if row.get('status') == 'failed']
    if not failed:
        return None
    message = f'{len(failed)} de {len(rows)} execuções falharam.'
    reason = failed[0].get('error')
    if isinstance(reason, str) and reason:
        message += ' Primeira falha: ' + reason[:2000]
        lowered = reason.lower()
        if 'does not support thinking' in lowered:
            message += ' Este modelo não suporta raciocínio. Desative a opção de raciocínio para um novo teste.'
        elif 'logprobs' in lowered and ('unsupported' in lowered or 'not support' in lowered):
            message += ' Desative a contagem instrumentada para testar este modelo sem essa opção.'
    message += ' Tokens das tentativas que falharam ficam indisponíveis; resultados válidos são preservados.'
    return message


def usage(rows):
    completed = [row for row in rows if row['status'] == 'completed']
    result = {'completed_runs': len(completed), 'excluded_runs': sum(row['status'] in {'failed', 'cancelled'} for row in rows)}
    for field in ['prompt_tokens', 'tokens', 'prompt_cached_tokens', 'total_tokens']:
        values = [token_count(row.get(field)) for row in completed]
        result[field] = sum(values) if values and all(value is not None for value in values) else None
    return result


def metrics(final, elapsed, first_content, first_text):
    count = final.get('eval_count')
    if type(count) is not int or count < 0:
        raise ValueError('Ollama não retornou uma contagem de tokens válida.')
    generation = seconds(final.get('eval_duration'))
    prompt = token_count(final.get('prompt_eval_count'))
    return {
        'tokens': count,
        'tokens_per_s': count / generation if generation and count else None,
        'first_content_s': first_content,
        'first_text_s': first_text,
        'wall_s': elapsed,
        'total_s': seconds(final.get('total_duration')),
        'load_s': seconds(final.get('load_duration')),
        'prompt_tokens': prompt,
        'prompt_cached_tokens': token_count(final.get('prompt_eval_cached_count')),
        'total_tokens': prompt + count if prompt is not None else None,
        'prompt_s': seconds(final.get('prompt_eval_duration')),
        'generation_s': generation,
        'done_reason': final.get('done_reason', 'unknown'),
    }


def summarize(rows):
    result = []
    for model in dict.fromkeys(row['model'] for row in rows):
        selected = [r for r in rows if r['model'] == model and r['status'] == 'completed']
        initial = next((r for r in selected if r['run'] == 1), None)
        warm = [r for r in selected if r['run'] > 1]
        summary = {'model': model, 'initial': initial, 'repeated_count': len(warm)}
        for field in ['tokens_per_s', 'first_text_s', 'wall_s']:
            values = [r[field] for r in warm if isinstance(r.get(field), (int, float))]
            summary[field] = statistics.median(values) if values else None
        result.append(summary)
    return result


def performance_indication(state):
    """Compare repeated-run medians only when every selected run is complete."""
    objectives = ('tokens_per_s', 'first_text_s')

    def unavailable(reason):
        return {field: {'status': 'insufficient_data', 'reason': reason,
                        'winners': [], 'candidates': []} for field in objectives}

    status = state.get('status')
    settings = state.get('settings')
    if status in ('running', 'cancelling'):
        return unavailable('active')
    if status == 'idle' or settings is None:
        return unavailable('no_comparison')
    if status != 'completed':
        return unavailable('unsuccessful')
    if not isinstance(settings, dict):
        return unavailable('inconsistent_runs')
    models = settings.get('models')
    repetitions = settings.get('repetitions')
    rows = state.get('rows')
    if (not isinstance(models, list)
            or any(not isinstance(model, str) or not model.strip() for model in models)
            or len(set(models)) != len(models)
            or type(repetitions) is not int or repetitions < 1
            or not isinstance(rows, list)):
        return unavailable('inconsistent_runs')
    if len(models) < 2:
        return unavailable('too_few_models')
    if len(rows) != len(models) * repetitions:
        return unavailable('inconsistent_runs')
    selected = set(models)
    seen = set()
    for row in rows:
        if (not isinstance(row, dict) or not isinstance(row.get('model'), str)
                or row['model'] not in selected
                or type(row.get('run')) is not int
                or not 1 <= row['run'] <= repetitions
                or row.get('status') != 'completed'):
            return unavailable('inconsistent_runs')
        pair = (row['model'], row['run'])
        if pair in seen:
            return unavailable('inconsistent_runs')
        seen.add(pair)

    def finite_number(value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return False
        try:
            return math.isfinite(value)
        except OverflowError:
            return False

    result = {}
    for field in objectives:
        candidates = []
        for model in models:
            values = [row[field] for row in rows
                      if row['model'] == model and row['run'] > 1
                      and finite_number(row.get(field))
                      and (row[field] > 0 if field == 'tokens_per_s' else row[field] >= 0)]
            median = statistics.median(values) if values else None
            candidates.append({'model': model,
                               'median': median if finite_number(median) else None,
                               'valid_repetitions': len(values)})
        indication = {'status': 'insufficient_data', 'reason': 'too_few_samples',
                      'winners': [], 'candidates': candidates}
        if all(candidate['valid_repetitions'] >= 2 and candidate['median'] is not None
               for candidate in candidates):
            choose = max if field == 'tokens_per_s' else min
            best = choose(candidate['median'] for candidate in candidates)
            winners = [candidate['model'] for candidate in candidates if candidate['median'] == best]
            indication.update(status='recommended' if len(winners) == 1 else 'tie',
                              reason=None, winners=winners)
        result[field] = indication
    return result
