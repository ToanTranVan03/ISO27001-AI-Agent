"""Synthetic physical inspection exports; no actual site inspection is implied."""
import argparse,csv,json,random
from io import BytesIO
from hashlib import sha256
from pathlib import Path
from docx import Document
from openpyxl import Workbook
from agent_core.physical_sources import CONTROLS


def create(cid,aid,output,case='complete',seed=42):
    folder=Path(output);folder.mkdir(parents=True,exist_ok=False);rng=random.Random(seed)
    identifiers=[f'ASSET-{n}' for n in rng.sample(range(1000,9999),3)]
    common=dict(site_id='SITE-A',period='2026-Q4')
    assets=[dict(asset_id=a,**common,zone_id='ZONE-'+str(i),physical_location='RACK-'+str(i),custodian_id='TRIAL-CUSTODIAN-'+str(i),media_serial='SERIAL-'+str(i)) for i,a in enumerate(identifiers)]
    policy=dict(evidence_schema='physical-inspection-policy-v1',control_id=cid,assessment_id=aid,**common,version='PHYS-1',is_synthetic=True,
        measured_at='2026-12-12T00:00:00+07:00',effective_at='2026-01-01T00:00:00+07:00',expires_at='2027-01-01T00:00:00+07:00',sources={},
        maximum_perimeter_gaps=0,minimum_retention_days=30,min_temperature=15,max_temperature=30,min_humidity=20,max_humidity=70,
        maximum_unattended_papers=0,maximum_lock_seconds=300,permitted_sanitization_methods=['cryptographic_erase'],
        off_hours_rule='Khóa cửa sau giờ làm việc',no_photography_rule='Không quay phim hoặc chụp ảnh trong vùng hạn chế',usb_use_rule='USB chỉ được sử dụng theo danh mục được cấp quyền')
    rows=[]
    for i,asset in enumerate(assets):
        row=dict(asset_id=asset['asset_id'],**common,inspection_id='INSPECTION-'+str(i),inspector_id='TRIAL-INSPECTOR',confirmation_reference='TRIAL-RECEIPT-'+str(i),inspected_at='2026-12-11T00:00:00+07:00')
        fields={
            'A.7.1':dict(door_lock='locked',perimeter_gaps=0),
            'A.7.3':dict(inspection_receipt='INSPECTION-'+str(i),off_hours_door='locked'),
            'A.7.4':dict(camera_status='recording',recording_from='2026-11-01T00:00:00+07:00',recording_to='2026-12-11T00:00:00+07:00'),
            'A.7.5':dict(fire_safety_receipt='FIRE-TEST-'+str(i),fire_test_result='pass',sensor_status='working',temperature_c=23,humidity_percent=45),
            'A.7.6':dict(visitor_log_ref='VISITOR-LOG-'+str(i),escort_id='TRIAL-ESCORT',escort_status='escorted'),
            'A.7.7':dict(unattended_sensitive_papers=0,screen_lock_seconds=180),
            'A.7.8':dict(physical_location=asset['physical_location'],rack_lock='locked'),
            'A.7.9':dict(handover_receipt='OFFSITE-'+str(i),custodian_id=asset['custodian_id'],disk_encryption='enabled'),
            'A.7.10':dict(media_serial=asset['media_serial'],media_owner='TRIAL-OWNER',usb_policy_version='PHYS-1'),
            'A.7.11':dict(ups_maintenance_receipt='UPS-'+str(i),ups_maintained_at='2026-12-01T00:00:00+07:00',cooling_inspection_receipt='COOLING-'+str(i),cooling_test_result='pass'),
            'A.7.12':dict(cable_route='protected_conduit',infrastructure_inspection_receipt='CABLE-'+str(i)),
            'A.7.13':dict(maintenance_contract_ref='CONTRACT-'+str(i),contract_effective_at='2026-01-01T00:00:00+07:00',contract_expires_at='2027-01-01T00:00:00+07:00',maintenance_receipt='MAINTENANCE-'+str(i),maintained_at='2026-12-01T00:00:00+07:00'),
            'A.7.14':dict(wipe_receipt='WIPE-'+str(i),wipe_method='cryptographic_erase',residual_test_result='none_found',destruction_receipt='DISPOSE-'+str(i),destruction_result='destroyed'),
        }[cid];row.update(fields);rows.append(row)
    bad={'A.7.1':('perimeter_gaps',2),'A.7.3':('off_hours_door','unlocked'),'A.7.4':('recording_from','2026-12-10T00:00:00+07:00'),
        'A.7.5':('sensor_status','failed'),'A.7.6':('escort_status','unescorted'),'A.7.7':('unattended_sensitive_papers',3),
        'A.7.8':('rack_lock','unlocked'),'A.7.9':('disk_encryption','disabled'),'A.7.10':('usb_policy_version','OLD'),
        'A.7.11':('cooling_test_result','fail'),'A.7.12':('cable_route','exposed'),'A.7.13':('contract_expires_at','2026-12-02T00:00:00+07:00'),
        'A.7.14':('residual_test_result','found')}
    if case=='bad':key,value=bad[cid];rows[0][key]=value
    if case=='missing':rows=rows[1:]
    book=Workbook();sheet=book.active;sheet.title='Assets';sheet.append(list(assets[0]))
    for asset in assets:sheet.append(list(asset.values()))
    blob=BytesIO();book.save(blob);(folder/'assets.xlsx').write_bytes(blob.getvalue())
    with (folder/'inspections.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    doc=Document();doc.add_paragraph('DỮ LIỆU MÔ PHỎNG · PHYS-1 · chính sách tại SITE-A')
    for key in ('off_hours_rule','no_photography_rule','usb_use_rule'):doc.add_paragraph(policy[key])
    for i in range(3):doc.add_paragraph('CONTRACT-'+str(i))
    diagram=doc.add_table(rows=1,cols=3)
    for cell,value in zip(diagram.rows[0].cells,['zone_id','boundary','entry_point']):cell.text=value
    for asset in assets:
        for cell,value in zip(diagram.add_row().cells,[asset['zone_id'],'BOUNDARY-'+asset['zone_id'],'DOOR-'+asset['zone_id']]):cell.text=value
    doc.save(folder/'policy-document.docx')
    for role,file in [('assets','assets.xlsx'),('inspections','inspections.csv'),('policy_document','policy-document.docx')]:policy['sources'][role]=sha256((folder/file).read_bytes()).hexdigest()
    (folder/'policy.json').write_text(json.dumps(policy,ensure_ascii=False,indent=2),encoding='utf-8');return policy


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--control',choices=CONTROLS,required=True);p.add_argument('--assessment',required=True);p.add_argument('--output',required=True);p.add_argument('--case',choices=['complete','bad','missing'],default='complete');p.add_argument('--seed',type=int,default=42);a=p.parse_args();create(a.control,a.assessment,a.output,a.case,a.seed)
