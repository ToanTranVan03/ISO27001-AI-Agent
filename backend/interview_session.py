"""Append-only, session-bound keyword guidance; never a semantic or human verdict."""
import re
from unicodedata import combining, normalize


def _text(value):
    return ''.join(c for c in normalize('NFD', value.casefold().replace('đ', 'd'))
                   if not combining(c))


def summarize(turns, rubric, grade):
    """Keep literal locations and unresolved opposing signals, rather than OR alone."""
    replaced = {turn.get('corrects_response_id') for turn in turns}
    evidence = {key: [] for key in rubric['criteria']}
    for turn in turns:
        if turn['response_id'] in replaced:
            continue
        answer = turn['answer']
        normalized, positions = '', []
        for index, char in enumerate(answer):
            piece = _text(char)
            normalized += piece
            positions.extend([index] * len(piece))
        for key, criterion in rubric['criteria'].items():
            for term in criterion['keywords']:
                for match in re.finditer(r'(?<!\w)' + re.escape(term) + r'(?!\w)', normalized):
                    negative = bool(re.search(r'\b(?:khong|chua|chang)(?:\s+he|\s+tung)?\s*$',
                                              normalized[:match.start()]))
                    start, end = positions[match.start()], positions[match.end() - 1] + 1
                    evidence[key].append(dict(response_id=turn['response_id'],
                                              quote=answer[start:end], start=start, end=end,
                                              signal='negated' if negative else 'keyword'))
    checks, conflicts = {}, []
    for key, rows in evidence.items():
        signs = {row['signal'] for row in rows}
        if len(signs) > 1:
            conflicts.append(key)
        checks[key] = any(turn.get('turn_feedback', turn['feedback'])['checks'].get(key, False)
                          for turn in turns if turn['response_id'] not in replaced) and key not in conflicts
    return dict(grade, checks=checks, session_evidence=evidence, conflicts=conflicts,
                followup=[criterion['followup'] for key, criterion in rubric['criteria'].items()
                          if not checks[key]],
                aggregation='same-session-keywords-v1',
                note='Gợi ý từ khóa theo cùng phiên; ý mâu thuẫn cần làm rõ. '
                     'Không thay thế kiểm nghĩa hoặc quyết định của người thẩm định.')


def attach(doc, response, followup, rubric):
    previous = doc.get('responses', [])
    response['response_id'] = f'turn-{len(previous) + 1}'
    response['session_id'] = (previous[-1].get('session_id', 'interview-1') if followup
                              else f"{response['phase']}-{len(previous) + 1}")
    turns = []
    if followup:
        # Historical documents have no IDs. Derive stable positions without rewriting them.
        for index, old in enumerate(previous):
            if old.get('phase') == 'retest':
                turns = []
            turns.append(dict(old, response_id=old.get('response_id', f'turn-{index + 1}')))
    correction = response.get('corrects_response_id')
    replaced = {t.get('corrects_response_id') for t in turns}
    if correction and (not followup or correction not in {t['response_id'] for t in turns}
                       or correction in replaced):
        raise ValueError('Chỉ đính chính một câu trả lời trong cùng phiên đang hỏi bổ sung.')
    response['turn_feedback'] = response['feedback']
    response['feedback'] = summarize([*turns, response], rubric, response['feedback'])
