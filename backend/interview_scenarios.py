"""Versioned research scenarios shared by the employee API and model advice."""
import json
import re
from pathlib import Path
from unicodedata import combining, normalize

BANK = Path(__file__).resolve().parents[1] / 'configs' / 'interview_scenarios.json'


def scenarios():
    return json.loads(BANK.read_text(encoding='utf-8'))['scenarios']


def scenario(identifier):
    return next((item for item in scenarios() if item['id'] == identifier), None)


def feedback(answer, rubric):
    text = ''.join(c for c in normalize('NFD', answer.casefold().replace('đ', 'd'))
                   if not combining(c))
    def present(term):
        for match in re.finditer(r'(?<!\w)'+re.escape(term)+r'(?!\w)',text):
            # A negated keyword is not a positive heuristic signal. This is not semantic proof.
            prefix=text[:match.start()]
            if not re.search(r'\b(?:khong|chua|chang)(?:\s+he|\s+tung)?\s*$',prefix):
                return True
        return False
    checks = {key: any(present(term) for term in criterion['keywords'])
              for key, criterion in rubric['criteria'].items()}
    return dict(rubric=rubric['version'], heuristic_version='word-boundary-negation-v1', checks=checks,
                criteria={key: item['description'] for key, item in rubric['criteria'].items()},
                followup=[item['followup'] for key, item in rubric['criteria'].items()
                          if not checks[key]], human_review_required=True,
                note='Từ khóa là gợi ý, không kiểm chứng phủ định hoặc mâu thuẫn. '
                     'Qwen chỉ nhận xét có viện dẫn; người thẩm định quyết định.')
