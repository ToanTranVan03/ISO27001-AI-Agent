"""Source-bound checks of HR records. Never signs or confirms a person's physical acts."""
from agent_core.operational_sources import documents,reference,report,criterion,aggregate
from agent_core.training_sources import table,instant
from datetime import datetime,timezone
import re

ROLES={
 'A.6.1':('screenings','hr_reviews'), 'A.6.2':('contracts','template'),
 'A.6.4':('procedure','acknowledgements'), 'A.6.5':('returns','disabled_accounts'),
 'A.6.6':('ndas','template'), 'A.6.7':('remote_policy','devices'), 'A.6.8':('form','receiver_log'),
}


def evaluate(control_id: str,sources: list[dict],assessment_id: str) -> dict | None:
    if control_id not in ROLES:return None
    docs=documents(sources);policies=[(s,w,d) for s,w,d in docs if isinstance(d,dict) and d.get('evidence_schema')=='people-source-policy-v1']
    if not policies:return None
    subjects=[];issues=[];ids=set();policy=policies[0][2];checks=[[],[]]
    try:
        if len(policies)!=1:raise ValueError('Nhiều chính sách cần thẩm định, không tự chọn phiên bản')
        s,w,policy=policies[0];ids.add(s['evidence_id'])
        if policy['control_id']!=control_id or policy['assessment_id']!=str(assessment_id):raise ValueError('Chính sách sai control/đợt')
        at=instant(policy['measured_at'])
        if at>datetime.now(timezone.utc):raise ValueError('Thời điểm đo ở tương lai')
        if not instant(policy['effective_at'])<=at<instant(policy['expires_at']):raise ValueError('Chính sách không hiệu lực tại thời điểm đo')
        if any(not isinstance(policy[k],str) or not policy[k].strip() for k in ('version','system_id','period')):raise ValueError('Thiếu phiên bản/hệ thống/kỳ chính sách')
        loaded={}
        for role in ('roster',*ROLES[control_id]):
            matches=[(s,w) for s,w,_ in docs if w.get('original_sha256')==policy['sources'][role]]
            if not matches:raise ValueError('Thiếu tệp gốc của '+role)
            s,w=matches[0];ids.add(s['evidence_id']);loaded[role]=(s,w,table(w))
        used=set(policy['sources'].values())
        for s,w,_ in docs:
            if s['evidence_id']!=policies[0][0]['evidence_id'] and w.get('original_sha256') not in used:
                issues.append('Nguồn chưa ánh xạ được: '+s['evidence_id']);ids.add(s['evidence_id'])
        roster=loaded['roster'][2];seen=set()
        def one(role,pid,key='employee_id',multiple=False):
            s,w,rows=loaded[role];matched=[(r,loc) for r,loc in rows if str(r.get(key,''))==pid]
            if not matched:evidence.append(reference(s,w,{'search_key':key,'search_value':pid,'matched_rows':0,'examined_rows':len(rows)}))
            if not matched or not multiple and len(matched)!=1:raise ValueError('Thiếu/trùng hồ sơ '+role+' cho '+pid)
            for r,_ in matched:
                if r.get('system_id')!=policy['system_id'] or r.get('period')!=policy['period']:raise ValueError('Hồ sơ sai hệ thống/kỳ: '+role)
            return [(r,reference(s,w,loc)) for r,loc in matched]
        def document(role,phrases,identifiers=()):
            _,w,_=loaded[role];text=w.get('content','')
            valid=isinstance(phrases,list) and 0<len(phrases)<=64 and all(isinstance(p,str) and 0<len(p.strip())<=2000 for p in phrases)
            entries=w.get('source_locations',{}).get('entries',[])
            locations=[e['location'] for e in entries if valid and any(p.casefold() in str(e.get('value','')).casefold() for p in phrases)]
            ref=reference(loaded[role][0],w,{'matched_locations':locations[:32],'location_count':len(locations),
                'search_phrases':phrases if valid else [],'match_scope':'Exact clause lines or version identifiers; other wording needs human review'})
            evidence.append(ref)
            if not valid:raise ValueError('Chưa khóa nội dung/phiên bản phải đối chiếu cho '+role)
            lines=[' '.join(line.split()).casefold() for line in text.splitlines() if line.strip()]
            for phrase in phrases:
                normalized=' '.join(phrase.split()).casefold()
                if phrase in identifiers:
                    if not re.search(r'(?<!\w)'+re.escape(phrase)+r'(?!\w)',text):raise ValueError('Chưa liên kết được phiên bản trong '+role)
                elif normalized not in lines or any(normalized in line and normalized!=line for line in lines):
                    raise ValueError('Điều khoản không khớp nguyên văn độc lập hoặc có ngữ cảnh khác; cần thẩm định '+role)
            return ref
        for person,locations in roster:
            pid=str(person.get('employee_id',''));states=[];reasons=[];evidence=[reference(loaded['roster'][0],loaded['roster'][1],locations)]
            identity=person.get('event_id',pid) if control_id=='A.6.8' else pid
            if not pid or not identity or identity in seen:issues.append('Thiếu/trùng mã đối tượng trong roster');continue
            seen.add(identity)
            invalid_scope=person.get('system_id')!=policy['system_id'] or person.get('period')!=policy['period']
            if invalid_scope:
                issues.append('Đối tượng sai hệ thống/kỳ: '+pid)
            def record(role,multiple=False,key='employee_id'):
                rows=one(role,pid,key,multiple);evidence.extend(c for _,c in rows);return [r for r,_ in rows] if multiple else rows[0][0]
            def check(index,operation):
                try:
                    if invalid_scope:raise ValueError('Đối tượng trong danh sách sai hệ thống/kỳ đánh giá')
                    met,reason=operation();states.append('Compliant' if met else 'Non-Compliant');reasons.append(reason)
                except (ValueError,KeyError,TypeError) as exc:states.append('Insufficient Evidence');reasons.append(str(exc))
                checks[index].append(states[-1])
            if control_id=='A.6.1':
                def screening():
                    from agent_core.screening_time import screening_before_start
                    r=record('screenings');ref=r['screening_reference']
                    if not ref:raise ValueError('Thiếu tham chiếu hồ sơ kiểm tra lý lịch')
                    started=person.get('employment_started_at')
                    if not started:raise ValueError('Thiếu ngày bắt đầu làm việc để đối chiếu H01')
                    review=record('hr_reviews')
                    exception={k:review.get('exception_'+k,'') for k in ('reference','approved_by','approved_at',
                        'effective_at','expires_at','deadline','employee_id','screening_reference','status')} if any(k.startswith('exception_') and v for k,v in review.items()) else None
                    met=screening_before_start(r['screened_at'],started,at,exception=exception,
                        employee_id=pid,screening_reference=ref)
                    return met,'Đối chiếu ngày sàng lọc/ngày bắt đầu và ngoại lệ HR nếu có; không đánh giá tuyển dụng hoặc tự xác thực thẩm quyền của nguồn.'
                def hr_review():
                    r=record('hr_reviews');original=record('screenings')
                    if not r['reviewer_id'] or not instant(original['screened_at'])<=instant(r['reviewed_at'])<=at:raise ValueError('Chưa có xác nhận HR hợp lệ tại thời điểm đo')
                    return r['screening_reference']==original['screening_reference'],'Đối chiếu mã hồ sơ trong bản xác nhận HR.'
                check(0,screening);check(1,hr_review)
            elif control_id=='A.6.2':
                def terms():
                    r=record('contracts');document('template',policy['required_security_phrases'])
                    return r['document_sha256']==policy['sources']['template'],'Hợp đồng liên kết đúng tài liệu có điều khoản nguyên văn; chưa xác thực chữ ký.'
                def signature():
                    r=record('contracts')
                    if r['signature_status'] not in ('signed','not_signed'):raise ValueError('Chưa biết tình trạng ký hợp đồng')
                    if r['signature_status']=='signed' and (not r['signature_reference'] or instant(r['signed_at'])>at):raise ValueError('Thiếu tham chiếu/thời điểm ký')
                    return r['signature_status']=='signed' and r['signer_id']==pid,'Đối chiếu người ký và tham chiếu ký trên hồ sơ; người thẩm định xác thực nguồn.'
                check(0,terms);check(1,signature)
            elif control_id=='A.6.4':
                def procedure():
                    document('procedure',[policy['version'],policy['publication_phrase']],[policy['version']])
                    return True,'Tài liệu có phiên bản và tuyên bố ban hành theo chính sách thử.'
                def acknowledgement():
                    r=record('acknowledgements')
                    if not r['receipt_id'] or instant(r['received_at'])>at:raise ValueError('Thiếu biên nhận truyền đạt đúng thời điểm')
                    return r['procedure_version']==policy['version'],'Đối chiếu phiên bản quy trình và biên nhận từng người.'
                check(0,procedure);check(1,acknowledgement)
            elif control_id=='A.6.5':
                def returned():
                    from agent_core.asset_receipts import resolve_returns
                    rows=record('returns',True);required=set(str(person['assigned_asset_ids']).split(';'))
                    if '' in required:raise ValueError('Chưa rõ danh sách tài sản phải bàn giao')
                    met,decisions=resolve_returns(rows,required,at)
                    return met,'Đối chiếu từng tài sản và toàn bộ biên nhận hiệu lực: '+str(decisions)+'; chưa xác nhận bàn giao vật lý.'
                def disabled():
                    r=record('disabled_accounts')
                    if r['account_id']!=person['account_id']:raise ValueError('Bản ghi cắt quyền sai tài khoản')
                    if r['status'] not in ('active','disabled'):raise ValueError('Trạng thái tài khoản chưa rõ')
                    if r['status']=='disabled' and instant(r['disabled_at'])>at:raise ValueError('Thời điểm cắt quyền ở tương lai so với phép đo')
                    return r['status']=='disabled','Bản ghi trạng thái đúng tài khoản; không coi yêu cầu cắt quyền là đã cắt.'
                check(0,returned);check(1,disabled)
            elif control_id=='A.6.6':
                def nda_signature():
                    r=record('ndas')
                    if r['signature_status'] not in ('signed','not_signed'):raise ValueError('Chưa biết tình trạng ký NDA')
                    if r['signature_status']=='signed' and (not r['signature_reference'] or instant(r['signed_at'])>at):raise ValueError('Thiếu tham chiếu/thời điểm ký NDA')
                    return r['signature_status']=='signed' and r['signer_id']==pid,'Danh sách bên ký được đối chiếu theo mã người và biên nhận, không ký thay.'
                def nda_validity():
                    r=record('ndas');document('template',[r['document_version']],[r['document_version']])
                    return (r['document_sha256']==policy['sources']['template'] and instant(r['effective_at'])<=at<instant(r['expires_at'])), 'Đối chiếu đúng văn bản, phiên bản và khoảng hiệu lực NDA.'
                check(0,nda_signature);check(1,nda_validity)
            elif control_id=='A.6.7':
                def remote_policy():
                    document('remote_policy',[policy['version'],policy['remote_policy_phrase']],[policy['version']])
                    return True,'Đọc chính sách remote work đúng phiên bản, không coi văn bản là cấu hình endpoint.'
                def remote_device():
                    r=record('devices')
                    if r['device_id']!=person['device_id']:raise ValueError('Nguồn cấu hình sai thiết bị của người dùng')
                    if instant(r['measured_at'])>at:raise ValueError('Nguồn thiết bị ở tương lai')
                    if r['encryption'] not in ('enabled','disabled') or r['vpn'] not in ('enabled','disabled'):raise ValueError('Chưa có trạng thái cấu hình đo được')
                    return r['encryption']=='enabled' and r['vpn']=='enabled','Đối chiếu trạng thái bảo mật/VPN trên đúng mã thiết bị trong nguồn nộp.'
                check(0,remote_policy);check(1,remote_device)
            else:
                def form():
                    document('form',[policy['form_version'],policy['report_channel']],[policy['form_version']])
                    return True,'Biểu mẫu/kênh báo cáo có nguồn được liên kết, chưa suy rằng đã nhận sự kiện.'
                def received():
                    event=person['event_id'];rows=[(r,c) for r,c in loaded['receiver_log'][2] if r.get('event_id')==event]
                    if len(rows)!=1:raise ValueError('Thiếu/trùng sự kiện tại bên nhận')
                    r,loc=rows[0];evidence.append(reference(loaded['receiver_log'][0],loaded['receiver_log'][1],loc))
                    if r.get('system_id')!=policy['system_id'] or r.get('period')!=policy['period'] or not r['receiver_reference']:raise ValueError('Log nhận sai phạm vi hoặc thiếu tham chiếu')
                    if not instant(person['reported_at'])<=instant(r['received_at'])<=at:raise ValueError('Thời điểm gửi/nhận chưa đối chiếu được')
                    return r['sender_id']==pid and r['recipient_id']==policy['recipient_id'],'Liên kết cùng event_id, bên gửi/nhận và hai thời điểm; không dùng số tổng hợp.'
                check(0,form);check(1,received)
            subjects.append(dict(subject_id=person.get('event_id',pid) if control_id=='A.6.8' else pid,conclusion=aggregate(states),reasons=reasons,evidence=evidence,
                criterion_results=[dict(criterion_index=i,conclusion=value,source_fields=[]) for i,value in enumerate(states)],
                remediation='Bổ sung hoặc xử lý đúng hồ sơ được nêu; nhân sự/người thẩm định xác nhận theo quyền, không tự hoàn tất thay con người.'))
        people={str(r.get('employee_id','')) for r,_ in roster}
        for role,(_,_,rows) in loaded.items():
            if role!='roster' and any('employee_id' in r and str(r['employee_id']) not in people for r,_ in rows):issues.append('Hồ sơ ngoài danh sách đối tượng: '+role)
    except (ValueError,KeyError,TypeError) as exc:issues.append(str(exc))
    from evidence_collectors.source_intake import controls
    descriptions=next(c for c in controls() if c['control_id']==control_id)['pass_criteria']
    criteria=[criterion('people_criterion_'+str(i+1),descriptions[i],aggregate(values),[]) for i,values in enumerate(checks)]
    result=report(control_id,'people-source-join-v1',subjects,issues,ids,criteria,policy.get('is_synthetic') is True)
    if not issues:result['conclusion']=aggregate([c['conclusion'] for c in criteria])
    result['scope']='Đối chiếu các trường/biên nhận và tài liệu nguồn theo từng đối tượng; chưa xác thực chữ ký, hành vi hoặc dữ liệu nhân sự ngoài lab.'
    return result
