"""Run the isolated A.8.8 ReAct experiment against local Ollama."""
import argparse
import json
from pathlib import Path

import ollama

from agent_core.a88_readonly_react import CASE_VERSIONS, run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Choose a new output to preserve history')
    host = 'http://127.0.0.1:11434'
    model = 'qwen2.5:7b'
    selected = next((item for item in ollama.Client(host=host, timeout=5).list().models
                     if item.model == model), None)
    if selected is None:
        parser.error(f'Model not installed in local Ollama: {model}')
    options = dict(temperature=0, num_predict=220, num_ctx=2048)
    def choose(facts, timeout):
        observation = facts['observation']
        if observation is None:
            instruction = 'Request the read_saved_measurement tool with evidence_ids=[] to get a measurement.'
        else:
            instruction = (
                'Công cụ đọc đã trả kết quả. So sánh measured_version với required_version. '
                'Chọn đúng một action: REQUEST_REVIEW khi hai phiên bản bằng nhau; '
                'KEEP_OPEN khi có phiên bản đo nhưng hai phiên bản khác nhau; '
                'COLLECT_EVIDENCE chỉ khi measured_version là null. '
                f'Điền evidence_ids đúng {json.dumps([observation["source_id"]])}.'
            )
            facts = {'required_version': facts['required_version'],
                     'measured_version': (observation['measurement'] or {}).get('version'),
                     'source_id': observation['source_id'], 'rubric': facts['rubric']}
        system = ('Use only supplied data. ' + instruction + ' Trả JSON có đúng ba trường '
                  'action, evidence_ids và reason. Ghi reason ngắn gọn bằng tiếng Việt.')
        return ollama.Client(host=host, timeout=timeout).chat(model=model, format='json', options=options,
            messages=[{'role': 'system', 'content': system},
                      {'role': 'user', 'content': json.dumps(facts)}]).message.content

    with args.output.open('x', encoding='utf-8') as stream:
        results = [run(case, choose) for case in CASE_VERSIONS]
        json.dump(dict(model=model, model_digest=selected.digest, options=options, results=results),
                  stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
