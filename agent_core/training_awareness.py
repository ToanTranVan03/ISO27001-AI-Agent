"""Versioned A.6.3 awareness-test records; not interview semantic grading."""
from collections import Counter
from datetime import datetime,timezone
from agent_core.training_sources import table,instant
from agent_core.operational_sources import documents,reference,aggregate,criterion


def recognizes(wrapper,doc):
    if isinstance(doc,dict) and doc.get('evidence_schema')=='awareness-test-register-v1':return True
    return any({'question_id','question_text'}<=r.keys() or {'attempt_id','quiz_id','question_id','answer','submitted_at','employee_id','system_id','period'}<=r.keys() for r,_ in table(wrapper))


def augment(result,sources,policy,assessment_id):
    """Require original question paper and submitted answers for each roster identity."""
    docs=documents(sources);issues=result['issues'];ids=set(result['evidence_ids']);registry=None;paper=None;responses=None
    try:
        selected=[]
        for source,wrapper,doc in docs:
            if isinstance(doc,dict) and doc.get('evidence_schema')=='awareness-test-register-v1':selected.append((source,wrapper,doc))
        if len(selected)!=1:raise ValueError('Cần đúng một sổ bài kiểm tra nhận thức gốc')
        source,wrapper,registry=selected[0];ids.add(source['evidence_id'])
        if registry['assessment_id']!=assessment_id or registry.get('control_id')!='A.6.3' or registry['system_id']!=policy['system_id'] or registry['period']!=policy['period']:raise ValueError('Bài kiểm tra sai đợt/control/hệ thống/kỳ')
        at=instant(policy['measured_at'])
        if at>datetime.now(timezone.utc):raise ValueError('Thời điểm đo bài kiểm tra ở tương lai')
        if not instant(registry['effective_at'])<=at<instant(registry['expires_at']) or not registry['version'] or not registry['quiz_id']:raise ValueError('Phiên bản/hiệu lực bài kiểm tra không hợp lệ')
        for role in ('question_paper','responses'):
            matched=[(s,w) for s,w,_ in docs if w.get('original_sha256')==registry['sources'][role]]
            if len(matched)!=1:raise ValueError('Thiếu/trùng bản gốc '+role)
            ids.add(matched[0][0]['evidence_id'])
            if role=='question_paper':paper=(*matched[0],table(matched[0][1]))
            else:responses=(*matched[0],table(matched[0][1]))
        for item,wrapped,document in docs:
            if item['evidence_id']!=source['evidence_id'] and recognizes(wrapped,document) and wrapped.get('original_sha256') not in registry['sources'].values():raise ValueError('Có nguồn bài kiểm tra chưa được liên kết hoặc mâu thuẫn')
        questions={}
        for question,location in paper[2]:
            key=question.get('question_id');value=question.get('question_text')
            if not isinstance(key,str) or not key.strip() or not isinstance(value,str) or not value.strip() or key in questions:raise ValueError('Bài kiểm tra thiếu/trùng mã hoặc câu hỏi')
            questions[key]=location
        required=registry['required_question_ids']
        if not isinstance(required,list) or not required or len(required)!=len(set(required)) or set(required)!=set(questions):raise ValueError('Mã câu hỏi không khớp sổ bài kiểm tra')
        roster={s['subject_id'] for s in result['subjects']}
        if any(r.get('employee_id') not in roster for r,_ in responses[2]):raise ValueError('Bài làm có người ngoài danh sách')
    except (KeyError,ValueError,TypeError) as exc:
        issues.append(str(exc));registry=None
    training_states=[];quiz_states=[]
    for subject in result['subjects']:
        training=subject['conclusion'];training_states.append(training);state='Insufficient Evidence';reason='Chưa đọc được bộ đề và bài làm đúng nguồn.';refs=[]
        if registry is not None:
            try:
                refs.append(reference(source,wrapper,{'json_pointers':['/quiz_id','/version','/period','/effective_at','/expires_at','/required_question_ids','/sources']}))
                rows=[(r,p) for r,p in responses[2] if r.get('employee_id')==subject['subject_id']]
                refs.extend(reference(responses[0],responses[1],p) for _,p in rows)
                if not rows:raise ValueError('Thiếu bài làm cho đúng nhân viên; không suy thành chưa hoàn thành')
                if any(r['system_id']!=policy['system_id'] or r['period']!=policy['period'] or r['quiz_id']!=registry['quiz_id'] for r,_ in rows):raise ValueError('Bài làm sai hệ thống/kỳ/bộ đề')
                if len({r['attempt_id'] for r,_ in rows})!=1:raise ValueError('Bài làm trùng hoặc gồm nhiều lần chưa được chọn')
                answers={}
                for row,location in rows:
                    qid=row['question_id'];answer=row['answer']
                    if qid not in questions or qid in answers:raise ValueError('Mã câu trả lời sai/trùng')
                    if not isinstance(answer,str) or not answer.strip():raise ValueError('Chưa có nội dung câu trả lời')
                    if not instant(registry['effective_at'])<=instant(row['submitted_at'])<=instant(policy['measured_at']):raise ValueError('Giờ nộp bài nằm ngoài thời điểm đo')
                    if not row['attempt_id']:raise ValueError('Thiếu mã lần làm bài')
                    answers[qid]=answer
                if set(answers)!=set(questions):raise ValueError('Chưa đủ câu trả lời theo bộ đề')
                refs.extend(reference(paper[0],paper[1],p) for p in questions.values())
                state='Compliant';reason='Có bộ đề gốc và bài làm nộp đủ câu đúng người/kỳ; chưa xác thực hành vi người học hoặc chất lượng ngữ nghĩa.'
                if 'awareness_minimum_score' in policy:
                    threshold=policy['awareness_minimum_score']
                    if type(threshold) not in (int,float) or not 0<=threshold<=100:raise ValueError('Ngưỡng nhận thức trong chính sách không hợp lệ')
                    scores=[r.get('awareness_score') for r,_ in rows]
                    if any(type(v) is bool or v is None for v in scores):raise ValueError('Thiếu kết quả chấm nhận thức; bài làm không đồng nghĩa đã đạt')
                    scores=[float(v) for v in scores]
                    if any(not 0<=v<=100 for v in scores) or len(set(scores))!=1:raise ValueError('Điểm nhận thức sai miền hoặc mâu thuẫn trong cùng lần làm')
                    state='Compliant' if scores[0]>=threshold else 'Non-Compliant'
                    reason=f'Điểm nhận thức được nguồn khai báo {scores[0]}; ngưỡng nội bộ {threshold}, chính sách {policy["version"]}. Không phải ngưỡng ISO hoặc xác nhận ngữ nghĩa của chuyên gia.'
            except (KeyError,ValueError,TypeError) as exc:state='Insufficient Evidence';reason=str(exc)
        quiz_states.append(state);subject['evidence'].extend(refs)
        subject['criterion_results']=[dict(criterion_index=0,conclusion=training,source_fields=[]),dict(criterion_index=1,conclusion=state,source_fields=[])]
        subject['reasons']=['; '.join(subject['reasons']),reason];subject['conclusion']=aggregate([training,state])
    result.update(protocol='training-awareness-source-join-v2',evidence_ids=sorted(ids),counts=dict(Counter(s['conclusion'] for s in result['subjects'])),
        criteria=[criterion('training_records','Tỷ lệ nhân sự hoàn thành khóa học đạt 100%',aggregate(training_states),[]),
                  criterion('awareness_test','Có bài kiểm tra đánh giá nhận thức',aggregate(quiz_states),[])])
    result['conclusion']='Insufficient Evidence' if issues else aggregate([c['conclusion'] for c in result['criteria']])
    result['scope']='Đối chiếu hồ sơ đào tạo và sự tồn tại bộ đề/bài làm gốc theo người/kỳ; không thay chấm ngữ nghĩa AC06, xác thực con người hay nhãn chuyên gia.'
    if 'awareness_minimum_score' in policy:
        result['policy_reference']['awareness_minimum_score']=policy['awareness_minimum_score']
        result['policy_reference']['json_pointers'].append('/awareness_minimum_score')
        result['scope']+=' Điểm nhận thức do nguồn khai báo được so riêng với ngưỡng nội bộ đã ghi trong chính sách; không phải model tự xác nhận câu trả lời đúng.'
    return result
