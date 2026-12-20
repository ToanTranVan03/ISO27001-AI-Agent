"""Read inventory/configuration exports against explicit policies; no endpoint writes."""
from datetime import datetime,timezone
from hashlib import sha256
import json
from contextvars import ContextVar
from agent_core.operational_sources import documents,reference,report,criterion,aggregate
from agent_core.training_sources import table,instant

CONTROLS=tuple('A.8.'+str(i) for i in range(1,35) if i!=13)
_FIELD_TRACE=ContextVar('technical_field_trace',default=None)
DERIVED_EXPORTS = {'sast': 'sarif', 'change': 'git_history', 'pipeline': 'github_actions'}


def get(data,path):
    original=data
    for key in path.split('.'):
        if not isinstance(data,dict) or key not in data:raise ValueError('Thiếu trường '+path)
        data=data[key]
    trace=_FIELD_TRACE.get()
    if trace is not None and id(original) in trace['index']:
        eid,prefix=trace['index'][id(original)];pointer=prefix+'/'+path.replace('.','/')
        export_key=next((key for field,key in DERIVED_EXPORTS.items() if path.startswith(field+'.') and key in original),None)
        if export_key:
            pointer=prefix+'/'+export_key
            raw=json.dumps(original[export_key],ensure_ascii=False,sort_keys=True)
            trace['used'][(eid,pointer)]=dict(evidence_id=eid,json_pointer=pointer,value_preview=raw[:160],value_sha256=sha256(raw.encode()).hexdigest(),value_characters=len(raw),derived_field=path)
            return data
        raw=json.dumps(data,ensure_ascii=False,sort_keys=True)
        trace['used'][(eid,pointer)]=dict(evidence_id=eid,json_pointer=pointer,value_preview=raw[:160],value_sha256=sha256(raw.encode()).hexdigest(),value_characters=len(raw))
    return data


def field_index(value,eid,pointer='',result=None):
    result={} if result is None else result
    if isinstance(value,(dict,list)):
        result[id(value)]=(eid,pointer)
        for key,child in value.items() if isinstance(value,dict) else enumerate(value):
            # These child objects are derived, not paths in the submitted JSON.
            # get() on the parent records the original export plus derived_field.
            if isinstance(value,dict) and key in DERIVED_EXPORTS and DERIVED_EXPORTS[key] in value:
                continue
            field_index(child,eid,pointer+'/'+str(key).replace('~','~0').replace('/','~1'),result)
    return result


def flag(data,path):
    value=get(data,path)
    if type(value) is not bool:raise ValueError('Cần Boolean đo được cho '+path)
    return value


def number(data,path,minimum=0,maximum=1e12):
    value=get(data,path)
    if type(value) not in (int,float) or not minimum<=value<=maximum:raise ValueError('Số đo không hợp lệ: '+path)
    return value


def sequence(data,path,allow_empty=False):
    value=get(data,path)
    if not isinstance(value,list) or not allow_empty and not value:raise ValueError('Chưa có danh sách '+path)
    return value


def text(data,path):
    value=get(data,path)
    if not isinstance(value,str) or not value.strip():raise ValueError('Chưa có giá trị '+path)
    return value


def checks(cid,observed,asset,policy,at,document):
    def strings(data,path,empty=False):
        values=sequence(data,path,empty)
        if any(not isinstance(v,str) or not v.strip() for v in values) or len(set(values))!=len(values):raise ValueError('Định danh thiếu/trùng: '+path)
        return set(values)
    def doc(key):
        phrase=text(policy,key);lines=[' '.join(line.split()).casefold() for line in document.splitlines() if line.strip()]
        if ' '.join(phrase.split()).casefold() not in lines:raise ValueError('Chưa tìm được điều khoản độc lập trong tài liệu: '+key)
        trace=_FIELD_TRACE.get()
        if trace is not None:
            evidence_id,entries=trace['document']
            for entry in entries:
                if ' '.join(str(entry.get('value','')).split()).casefold()==' '.join(phrase.split()).casefold():
                    raw=json.dumps(entry['value'],ensure_ascii=False,sort_keys=True)
                    trace['used'][(evidence_id,str(entry['location']))]=dict(evidence_id=evidence_id,reader_location=entry['location'],value_preview=raw[:160],value_sha256=sha256(raw.encode()).hexdigest(),value_characters=len(raw))
        return True
    def fresh(path,age):
        when=instant(text(observed,path));seconds=(at-when).total_seconds()
        if seconds<0:raise ValueError('Thời điểm nguồn ở tương lai: '+path)
        return seconds<=age
    def outcome(path,accepted,failed):
        value=text(observed,path)
        if value not in (accepted,failed):raise ValueError('Chưa có kết quả thực thi xác định cho '+path)
        return value==accepted
    if cid=='A.8.1':return [lambda:flag(observed,'disk_encryption.enabled'),lambda:flag(observed,'antivirus.running'),lambda:number(observed,'screen_lock_seconds')<=number(policy,'maximum_lock_seconds')]
    if cid=='A.8.2':return [lambda:strings(observed,'privileged_accounts')<=strings(policy,'permitted_admins'),lambda:bool(text(observed,'access_review.reference')) and strings(observed,'privileged_accounts')<=strings(observed,'access_review.reviewed_accounts') and fresh('access_review.reviewed_at',number(policy,'maximum_review_age_days')*86400)]
    if cid=='A.8.3':
        def rbac():
            actual=sequence(observed,'access_grants',True);expected=sequence(policy,'approved_grants')
            def keys(rows):return {(text(r,'subject'),text(r,'resource'),text(r,'action')) for r in rows}
            if len(keys(actual))!=len(actual) or len(keys(expected))!=len(expected):raise ValueError('Trùng dòng ACL')
            return keys(actual)==keys(expected)
        return [lambda:doc('access_matrix_phrase'),rbac]
    if cid=='A.8.4':return [lambda:flag(observed,'branch_protection.enabled') and number(observed,'branch_protection.required_reviews')>=number(policy,'minimum_code_reviews') and not flag(observed,'branch_protection.allow_force_push'),lambda:strings(observed,'repository_writers')<=strings(policy,'permitted_writers')]
    if cid=='A.8.5':
        def root_login():
            mode=text(observed,'ssh.permit_root_login')
            if mode not in ('no','prohibit-password','yes'):raise ValueError('Chưa biết chế độ SSH root login')
            return mode in ('no','prohibit-password')
        def mfa():
            rows=sequence(observed,'privileged_account_auth');accounts={text(r,'account_id') for r in rows}
            if len(accounts)!=len(rows) or accounts!=strings(policy,'privileged_account_ids'):raise ValueError('Chưa đủ trạng thái MFA theo đúng danh sách tài khoản đặc quyền')
            return all(flag(a,'mfa_enabled') for a in rows)
        return [lambda:number(observed,'password_policy.minimum_length')>=number(policy,'minimum_password_length'),mfa,root_login]
    if cid=='A.8.6':
        def metrics():
            rows=sequence(observed,'metric_samples');names=set()
            for row in rows:
                names.add(text(row,'metric'));number(row,'value');when=instant(text(row,'sampled_at'))
                if not 0<=(at-when).total_seconds()<=number(policy,'maximum_metric_age_seconds'):raise ValueError('Mẫu đo ngoài cửa sổ giám sát')
            return strings(policy,'required_metrics')<=names
        def alerts():
            rows=sequence(observed,'capacity_alert_rules');enabled=set()
            for row in rows:
                threshold=number(row,'threshold_percent',0,100)
                if flag(row,'enabled') and threshold<=number(policy,'maximum_alert_threshold_percent',0,100):enabled.add(text(row,'metric'))
            return strings(policy,'required_metrics')<=enabled
        return [metrics,alerts]
    if cid=='A.8.7':return [lambda:flag(observed,'edr.active'),lambda:fresh('edr.signatures_updated_at',number(policy,'maximum_signature_age_days')*86400)]
    if cid=='A.8.8':
        def scans():
            rows=sequence(observed,'scan_history')
            if len(rows)<2:raise ValueError('Chưa có lịch sử qua ít nhất hai kỳ trên cùng tài sản')
            for row in rows:
                if text(row,'asset_id')!=asset['asset_id']:raise ValueError('Báo cáo quét sai tài sản')
                if instant(text(row,'finished_at'))>at:raise ValueError('Báo cáo quét ở tương lai')
                text(row,'report_reference')
            periods={text(row,'period') for row in rows}
            if not strings(policy,'required_scan_periods')<=periods:raise ValueError('Thiếu báo cáo đúng kỳ chính sách yêu cầu')
            return all(text(row,'status')=='completed' for row in rows)
        def patch():
            if asset.get('asset_kind')!='vm':raise ValueError('Tiêu chí vá OS cần nguồn trên VM; container không thay VM')
            receipt=get(observed,'os_patch')
            if text(receipt,'vm_id')!=asset['asset_id'] or not text(receipt,'approval_reference') or not text(receipt,'patch_id'):raise ValueError('Thiếu liên kết VM/mã vá/phiếu duyệt')
            if not instant(text(receipt,'before_at'))<=instant(text(receipt,'applied_at'))<=instant(text(receipt,'after_at'))<=at:raise ValueError('Thứ tự trước–áp dụng–sau chưa hợp lệ')
            text(receipt,'before_version')
            return text(receipt,'measured_version')==text(receipt,'target_version') and flag(receipt,'postcheck_passed')
        return [scans,patch]
    if cid=='A.8.9':
        def baseline():
            actual=get(observed,'configuration_snapshot');expected=get(policy,'approved_baseline')
            if not isinstance(actual,dict) or not isinstance(expected,dict) or not expected:raise ValueError('Chưa có baseline/cấu hình nguyên bản')
            return actual==expected
        def change_alert():
            if text(observed,'configuration_test.asset_id')!=asset['asset_id'] or text(observed,'configuration_alert.asset_id')!=asset['asset_id']:raise ValueError('Cảnh báo cấu hình sai tài sản')
            return text(observed,'configuration_test.event_id')==text(observed,'configuration_alert.event_id') and flag(observed,'configuration_alert.received')
        return [baseline,change_alert]
    if cid=='A.8.10':return [lambda:flag(observed,'retention.enabled') and number(observed,'retention.days')<=number(policy,'maximum_retention_days'),lambda:strings(observed,'deletion_receipt.object_ids')<=strings(observed,'before_objects') and not strings(observed,'deletion_receipt.object_ids').intersection(strings(observed,'after_objects',True))]
    if cid=='A.8.11':
        def masked():
            rows=sequence(observed,'nonproduction_rows');fields=strings(policy,'required_masked_fields');marker=text(policy,'mask_marker')
            return all(text(row,field)==marker for row in rows for field in fields)
        return [lambda:flag(observed,'masking.enabled') and strings(policy,'required_masked_fields')<=strings(observed,'masking.fields'),masked]
    if cid=='A.8.12':return [lambda:flag(observed,'usb_control.enabled') and outcome('usb_copy_probe.result','denied','allowed'),lambda:flag(observed,'mail_dlp.enabled') and outcome('mail_dlp_probe.result','blocked','allowed') and text(observed,'mail_dlp_probe.rule_id')==text(observed,'mail_dlp.rule_id')]
    if cid=='A.8.14':return [lambda:len(strings(observed,'ha.healthy_nodes'))>=number(policy,'minimum_ha_nodes'),lambda:doc('redundancy_architecture_phrase')]
    if cid=='A.8.15':
        def receiver():
            sent=get(observed,'emitted_event');received=get(observed,'received_event')
            if text(sent,'asset_id')!=asset['asset_id'] or text(received,'asset_id')!=asset['asset_id']:raise ValueError('Sự kiện sai nguồn phát')
            if not instant(text(sent,'at'))<=instant(text(received,'at'))<=at:raise ValueError('Thời điểm hai phía chưa khớp')
            return text(sent,'event_id')==text(received,'event_id') and sha256(text(sent,'message').encode()).hexdigest()==sha256(text(received,'message').encode()).hexdigest()
        return [lambda:flag(observed,'logging_service.running'),receiver]
    if cid=='A.8.16':
        def triage():
            rows=sequence(observed,'alert_triage');expected=strings(observed,'generated_alert_ids');seen=set();met=True
            for row in rows:
                aid=text(row,'alert_id')
                if aid in seen:raise ValueError('Trùng biên nhận xử lý cảnh báo')
                seen.add(aid);status=text(row,'status')
                if status not in ('triaged','pending'):raise ValueError('Chưa rõ tình trạng xử lý cảnh báo')
                if status=='triaged':text(row,'reviewer')
                else:met=False
            if seen!=expected:raise ValueError('Chưa có đúng bộ hồ sơ xử lý cho những cảnh báo đã phát')
            return met
        return [lambda:all(flag(row,'enabled') for row in sequence(observed,'security_alert_rules')),triage]
    if cid=='A.8.17':return [lambda:flag(observed,'ntp.active'),lambda:flag(observed,'ntp.synchronized') and abs(number(observed,'ntp.offset_ms',-1e9))<=number(policy,'maximum_clock_offset_ms')]
    if cid=='A.8.18':return [lambda:strings(observed,'suid_sgid_paths',True)<=strings(policy,'permitted_suid_paths',True),lambda:strings(observed,'administrative_tools',True)<=strings(policy,'permitted_admin_tools',True)]
    if cid=='A.8.19':
        def catalogue():
            catalogs=[c for c in sequence(policy,'software_catalogs') if text(c,'asset_id')==asset['asset_id'] and instant(text(c,'effective_at'))<=at<instant(text(c,'expires_at'))]
            if len(catalogs)!=1:raise ValueError('Chưa có đúng một danh mục còn hiệu lực cho tài sản tại phép đo')
            allowed={(text(p,'name'),text(p,'version'),text(p,'architecture')) for p in sequence(catalogs[0],'packages')}
            installed=sequence(observed,'installed_packages')
            if len({(text(p,'name'),text(p,'architecture')) for p in installed})!=len(installed):raise ValueError('Trùng/mâu thuẫn bản kê gói nhị phân')
            return all((text(p,'name'),text(p,'version'),text(p,'architecture')) in allowed for p in installed)
        return [lambda:outcome('normal_user_install_probe.result','permission_denied','success'),catalogue]
    if cid=='A.8.20':
        def ports():
            permitted=sequence(policy,'permitted_ports',True)
            if any(type(p) is not int or not 1<=p<=65535 for p in permitted):raise ValueError('Danh mục cổng sai kiểu/miền')
            return set(number(r,'port',1,65535) for r in sequence(observed,'listening_ports',True))<=set(permitted)
        return [lambda:flag(observed,'firewall.active'),ports]
    if cid=='A.8.21':return [lambda:doc('network_sla_clause'),lambda:flag(observed,'dns.dnssec_validation') and flag(observed,'vpn.require_mfa')]
    if cid=='A.8.22':
        def vlans():
            from ipaddress import ip_network
            rows=sequence(observed,'vlan_subnet_inventory');seen=set()
            for row in rows:
                vid=number(row,'vlan_id',1,4094)
                if vid in seen:raise ValueError('Trùng VLAN')
                seen.add(vid);ip_network(text(row,'subnet'),strict=False)
            return True
        def probes():
            ids={number(r,'vlan_id',1,4094) for r in sequence(observed,'vlan_subnet_inventory')}
            rows=sequence(observed,'prohibited_cross_vlan_probes');met=True
            for row in rows:
                if number(row,'from_vlan',1,4094) not in ids or number(row,'to_vlan',1,4094) not in ids:raise ValueError('Phép kiểm không thuộc danh mục VLAN')
                text(row,'probe_reference');value=text(row,'result')
                if value not in ('denied','allowed'):raise ValueError('Chưa có kết quả phép thử liên VLAN')
                met=met and value=='denied'
            return met
        return [vlans,probes]
    if cid=='A.8.23':
        def filtered():
            required=strings(policy,'required_blocked_domains');probes=sequence(observed,'web_filter.probes')
            if not required<={text(r,'domain') for r in probes}:raise ValueError('Chưa có phép kiểm cho đủ tên miền mẫu trong chính sách')
            if any(text(r,'result') not in ('blocked','allowed') for r in probes):raise ValueError('Phép thử lọc web chưa có kết quả')
            return required<=strings(observed,'web_filter.blocked_domains') and all(text(r,'result')=='blocked' for r in probes)
        return [lambda:flag(observed,'web_filter.active'),filtered]
    if cid=='A.8.24':
        def certificate():
            if text(observed,'certificate.server_name')!=asset['dns_name']:raise ValueError('Chứng chỉ sai tên máy chủ cần kiểm')
            return instant(text(observed,'certificate.not_before'))<=at<instant(text(observed,'certificate.not_after'))
        return [certificate,lambda:strings(observed,'tls.protocols')<=strings(policy,'permitted_tls_protocols') and not strings(observed,'tls.ciphers').intersection(strings(policy,'prohibited_ciphers'))]
    if cid=='A.8.25':return [lambda:doc('sdlc_phrase'),lambda:flag(observed,'pipeline.security_scan_enabled') and outcome('pipeline.last_result','passed','failed') and bool(text(observed,'pipeline.run_reference'))]
    if cid=='A.8.26':
        def requirement_approval():
            doc('security_requirements_phrase');state=text(observed,'security_requirements.approval_status')
            if state not in ('approved','rejected'):raise ValueError('Yêu cầu bảo mật còn chờ thẩm định hoặc chưa rõ')
            return state=='approved' and bool(text(observed,'security_requirements.approval_reference'))
        return [requirement_approval]
    if cid=='A.8.27':return [lambda:doc('security_architecture_phrase'),lambda:strings(policy,'required_architecture_components')<=strings(observed,'deployed_architecture_components')]
    if cid=='A.8.28':
        def sast():
            if text(observed,'sast.status')!='completed':raise ValueError('SAST lỗi/chưa chạy không chứng minh mã an toàn hay có lỗ hổng')
            return not any(text(issue,'severity') in ('critical','high') for issue in sequence(observed,'sast.issues',True))
        return [lambda:doc('secure_coding_phrase'),sast]
    if cid=='A.8.29':
        def acceptance():
            scan=get(observed,'security_test');receipt=get(observed,'security_acceptance')
            if text(scan,'asset_id')!=asset['asset_id']:raise ValueError('Phép thử sai đích')
            if not instant(text(scan,'finished_at'))<=instant(text(receipt,'signed_at'))<=at:raise ValueError('Nghiệm thu không sau phép thử')
            content=get(scan,'content')
            if not isinstance(content,dict) or not content:raise ValueError('Chưa có nội dung báo cáo kiểm thử gốc')
            calculated=sha256(json.dumps(content,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
            if text(receipt,'report_sha256')!=text(scan,'report_sha256') or text(scan,'report_sha256')!=calculated:raise ValueError('Nghiệm thu không liên kết đúng hash nội dung báo cáo')
            if text(receipt,'decision') not in ('accepted','rejected'):raise ValueError('Nghiệm thu kiểm thử còn chờ hoặc chưa rõ')
            return text(receipt,'decision')=='accepted' and bool(text(receipt,'reviewer_reference'))
        def performed():
            if text(observed,'security_test.status')!='completed':raise ValueError('Kiểm thử chưa hoàn tất; không suy lỗi công cụ thành kết quả kiểm thử')
            return bool(text(observed,'security_test.authorization_reference'))
        return [performed,acceptance]
    if cid=='A.8.30':return [lambda:doc('outsourcing_security_clause'),lambda:text(observed,'supplier_delivery.revision')==text(observed,'supplier_code_review.revision') and text(observed,'supplier_code_review.decision')=='accepted' and bool(text(observed,'supplier_code_review.reviewer_reference'))]
    if cid=='A.8.31':
        def separated():
            rows=sequence(observed,'environment_inventory');groups={name:set() for name in ('development','test','production')}
            for row in rows:
                name=text(row,'environment')
                if name not in groups:raise ValueError('Môi trường máy chủ chưa phân loại')
                groups[name].add(text(row,'network_id'))
            if not all(groups.values()):raise ValueError('Chưa có danh mục đủ ba môi trường trong phạm vi phép kiểm')
            return not (groups['production'] & (groups['test']|groups['development']))
        return [separated,lambda:outcome('developer_production_access_probe.result','denied','allowed')]
    if cid=='A.8.32':return [lambda:doc('change_management_phrase'),lambda:bool(text(observed,'change.approval_reference')) and instant(text(observed,'change.approved_at'))<=instant(text(observed,'change.applied_at'))<=at and text(observed,'change.approved_revision')==text(observed,'change.applied_revision')]
    if cid=='A.8.33':
        def synthetic():
            from evidence_collectors.synthetic_test_records import generate
            if text(observed,'test_dataset.generator_reference')!='hivefive-test-records-v1':raise ValueError('Chưa kiểm chứng được generator ngoài bộ tái lập được phép')
            rows=sequence(observed,'test_dataset.rows');seed=number(observed,'test_dataset.seed')
            if type(seed) is not int:raise ValueError('Seed phải là số nguyên')
            return rows==generate(seed,len(rows))
        return [lambda:doc('test_data_policy_phrase'),synthetic]
    if cid=='A.8.34':return [lambda:strings(observed,'auditor_database_grants')<=strings(policy,'permitted_readonly_grants'),lambda:doc('audit_plan_phrase') and bool(text(observed,'audit.authorization_reference')) and instant(text(observed,'audit.approved_at'))<=instant(text(observed,'audit.scan_started_at'))<=at]
    raise ValueError('Technical domain not registered')


def evaluate(cid: str,sources: list[dict],assessment_id: str) -> dict | None:
    if cid not in CONTROLS:return None
    docs=documents(sources);policies=[(s,w,d) for s,w,d in docs if isinstance(d,dict) and d.get('evidence_schema')=='technical-source-policy-v1']
    if not policies:return None
    from evidence_collectors.source_intake import controls
    descriptions=next(c for c in controls() if c['control_id']==cid)['pass_criteria'];outcomes=[[] for _ in descriptions]
    policy=policies[0][2];subjects=[];issues=[];ids=set()
    try:
        if len(policies)!=1 or policy['control_id']!=cid or policy['assessment_id']!=assessment_id:raise ValueError('Chính sách thiếu/trùng/sai control hoặc đợt')
        if any(not isinstance(policy[k],str) or not policy[k].strip() for k in ('version','system_id','period')):raise ValueError('Thiếu phiên bản/hệ thống/kỳ')
        at=instant(policy['measured_at'])
        if at>datetime.now(timezone.utc) or not instant(policy['effective_at'])<=at<instant(policy['expires_at']):raise ValueError('Hiệu lực/thời điểm chính sách không hợp lệ')
        loaded={};ids.add(policies[0][0]['evidence_id'])
        for role in ('assets','configuration_export','policy_document'):
            matches=[(s,w,d) for s,w,d in docs if w.get('original_sha256')==policy['sources'][role]]
            if not matches:raise ValueError('Chưa có tệp gốc '+role)
            loaded[role]=matches[0];ids.add(matches[0][0]['evidence_id'])
        for s,w,_ in docs:
            if s['evidence_id']!=policies[0][0]['evidence_id'] and w.get('original_sha256') not in policy['sources'].values():issues.append('Nguồn chưa liên kết: '+s['evidence_id']);ids.add(s['evidence_id'])
        exports=sequence(loaded['configuration_export'][2],'records');seen=set()
        if any(not isinstance(r,dict) for r in exports):raise ValueError('Export cần từng bản ghi đối tượng hợp lệ')
        for asset,location in table(loaded['assets'][1]):
            aid=str(asset.get('asset_id',''));values=[];reasons=[];details=[];refs=[reference(loaded['assets'][0],loaded['assets'][1],location),reference(policies[0][0],policies[0][1],{'json_pointer':''})]
            if not aid or aid in seen:issues.append('Thiếu/trùng mã tài sản');continue
            seen.add(aid)
            try:
                if asset['system_id']!=policy['system_id'] or asset['period']!=policy['period']:raise ValueError('Tài sản sai hệ thống/kỳ')
                matching=[(i,r) for i,r in enumerate(exports) if r.get('asset_id')==aid]
                if len(matching)!=1:raise ValueError('Thiếu/trùng export đúng tài sản')
                index,observed=matching[0]
                for target,export_key,field in [('A.8.32','git_history','change'),('A.8.25','github_actions','pipeline')]:
                    if cid==target and export_key in observed:
                        from evidence_collectors.development_exports import git_change,actions_pipeline
                        if field in observed:raise ValueError('Nguồn xuất và kết quả tổng hợp cùng tồn tại; cần rà mâu thuẫn')
                        observed={**observed,field:(git_change if field=='change' else actions_pipeline)(observed)}
                if cid=='A.8.28' and 'sarif' in observed:
                    from evidence_collectors.sarif_reader import read_sarif
                    if 'sast' in observed:
                        raise ValueError('Có cả SARIF và kết quả SAST tổng hợp; cần giải quyết nguồn mâu thuẫn')
                    observed={**observed,'sast':read_sarif(observed,aid)}
                refs.append({**reference(loaded['configuration_export'][0],loaded['configuration_export'][1],{'json_pointer':'/records/'+str(index)}),'observed_values':observed})
                refs.append(reference(loaded['policy_document'][0],loaded['policy_document'][1],{'reader_locations':[e['location'] for e in loaded['policy_document'][1].get('source_locations',{}).get('entries',[])][:32]}))
                if observed['system_id']!=policy['system_id'] or observed['period']!=policy['period'] or not instant(policy['effective_at'])<=instant(observed['observed_at'])<=at:raise ValueError('Export sai hệ thống/kỳ hoặc ngoài cửa sổ đo')
                if text(observed,'collection_status')!='completed':raise ValueError('Lần thu cấu hình lỗi/chưa hoàn tất; không suy thành vi phạm hoặc đạt')
                functions=checks(cid,observed,asset,policy,instant(observed['observed_at']),loaded['policy_document'][1].get('content',''))
                if len(functions)!=len(descriptions):raise ValueError('Bộ luật chưa phủ đúng số tiêu chí')
                for function in functions:
                    index_map=field_index(observed,loaded['configuration_export'][0]['evidence_id'],'/records/'+str(index));field_index(policy,policies[0][0]['evidence_id'],'',index_map)
                    trace={'index':index_map,'used':{},'document':(loaded['policy_document'][0]['evidence_id'],loaded['policy_document'][1].get('source_locations',{}).get('entries',[]))};token=_FIELD_TRACE.set(trace)
                    try:
                        met=function();values.append('Compliant' if met else 'Non-Compliant')
                        reasons.append(('Trường nguồn đáp ứng: ' if met else 'Trường nguồn không đáp ứng: ')+descriptions[len(values)-1]+'. Xem giá trị và chính sách ở các trường viện dẫn; chưa xác thực endpoint ngoài nguồn nộp.')
                    except (KeyError,ValueError,TypeError,OverflowError) as exc:values.append('Insufficient Evidence');reasons.append(str(exc))
                    finally:_FIELD_TRACE.reset(token)
                    fields=list(trace['used'].values());details.append(dict(criterion_index=len(values)-1,conclusion=values[-1],source_fields=fields[:128],omitted_field_references=max(0,len(fields)-128)))
            except (KeyError,ValueError,TypeError) as exc:values=['Insufficient Evidence']*len(descriptions);reasons=[str(exc)]
            for i,value in enumerate(values):outcomes[i].append(value)
            subjects.append(dict(subject_id=aid,conclusion=aggregate(values),reasons=reasons,evidence=refs,criterion_results=details,remediation='Xử lý đúng tài sản qua phê duyệt, thu export/biên nhận mới và người xác minh rà; không coi tool success là đã đạt.'))
        if any(r.get('asset_id') not in seen for r in exports):issues.append('Export có tài sản ngoài danh mục')
    except (KeyError,ValueError,TypeError) as exc:issues.append(str(exc))
    criteria=[criterion('technical_'+str(i+1),descriptions[i],aggregate(v),[]) for i,v in enumerate(outcomes)]
    result=report(cid,'technical-source-join-v1',subjects,issues,ids,criteria,policy.get('is_synthetic') is True)
    result['policy_reference']=reference(policies[0][0],policies[0][1],{'json_pointers':['/version','/system_id','/period','/effective_at','/expires_at','/measured_at','/sources']})
    if not issues:result['conclusion']=aggregate([c['conclusion'] for c in criteria])
    result['scope']='Đối chiếu các thuộc tính trong export/tài liệu gốc theo tài sản và chính sách; chưa chứng minh phép đo trực tiếp, quyền VM, chữ ký hoặc vận hành ngoài nguồn nộp.'
    return result
