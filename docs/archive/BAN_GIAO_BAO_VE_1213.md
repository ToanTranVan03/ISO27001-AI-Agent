# Bàn giao demo sau tổng kiểm định · 13/12/2026

## Mở lại trên Windows · kiểm ngày 14/12

Tại thư mục gốc đã có biên nhận thử, chạy `powershell -NoProfile -File scripts/Start-Defense.ps1` rồi giữ cửa sổ đó mở. Mở [trang vào demo](../defense/live.html) → Mở bộ demo đã chuẩn bị tại máy → Báo cáo ReAct → Mở báo cáo lượt này. Đối chiếu mã trong JSON và mở phát hiện, lịch sử xác minh. Cổng 8001 hoạt động không chứng minh API thử 8002 đang chạy.

Lượt kiểm ngày 14/12 không có listener trên 8002. Mở lại đúng DB theo biên nhận, dừng riêng tiến trình demo rồi mở lại bằng lệnh trên. Edge tải JSON đúng lượt `9fbc6952`, đọc biên nhận 1.0.0 → 1.1.0 và “Cải thiện một phần” sau reload. Đây là đọc lại kết quả, không cần Ollama cho bước xem. Launcher kiểm bản build và cổng. Khi tạo lần đầu còn kiểm PostgreSQL, model và danh tính container. Không tự tạo lại nếu thiếu DB cũ. Không đưa thông tin truy cập hay dữ liệu trong work lên Git.

## Kết quả đã chạy và lỗi đã xử lý

[Biên bản máy đọc được, hash và nguồn quyết định](../a8-results/a88-defense-recovery-1213.json).
Lượt cuối `9fbc6952-3b73-4ce8-af19-9642268de393`: LangGraph **3,547 giây**,
**3 phản hồi Ollama HTTP200**, model `qwen2.5:7b`; ba lần chọn/đọc là
`read_inventory` (không có nguồn mới), `read_probe_receipts` (hai nguồn),
`live_package_versions` (một nguồn mới). Hết ngân sách đọc, rubric cho hai nhãn
Chưa đủ bằng chứng và VERIFY giữ nguyên; không có vòng sau VERIFY ở lượt này.
Hai trace lịch sử có/không đọc thêm giữ riêng ở [trang so sánh](../defense/a88-react-archive.html).

DB thử mới, nguồn đầu lịch sử **is_synthetic=true/CONTROL_RECORD_SYNTHETIC**;
phép đo ứng dụng mới mang nguồn SERVER_SOFTWARE_LAB. Đã đi qua Edge bằng ba
vai trò thử, chặn chạy trước duyệt, thực hiện/đo **1.0.0→1.1.0** trên cùng
binding Linux, REQUEST_REVIEW, gửi nguồn, xác minh partial→**REWORK**. PDF
**4 trang**, Excel **11 sheet**, JSON khớp mã phát hiện/trạng thái; Edge tải
JSON, reload và tải bản gốc khớp SHA trong DB, không có pageerror. UI vẫn
ghi “chưa xác nhận provider” nếu chỉ dựa báo cáo; log HTTP cùng lượt ở bộ
minh chứng xác nhận Qwen, không đổi nhãn UI chỉ vì có trace.

Nền `00d7213`; code sửa ở `53a83bc`, phần nguồn thử/mở lại ở `1e50296`.
Lượt trên chạy tại HEAD53a83bc có diff nguồn thử, hash mã thực chạy giữ trong
biên bản; sau đó mở lại bằng mã đã lưu1e50296 ở cổng8002. Không gán mọi phép
đo lịch sử cho SHA bàn giao. Log các lần lỗi/thử đồng bộ locator được giữ
trong `work/defense-recovery-20261213/`, không xóa hoặc lấy trung bình để che lỗi.

| Phát hiện | Xử lý và giới hạn |
| --- | --- |
| P0 link57631 chết | Tìm đúng DB thử cũ còn dữ liệu; mở lại chỉ đọc, tạo lượt mới và launcher8002; không phục hồi DB chính. |
| Nguồn ứng dụng chưa được đọc đã mất công cụ | Giữ công cụ hồ sơ chưa đọc trước khi chuyển sang Docker; ngân sách3 không đổi; có regression. |
| Runner phụ thuộc tệp/row riêng trongwork | Dùng bản nguồn nhúng có manifest/hash trong repo; giữ nhãn mô phỏng và chỉ cho luồng thử nhận theo origin được phép. |
| Chuẩn bị thất bại khóa lần tạo kế tiếp | Mỗi lần tạo có thư mục thử riêng; chỉ công bố con trỏ hiện hành sau khi nghiệm thu đạt. Không ghi đè log. |
| P1 diễn giải học thuật | Ghi riêng graph chính/prototype, luật/AI, RAG băm, held-out/hồi quy và đóng góp; không tuyên bố hơn tuyến tính. |
| P0 điều kiện VM; P1 kiểm định độc lập | Chưa giải quyết bằng demo này: WindowsPort thật/VM phê duyệt, chuyên gia và quyền ISO còn thiếu. Không nâng AC. |

Kiểm mới: **1.976 Python đạt, 8 PGskip mặc định; PostgreSQL riêng8/8**;
**44/44 JavaScript**, lint/build/Ruff/mypy đạt; manifest6 trang và bộ QA
53 nhóm/56 control/125 route kiểm toàn vẹn đạt (không phải chạy lại toàn bộ
QA lịch sử). Bổ sung hồi quy10/10 cho bộ khởi động/nguồn. Đây là nghiệm thu
nguyên mẫu lab, chưa đủ tuyên bố toàn bộ đặc tả/ISO hoặc sản phẩm production.

## Khởi động và phân biệt dữ liệu

Chạy từ gốc repo sau khi cài Python/node theo README, build frontend, bật
PostgreSQL cục bộ, Docker Desktop và Ollama có `qwen2.5:7b`. Không cần Internet
cho phép đánh giá sau khi đã có dependency, image và model. `.env` chỉ chứa DSN
cục bộ, không đưa lên Git. Có thể kiểm trước bằng `scripts/check_local_services.py`.

Bản live A.8.8 này còn cần image **`iso-a8-live-lab:v2`** và container đã
allowlist **`iso-a8-lab`**, ID bắt đầu **`08b11382ce92`**, đúng image digest
trong `evidence_collectors/a88_live_reads.py`, đang chạy. Kiểm chỉ đọc:
`docker inspect iso-a8-lab --format '{{.Id}} {{.Image}} {{.State.Running}}'`.
Runner không tự thay allowlist hoặc tạo container mang danh tính cũ. Vì vậy
không khẳng định clone sang máy khác sẽ chạy ngay bộ live này; cần chuẩn bị
lab được phép tương ứng. Demo tổng hợp cài sạch trong README là đường riêng,
còn các trang ngoại tuyến vẫn mở được khi chưa có lab.

```powershell
# Lần đầu: tạo DB thử mới, mở Edge, gọi Qwen thật, cập nhật ứng dụng mẫu có duyệt thử.
powershell -NoProfile -File scripts/Start-Defense.ps1 -Create
# Lần sau, khi API demo đã tắt: mở lại đúng DB từ biên nhận, không seed/gọi Qwen lại.
powershell -NoProfile -File scripts/Start-Defense.ps1
# Chỉ xem thông tin đăng nhập lab tại máy, không chụp/gửi hoặc đưa lên Git.
powershell -NoProfile -File scripts/Start-Defense.ps1 -ShowAccess
```

Trang có mã lượt và đường bấm thật nằm ở `work/defense-current/index.html`;
ứng dụng demo dùng cổng **8002**, ứng dụng hồ sơ vận hành **8001** giữ riêng.
Nếu 8002 có dịch vụ khác, dừng chuẩn bị và báo lỗi; không tự tắt tiến trình đó.
Lệnh `-Create` không ghi đè biên nhận cũ. Bộ demo dùng chính `backend.main:app`,
LangGraph/React của repo và DB tên `iso_acceptance_*`, không phải giao diện giả.
Các mật khẩu lab ngẫu nhiên được bảo vệ DPAPI theo tài khoản Windows tạo bộ demo.

Lượt lịch sử `17260523…` không nằm trong DB cấu hình vận hành. Biên nhận cũ chỉ
đến DB thử `iso_acceptance_602f085ec06d`, vẫn còn hồ sơ REWORK; cổng 57631 là
server thử đã dừng. Không chép ID/hồ sơ đó vào DB chính. Bản lưu
[PDF](../a8-results/a88-react-remediation-verified-1130.pdf),
[Excel](../a8-results/a88-react-remediation-verified-1130.xlsx) và trace lịch sử giữ nguyên.

## Vai trò và thứ tự thao tác

1. `release_admin`: chọn đợt A.8.8 lab, xem hai nguồn đầu (kiểm kê lịch sử với
   cảnh báo mô phỏng và phép đọc ứng dụng mới). Agent chọn công cụ, đọc nguồn,
   dùng rubric và VERIFY; tải JSON cùng mã lượt. Mở từng sự kiện/nguồn, không
   suy “có trace” thành “đã gọi Ollama”: đối chiếu thêm `a88-ollama.jsonl`.
2. Trên đúng phát hiện, vai trò tư vấn duyệt/giao cập nhật ứng dụng mẫu. Khi
   chưa duyệt, API chặn thực thi. Công cụ cố định cập nhật đúng ứng dụng Linux,
   độc lập đọc lại phiên bản/hash và lưu nguồn sau.
3. `a88_operator`: bắt đầu, hoàn thành các việc có chứng cứ, gắn nguồn sau,
   gửi xác minh. Không được tự xác minh.
4. `a88_verifier`: đọc biên nhận/cùng đích và phần thiếu của toàn control;
   trong phép thử lưu “Cải thiện một phần”, hành động REWORK. Đây là vai trò
   thử tự động, không phải quyết định của Tú hoặc nhãn chuyên gia độc lập.
5. Tải báo cáo JSON/PDF/Excel; reload và so mã hồ sơ, nguồn, lịch sử và trạng thái.

Ba kết quả phải phân biệt: phiên bản ứng dụng **1.0.0 chưa đạt ngưỡng lab**;
**1.1.0 đạt ngưỡng phiên bản ứng dụng**; hai tiêu chí quét định kỳ/vá OS vẫn
**Chưa đủ bằng chứng**. Không gọi cả A.8.8 Đạt sau nâng một ứng dụng.
Nguồn đầu lịch sử không bị đổi thời gian thành phép đo mới.

## Kịch bản 5 phút (dự kiến, chưa phải thời lượng của Toàn)

| Mốc | Bấm ở đâu | Nói và chỉ bằng chứng |
| --- | --- | --- |
| 0:00–1:20 | Trang hiện hành → báo cáo ReAct → Các bước thu bằng chứng | Qwen chọn trong registry công cụ; từng sự kiện có thời điểm, nguồn và ngân sách. Rubric/VERIFY quyết định nhãn. |
| 1:20–2:50 | Mở phát hiện → biên nhận cập nhật → lịch sử | Chỉ cùng binding Linux, 1.0.0→1.1.0, hash trước/sau; tư vấn duyệt, công cụ chạy, người thực hiện nộp, vai trò xác minh quyết định. |
| 2:50–3:30 | Hai trace lịch sử cùng SHA, từ trang ngoại tuyến | Lượt mặc định hết ngân sách; lượt có hướng dẫn dừng sớm còn ngân sách và đọc thêm sau VERIFY. Không nói đó là mặc định mọi lượt. |
| 3:30–4:20 | T01/T02 và C06 | Hết hiệu lực làm VERIFY đổi kết luận; C06 trích đúng chữ nhưng sai nghĩa. Điểm khớp đáp án lab khác nhãn chuyên gia. |
| 4:20–5:00 | Lịch sử xác minh REWORK → phần còn thiếu | Ứng dụng đã đạt ngưỡng thử, chưa có lịch sử quét đúng phạm vi và hồ sơ vá VM. Checklist giữ 11/15. |

## Kịch bản 10 phút (dự kiến)

Dành 0–2 phút chọn doanh nghiệp/control và đọc nguồn đầu; 2–4 phút mở trace và
JSON; 4–7 phút lần theo duyệt–giao–biên nhận–đo lại–xác minh; 7–9 phút so
T01/T02, C06, GNU Find; 9–10 phút xuất báo cáo và nêu giới hạn. Chỉ tái chạy
thao tác khắc phục trong DB thử mới; hồ sơ đã chạy xong dùng chế độ xem lịch sử.
Không bấm giờ hoặc điền thời lượng diễn tập của Toàn trong đợt này.

## Dự phòng

| Sự cố | Xử lý an toàn |
| --- | --- |
| Ollama tắt/timeout | Không chuyển mock rồi gọi là kết quả thật. Giữ log/lượt lỗi; mở trace/Qwen đã lưu và video. |
| Docker tắt/không có image | Không nâng gói host hoặc seed kết quả thành công. Mở biên nhận Linux đã kiểm; bật lại Docker trước một DB thử mới. |
| API/DB thử tắt | Chạy launcher không `-Create` để mở lại đúng biên nhận; nếu DB không còn thì dùng bản ngoại tuyến hoặc tạo DB thử mới có nguồn gốc mới. |
| Cổng bận | Giữ dịch vụ đang chạy; xác định đúng API trước khi mở lại, không kill hàng loạt. |
| Mất mạng | [Trang ngoại tuyến](../defense/start.html), PDF/Excel trong repo; model/image phải có sẵn. Video YouTube/Drive cần mạng. |

## Phạm vi học thuật phải trình bày đúng

- LangGraph chính ở `agent_core/graph_builder.py`, `react_collection.py`;
  `src/compliance_ai/` là prototype/CLI độc lập, không gộp kết quả hai luồng.
- Qwen chọn công cụ và đề xuất; reader, rubric, VERIFY, cổng quyền/duyệt là
  luật xác định. 56 profile hồ sơ, 113 tiêu chí native/catalog và 112 kiểm tra
  cấu trúc có phạm vi khác nhau, không phải 56 probe đạt mọi nội dung ISO.
- `src/compliance_ai/rag.py` dùng embedding băm từ vựng; chưa chứng minh truy
  hồi ngữ nghĩa hoặc có toàn văn ISO được cấp phép. OCR đã có trong luồng nhập
  nguồn; lời ghi chưa có OCR trong tài liệu cũ là lịch sử.
- Bộ 120 ca là hồi quy, bộ 36 ca là held-out đã khóa. Không diễn giải sửa
  VERIFY trên cùng đầu ra Qwen thành Qwen tự tốt lên; model thứ hai không phải
  chuyên gia thật. Zlib1g đã CLOSED riêng, không đóng A.8.8 REWORK.
- Đóng góp được kiểm chứng là tích hợp thu nguồn có truy vết, xác minh bằng
  rubric và khắc phục có duyệt/đo độc lập. Chưa chứng minh ReAct hơn tuyến tính:
  giữ cả kết quả lỗi ban đầu và kết quả sau guard trong [báo cáo](../EXPERIMENT.md).

### Cơ sở nghiên cứu và giới hạn so sánh

[ReAct, Yao và cộng sự, ICLR 2023](https://arxiv.org/abs/2210.03629v3)
nghiên cứu tương tác xen kẽ suy luận và hành động. Đề tài vận dụng cách tổ chức
đó trong bài toán tuân thủ, không nhận là thuật toán ReAct mới hoặc suy kết quả
trên benchmark của bài báo thành hiệu quả của hệ thống này.
[RAG, Lewis và cộng sự, NeurIPS 2020](https://arxiv.org/abs/2005.11401v4)
kết hợp mô hình sinh và truy hồi dense; bản băm từ vựng ở đây có giới hạn khác,
không đồng nhất với retriever neural của nghiên cứu. Tra nguồn ngày13/12/2026.
RQ cần trả bằng artifact: có truy được công cụ/nguồn không; phép đo sau có
độc lập với lời báo thành công không; guard bắt được sai/thiếu gì. Kết quả
hiện có trả lời trong phạm vi lab, chưa thay thử nghiệm doanh nghiệp thật.

AC06 0/27 chuyên gia, AC13/A.8.8 0/2; AC03 thiếu nguồn/quyền và bản rà; AC11
còn WindowsPort thật, VM/snapshot/quyền/phê duyệt. Không đóng các mục bằng demo.
