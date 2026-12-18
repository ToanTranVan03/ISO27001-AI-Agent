"""Render an already authorized job; no database reads or authority decisions here."""
from io import BytesIO
from html import escape
import json
from backend.remediation_document_export import excel_text,_unicode_font


def rows(report: dict) -> list[list]:
    detail=report.get('control_record_report') or {}
    return [[s['subject_id'],s['conclusion'],'; '.join(s.get('reasons',[])),
             json.dumps(s.get('evidence',[]),ensure_ascii=False),s.get('remediation','')]
            for s in detail.get('subjects',[])]


OBS_HEADERS = ('Tiêu chí', 'Kết luận', 'Nguồn', 'Đối tượng', 'Thời điểm đo',
               'Trường đối chiếu', 'Kết quả phép so', 'Mã ngoài tập tham chiếu', 'Cần làm rõ')


def observation_rows(detail: dict):
    """Use only observations frozen in this job, never the latest control state."""
    if 'source_bindings' not in detail:
        return
    bindings = {b['evidence_id']: b for b in detail['source_bindings'] if 'evidence_id' in b}
    for criterion in detail.get('criteria', []):
        if not isinstance(criterion, dict) or 'observations' not in criterion:
            continue
        for obs in criterion['observations'] or [{}]:
            eid = obs.get('evidence_id', '')
            binding = bindings.get(eid, {})
            yield (
                criterion.get('criterion_id', ''), criterion.get('conclusion', ''), eid,
                binding.get('target_id', ''), binding.get('observed_at', ''),
                ', '.join(obs.get('fields', [])),
                'Khớp' if obs.get('value') is True else 'Không khớp' if obs.get('value') is False else 'Chưa đo',
                ', '.join(map(str, obs.get('problematic_ids', []))),
                ' · '.join(criterion.get('missing_evidence', [])),
            )


def xlsx(report: dict) -> bytes:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment
    book=Workbook();main=book.active;main.title='Lượt đánh giá'
    for key in ('job_id','assessment_id','control_id','started_at','finished_at','conclusion','rationale'):
        main.append([key,excel_text(report.get(key))])
    detail=report.get('control_record_report') or {}
    main.append(['Phạm vi',excel_text(detail.get('scope','Không ghi phạm vi chi tiết'))]);main.append(['Mô phỏng',str(detail.get('synthetic','Không ghi nhận'))])
    main.append(['Vấn đề nguồn',excel_text('; '.join(detail.get('issues',[])))]);main.append(['Giới hạn trace','Một sự kiện tối đa32000 ký tự; bản JSON giữ đầy đủ.'])
    main.append(['Chính sách',excel_text(json.dumps(detail.get('policy_reference'),ensure_ascii=False))])
    sheet=book.create_sheet('Từng đối tượng');sheet.append(['Mã đối tượng','Kết luận','Lý do','Nguồn/vị trí/hash','Khắc phục'])
    for row in rows(report):sheet.append([excel_text(v) for v in row])
    criteria=book.create_sheet('Từng tiêu chí');criteria.append(['Mã đối tượng','Chỉ số tiêu chí','Mô tả','Kết luận','Lý do','Số trường không hiển thị'])
    fields=book.create_sheet('Trường viện dẫn');fields.append(['Mã đối tượng','Chỉ số tiêu chí','Mã nguồn','JSON pointer','Giá trị xem trước','SHA-256 giá trị JSON','Số ký tự','Vị trí reader'])
    for subject in detail.get('subjects',[]):
        for item in subject.get('criterion_results',[]):
            index=item['criterion_index'];descriptions=detail.get('criteria',[]);reasons=subject.get('reasons',[])
            criteria.append([excel_text(subject['subject_id']),index+1,excel_text(descriptions[index].get('description','') if index<len(descriptions) else ''),excel_text(item['conclusion']),excel_text(reasons[index] if index<len(reasons) else ''),item.get('omitted_field_references',0)])
            for field in item.get('source_fields',[]):fields.append([excel_text(subject['subject_id']),index+1,*[excel_text(field.get(k,'')) for k in ('evidence_id','json_pointer','value_preview','value_sha256','value_characters')],excel_text(json.dumps(field.get('reader_location'),ensure_ascii=False))])
    observations = None
    for row in observation_rows(detail):
        if observations is None:
            observations = book.create_sheet('Đối chiếu nguồn')
            observations.append(OBS_HEADERS)
        observations.append([excel_text(value) for value in row])
    trail=book.create_sheet('Trace')
    for event in report.get('audit_trail',[]):
        # JSON remains the full trace if a single event exceeds the spreadsheet cell limit.
        trail.append([excel_text(str(event)[:32000])])
    for page in book:
        for row in page:
            for cell in row:cell.alignment=Alignment(wrap_text=True,vertical='top')
        for col in page.columns:page.column_dimensions[col[0].column_letter].width=45
    out=BytesIO();book.save(out);return out.getvalue()


def pdf(report: dict) -> bytes:
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.pagesizes import A4
    font=_unicode_font();style=ParagraphStyle('body',fontName=font,fontSize=9,leading=13,splitLongWords=True)
    story=[]
    def add(value):story.append(Paragraph(escape(str(value)),style));story.append(Spacer(1,5))
    add('Báo cáo đánh giá hồ sơ · không phải chứng nhận ISO')
    for key in ('job_id','assessment_id','control_id','started_at','finished_at','conclusion','rationale'):add(f'{key}: {report.get(key)}')
    detail=report.get('control_record_report') or {};add(detail.get('scope','Không ghi phạm vi chi tiết'));add('Mô phỏng: '+str(detail.get('synthetic','Không ghi nhận')))
    add(json.dumps(detail.get('policy_reference'),ensure_ascii=False));add('; '.join(detail.get('issues',[])))
    for row in rows(report):
        for value in row:add(value)
    for subject in detail.get('subjects',[]):
        for item in subject.get('criterion_results',[]):
            add(subject['subject_id']+' · tiêu chí '+str(item['criterion_index']+1)+' · '+item['conclusion'])
            for field in item.get('source_fields',[]):add(json.dumps(field,ensure_ascii=False))
    for row in observation_rows(detail):
        add(' · '.join(f'{key}: {value}' for key,value in zip(OBS_HEADERS,row) if value))
    add('Trace công cụ và VERIFY; báo cáo đối tượng đã trình bày phía trên.')
    for event in report.get('audit_trail',[]):
        if not str(event).startswith('CONTROL CRITERIA REPORT '):add(event)
    out=BytesIO();SimpleDocTemplate(out,pagesize=A4).build(story);return out.getvalue()
