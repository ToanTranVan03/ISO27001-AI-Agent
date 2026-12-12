"""Locked synthetic inventory/configuration exports, not live endpoint measurements."""
import argparse,json,random
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from docx import Document
from openpyxl import Workbook
from agent_core.technical_sources import CONTROLS
from evidence_collectors.synthetic_test_records import generate


def create(cid,aid,output,case='complete',seed=42):
    folder=Path(output);folder.mkdir(parents=True,exist_ok=False);rng=random.Random(seed)
    ids=[f'TRIAL-SYSTEM-{n}' for n in rng.sample(range(1000,9999),3)]
    at='2026-12-12T00:00:00+07:00';old='2026-12-11T00:00:00+07:00';start='2026-01-01T00:00:00+07:00';end='2027-01-01T00:00:00+07:00'
    assets=[dict(asset_id=a,system_id='ABC',period='2026-Q4',asset_kind='vm',dns_name=a.lower()+'.example.invalid') for a in ids]
    policy=dict(evidence_schema='technical-source-policy-v1',control_id=cid,assessment_id=aid,system_id='ABC',period='2026-Q4',version='TECH-1',
        is_synthetic=True,measured_at=at,effective_at=start,expires_at=end,sources={},maximum_lock_seconds=300,permitted_admins=['root','trialadmin'],
        maximum_review_age_days=30,approved_grants=[dict(subject='TRIAL-READER',resource='/srv/demo',action='read')],minimum_code_reviews=1,
        permitted_writers=['TRIAL-WRITER'],minimum_password_length=12,privileged_account_ids=['root','trialadmin'],required_metrics=['cpu','ram','disk'],maximum_metric_age_seconds=60,
        maximum_alert_threshold_percent=90,maximum_signature_age_days=7,required_scan_periods=['2026-W49','2026-W50'],approved_baseline={'port':443,'tls':'1.3'},
        maximum_retention_days=30,required_masked_fields=['email','phone'],mask_marker='***',minimum_ha_nodes=2,maximum_clock_offset_ms=100,
        permitted_suid_paths=['/usr/bin/passwd'],permitted_admin_tools=['/usr/bin/sudo'],permitted_ports=[443],required_blocked_domains=['blocked-a.invalid','blocked-b.invalid'],
        permitted_tls_protocols=['TLS1.2','TLS1.3'],prohibited_ciphers=['3DES','RC4'],required_architecture_components=['gateway','firewall'],permitted_readonly_grants=['SELECT'])
    phrases=dict(access_matrix_phrase='Ma trận quyền đọc của vai trò TRIAL-READER đối với /srv/demo',redundancy_architecture_phrase='Kiến trúc dự phòng gồm ít nhất hai nút độc lập',
        network_sla_clause='Nhà cung cấp mạng tuân theo SLA an toàn thông tin của hợp đồng thử',sdlc_phrase='Quy trình phát triển có bước rà soát và kiểm thử an toàn',
        security_requirements_phrase='Đặc tả yêu cầu bảo mật gồm xác thực, phân quyền và kiểm tra đầu vào',security_architecture_phrase='Kiến trúc an toàn gồm gateway và firewall',
        secure_coding_phrase='Quy chuẩn lập trình gồm kiểm tra đầu vào và kiểm soát truy cập',outsourcing_security_clause='Bên gia công bảo vệ thông tin và nộp mã nguồn để rà soát',
        change_management_phrase='Mọi thay đổi phải được duyệt trước khi áp dụng',test_data_policy_phrase='Chỉ dùng dữ liệu thử được tạo lại từ bộ sinh đã đăng ký',audit_plan_phrase='Kế hoạch audit thử được duyệt trước phép đọc có giới hạn')
    policy.update(phrases)
    policy['software_catalogs']=[dict(asset_id=a,version='CAT-1',effective_at=start,expires_at=end,packages=[dict(name='demo-inventory',version='1.1.0',architecture='all')]) for a in ids]
    records=[]
    for asset in assets:
        asset_id=asset['asset_id'];event='EVENT-'+asset_id
        test_content=dict(scope=asset_id,findings=[],tool='synthetic-report-fixture');test_hash=sha256(json.dumps(test_content,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        data={
         'A.8.1':dict(disk_encryption={'enabled':True},antivirus={'running':True},screen_lock_seconds=180),
         'A.8.2':dict(privileged_accounts=['root','trialadmin'],access_review=dict(reference='REVIEW-'+asset_id,reviewed_at=old,reviewed_accounts=['root','trialadmin'])),
         'A.8.3':dict(access_grants=policy['approved_grants']),
         'A.8.4':dict(branch_protection=dict(enabled=True,required_reviews=1,allow_force_push=False),repository_writers=['TRIAL-WRITER']),
         'A.8.5':dict(password_policy={'minimum_length':12},privileged_account_auth=[dict(account_id=a,mfa_enabled=True) for a in ['root','trialadmin']],ssh={'permit_root_login':'no'}),
         'A.8.6':dict(metric_samples=[dict(metric=m,value=40,sampled_at=at) for m in ['cpu','ram','disk']],capacity_alert_rules=[dict(metric=m,enabled=True,threshold_percent=80) for m in ['cpu','ram','disk']]),
         'A.8.7':dict(edr=dict(active=True,signatures_updated_at=old)),
         'A.8.8':dict(scan_history=[dict(asset_id=asset_id,period=p,report_reference='SCAN-'+p,finished_at=old,status='completed') for p in ['2026-W49','2026-W50']],
              os_patch=dict(vm_id=asset_id,approval_reference='TRIAL-APPROVAL-'+asset_id,patch_id='TRIAL-PATCH-1',before_at='2026-12-10T00:00:00+07:00',applied_at=old,after_at=at,before_version='1.0',target_version='1.1',measured_version='1.1',postcheck_passed=True,reported_status='success')),
         'A.8.9':dict(configuration_snapshot=policy['approved_baseline'],configuration_test=dict(asset_id=asset_id,event_id=event),configuration_alert=dict(asset_id=asset_id,event_id=event,received=True)),
         'A.8.10':dict(retention=dict(enabled=True,days=30),deletion_receipt=dict(object_ids=['OBJECT-old'],reported_status='success'),before_objects=['OBJECT-old','OBJECT-new'],after_objects=['OBJECT-new']),
         'A.8.11':dict(masking=dict(enabled=True,fields=['email','phone']),nonproduction_rows=[dict(email='***',phone='***')]),
         'A.8.12':dict(usb_control={'enabled':True},usb_copy_probe={'result':'denied'},mail_dlp=dict(enabled=True,rule_id='RULE-TEST-1'),mail_dlp_probe=dict(result='blocked',rule_id='RULE-TEST-1')),
         'A.8.14':dict(ha={'healthy_nodes':['NODE-A','NODE-B']}),
         'A.8.15':dict(logging_service={'running':True},emitted_event=dict(asset_id=asset_id,event_id=event,at=old,message='Harmless synthetic event '+event),received_event=dict(asset_id=asset_id,event_id=event,at=at,message='Harmless synthetic event '+event)),
         'A.8.16':dict(security_alert_rules=[dict(rule_id='RULE-1',enabled=True)],generated_alert_ids=[event],alert_triage=[dict(alert_id=event,status='triaged',reviewer='TRIAL-SOC')]),
         'A.8.17':dict(ntp=dict(active=True,synchronized=True,offset_ms=10)),
         'A.8.18':dict(suid_sgid_paths=['/usr/bin/passwd'],administrative_tools=['/usr/bin/sudo']),
         'A.8.19':dict(normal_user_install_probe={'result':'permission_denied'},installed_packages=[dict(name='demo-inventory',version='1.1.0',architecture='all')]),
         'A.8.20':dict(firewall={'active':True},listening_ports=[{'port':443}]),
         'A.8.21':dict(dns={'dnssec_validation':True},vpn={'require_mfa':True}),
         'A.8.22':dict(vlan_subnet_inventory=[dict(vlan_id=10,subnet='10.0.10.0/24'),dict(vlan_id=20,subnet='10.0.20.0/24')],prohibited_cross_vlan_probes=[dict(probe_reference='ISOLATED-RECEIPT-1',from_vlan=10,to_vlan=20,result='denied')]),
         'A.8.23':dict(web_filter=dict(active=True,blocked_domains=policy['required_blocked_domains'],probes=[dict(domain=d,result='blocked') for d in policy['required_blocked_domains']])),
         'A.8.24':dict(certificate=dict(server_name=asset['dns_name'],not_before=start,not_after=end),tls=dict(protocols=['TLS1.3'],ciphers=['TLS_AES_256_GCM_SHA384'])),
         'A.8.25':dict(pipeline=dict(security_scan_enabled=True,last_result='passed',run_reference='PIPELINE-'+asset_id)),
         'A.8.26':dict(security_requirements=dict(approval_status='approved',approval_reference='TRIAL-REQUIREMENTS-APPROVAL')),
         'A.8.27':dict(deployed_architecture_components=['gateway','firewall']),
         'A.8.28':dict(sast=dict(status='completed',issues=[])),
         'A.8.29':dict(security_test=dict(asset_id=asset_id,status='completed',authorization_reference='TRIAL-TEST-APPROVAL',finished_at=old,report_sha256=test_hash,content=test_content),security_acceptance=dict(report_sha256=test_hash,signed_at=at,decision='accepted',reviewer_reference='TRIAL-SECURITY-REVIEW')),
         'A.8.30':dict(supplier_delivery={'revision':'a'*40},supplier_code_review=dict(revision='a'*40,decision='accepted',reviewer_reference='TRIAL-CODE-REVIEW')),
         'A.8.31':dict(environment_inventory=[dict(environment=e,network_id='NET-'+e) for e in ['development','test','production']],developer_production_access_probe={'result':'denied'}),
         'A.8.32':dict(change=dict(approval_reference='TRIAL-CHANGE-1',approved_at=old,applied_at=at,approved_revision='a'*40,applied_revision='a'*40)),
         'A.8.33':dict(test_dataset=dict(generator_reference='hivefive-test-records-v1',seed=73,rows=generate(73,2))),
         'A.8.34':dict(auditor_database_grants=['SELECT'],audit=dict(authorization_reference='TRIAL-AUDIT-APPROVAL',approved_at=old,scan_started_at=at)),
        }[cid]
        records.append(dict(asset_id=asset_id,system_id='ABC',period='2026-Q4',observed_at=at,collection_status='completed',**data))
    bad={
      'A.8.1':('disk_encryption.enabled',False),'A.8.2':('privileged_accounts',['root','unapproved-user']),'A.8.3':('access_grants',[dict(subject='TRIAL-READER',resource='/srv/demo',action='write')]),
      'A.8.4':('branch_protection.allow_force_push',True),'A.8.5':('password_policy.minimum_length',8),'A.8.6':('capacity_alert_rules.0.enabled',False),
      'A.8.7':('edr.active',False),'A.8.8':('os_patch.measured_version','1.0'),'A.8.9':('configuration_snapshot',{'port':23,'tls':'1.0'}),
      'A.8.10':('after_objects',['OBJECT-old','OBJECT-new']),'A.8.11':('nonproduction_rows',[dict(email='synthetic-unmasked@example.invalid',phone='TEST-ONLY-NUMBER')]),
      'A.8.12':('usb_copy_probe.result','allowed'),'A.8.14':('ha.healthy_nodes',['NODE-A']),'A.8.15':('received_event.message','Different harmless synthetic event'),
      'A.8.16':('alert_triage.0.status','pending'),'A.8.17':('ntp.synchronized',False),'A.8.18':('suid_sgid_paths',['/tmp/unapproved-test-tool']),
      'A.8.19':('installed_packages.0.version','1.0.0'),'A.8.20':('listening_ports',[{'port':23}]),'A.8.21':('vpn.require_mfa',False),
      'A.8.22':('prohibited_cross_vlan_probes.0.result','allowed'),'A.8.23':('web_filter.probes.0.result','allowed'),
      'A.8.24':('certificate.not_after','2026-12-02T00:00:00+07:00'),'A.8.25':('pipeline.security_scan_enabled',False),
      'A.8.26':('security_requirements.approval_status','rejected'),'A.8.27':('deployed_architecture_components',['gateway']),
      'A.8.28':('sast.issues',[dict(severity='high',rule_id='SYNTHETIC-RULE')]),'A.8.29':('security_acceptance.decision','rejected'),
      'A.8.30':('supplier_code_review.decision','rejected'),'A.8.31':('developer_production_access_probe.result','allowed'),
      'A.8.32':('change.applied_revision','b'*40),'A.8.33':('test_dataset.rows.0.subject_id','NOT-FROM-REGISTERED-GENERATOR'),
      'A.8.34':('auditor_database_grants',['SELECT','UPDATE']),
    }
    if case=='bad':
        path,value=bad[cid];target=records[0];parts=path.split('.')
        for part in parts[:-1]:target=target[int(part)] if isinstance(target,list) else target[part]
        if isinstance(target,list):target[int(parts[-1])]=value
        else:target[parts[-1]]=value
    if case=='missing':records=records[1:]
    book=Workbook();sheet=book.active;sheet.title='Assets';sheet.append(list(assets[0]))
    for asset in assets:sheet.append(list(asset.values()))
    blob=BytesIO();book.save(blob);(folder/'assets.xlsx').write_bytes(blob.getvalue())
    (folder/'configuration-export.json').write_text(json.dumps(dict(export_version='research-export-1',is_synthetic=True,records=records),indent=2),encoding='utf-8')
    doc=Document();doc.add_paragraph('DỮ LIỆU MÔ PHỎNG · TECH-1')
    for phrase in phrases.values():doc.add_paragraph(phrase)
    architecture=doc.add_table(rows=1,cols=2);architecture.rows[0].cells[0].text='component';architecture.rows[0].cells[1].text='security_function'
    for component,function in [('gateway','authentication'),('firewall','traffic filtering')]:
        row=architecture.add_row();row.cells[0].text=component;row.cells[1].text=function
    doc.save(folder/'policy-document.docx')
    for role,file in [('assets','assets.xlsx'),('configuration_export','configuration-export.json'),('policy_document','policy-document.docx')]:policy['sources'][role]=sha256((folder/file).read_bytes()).hexdigest()
    (folder/'policy.json').write_text(json.dumps(policy,ensure_ascii=False,indent=2),encoding='utf-8');return policy


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--control',choices=CONTROLS,required=True);p.add_argument('--assessment',required=True);p.add_argument('--output',required=True);p.add_argument('--case',choices=['complete','bad','missing'],default='complete');p.add_argument('--seed',type=int,default=42);a=p.parse_args();create(a.control,a.assessment,a.output,a.case,a.seed)
