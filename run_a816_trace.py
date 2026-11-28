"""Replay sealed historical cases and record the model responses before validation."""
import argparse
import json
import os
from pathlib import Path
from unittest.mock import patch

from run_a8_full_replay import archived, replay, a8

CASES = {
    'A.8.16-nonconforming@3', 'A.8.16-nonconforming@7',
    'A.8.1-mixed@2', 'A.8.3-mixed@2', 'A.8.5-incomplete@4',
    'A.8.8-conflicting@12',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    output = parser.parse_args().output
    model_name = os.getenv('OLLAMA_MODEL', 'qwen2.5:7b')
    client = a8.ollama.Client(host=os.getenv('OLLAMA_HOST', 'http://localhost:11434'), timeout=10)
    model = next((item for item in client.list().models if item.model == model_name), None)
    if model is None:
        parser.error(f'Local model is unavailable: {model_name}')
    cases = [case for case in archived() if case['case_id'] in CASES]
    if {case['case_id'] for case in cases} != CASES:
        parser.error('Archived case selection does not match the trace manifest')
    original = a8.ollama.Client.chat
    responses = []

    def capture(client, *args, **kwargs):
        response = original(client, *args, **kwargs)
        responses.append(response['message']['content'])
        return response

    with output.open('x', encoding='utf-8') as stream, patch.object(a8.ollama.Client, 'chat', capture):
        rows = []
        for case in cases:
            responses.clear()
            result = replay(case)
            rows.append(dict(case=case, result=result, raw_responses=list(responses)))
        json.dump(dict(model=model.model, model_digest=model.digest,
                       implementation_sha256=a8.implementation_hash(), cases=rows),
                  stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
