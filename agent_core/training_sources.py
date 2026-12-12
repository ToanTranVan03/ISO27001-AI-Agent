"""Join supplied training records by identity, system and period; no expert claims."""
import json
import unicodedata
from datetime import datetime
from collections import Counter


def table(wrapper: dict) -> list:
    """Infer a table from inert cell locations, not the filename."""
    groups={}
    for entry in wrapper.get('source_locations',{}).get('entries',[]):
        loc=entry['location'];row=loc.get('row',loc.get('line_end'));col=loc.get('column')
        if row is not None and col is not None:
            group=('sheet',loc['sheet']) if 'sheet' in loc else ('table',loc['table']) if 'table' in loc else ('csv',None)
            groups.setdefault(group,{}).setdefault(row,{})[col]=entry
    result=[]
    for rows in groups.values():
        ordered=sorted(rows)
        if not ordered:continue
        header=rows[ordered[0]]
        aliases={'ma_nhan_vien':'employee_id','he_thong':'system_id','ky_danh_gia':'period','trang_thai':'status',
                 'diem':'score','hoan_thanh_luc':'completed_at','het_han_luc':'expires_at','tong_so':'total','so_hoan_thanh':'completed',
                 'staff_id':'employee_id','employee_code':'employee_id','system':'system_id','assessment_period':'period',
                 'course_status':'status','training_score':'score','completion_time':'completed_at','expiry_time':'expires_at'}
        def name(value):
            key=''.join(c for c in unicodedata.normalize('NFD',str(value).strip().lower()) if not unicodedata.combining(c)).replace('đ','d').replace(' ','_')
            return aliases.get(key,key)
        names={c:name(v['value']) for c,v in header.items()}
        if len(set(names.values()))!=len(names):raise ValueError('Trùng tên cột')
        for i in ordered[1:]:
            result.append(({names[c]:v['value'] for c,v in rows[i].items() if c in names},
                           {names[c]:v['location'] for c,v in rows[i].items() if c in names}))
    return result


def instant(value) -> datetime:
    import re
    raw=str(value)
    # Only year-first slash dates are unambiguous. Never guess a locale or timezone.
    if re.match(r'^\d{4}/\d{2}/\d{2}[ T]',raw):raw=raw[:10].replace('/','-')+raw[10:]
    t=datetime.fromisoformat(raw)
    if t.tzinfo is None:raise ValueError('Thời gian phải có múi giờ')
    return t


def evaluate(sources: list[dict],assessment_id: str) -> dict | None:
    policies=[];roster=[];training=[];summaries=[];issues=[];ids=[]
    from agent_core.training_awareness import recognizes,augment
    version2=False
    for source in sources:
        try:
            wrapper=json.loads(source['content']);document=json.loads(wrapper.get('content',''))
            if isinstance(document,dict) and document.get('evidence_schema')=='training-policy-v2':version2=True
        except (ValueError,TypeError,KeyError,AttributeError):pass
    for source in sources:
        try:
            wrapper=json.loads(source['content'])
            if not isinstance(wrapper,dict):continue
            content=wrapper.get('content')
            doc=json.loads(content) if isinstance(content,str) and content.lstrip().startswith('{') else None
            eid=source['evidence_id']
            if isinstance(doc,dict) and doc.get('evidence_schema') in ('training-policy-v1','training-policy-v2'):
                policies.append((doc,eid));ids.append(eid);continue
            if version2 and recognizes(wrapper,doc):ids.append(eid);continue
            recognized=False
            for row,locations in table(wrapper):
                cite=dict(evidence_id=eid,file=wrapper.get('file'),original_sha256=wrapper.get('original_sha256'),locations=locations,
                    stored_at=source.get('stored_at'),observed_at_declared=wrapper.get('observed_at'),
                    document_version=row.get('version'),declared_subject=row.get('employee_id'),
                    declared_period=row.get('period'),declared_system=row.get('system_id'))
                if {'employee_id','system_id','period','status','score','completed_at','expires_at'}<=row.keys():training.append((row,cite));ids.append(eid);recognized=True
                elif {'status','score','completed_at','expires_at'}&row.keys():issues.append('Bảng đào tạo thiếu cột bắt buộc: '+eid);recognized=True
                elif {'employee_id','system_id','period'}<=row.keys():roster.append((row,cite));ids.append(eid);recognized=True
                elif {'completed','total','period','system_id'}<=row.keys():summaries.append((row,cite));ids.append(eid);recognized=True
            if not recognized:issues.append('Nguồn chưa ánh xạ được, cần thẩm định: '+eid)
        except (ValueError,KeyError,TypeError) as exc:issues.append(str(exc))
    if not policies:return None
    if len(policies)!=1:issues.append('Cần đúng một chính sách hiện hành; nguồn chính sách trùng/mâu thuẫn.')
    policy,policy_id=policies[0]
    try:
        if policy['assessment_id']!=str(assessment_id):raise ValueError('Chính sách sai đợt')
        measured=instant(policy['measured_at'])
        if not instant(policy['effective_at'])<=measured<instant(policy['expires_at']):raise ValueError('Chính sách không có hiệu lực tại thời điểm đo')
        threshold=policy['minimum_score']
        if type(threshold) not in (int,float) or not 0<=threshold<=100:raise ValueError('Ngưỡng điểm không hợp lệ')
        system=policy['system_id'];period=policy['period']
        if not system or not period or not policy.get('version'):raise ValueError('Thiếu hệ thống/kỳ/phiên bản chính sách')
    except (KeyError,ValueError,TypeError) as exc:
        issues.append(str(exc));measured=None;threshold=None;system=None;period=None
    subjects=[];seen=set()
    for person,cite in roster:
        sid=str(person['employee_id']).strip()
        if not sid or sid in seen:issues.append('Danh sách nhân sự trùng hoặc thiếu mã: '+sid);continue
        seen.add(sid);errors=[];explanations=[];evidence=[cite];state='Insufficient Evidence'
        if person['system_id']!=system or person['period']!=period:errors.append('Nhân sự sai hệ thống/kỳ')
        rows=[(r,c) for r,c in training if str(r['employee_id']).strip()==sid and r['system_id']==system and r['period']==period]
        other=[(r,c) for r,c in training if str(r['employee_id']).strip()==sid and (r['system_id']!=system or r['period']!=period)]
        evidence.extend(c for _,c in rows+other)
        if other:errors.append('Có hồ sơ bị loại vì sai hệ thống/kỳ; xem vị trí nguồn.')
        if len(rows)!=1:errors.append('Thiếu hồ sơ đúng kỳ' if not rows else 'Hồ sơ đào tạo trùng/mâu thuẫn')
        if len(rows)==1:
            row,ref=rows[0]
            try:
                if measured is None or threshold is None:raise ValueError('Chính sách chưa hợp lệ')
                if not instant(row['completed_at'])<=measured<instant(row['expires_at']):raise ValueError('Hồ sơ hết hạn hoặc chưa có hiệu lực')
                score=float(row['score'])
                if type(row['score']) is bool:raise ValueError('Giá trị Boolean không phải điểm kiểm tra')
                if not 0<=score<=100:raise ValueError('Điểm ngoài miền')
                status=str(row['status']).lower()
                status={'hoàn thành':'completed','chưa hoàn thành':'not_completed','không hoàn thành':'not_completed'}.get(status,status)
                if status not in ('completed','not_completed'):raise ValueError('Trạng thái đào tạo chưa được nhận diện')
                state='Compliant' if status=='completed' and score>=threshold else 'Non-Compliant'
                if status=='not_completed':explanations.append('Hồ sơ ghi rõ chưa hoàn thành khóa học.')
                if score<threshold:explanations.append(f'Điểm {score} dưới ngưỡng {threshold} trong chính sách {policy.get("version")}.')
                if state=='Compliant':explanations.append(f'Hồ sơ đúng kỳ, còn hiệu lực; điểm {score} đáp ứng ngưỡng {threshold}.')
            except (ValueError,TypeError,KeyError) as exc:errors.append(str(exc))
        if errors:state='Insufficient Evidence'
        subjects.append(dict(subject_id=sid,conclusion=state,reasons=errors+explanations,evidence=evidence,
            remediation='Bổ sung hồ sơ đúng người/kỳ hoặc giao đào tạo và đo lại; không tự xác nhận người học hoàn thành.'))
    if not subjects:issues.append('Chưa có danh sách nhân sự đọc được')
    outside=sorted({str(r['employee_id']).strip() for r,_ in training}-seen)
    if outside:issues.append('Hồ sơ đào tạo ngoài danh sách nhân sự: '+', '.join(outside))
    counts=dict(Counter(s['conclusion'] for s in subjects));completed=counts.get('Compliant',0)
    for row,_ in summaries:
        try:
            if row['period']!=period or row['system_id']!=system:raise ValueError('Báo cáo tổng hợp sai kỳ/hệ thống')
            if int(row['total'])!=len(subjects) or int(row['completed'])!=completed:raise ValueError('Báo cáo tổng hợp khác hồ sơ chi tiết')
        except (ValueError,TypeError) as exc:issues.append(str(exc))
    conclusion='Insufficient Evidence' if issues or counts.get('Insufficient Evidence') else 'Compliant' if completed==len(subjects) else 'Non-Compliant' if not completed else 'Partially Compliant'
    result=dict(protocol='training-source-join-v1',control_id='A.6.3',conclusion=conclusion,
        scope='Đối chiếu hồ sơ đào tạo theo người/kỳ/hệ thống; chưa xác thực nguồn hoặc hành vi ngoài thực tế.',
        synthetic=policy.get('is_synthetic') is True,certification_claim=False,professional_confirmation=False,
        evidence_ids=sorted(set(ids)),policy_reference=dict(evidence_id=policy_id,
            json_pointers=['/minimum_score','/period','/system_id','/version','/effective_at','/expires_at','/measured_at'],
            minimum_score=threshold,version=policy.get('version'),period=period,system_id=system),
        subjects=subjects,counts=counts,total_subjects=len(subjects),issues=issues,
        criteria=[dict(criterion_id='training_records',description='Hồ sơ đào tạo đúng người/kỳ và điểm theo chính sách',
            conclusion=conclusion,rationale='Đối chiếu danh sách nhân sự với từng hồ sơ; thiếu không tự thành không hoàn thành.',
            missing_evidence=issues,remediation='Rà từng đối tượng và nguồn được viện dẫn.',observations=[])])
    return augment(result,sources,policy,assessment_id) if policy.get('evidence_schema')=='training-policy-v2' else result
