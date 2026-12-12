"""Compare physical inspection records, never infer an on-site inspection was performed by AI."""
from datetime import datetime,timezone
from agent_core.operational_sources import documents,reference,report,criterion,aggregate
from agent_core.training_sources import table,instant

CONTROLS=tuple('A.7.'+str(i) for i in range(1,15) if i!=2)


def domain_checks(cid,row,asset,policy,at,policy_text,policy_rows):
    def known(value,accepted):
        if value not in accepted:raise ValueError('Trạng thái chưa rõ: '+str(value))
        return value
    def nonempty(key):
        value=row[key]
        if not isinstance(value,str) or not value.strip():raise ValueError('Thiếu tham chiếu '+key)
        return value
    def number(key):
        value=float(row[key])
        if not (-273.15 if key=='temperature_c' else 0)<=value<1e12:raise ValueError('Số đo ngoài miền: '+key)
        return value
    def asset_value(key):
        value=asset[key]
        if not isinstance(value,str) or not value.strip():raise ValueError('Danh mục thiếu '+key)
        return value
    def document(phrase):
        lines=[' '.join(line.split()).casefold() for line in policy_text.splitlines() if line.strip()]
        if not isinstance(phrase,str) or not phrase.strip() or ' '.join(phrase.split()).casefold() not in lines:raise ValueError('Cần rà tài liệu gốc; chưa tìm thấy nguyên văn độc lập '+str(phrase))
        return True
    if cid=='A.7.1':
        def diagram():
            zones=[r for r,_ in policy_rows if r.get('zone_id')==asset['zone_id']]
            if len(zones)!=1 or not zones[0].get('boundary') or not zones[0].get('entry_point'):raise ValueError('Chưa có bản mô tả vùng/ranh giới/lối vào liên kết được tài sản')
            return True
        return [diagram,lambda:known(row['door_lock'],['locked','unlocked'])=='locked' and number('perimeter_gaps')<=policy['maximum_perimeter_gaps']]
    if cid=='A.7.3':
        return [lambda:bool(nonempty('inspection_receipt')),lambda:known(row['off_hours_door'],['locked','unlocked'])=='locked' and document(policy['off_hours_rule'])]
    if cid=='A.7.4':
        def retention():
            start=instant(row['recording_from']);end=instant(row['recording_to'])
            if not start<=end<=at:raise ValueError('Khoảng video không hợp lệ tại thời điểm đo')
            return (end-start).total_seconds()>=policy['minimum_retention_days']*86400
        return [lambda:known(row['camera_status'],['recording','failed'])=='recording',retention]
    if cid=='A.7.5':
        return [lambda:bool(nonempty('fire_safety_receipt')) and known(row['fire_test_result'],['pass','fail'])=='pass',lambda:known(row['sensor_status'],['working','failed'])=='working' and policy['min_temperature']<=number('temperature_c')<=policy['max_temperature'] and policy['min_humidity']<=number('humidity_percent')<=policy['max_humidity']]
    if cid=='A.7.6':
        return [lambda:bool(nonempty('visitor_log_ref')) and known(row['escort_status'],['escorted','unescorted'])=='escorted' and bool(nonempty('escort_id')),lambda:document(policy['no_photography_rule'])]
    if cid=='A.7.7':
        return [lambda:number('unattended_sensitive_papers')<=policy['maximum_unattended_papers'],lambda:number('screen_lock_seconds')<=policy['maximum_lock_seconds']]
    if cid=='A.7.8':
        return [lambda:row['physical_location']==asset_value('physical_location'),lambda:known(row['rack_lock'],['locked','unlocked'])=='locked']
    if cid=='A.7.9':
        return [lambda:bool(nonempty('handover_receipt')) and row['custodian_id']==asset_value('custodian_id'),lambda:known(row['disk_encryption'],['enabled','disabled'])=='enabled']
    if cid=='A.7.10':
        return [lambda:row['media_serial']==asset_value('media_serial') and bool(nonempty('media_owner')),lambda:document(policy['usb_use_rule']) and row['usb_policy_version']==policy['version']]
    if cid=='A.7.11':
        return [lambda:bool(nonempty('ups_maintenance_receipt')) and instant(row['ups_maintained_at'])<=at,lambda:bool(nonempty('cooling_inspection_receipt')) and known(row['cooling_test_result'],['pass','fail'])=='pass']
    if cid=='A.7.12':
        return [lambda:known(row['cable_route'],['protected_conduit','exposed'])=='protected_conduit',lambda:bool(nonempty('infrastructure_inspection_receipt'))]
    if cid=='A.7.13':
        return [lambda:document(row['maintenance_contract_ref']) and instant(row['contract_effective_at'])<=at<instant(row['contract_expires_at']),lambda:bool(nonempty('maintenance_receipt')) and instant(row['maintained_at'])<=at]
    if cid=='A.7.14':
        return [lambda:bool(nonempty('wipe_receipt')) and row['wipe_method'] in policy['permitted_sanitization_methods'] and known(row['residual_test_result'],['none_found','found'])=='none_found',lambda:bool(nonempty('destruction_receipt')) and known(row['destruction_result'],['destroyed','not_destroyed'])=='destroyed']
    raise ValueError('Physical domain not registered')


def evaluate(cid: str,sources: list[dict],assessment_id: str) -> dict | None:
    if cid not in CONTROLS:return None
    docs=documents(sources);policies=[(s,w,d) for s,w,d in docs if isinstance(d,dict) and d.get('evidence_schema')=='physical-inspection-policy-v1']
    if not policies:return None
    policy=policies[0][2];issues=[];subjects=[];ids=set();outcomes=[[],[]]
    try:
        if len(policies)!=1 or policy['assessment_id']!=assessment_id or policy['control_id']!=cid:raise ValueError('Chính sách thiếu/trùng/sai đợt hoặc control')
        if not policy['version']:raise ValueError('Thiếu phiên bản chính sách')
        numeric={
            'A.7.1':['maximum_perimeter_gaps'],'A.7.4':['minimum_retention_days'],
            'A.7.5':['min_temperature','max_temperature','min_humidity','max_humidity'],
            'A.7.7':['maximum_unattended_papers','maximum_lock_seconds']}.get(cid,[])
        if any(type(policy.get(k)) not in (int,float) or not (-273.15 if 'temperature' in k else 0)<=policy[k]<1e9 for k in numeric):raise ValueError('Ngưỡng chính sách thiếu/sai kiểu/ngoài miền')
        if cid=='A.7.5' and not (policy['min_temperature']<=policy['max_temperature'] and 0<=policy['min_humidity']<=policy['max_humidity']<=100):raise ValueError('Khoảng cảm biến trong chính sách mâu thuẫn')
        at=instant(policy['measured_at'])
        if at>datetime.now(timezone.utc) or not instant(policy['effective_at'])<=at<instant(policy['expires_at']):raise ValueError('Thời điểm đo hoặc hiệu lực chính sách chưa hợp lệ')
        ids.add(policies[0][0]['evidence_id']);loaded={}
        for role in ('assets','inspections','policy_document'):
            matches=[(s,w) for s,w,_ in docs if w.get('original_sha256')==policy['sources'][role]]
            if not matches:raise ValueError('Thiếu tệp gốc '+role)
            s,w=matches[0];ids.add(s['evidence_id']);loaded[role]=(s,w,table(w))
        for s,w,_ in docs:
            if s['evidence_id']!=policies[0][0]['evidence_id'] and w.get('original_sha256') not in policy['sources'].values():issues.append('Nguồn chưa liên kết: '+s['evidence_id']);ids.add(s['evidence_id'])
        seen=set()
        for asset,loc in loaded['assets'][2]:
            asset_id=str(asset.get('asset_id',''));states=[];reasons=[];refs=[reference(loaded['assets'][0],loaded['assets'][1],loc)]
            if not asset_id or asset_id in seen:issues.append('Thiếu/trùng asset_id');continue
            seen.add(asset_id)
            try:
                if asset['site_id']!=policy['site_id'] or asset['period']!=policy['period']:raise ValueError('Tài sản sai địa điểm/kỳ')
                matches=[(r,p) for r,p in loaded['inspections'][2] if r.get('asset_id')==asset_id]
                if len(matches)!=1:raise ValueError('Thiếu/trùng lần kiểm tra tài sản')
                row,position=matches[0];refs.append({**reference(loaded['inspections'][0],loaded['inspections'][1],position),'observed_values':row})
                if row['site_id']!=asset['site_id'] or row['period']!=policy['period']:raise ValueError('Biên bản sai địa điểm/kỳ')
                if not row['inspection_id'] or not row['inspector_id'] or not row['confirmation_reference']:raise ValueError('Thiếu người kiểm tra hoặc căn cứ xác nhận vật lý')
                if not instant(policy['effective_at'])<=instant(row['inspected_at'])<=at:raise ValueError('Biên bản ngoài kỳ đo')
                terms=[str(asset.get('zone_id','')),str(row.get('maintenance_contract_ref','')),policy['version']]
                entries=loaded['policy_document'][1].get('source_locations',{}).get('entries',[])
                matching=[e['location'] for e in entries if any(term and term in str(e.get('value','')) for term in terms)]
                refs.append(reference(loaded['policy_document'][0],loaded['policy_document'][1],{'matched_locations':matching[:32],'location_count':len(matching)}))
                functions=domain_checks(cid,row,asset,policy,at,loaded['policy_document'][1].get('content',''),loaded['policy_document'][2])
                for function in functions:
                    try:states.append('Compliant' if function() else 'Non-Compliant');reasons.append('So trường biên bản và chính sách tại vị trí nguồn; cần người thẩm định xác thực kiểm tra vật lý.')
                    except (KeyError,ValueError,TypeError,OverflowError) as exc:states.append('Insufficient Evidence');reasons.append(str(exc))
            except (KeyError,ValueError,TypeError) as exc:states=['Insufficient Evidence']*2;reasons=[str(exc)]
            for i,value in enumerate(states):outcomes[i].append(value)
            subjects.append(dict(subject_id=asset_id,conclusion=aggregate(states),reasons=reasons,evidence=refs,
                remediation='Giao người có quyền kiểm tra/xử lý đúng tài sản; nộp biên bản mới, không đánh dấu AI đã quan sát vật lý.'))
        if any(r.get('asset_id') not in seen for r,_ in loaded['inspections'][2]):issues.append('Biên bản có tài sản ngoài danh mục')
    except (KeyError,ValueError,TypeError) as exc:issues.append(str(exc))
    from evidence_collectors.source_intake import controls
    descriptions=next(c for c in controls() if c['control_id']==cid)['pass_criteria']
    criteria=[criterion('physical_'+str(i+1),descriptions[i],aggregate(values),[]) for i,values in enumerate(outcomes)]
    result=report(cid,'physical-inspection-source-join-v1',subjects,issues,ids,criteria,policy.get('is_synthetic') is True)
    if not issues:result['conclusion']=aggregate([c['conclusion'] for c in criteria])
    result['scope']='Chỉ đối chiếu danh mục, trường biên bản và chính sách được nộp; AI chưa trực tiếp kiểm tra cửa, CCTV, PCCC, bàn làm việc hoặc tiêu hủy tài sản.'
    return result
