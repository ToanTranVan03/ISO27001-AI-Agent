"""Read source rows and backup bytes without accepting precomputed compliance facts."""
from collections import Counter
from hashlib import sha256
from datetime import datetime,timezone
import json
from agent_core.training_sources import table,instant


def documents(sources):
    result=[]
    for source in sources:
        try:
            wrapper=json.loads(source['content'])
            if not isinstance(wrapper,dict):continue
            text=wrapper.get('content')
            doc=json.loads(text) if isinstance(text,str) and text.lstrip().startswith('{') else None
            result.append((source,wrapper,doc))
        except (ValueError,KeyError,TypeError):continue
    return result


def reference(source,wrapper,locations=None):
    return dict(evidence_id=source['evidence_id'],file=wrapper.get('file'),original_sha256=wrapper.get('original_sha256'),
                stored_at=source.get('stored_at'),locations=locations or {})


def report(cid,protocol,subjects,issues,ids,criteria,synthetic):
    counts=dict(Counter(s['conclusion'] for s in subjects));met=counts.get('Compliant',0)
    conclusion=('Insufficient Evidence' if issues or not subjects or counts.get('Insufficient Evidence') else
                'Compliant' if met==len(subjects) else 'Non-Compliant' if met==0 else 'Partially Compliant')
    return dict(protocol=protocol,control_id=cid,scope='Đối chiếu nguồn nộp theo đúng tài sản/thời điểm; chưa xác thực nghiệp vụ ngoài lab.',
        synthetic=synthetic,certification_claim=False,professional_confirmation=False,subjects=subjects,counts=counts,
        total_subjects=len(subjects),issues=issues,evidence_ids=sorted(ids),criteria=criteria,conclusion=conclusion)


def criterion(key,description,conclusion,observations):
    return dict(criterion_id=key,description=description,conclusion=conclusion,rationale=description,
        missing_evidence=[] if conclusion!='Insufficient Evidence' else ['Bổ sung nguồn đúng tài sản/kỳ.'],
        remediation='Xử lý chênh lệch trên nguồn được phép và thu lại bằng chứng.',observations=observations)


def aggregate(values):
    if not values or 'Insufficient Evidence' in values:return 'Insufficient Evidence'
    if all(v=='Compliant' for v in values):return 'Compliant'
    if all(v=='Non-Compliant' for v in values):return 'Non-Compliant'
    return 'Partially Compliant'


def physical_entry(sources,assessment_id):
    docs=documents(sources);policies=[(s,w,d) for s,w,d in docs if isinstance(d,dict) and d.get('evidence_schema')=='physical-entry-policy-v1']
    if not policies:return None
    issues=[];subjects=[];ids=set();criteria=[];policy=policies[0][2]
    try:
        # A newer explicitly linked snapshot retains the old evidence, it does not rewrite it.
        policies.sort(key=lambda item:instant(item[2]['measured_at']))
        for index,(_,_,d) in enumerate(policies):
            if d['assessment_id']!=str(assessment_id):raise ValueError('Chính sách sai đợt')
            if index:
                old=policies[index-1][2]
                if (d.get('supersedes_version')!=old['version'] or d['site_id']!=old['site_id'] or d['zone_id']!=old['zone_id']
                        or instant(d['measured_at'])<=instant(old['measured_at'])):raise ValueError('Snapshot quyền mâu thuẫn, chưa có liên kết phiên bản hợp lệ')
        source,wrapper,policy=policies[-1];ids.add(source['evidence_id'])
        at=instant(policy['measured_at'])
        if at>datetime.now(timezone.utc):raise ValueError('Thời điểm đo trong tương lai')
        if not instant(policy['effective_at'])<=at<instant(policy['expires_at']):raise ValueError('Chính sách hết hạn/chưa hiệu lực tại phép đo')
        if not policy['version']:raise ValueError('Thiếu phiên bản chính sách')
        def rows(role,columns):
            matches=[(s,w) for s,w,_ in docs if w.get('original_sha256')==policy[role+'_sha256']]
            if not matches:raise ValueError('Nguồn thiếu hash cho '+role)
            s,w=matches[0];ids.add(s['evidence_id']);data=table(w)
            if not data or any(not columns<=r.keys() for r,_ in data):raise ValueError('Thiếu cột '+role)
            if any(r['site_id']!=policy['site_id'] or r['zone_id']!=policy['zone_id'] for r,_ in data):raise ValueError('Nguồn sai địa điểm/vùng: '+role)
            return [(r,reference(s,w,loc)) for r,loc in data]
        people=rows('authorized_people',{'subject_id','site_id','zone_id'})
        grants=rows('permissions',{'credential_id','subject_id','site_id','zone_id','status','valid_from','valid_until'})
        events=rows('entry_events',{'event_id','credential_id','subject_id','site_id','zone_id','entered_at','outcome'})
        allowed={r['subject_id'] for r,_ in people}
        if len(allowed)!=len(people):raise ValueError('Trùng mã người trong danh mục quyền')
        seen=set()
        for grant,ref in grants:
            gid=str(grant['credential_id']);reasons=[];evidence=[ref];status='Compliant';log_ok=False
            if gid in seen:issues.append('Trùng mã thẻ: '+gid);continue
            seen.add(gid)
            related=[(r,c) for r,c in events if r['credential_id']==gid]
            evidence.extend(c for _,c in related);evidence.extend(c for r,c in people if r['subject_id']==grant['subject_id'])
            try:
                if grant['status'] not in ('active','revoked'):raise ValueError('Trạng thái quyền chưa được nhận diện')
                active=grant['status']=='active' and instant(grant['valid_from'])<=at<instant(grant['valid_until'])
                if active and grant['subject_id'] not in allowed:status='Non-Compliant';reasons.append('Thẻ còn hiệu lực nhưng người không thuộc danh mục được phép vào vùng này.')
                for event,_ in related:
                    when=instant(event['entered_at'])
                    if event['subject_id']!=grant['subject_id'] or not instant(policy['effective_at'])<=when<=at:raise ValueError('Nhật ký sai người hoặc ngoài kỳ snapshot')
                    if event['outcome'] not in ('granted','denied'):raise ValueError('Kết quả ra vào chưa được nhận diện')
                    permitted=(grant['status']=='active' and instant(grant['valid_from'])<=when<instant(grant['valid_until']) and grant['subject_id'] in allowed)
                    if event['outcome']=='granted' and not permitted:status='Non-Compliant';reasons.append('Nhật ký ghi cho vào dù quyền không hợp lệ.')
                if not related:raise ValueError('Chưa có nhật ký thử đúng thẻ; không suy ra đã từ chối ra vào')
                log_ok=True
                if not reasons:reasons.append('Đối chiếu trạng thái quyền, danh mục và sự kiện đúng vùng/thời điểm trong hồ sơ thử.')
            except (ValueError,KeyError,TypeError) as exc:status='Insufficient Evidence';reasons.append(str(exc))
            subjects.append(dict(subject_id=gid,conclusion=status,reasons=reasons,evidence=evidence,log_valid=log_ok,
                remediation='Rà quyền sai phạm vi, thu hồi theo phê duyệt và nộp snapshot cùng nhật ký kiểm tra lại.'))
        if any(r['credential_id'] not in seen for r,_ in events):issues.append('Sự kiện có thẻ ngoài bản kê quyền')
        linked={d.get(role+'_sha256') for _,_,d in policies for role in ('authorized_people','permissions','entry_events')}
        policy_ids={s['evidence_id'] for s,_,_ in policies}
        for s,w,_ in docs:
            if s['evidence_id'] not in policy_ids and w.get('original_sha256') not in linked:
                issues.append('Nguồn chưa được liên kết vào snapshot quyền: '+s['evidence_id']);ids.add(s['evidence_id'])
        criteria=[criterion('entry_log','Có nhật ký đúng thẻ/địa điểm/thời điểm','Compliant' if all(s['log_valid'] for s in subjects) else 'Insufficient Evidence',[])]
    except (ValueError,KeyError,TypeError) as exc:
        issues.append(str(exc))
    result=report('A.7.2','physical-entry-source-join-v1',subjects,issues,ids,criteria,policy.get('is_synthetic') is True)
    result['policy_reference']=dict(version=policy.get('version'),measured_at=policy.get('measured_at'),site_id=policy.get('site_id'),zone_id=policy.get('zone_id'))
    result['criteria'].append(criterion('authorized_entry','Quyền và sự kiện phải thuộc phạm vi danh mục',result['conclusion'],[]))
    if not issues:result['conclusion']=aggregate([c['conclusion'] for c in result['criteria']])
    return result


def backup_restore(sources,assessment_id):
    docs=documents(sources);backups=[(s,w,d) for s,w,d in docs if isinstance(d,dict) and d.get('schema')=='a813-backup-receipt-v1']
    restores=[(s,w,d) for s,w,d in docs if isinstance(d,dict) and d.get('schema')=='a813-restore-receipt-v1']
    if not backups and not restores:return None
    subjects=[];issues=[];ids=set();seen=set()
    def measured_data(hash_value,filename):
        if not isinstance(hash_value,str) or len(hash_value)!=64:raise ValueError('Hash nội dung sai định dạng')
        if not isinstance(filename,str) or not filename:raise ValueError('Thiếu liên kết tệp dữ liệu trong biên nhận')
        matches=[(s,w) for s,w,d in docs if d is None and w.get('original_sha256')==hash_value and w.get('file')==filename]
        if not matches:raise ValueError('Chưa có tệp dữ liệu gốc khớp hash nội dung')
        s,w=matches[0]
        # Text data is rehashed as bytes. Receipt JSON hashes never stand in for data hashes.
        text=w.get('content')
        if not isinstance(text,str) or sha256(text.encode('utf-8')).hexdigest()!=hash_value:raise ValueError('Không đọc lại được bytes dữ liệu UTF-8 nguyên vẹn')
        ids.add(s['evidence_id']);return reference(s,w,{'byte_sha256':hash_value})
    for source,wrapper,backup in backups:
        bid=str(backup.get('backup_id',''));reasons=[];evidence=[reference(source,wrapper,{'json_pointer':'/backup_sha256'})];ids.add(source['evidence_id']);status='Insufficient Evidence';backup_status='Insufficient Evidence'
        if not bid or bid in seen:issues.append('Thiếu/trùng mã bản sao: '+bid);continue
        seen.add(bid)
        try:
            if backup.get('assessment_id',assessment_id)!=assessment_id:raise ValueError('Biên nhận sai đợt')
            if instant(backup['created_at'])>datetime.now(timezone.utc):raise ValueError('Biên nhận sao lưu ở tương lai')
            evidence.append(measured_data(backup['backup_sha256'],backup.get('data_file')))
            backup_status='Compliant'
            candidates=[(s,w,d) for s,w,d in restores if d.get('backup_id')==bid]
            if not candidates:raise ValueError('Chưa có biên nhận khôi phục cho bản sao')
            candidates.sort(key=lambda item:instant(item[2]['restored_at']))
            if len(candidates)>1 and instant(candidates[-1][2]['restored_at'])==instant(candidates[-2][2]['restored_at']):raise ValueError('Hai biên nhận khôi phục mâu thuẫn cùng thời điểm')
            s,w,restored=candidates[-1];ids.add(s['evidence_id']);evidence.append(reference(s,w,{'json_pointers':['/backup_id','/asset_id','/object_id','/input_sha256','/restored_sha256','/restored_at']}))
            if restored.get('assessment_id',assessment_id)!=assessment_id:raise ValueError('Biên nhận khôi phục sai đợt')
            if instant(restored['restored_at'])>datetime.now(timezone.utc):raise ValueError('Biên nhận khôi phục ở tương lai')
            if any(restored[k]!=backup[k] for k in ('asset_id','object_id','backup_id')):raise ValueError('Biên nhận không cùng tài sản/đối tượng/bản sao')
            if instant(restored['restored_at'])<instant(backup['created_at']):raise ValueError('Thời điểm khôi phục trước sao lưu')
            evidence.append(measured_data(restored['restored_sha256'],restored.get('data_file')))
            match=restored['input_sha256']==backup['backup_sha256']==restored['restored_sha256']
            status='Compliant' if match else 'Non-Compliant';reasons.append('Bytes khôi phục khớp bản sao đã niêm phong.' if match else 'Đã có đủ bytes nhưng nội dung khôi phục khác bản sao đã niêm phong.')
            if len(candidates)>1:reasons.append(f'Giữ lịch sử {len(candidates)} lần khôi phục; kết luận dùng lần đo mới nhất của cùng bản sao.')
        except (ValueError,KeyError,TypeError) as exc:reasons.append(str(exc))
        subjects.append(dict(subject_id=bid,conclusion=status,reasons=reasons,evidence=evidence,backup_status=backup_status,
            remediation='Khôi phục lại đúng bản sao được duyệt trên đích thử, đo hash bytes và nộp biên nhận mới.'))
    if any(d.get('backup_id') not in seen for _,_,d in restores):issues.append('Biên nhận khôi phục chưa liên kết được bản sao')
    linked={(d.get('data_file'),d.get('backup_sha256',d.get('restored_sha256'))) for _,_,d in backups+restores}
    receipt_ids={s['evidence_id'] for s,_,_ in backups+restores}
    for s,w,_ in docs:
        if s['evidence_id'] not in receipt_ids and (w.get('file'),w.get('original_sha256')) not in linked:
            issues.append('Nguồn chưa liên kết được cặp sao lưu–khôi phục: '+s['evidence_id']);ids.add(s['evidence_id'])
    result=report('A.8.13','backup-restore-source-join-v1',subjects,issues,ids,[],any(d.get('is_synthetic') is True for _,_,d in backups+restores))
    result['criteria']=[criterion('backup_content','Bytes bản sao khớp hash đã niêm phong',aggregate([s['backup_status'] for s in subjects]),[]),
        criterion('restore_content','Khôi phục đúng bản sao/tài sản/đối tượng và bytes đã niêm phong',result['conclusion'],[])]
    if not issues:result['conclusion']=aggregate([c['conclusion'] for c in result['criteria']])
    return result
