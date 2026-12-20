"""API receipt accounting only; contains no builder or domain instructions.

Accounting is equivalent to the original builder pilot. Prompts, model outputs
and private reasoning are not retained in construction usage receipts.
"""
import hashlib
import json
from pathlib import Path
from agent_runtime import Recorder


def save(path, value):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    temporary.replace(path)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class UsageRecorder(Recorder):
    """Retain API usage and tool metadata, without prompts or private reasoning."""
    def __init__(self, path, phase):
        super().__init__(path)
        self.phase = phase

    def emit(self, kind, **data):
        if kind == 'llm_start':
            data = {k: v for k, v in data.items() if k in {'role', 'model'}}
        elif kind == 'llm_response':
            data = {k: v for k, v in data.items() if k != 'output'}
        super().emit(kind, **data)
        if kind == 'llm_response':
            usage = data.get('usage') or {}
            print(json.dumps({'phase': self.phase, 'call_completed': len(self.seen),
                              'input_tokens': usage.get('input_tokens'),
                              'output_tokens': usage.get('output_tokens') or 0}), flush=True)


def usage_report(recorder, agent, elapsed):
    result = recorder.metrics(elapsed)
    receipts = [e for e in recorder.events if e['kind'] == 'llm_response']
    known = [e['usage'] for e in receipts if e.get('usage') is not None]
    result['cached_input_tokens'] = sum((u.get('input_tokens_details') or {}).get('cached_tokens', 0) or 0 for u in known)
    result['reasoning_output_tokens'] = sum((u.get('output_tokens_details') or {}).get('reasoning_tokens', 0) or 0 for u in known)
    result['api_response_ids'] = [e.get('response_id') for e in receipts]
    result['builder_tool_calls'] = sum(e['kind'] == 'builder_tool' for e in recorder.events)
    result['model'] = agent.model
    result['reasoning_effort'] = agent.reasoning_effort
    result['maximum_steps'] = agent.max_steps
    result['agent_counter_input_tokens'] = agent.total_input_tokens
    result['agent_counter_output_tokens'] = agent.total_output_tokens
    result['native_counter_matches_api_receipts'] = (
        agent.total_input_tokens == result['known_input_tokens'] and
        agent.total_output_tokens == result['known_output_tokens'])
    result['accounting_note'] = ('API-reported usage summed over requests, including repeated conversation context. '
                                 'Cached tokens are part of input tokens; reasoning tokens are part of output tokens. '
                                 'Do not add either breakdown again. Unreported usage is not estimated.')
    return result

