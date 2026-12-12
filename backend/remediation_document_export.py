"""Downloadable XLSX/PDF views of an already authorized corrective-action report."""
from io import BytesIO
from pathlib import Path
from html import escape
import hashlib
import json
import os
import re
import threading

DISCLAIMER='Báo cáo hỗ trợ đánh giá và khắc phục; không phải chứng nhận ISO. Hoàn tất công việc không tự chứng minh tuân thủ.'
_font_lock=threading.Lock()


def text(value):
    return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '\ufffd', str(value if value is not None else ''))


def excel_text(value):
    value=text(value)
    if len(value)>32767:raise ValueError('Nội dung vượt giới hạn 32767 ký tự/ô Excel; dùng JSON để giữ toàn bộ dữ liệu.')
    if value.lstrip('\ufeff \t\r\n').startswith(('=','+','-','@')):value="'"+value
    return value


def action_activity(document, action):
    last_events = {}
    for event in document.get('history', []):
        if event.get('action_id') == action['action_id']:
            last_events[event['command']] = event
    receipt = action.get('software_lab_receipt') or action.get('mfa_lab_receipt') or {}
    workflow_approval = receipt.get('workflow_approval') or {}
    approval = last_events.get('approve', {})
    submission = last_events.get('submit', {})
    execution = receipt.get('execution') or {}
    return {
        'approver': approval.get('actor') or action.get('approved_by') or workflow_approval.get('actor'),
        'approved_at': approval.get('at') or workflow_approval.get('at'),
        'submitted_by': submission.get('actor'),
        'submitted_at': submission.get('at'),
        'tool': execution.get('tool'),
        'tool_runner': (receipt.get('approval') or {}).get('operator_declared'),
        'execution': execution.get('status'),
        'measurement': receipt.get('status'),
        'measured_at': (receipt.get('after') or {}).get('observed_at'),
    }


def verification_sources(verification):
    if 'evidence_at_verification' not in verification:
        return 'Lượt cũ chưa lưu bản chụp nguồn'
    return '\n'.join(
        text(ref.get('evidence_id')) + ' | ' + text(ref.get('sha256_hash'))
        for ref in verification['evidence_at_verification']
    )


def xlsx_report(report):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment,Font,PatternFill
    from openpyxl.utils import get_column_letter
    workbook=Workbook();workbook.remove(workbook.active)
    def sheet(name,headers,rows):
        ws=workbook.create_sheet(name)
        ws.append([excel_text(h) for h in headers])
        for row in rows:ws.append([v if type(v) in (int,float,bool) else excel_text(v) for v in row])
        ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
        ws.sheet_view.showGridLines=False
        for cell in ws[1]:
            cell.fill=PatternFill('solid',fgColor='103547');cell.font=Font(name='Arial',bold=True,color='FFFFFF')
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.font=Font(name='Arial',size=10,color='17354A')
                cell.alignment=Alignment(vertical='top',wrap_text=True)
                if cell.row%2==0:cell.fill=PatternFill('solid',fgColor='EDF7F6')
        for col in range(1,len(headers)+1):
            maximum=max(len(text(ws.cell(r,col).value).split('\n')[0]) for r in range(1,ws.max_row+1))
            ws.column_dimensions[get_column_letter(col)].width=min(58,max(18,maximum+2))
        ws.row_dimensions[1].height=30
        ws.print_title_rows='1:1';ws.sheet_properties.pageSetUpPr.fitToPage=True
        ws.page_setup.orientation='landscape';ws.page_setup.paperSize=ws.PAPERSIZE_A4
        ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0
        ws.oddFooter.center.text='Page &P / &N'
        return ws
    summary=[['Assessment',report['assessment_id']],['Total actions',report['total_actions']],
        ['Overdue actions',report['overdue']],['Certification claim',False],['Notice',DISCLAIMER]]
    summary.extend(['State: '+str(k),v] for k,v in report.get('by_state',{}).items())
    dashboard=report.get('dashboard',{})
    if dashboard:
        summary.extend([['Workflow completion percent (not compliance)',dashboard.get('completion_percent')],['Applicability decisions pending',dashboard.get('decisions_pending')],['Estimated cost','Not provided']])
    for context in report.get('context',[]):
        for key in ('name','sector','isms_scope','locations','departments','assets_systems','obligations','risks','contact'):
            summary.append(['Company: '+key,context['document'].get(key,'')])
    sheet('Summary',['Field','Recorded value'],summary)
    findings=[];actions=[];tasks=[];verifications=[]
    agent_decisions = []

    def record_agent_decision(decision, stage, finding_id, control_id, job_id, evidence, action_id=None):
        if not decision:
            return
        source_id = decision.get('evidence_id')
        source_hash = next(
            (source.get('sha256_hash') for source in evidence if source_id and source.get('evidence_id') == source_id),
            None,
        )
        agent_decisions.append([
            finding_id, action_id, control_id, job_id, stage, decision.get('target'), decision.get('application'),
            decision.get('criterion'), decision.get('rubric'), decision.get('decision'), decision.get('reason'),
            decision.get('observed_version'), decision.get('required_version'), source_id, source_hash,
            decision.get('observed_sha256'),decision.get('execution'),
        ])

    for row in report['records']:
        doc=row['document'];fid=row.get('record_id',doc.get('finding_id',''))
        baseline=doc['baseline']
        capture=doc.get('a8_capture') or {}
        job_id = (doc.get('react_run') or {}).get('job_id')
        record_agent_decision(doc.get('agent_before'), 'Trước khắc phục', fid, doc['control_id'], job_id, baseline['evidence'])
        findings.append([fid,doc['control_id'],doc['description'],doc['location'],doc['root_cause'],doc.get('risk'),
            baseline['conclusion'],row.get('current_conclusion'),row.get('current_human_conclusion'),
            baseline['review_token'],row.get('current_review_token'),row.get('verification_stale',False),
            '\n'.join(text(e.get('evidence_id'))+' | '+text(e.get('sha256_hash')) for e in baseline['evidence']),
            '\n'.join(baseline.get('criteria',[])),
            baseline['criteria'][doc['criterion_index']] if doc.get('criterion_index') is not None else '',
            (baseline.get('human_review') or {}).get('rationale'),
            capture.get('run_id'),capture.get('report_sha256'),capture.get('asset_id'),capture.get('evidence_id'),
            job_id])
        for a in doc['actions']:
            aid=a['action_id']
            record_agent_decision(a.get('agent_after'), 'Sau thực hiện', fid, doc['control_id'], job_id, a['evidence'], aid)
            actions.append([fid,doc['control_id'],aid,a['title'],a['state'],a.get('department'),a.get('assignee'),
                a.get('due_date'),a.get('priority'),a['steps'],a['acceptance'],a.get('resources'),a.get('proposal_origin'),
                '\n'.join(text(e.get('evidence_id'))+' | '+text(e.get('sha256_hash')) for e in a['evidence']),', '.join(a.get('collaborator_ids',[])),a.get('objective'),a.get('possible_causes'),a.get('rationale'),a.get('target_location'),a.get('estimated_effort'),a.get('required_evidence'),a.get('recheck_method'),'\n'.join(a.get('clarification_questions',[]))])
            actions[-1].extend(action_activity(doc,a).values())
            for index,task in enumerate(a['tasks'],1):tasks.append([fid,aid,index,task['task_id'],task['title'],task['done'],task.get('assignee')])
            for v in a['verifications']:verifications.append([fid,aid,v.get('at'),v.get('reviewer_id'),v['outcome'],
                v['note'],v.get('review_token'),v.get('conclusion'),v.get('human_review_signature'),v.get('criterion'),verification_sources(v),', '.join(v.get('cited_evidence_ids') or [])])
    sheet('Findings',['Finding ID','Control','Finding','Location','Reported cause','Risk proposed','Initial result','Current machine','Current human','Baseline token','Current token','Verification stale','Initial evidence ID / hash','Criteria','Tiêu chí cần khắc phục','Căn cứ thẩm định ban đầu','Lượt A.8','Hash báo cáo A.8','Đối tượng bản thu A.8','Mã nguồn A.8','Mã lượt ReAct'],findings)
    sheet('Actions',['Finding ID','Control','Action ID','Action','Workflow state','Department','Assignee ID','Due date','Priority','Instructions','Acceptance evidence','Resources','Proposal origin','After evidence ID / hash','Collaborators','Objective','Possible causes - unconfirmed','Why','Where','Estimated effort - proposed','Required evidence','Recheck method','Clarification questions',
        'Người duyệt (ID)','Giờ duyệt','Người gửi (ID)','Giờ gửi','Công cụ thực thi','Người chạy công cụ (ID)',
        'Kết quả thực thi','Kết quả đo độc lập','Giờ đo'],actions)
    sheet('Tasks',['Finding ID','Action ID','Sequence','Task ID','Task','Done by executor','Assigned step owner'],tasks)
    lab_rows=[]
    for row in report['records']:
        for item in row['document']['actions']:
            receipt=item.get('mfa_lab_receipt')
            if receipt:
                lab_rows.append([item['action_id'],receipt['status'],json.dumps(receipt,ensure_ascii=False)])
    software_rows=[]
    for row in report['records']:
        for item in row['document']['actions']:
            receipt=item.get('software_lab_receipt')
            if receipt:
                software_rows.append([item['action_id'],receipt['status'],json.dumps(receipt,ensure_ascii=False)])
    if software_rows:
        sheet('Cập nhật lab',['Mã hành động','Kết quả kỹ thuật','Biên nhận trước–sau'],software_rows)
    if lab_rows:
        sheet('MFA lab',['Mã hành động','Kết quả kỹ thuật','Biên nhận trước–sau'],lab_rows)
    sheet('Verification',['Finding ID','Action ID','Time','Reviewer ID','Outcome','Rationale','Review token','Human conclusion','Review signature','Tiêu chí xác minh','Nguồn đính lúc xác minh (ID | SHA-256)','Mã nguồn viện dẫn khi xác minh đạt'],verifications)
    if dashboard:
        sheet('Control worklist',['Control','Name','Current machine result','Required work','Findings','Actions','Usable sources'],
            [[c['control_id'],c['name'],c['conclusion'],'; '.join(c['flags']),c['findings'],c['actions'],c['usable_sources']] for c in dashboard['worklist']])
    if 'governance' in report:
        sheet('Risk register',['ID','Title','Controls','Status','Inherent score (project 5x5)','Residual score','Treatment','Owner','Due date','Rationale'],
            [[r['record_id'],r['document']['title'],', '.join(r['document']['control_ids']),r['document']['status'],r['document'].get('inherent_score'),r['document'].get('residual_score'),r['document']['treatment_plan'],r['document']['owner_id'],r['document']['due_date'],r['document']['rationale']] for r in report['governance'] if r['kind']=='risk'])
        sheet('Requirements',['ID','Reference','Title','Source','Source version','Rights basis','Scope','Controls','Status'],
            [[r['record_id'],r['document']['reference'],r['document']['title'],r['document']['source_reference'],r['document']['source_version'],r['document']['rights_basis'],r['document']['applicability_scope'],', '.join(r['document']['control_ids']),r['document']['status']] for r in report['governance'] if r['kind']=='requirement'])
    if agent_decisions:
        sheet('Dấu vết Agent', [
            'Mã phát hiện', 'Mã đầu việc', 'Control', 'Mã lượt ReAct', 'Giai đoạn', 'Đích lab', 'Ứng dụng',
            'Tiêu chí', 'Rubric', 'Quyết định Agent', 'Căn cứ', 'Phiên bản quan sát', 'Phiên bản yêu cầu',
            'Mã nguồn', 'SHA-256 nguồn', 'SHA-256 gói quan sát', 'Kết quả thực thi của công cụ',
        ], agent_decisions)
    from backend.remediation_detail_helpers import collect_detail_rows
    detail_rows = [
        [
            item['group'],
            item['control_id'],
            item['finding_id'],
            item['criterion_id'],
            item['problematic_ids_text'],
            item['evidence_id'],
            item['file'],
            item['location_label'],
            item['preview'],
        ]
        for item in collect_detail_rows(report)
    ]
    if detail_rows:
        sheet(
            'Doi_tuong_&_Toa_do_nguon',
            [
                'Nhóm',
                'Control',
                'Mã phát hiện',
                'Tiêu chí',
                'Đối tượng vi phạm / thiếu (problematic_ids)',
                'Mã nguồn',
                'Tệp nguồn',
                'Tọa độ nguồn (source_locations)',
                'Trích đoạn dữ liệu',
            ],
            detail_rows,
        )
    stream=BytesIO();workbook.save(stream);return stream.getvalue()


def _unicode_font():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    configured=os.getenv('REMEDIATION_PDF_FONT')
    candidates=[configured] if configured else [r'C:\Windows\Fonts\arial.ttf',
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf']
    path=next((Path(p) for p in candidates if p and Path(p).is_file()),None)
    if path is None:raise ValueError('Thiếu font Unicode cho PDF. Cấu hình REMEDIATION_PDF_FONT tới Arial/DejaVuSans có tiếng Việt.')
    name='Remediation-'+hashlib.sha256(str(path.resolve()).encode()).hexdigest()[:12]
    with _font_lock:
        if name not in pdfmetrics.getRegisteredFontNames():
            font=TTFont(name,str(path))
            if any(ord(c) not in font.face.charToGlyph for c in 'Đđăâêôơưấếộựỹ'):
                raise ValueError('Font PDF đã cấu hình không có đủ ký tự tiếng Việt.')
            pdfmetrics.registerFont(font)
    return name


def pdf_report(report):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
    font=_unicode_font();stream=BytesIO()
    styles={
        'title':ParagraphStyle('title',fontName=font,fontSize=20,leading=26,textColor=colors.HexColor('#065F58'),spaceAfter=16),
        'heading':ParagraphStyle('heading',fontName=font,fontSize=13,leading=18,textColor=colors.HexColor('#103547'),spaceBefore=14,spaceAfter=7,keepWithNext=True),
        'body':ParagraphStyle('body',fontName=font,fontSize=10,leading=15,spaceAfter=7,splitLongWords=True),
        'small':ParagraphStyle('small',fontName=font,fontSize=8,leading=11,textColor=colors.HexColor('#526575'),spaceAfter=6,splitLongWords=True),
    }
    flow=[]
    def paragraph(value,style='body'):
        value=text(value)
        # Chunking also handles unexpectedly large legacy fields without a single oversized flowable.
        for start in range(0,max(1,len(value)),2500):
            flow.append(Paragraph(escape(value[start:start+2500]).replace('\n','<br/>'),styles[style]))
    paragraph('Báo cáo đánh giá và khắc phục','title');paragraph(DISCLAIMER,'small')
    paragraph('Đợt: '+text(report['assessment_id']),'small')
    paragraph(f"Hành động: {report['total_actions']} | Quá hạn cần rà: {report['overdue']}")
    for context in report.get('context',[]):
        doc=context['document'];paragraph(doc.get('name','Doanh nghiệp'),'heading')
        paragraph('Phạm vi ISMS: '+text(doc.get('isms_scope')))
    dashboard=report.get('dashboard')
    if dashboard:
        paragraph('Tổng quan cho lãnh đạo','heading')
        paragraph('Tiến độ hành động (không phải mức tuân thủ): '+text(dashboard['completion_percent'] if dashboard['completion_percent'] is not None else 'Chưa có mẫu để tính')+'%')
        paragraph('Chưa xác định tính áp dụng: '+text(dashboard['decisions_pending'])+' | Sắp đến hạn: '+text(dashboard['due_soon'])+' | Chi phí: chưa có dữ liệu số tiền.')
        paragraph('Kết luận máy theo control: '+text(dashboard['conclusions']))
        for item in dashboard['urgent']:paragraph('Ưu tiên cần người phụ trách rà: '+item['control_id']+' — '+item['description'])
        paragraph('Các control còn việc cần xử lý','heading')
        for item in dashboard['worklist']:
            if item['flags']:paragraph(item['control_id']+' | '+', '.join(item['flags']),'small')
    for record in report.get('governance',[]):
        item=record['document'];paragraph(('Rủi ro: ' if record['kind']=='risk' else 'Yêu cầu: ')+item['title'],'heading')
        paragraph('Trạng thái sổ: '+item['status']+' | Control: '+', '.join(item['control_ids']),'small')
        if record['kind']=='risk':
            paragraph('Điểm dự án 5×5 trước / còn lại: '+text(item.get('inherent_score'))+' / '+text(item.get('residual_score')))
            paragraph(item['treatment_plan']);paragraph('Căn cứ: '+item['rationale'])
        else:paragraph('Nguồn: '+item['source_reference']+' | Phiên bản: '+item['source_version'])
    for row in report['records']:
        doc=row['document'];baseline=doc['baseline']
        paragraph(doc['control_id']+' — '+doc['description'],'heading')
        paragraph('Mã phát hiện: '+text(row.get('record_id') or doc.get('finding_id')),'small')
        if react_run:=doc.get('react_run'):
            paragraph('Mã lượt ReAct: '+text(react_run['job_id'])+' | '+text(react_run['evidence_id']),'small')
        if decision:=doc.get('agent_before'):
            paragraph('Agent ban đầu: '+decision['reason']+' | '+decision['rubric']+' | '+text(decision['evidence_id']))
        if capture:=doc.get('a8_capture'):
            paragraph('Bản thu A.8: '+text(capture['run_id'])+' | '+text(capture['asset_id'])+' | '+text(capture['evidence_id']),'small')
            paragraph('Hash báo cáo A.8: '+text(capture['report_sha256']),'small')
        if doc.get('criterion_index') is not None:
            paragraph('Tiêu chí cần khắc phục: '+baseline['criteria'][doc['criterion_index']])
        paragraph('Vị trí: '+text(doc['location']))
        paragraph('Nguyên nhân cần xác nhận: '+text(doc['root_cause']))
        paragraph('Rủi ro đề nghị: '+text(doc.get('risk','unconfirmed')))
        paragraph('Trước khắc phục: '+text(baseline['conclusion'])+'\nMáy hiện tại: '+text(row.get('current_conclusion'))+
                    '\nThẩm định hiện hành: '+text(row.get('current_human_conclusion') or 'Chưa có'))
        initial_review=baseline.get('human_review')
        if initial_review:
            paragraph('Thẩm định ban đầu: '+text(initial_review['conclusion'])+' | '+text(initial_review['rationale']))
        baseline_text = text(baseline['review_token'])
        paragraph('Baseline: '+baseline_text,'small')
        from backend.remediation_detail_helpers import normalize_row_trace_details
        prob_ids, _, source_locs = normalize_row_trace_details(row)
        if prob_ids:
            paragraph('Đối tượng vi phạm / thiếu (problematic_ids): ' + ', '.join(prob_ids))
        for loc in source_locs[:15]:
            loc_parts = [loc['evidence_id'], loc['file'], loc['location_label']]
            if loc.get('preview'):
                loc_parts.append(loc['preview'])
            paragraph('Tọa độ nguồn: ' + ' | '.join(part for part in loc_parts if part), 'small')
        for criterion in baseline.get('criteria',[]):paragraph('Tiêu chí: '+text(criterion),'small')
        for evidence in baseline['evidence']:paragraph('Nguồn ban đầu: '+text(evidence.get('evidence_id'))+' | '+text(evidence.get('sha256_hash')),'small')
        if row.get('verification_stale'):paragraph('CẢNH BÁO: xác minh đã cũ, cần rà trên nguồn và thẩm định hiện hành.')
        for a in doc['actions']:
            paragraph(a['title']+' — '+a['state'],'heading')
            paragraph('Mã đầu việc: '+text(a['action_id']),'small')
            paragraph('Bộ phận: '+text(a.get('department'))+' | Người thực hiện: '+text(a.get('assignee') or 'Chưa giao')+
                ' | Hạn: '+text(a.get('due_date') or 'Chưa ghi')+' | Ưu tiên: '+text(a.get('priority')))
            activity=action_activity(doc,a)
            paragraph('Người duyệt: '+text(activity['approver'] or 'Chưa ghi nhận')+
                      (' | '+text(activity['approved_at']) if activity['approved_at'] else ''))
            if activity['submitted_by']:
                paragraph('Người gửi xác minh: '+text(activity['submitted_by'])+' | '+text(activity['submitted_at']))
            if activity['tool']:
                paragraph('Công cụ thực thi: '+text(activity['tool'])+' | '+text(activity['execution'])+
                          ' | Người chạy: '+text(activity['tool_runner']))
                paragraph('Đo độc lập sau thao tác: '+text(activity['measurement'])+' | '+text(activity['measured_at']))
            if a.get('collaborator_ids'):paragraph('Người phối hợp: '+', '.join(a['collaborator_ids']))
            if a.get('mfa_lab_receipt'):
                paragraph('Biên nhận MFA lab: '+json.dumps(a['mfa_lab_receipt'],ensure_ascii=False),'small')
            if a.get('software_lab_receipt'):
                paragraph('Biên nhận cập nhật lab: '+json.dumps(a['software_lab_receipt'],ensure_ascii=False),'small')
            if proposal:=a.get('agent_proposal'):
                paragraph('Đề xuất gốc của Agent: '+proposal['steps']+' | '+proposal['acceptance'])
            if decision:=a.get('agent_after'):
                paragraph('Agent sau đo lại: '+text(decision.get('decision'))+' | '+decision['reason']+' | '+text(decision.get('evidence_id')))
            paragraph(a['steps']);paragraph('Điều kiện nghiệm thu: '+a['acceptance'])
            paragraph('Nguồn lực: '+text(a.get('resources')))
            for key,label in [('objective','Mục tiêu'),('rationale','Vì sao'),('possible_causes','Nguyên nhân có thể, cần xác minh'),('target_location','Vị trí'),('estimated_effort','Ước lượng cần chuyên viên xem xét'),('required_evidence','Bằng chứng cần nộp'),('recheck_method','Cách kiểm tra lại')]:
                if a.get(key):paragraph(label+': '+a[key])
            for question in a.get('clarification_questions',[]):paragraph('Cần hỏi bổ sung: '+question)
            for index,t in enumerate(a['tasks'],1):paragraph(f"{index}. [{'x' if t['done'] else ' '}] "+t['title'])
            for e in a['evidence']:paragraph('Nguồn sau: '+text(e.get('evidence_id'))+' | '+text(e.get('sha256_hash')),'small')
            for v in a['verifications']:
                paragraph('Xác minh: '+text(v.get('at'))+' | '+text(v.get('reviewer_id'))+' | '+text(v['outcome']))
                paragraph(v['note']);paragraph('Token xác minh: '+text(v.get('review_token')),'small')
                refs = verification_sources(v)
                if refs:
                    paragraph('Nguồn đính lúc xác minh: '+refs,'small')
                if v.get('cited_evidence_ids'):
                    paragraph('Nguồn viện dẫn khi xác minh đạt: '+', '.join(v['cited_evidence_ids']),'small')
        flow.append(Spacer(1,8))
    extra_control_details = [
        entry for entry in report.get('control_details') or []
        if isinstance(entry, dict) and entry.get('control_id') not in {r['document'].get('control_id') for r in report.get('records', [])}
    ]
    if extra_control_details:
        paragraph('Chi tiết đối tượng vi phạm & Tọa độ nguồn theo control (A.6 / A.7 / A.8)', 'heading')
        for entry in extra_control_details:
            cid = text(entry.get('control_id'))
            paragraph(f"{text(entry.get('group'))} — {cid}", 'small')
            if entry.get('problematic_ids'):
                paragraph('Đối tượng vi phạm / thiếu (problematic_ids): ' + ', '.join(text(x) for x in entry['problematic_ids']))
            for loc in (entry.get('source_locations') or [])[:15]:
                loc_parts = [text(loc.get('evidence_id')), text(loc.get('file')), text(loc.get('location_label'))]
                paragraph('Tọa độ nguồn: ' + ' | '.join(p for p in loc_parts if p), 'small')
    def footer(canvas,document):
        canvas.saveState();canvas.setFont(font,8);canvas.setFillColor(colors.HexColor('#526575'))
        canvas.drawString(42,25,'Hỗ trợ đánh giá / khắc phục — không phải chứng nhận ISO')
        canvas.drawRightString(A4[0]-42,25,str(document.page));canvas.restoreState()
    SimpleDocTemplate(stream,pagesize=A4,rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=45,
        title='Báo cáo trước và sau khắc phục',author='ISO 27001 project').build(flow,onFirstPage=footer,onLaterPages=footer)
    return stream.getvalue()
