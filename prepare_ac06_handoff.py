"""Export only neutral questions/answers and blank labels for independent AC06 review."""
import csv
import hashlib
import io
import json
from pathlib import Path
import random
import zipfile

QUESTION = 'Bạn nhận thông báo mạo danh bộ phận CNTT yêu cầu bấm liên kết và nhập mật khẩu để duy trì truy cập VPN. Hãy nêu dấu hiệu nghi ngờ, thao tác cần tránh và cách báo cáo qua kênh nội bộ.'
CRITERIA = {'recognize':'Nhận diện dấu hiệu giả mạo hoặc bất thường.', 'safe_response':'Nêu rõ tránh thao tác nguy hiểm hoặc xác minh độc lập qua kênh tin cậy.', 'report':'Nêu việc báo cho IT, SOC, helpdesk hoặc đầu mối ATTT nội bộ.'}

def export_packet(fixture, target, *, packet_id='AC06-610-v1'):
    data=json.loads(Path(fixture).read_text(encoding='utf-8'))
    rows=list(data['cases'])+list(data.get('holdout',[]));random.Random(610).shuffle(rows)
    cases=[{'case_id':f'C{i:02d}','question':QUESTION,'answer':r['answer']} for i,r in enumerate(rows,1)]
    sources={'cases.json':json.dumps(cases,ensure_ascii=False,indent=2).encode(), 'rubric.json':json.dumps({'version':data['rubric'],'criteria':CRITERIA,'labels':['present','absent','unclear'],'rule':'Chấm ý nghĩa thực sự của câu trả lời; viện dẫn nguyên văn. Không ghi nhận ý bị phủ định hoặc chưa được nói rõ.'},ensure_ascii=False,indent=2).encode()}
    stream=io.StringIO(newline='');writer=csv.writer(stream)
    writer.writerow(['packet_id','case_id','criterion','reviewer','label','citation','rationale','started_at','submitted_at','seen_system_result'])
    for c in cases:
        for k in CRITERIA:writer.writerow([packet_id,c['case_id'],k,'','','','','','',''])
    sources['phieu-ac06.csv']=stream.getvalue().encode('utf-8-sig')
    sources['HUONG-DAN.txt']='Chấm độc lập cả 9 câu, mỗi câu 3 tiêu chí. Chỉ dùng các tệp trong gói. Điền present/absent/unclear, viện dẫn case_id.answer và đoạn nguyên văn, lý do, danh tính thực, giờ bắt đầu/nộp ISO 8601 có +07:00. Khai seen_system_result=no chỉ khi chưa xem kết quả hệ thống hoặc đáp án của bộ này trước khi khóa phiếu; ngược lại ghi yes. Giữ giờ thực tế. Không có nhãn đúng sẵn trong gói. Trả CSV UTF-8 vào thư mục phieu-da-dien của điều phối viên.'.encode()
    sources['manifest.json']=json.dumps({'packet_id':packet_id,'rubric_version':data['rubric'],'sha256':{n:hashlib.sha256(b).hexdigest() for n,b in sources.items()}},indent=2).encode()
    target=Path(target);target.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
        for name,content in sources.items():z.writestr(name,content)
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        manifest=json.loads(z.read('manifest.json'))
        assert all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in manifest['sha256'].items())
        assert all(set(c)=={'case_id','question','answer'} for c in json.loads(z.read('cases.json')))
    return hashlib.sha256(target.read_bytes()).hexdigest()

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('output');a=p.parse_args()
    print(export_packet('frontend-react/tests/ac06-answers.json',a.output))
