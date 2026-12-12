"""Read inert evidence with original coordinates; never evaluate formulas or macros."""
from io import BytesIO, StringIO
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import csv
import json


def read_locations(filename: str, raw: bytes) -> dict:
    extension=Path(filename).suffix.lower();entries=[]
    def add(location,value):
        if value is None:return
        if len(entries)>=20000:raise ValueError('Nguồn vượt 20000 vị trí; chia nhỏ tệp.')
        entries.append(dict(location=location,value=value))
    if len(raw)>15*1024*1024:raise ValueError('Nguồn vượt 15MB.')
    if extension in ('.xlsx','.docx'):
        with ZipFile(BytesIO(raw)) as archive:
            if sum(x.file_size for x in archive.infolist())>40*1024*1024:raise ValueError('Tệp giải nén quá lớn.')
    if extension=='.xlsx':
        from openpyxl import load_workbook
        book=load_workbook(BytesIO(raw),read_only=True,data_only=False,keep_links=False)
        try:
            cells=0
            for sheet in book:
                for row in sheet:
                    for cell in row:
                        cells+=1
                        if cells>200000:raise ValueError('Nguồn vượt 200000 ô.')
                        if cell.value is not None:
                            add(dict(sheet=sheet.title,cell=cell.coordinate,row=cell.row,column=cell.column,
                                     formula_not_executed=cell.data_type=='f'),str(cell.value) if cell.data_type=='f' else cell.value)
        finally:book.close()
    elif extension in ('.csv','.tsv'):
        from evidence_collectors.table_mapping import normalize,FIELDS
        reader=csv.reader(StringIO(raw.decode('utf-8-sig')),delimiter='\t' if extension=='.tsv' else ',')
        rows=[]
        for row in reader:
            rows.append((reader.line_num,row))
        nonempty=[(number,row) for number,row in rows if any(v.strip() for v in row)]
        headers=[(number,row) for number,row in nonempty[:20] if sum(normalize(v) in FIELDS for v in row)>=2]
        header,width=(headers or nonempty or [(0,[])])[0]
        width=len(width)
        for number,row in rows:
            if not any(v.strip() for v in row):
                add(dict(line_end=number,column=1,blank_row=True),'');continue
            if number>=header and len(row)!=width:raise ValueError(f'Sai số cột tại dòng CSV kết thúc {number}.')
            for col,value in enumerate(row,1):add(dict(line_end=number,column=col),value)
    elif extension=='.json':
        def pairs(items):
            result={}
            for key,value in items:
                if key in result:raise ValueError('JSON có khóa trùng: '+key)
                result[key]=value
            return result
        doc=json.loads(raw.decode('utf-8-sig'),object_pairs_hook=pairs,
                       parse_constant=lambda x:(_ for _ in ()).throw(ValueError('JSON không hữu hạn: '+x)))
        def walk(value,path,depth=0):
            if depth>40:raise ValueError('JSON lồng quá sâu.')
            if isinstance(value,dict):
                for key,item in value.items():walk(item,path+'/'+key.replace('~','~0').replace('/','~1'),depth+1)
            elif isinstance(value,list):
                for index,item in enumerate(value):walk(item,path+'/'+str(index),depth+1)
            else:add(dict(json_pointer=path),value)
        walk(doc,'')
    elif extension=='.pdf':
        from pypdf import PdfReader
        doc=PdfReader(BytesIO(raw))
        if doc.is_encrypted:raise ValueError('PDF mã hóa chưa hỗ trợ.')
        for number,page in enumerate(doc.pages,1):add(dict(page=number),page.extract_text() or '')
    elif extension=='.docx':
        from docx import Document
        doc=Document(BytesIO(raw))
        for i,p in enumerate(doc.paragraphs,1):add(dict(paragraph=i),p.text)
        for t,table in enumerate(doc.tables,1):
            for r,row in enumerate(table.rows,1):
                for c,cell in enumerate(row.cells,1):add(dict(table=t,row=r,column=c),cell.text)
    else:
        for line,text in enumerate(raw.decode('utf-8-sig').splitlines(),1):add(dict(line=line),text)
    # Excel date objects are represented, never coerced into trusted measurement times.
    normalized=json.loads(json.dumps(entries,ensure_ascii=False,default=str))
    if len(json.dumps(normalized,ensure_ascii=False))>400000:raise ValueError('Bản tọa độ quá lớn; chia nhỏ nguồn.')
    return dict(reader_version='located-reader-v1',file=filename,original_sha256=sha256(raw).hexdigest(),
                authenticity_verified=False,entries=normalized)
