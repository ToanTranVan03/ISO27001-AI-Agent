"""Blank Excel convenience copy of a hash-locked blind form; never receives expert labels."""
import argparse
import csv
from hashlib import sha256
import io
from pathlib import Path
from zipfile import ZipFile

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, Protection
from openpyxl.worksheet.datavalidation import DataValidation


def template(packet, expected_sha):
    packet = Path(packet)
    if sha256(packet.read_bytes()).hexdigest() != expected_sha:
        raise ValueError('ZIP không khớp SHA-256 đã khóa.')
    with ZipFile(packet) as archive:
        name = 'phieu-ac06.csv' if 'phieu-ac06.csv' in archive.namelist() else 'phieu-cham.csv'
        raw = archive.read(name).decode('utf-8-sig')
    rows = list(csv.reader(io.StringIO(raw)))
    if not rows or len(rows) not in (3, 28):
        raise ValueError('Không phải phiếu trống 27 ý AC06 hoặc hai tiêu chí A.8.8.')
    locked = 3 if name == 'phieu-ac06.csv' else 5
    if any(any(row[locked:]) for row in rows[1:]):
        raise ValueError('Chỉ chuyển phiếu trống; không cấp kết quả cho người chấm.')
    return rows, locked


def create(packet, expected_sha, output):
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    rows, locked = template(packet, expected_sha)
    book = Workbook()
    sheet = book.active
    sheet.title = 'Phieu'
    for row in rows:
        sheet.append(row)
    sheet.freeze_panes = 'D2'
    sheet.auto_filter.ref = sheet.dimensions
    for row in sheet:
        for cell in row:
            cell.number_format = '@'
            cell.data_type = 's'
            cell.alignment = Alignment(wrap_text=True, vertical='top')
            cell.protection = Protection(locked=cell.row == 1 or cell.column <= locked)
    for cell in sheet[1]:
        cell.font = Font(bold=True)
        sheet.column_dimensions[cell.column_letter].width = 25 if cell.column <= locked else 38
    sheet.protection.sheet = True  # Accidental-edit protection, not an access control.
    for field, choices in [('label', 'present,absent,unclear'),
                           ('conclusion', 'Compliant,Non-Compliant,Insufficient Evidence'),
                           ('seen_system_result', 'yes,no'), ('seen_agent_result', 'yes,no')]:
        if field in rows[0]:
            column = rows[0].index(field) + 1
            validation = DataValidation(type='list', formula1='"' + choices + '"', allow_blank=True)
            validation.showErrorMessage = True
            validation.error = 'Chọn giá trị theo rubric; không dùng nhãn gợi ý của hệ thống.'
            sheet.add_data_validation(validation)
            for row in range(2, len(rows) + 1):
                validation.add(sheet.cell(row, column))
    metadata = book.create_sheet('Thong_tin')
    metadata.append(['packet_sha256', expected_sha])
    metadata.append(['scope', 'Bản sao phiếu trống. Chỉ đọc đề/rubric trong ZIP đã khóa.'])
    metadata.append(['independence', 'Khai trung thực đã xem kết quả hệ thống/đáp án trước khi khóa phiếu hay chưa.'])
    metadata.append(['time', 'Ghi giờ thực tế ISO 8601 có +07:00; không ghi giờ ví dụ.'])
    book.save(output)
    return output


def export_csv(packet, expected_sha, workbook, output):
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    original, locked = template(packet, expected_sha)
    book = load_workbook(workbook, read_only=True, data_only=False)
    try:
        sheet = book['Phieu']
        if book['Thong_tin']['B1'].value != expected_sha:
            raise ValueError('Workbook thuộc gói khác.')
        rows = []
        for row in sheet:
            if any(cell.data_type == 'f' for cell in row):
                raise ValueError('Phiếu chứa công thức; cần văn bản thực.')
            rows.append(['' if cell.value is None else str(cell.value) for cell in row])
        if len(rows) != len(original) or rows[0] != original[0]:
            raise ValueError('Sai số dòng hoặc tên/thứ tự cột.')
        if any(len(row) != len(original[0]) or row[:locked] != expected[:locked]
               for row, expected in zip(rows[1:], original[1:])):
            raise ValueError('Mã dòng/gói/rubric đã đổi; giữ nguyên phiếu và kiểm lại.')
    finally:
        book.close()
    with output.open('x', encoding='utf-8-sig', newline='') as stream:
        csv.writer(stream).writerows(rows)
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['create', 'csv'])
    parser.add_argument('--packet', required=True)
    parser.add_argument('--expected-sha256', required=True)
    parser.add_argument('--workbook')
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    if args.command == 'csv' and not args.workbook:
        parser.error('csv cần --workbook')
    result = create(args.packet, args.expected_sha256, args.output) if args.command == 'create' else export_csv(
        args.packet, args.expected_sha256, args.workbook, args.output)
    print(result)
