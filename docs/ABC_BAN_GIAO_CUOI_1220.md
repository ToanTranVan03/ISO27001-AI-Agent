# Chốt bộ nghiệm thu ABC sau `4f6a1ca`

## Kết luận

Bản `4f6a1ca842cdabc07d25cca8cb961d3c79789416` đã đồng bộ `main`/`origin/main`; [CI đúng SHA đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/50634911454). Lượt rà tiếp không chạy lại benchmark hoặc tạo doanh nghiệp mới. Có một lỗi viện dẫn SARIF được tái hiện và sửa riêng; giữ nguyên các artifact, nhãn và video lịch sử.

**56/56 là số control trong bộ mẫu có kết quả khớp nhãn thiết kế, không phải độ chính xác 100% trên doanh nghiệp thật.** Dữ liệu thuộc nhiều DB thử, không ghép thành một đợt vận hành. Nguồn được đọc chủ yếu là hồ sơ tổng hợp; hai phép khôi phục tệp Docker và cập nhật ứng dụng Linux được báo riêng.

## Kiểm định con số 56/56

| Chiều kiểm tra | Số control | Căn cứ |
| --- | ---: | --- |
| Có Qwen thật chọn công cụ | 56/56 | HTTP 200 `/api/chat`, đúng model `qwen2.5:7b`, control và khoảng thời gian của mã lượt trong JSON. |
| Reader/rule engine phân loại | 56/56 | Trace ghi `EVALUATE ... SOURCE JOIN; NO LLM CLASSIFICATION`. |
| Qwen là bộ phân loại cuối | 0/56 | Không có lượt phân loại LLM trong 56 báo cáo được chọn này. Không ngoại suy sang mọi luồng của hệ thống. |
| Chỉ kiểm cấu trúc tệp | 0/56 | Có đối chiếu nội dung theo người/tài sản/chính sách và kết quả từng đối tượng, không chỉ parse JSON. |
| Qua đường nộp/chạy/xuất JSON/reload Edge | 56/56 | Báo cáo tải về cùng `job_id`/kết luận với kết quả lưu; runner ghi ma trận sau reload. Không phải mọi nút × vai trò đều đã thử. |
| Cần thẩm định đúng thẩm quyền khi dùng thật | 56/56 | Độ thật/đầy đủ/phạm vi nguồn và quyết định SoA không được thay bằng nhãn máy. |

Các dòng trên **không loại trừ nhau**, không cộng thành tổng số control khác nhau. Phân bổ reader: 7 con người, 1 chứng từ đào tạo, 13 khảo sát vật lý, 1 quyền ra vào, 33 công nghệ, 1 sao lưu–khôi phục. A.6.3 đọc 150 người; các control khác dùng mẫu ghi rõ trong báo cáo.

Luồng phỏng vấn riêng đã lưu có nhận xét Qwen; con số 0/56 ở trên chỉ nói về phân loại cuối trong bộ mẫu ABC, không áp cho mọi chức năng AI của project.

## Lỗi và chức năng đã bổ sung

| Vấn đề | Cách xử lý và kiểm chứng |
| --- | --- |
| Thiếu chọn dữ liệu mô phỏng khi tạo khách hàng | Thêm lựa chọn có sẵn ở backend lên React; mặc định hồ sơ cũ không đổi. |
| Chỉ mục bỏ nhóm 0 nguồn | Trả đủ số lượng theo đợt/control, không cho chọn nhầm nhóm đã biết rỗng; giữ Qwen lựa chọn và ngân sách. |
| Loại nhầm tệp khôi phục cùng bytes nhưng khác tên | Khử trùng nguồn web theo tên/hash và ID; phát lại Docker/Edge đóng đúng hành động A.8.13 riêng. |
| Ghi nhầm lý do dừng | Phân biệt không còn công cụ phù hợp với hết ngân sách đọc; hồi quy riêng. |
| JSON Pointer vào cây SAST dẫn xuất | Sửa chỉ mục để trích export gốc; 133 hồi quy đạt, phát lại A.8.28 không đổi kết luận. |

Tổng cộng năm vấn đề sản phẩm được ghi nhận trong toàn đợt; chỉ vấn đề cuối phát hiện mới ở lượt tiếp tục này. Không cộng lỗi locator, dữ liệu gọi sai schema hoặc assertion của runner thành lỗi sản phẩm. Bổ sung runner ABC cô lập, xuất báo cáo tổng hợp, kiểm định log/hash và lời/phụ đề video; không mở thêm chức năng nghiệp vụ.

## Commit đã push của bộ ABC

| Commit | Nội dung | CI |
| --- | --- | --- |
| [d14ee51](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/d14ee51) | Phân loại dữ liệu mô phỏng trên React | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/50630307185) |
| [77bc7dc](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/77bc7dc) | Chỉ mục nhóm rỗng | [Lỗi test hợp đồng cũ, giữ lịch sử](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/50632560397) |
| [389a376](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/389a376) | Đồng bộ hợp đồng kiểm thử chỉ mục | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/50633264846) |
| [7034fc1](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/7034fc1) | Giữ tên/hash tệp khôi phục và lý do dừng | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/50633873346) |
| [4f6a1ca](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/4f6a1ca) | Runner và hồ sơ bàn giao ABC | [Đạt](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/50634911454) |
| [6416a4f](https://github.com/ToanTranVan03/ISO27001-AI-Agent/commit/6416a4f) | Sửa viện dẫn SARIF | [Đạt cả ba job](https://github.com/ToanTranVan03/ISO27001-AI-Agent/actions/runs/50636388857) |

## Số liệu dùng cho Word và PowerPoint

| Chỉ số | Giá trị | Phạm vi diễn giải |
| --- | ---: | --- |
| Khớp nhãn thiết kế | 56/56 | Chọn một báo cáo đại diện/control từ nhiều lượt đã lưu, giữ báo cáo đầu và các lần chạy khác. Không phải chuyên gia. |
| Phản hồi Qwen HTTP 200 | 124 | Trong khoảng thời gian đúng 56 mã lượt được chọn; gồm quyết định đọc, dừng và thử lại quyết định. |
| Lần gọi công cụ đọc | 120 | Số sự kiện `REACT OBSERVE`, khác số lần gọi LLM. |
| Control thực sự đọc sau VERIFY | 1/56 | A.8.13, mã lượt `54eb8dfa-0447-4bbc-a951-4f255b830121`; một lần đọc sau VERIFY. Không thay diễn giải cặp ReAct lịch sử A.8.8. |
| Thời gian UI trung bình / trung vị | 6,205 / 6,467 giây | Từ POST chạy tới sau xuất/chụp/reload; chưa tính nộp nguồn trước đó. Trộn các bản mã đã ghi nhận, chỉ mô tả, không đối chứng tốc độ hoặc thời gian người dùng. |
| Video | 468,20 giây | Clip ba đợt độc lập, không phải số đo diễn tập. |
| Chuyên gia AC06 / A.8.8 | 0/27 · 0/2 | Không tính phiếu thử, Codex hoặc model thứ hai thành chuyên gia thật. |
| Checklist | 11/15 PASS | Không đổi theo số control chạy hoặc số bài test. |

Không có mẫu số để tính độ đúng chuyên gia, lợi ích thời gian thủ công hoặc chi phí thực thi tiền tệ trong lượt này: ghi N/A. Không biến khớp nhãn thiết kế thành độ chính xác của doanh nghiệp thật.

### Khớp nhãn nhưng còn vấn đề về căn cứ

- **A.8.15 lần đầu:** nhãn Chưa đủ bằng chứng khớp thiết kế nhưng Agent chưa đọc nguồn; không chứng minh được lý do thiếu đúng tài sản. Sau sửa chỉ mục, báo cáo chỉ rõ một tài sản thiếu export và hai tài sản có dữ liệu. Giữ báo cáo đầu trong `work/iso_acceptance_48225ff89c37/abc-A.8.15-report.json`.
- **A.8.28 lịch sử:** kết luận Partially Compliant giữ đúng, nhưng ba đường dẫn `/records/*/sast/issues/0/severity` không tồn tại trong JSON gốc. Đã sửa chỉ mục dữ liệu dẫn xuất để dùng SARIF gốc và ghi trường dẫn xuất. Phát lại luật trên cùng bytes: kết luận không đổi, sáu trường JSON được kiểm hash/đường dẫn hợp lệ. Không tạo mã lượt Qwen hoặc sự kiện DB mới.
- Từ các báo cáo cũ, kiểm được **674 giá trị viện dẫn JSON hợp lệ**, phát hiện ba đường dẫn trên; 30 trường ngoài JSON không nằm trong phép kiểm này. Đó là kiểm truy vết, không phải chuyên gia xác nhận mọi lập luận/tiêu chí ISO.

### Rò rỉ đáp án

Không phát hiện đường truyền đáp án thiết kế vào Agent qua mã runner và các nguồn đã nộp: tệp đáp án là tệp kề thư mục nguồn; chỉ tải từng thư mục control; trường `expected` chỉ dùng để so sau khi nhận báo cáo. Công cụ ứng dụng đọc nguồn theo đợt/control, không đọc tệp đáp án ở `work/`.

Giới hạn: log Ollama lưu hash yêu cầu, model và phản hồi, **không lưu toàn văn prompt**. Vì vậy chưa thể chứng minh tuyệt đối từng yêu cầu không có rò rỉ chỉ bằng log; không gọi đây là thí nghiệm chấm mù chuyên gia hoặc kiểm định độc lập.

## Đối chiếu 15 phần nhiệm vụ gốc

| Phần | Mức hoàn thành | Đã có / còn giới hạn |
| --- | --- | --- |
| 1. Hiểu đề tài | Đã thực hiện | Đặc tả, AC, RQ, góp ý và giới hạn đã được đối chiếu; không thêm xác nhận chuyên gia. |
| 2. Môi trường | Đã thực hiện | DB/container thử tự dọn, Edge/Qwen thật; giữ 8001/8002 và dữ liệu vận hành. |
| 3. Hồ sơ ABC | Một phần | 150 người, tám phòng ban, 10 tài sản, ba tài khoản; chỉ một số nguồn bao phủ toàn bộ 150 người. |
| 4. Trải nghiệm đầu cuối | Một phần | Luồng chính và chu trình thử đi được; khai hàng loạt/một số sự kiện vai trò qua API, chưa toàn bộ thao tác tay. |
| 5. 56 control | Một phần | 56 đường đọc/đánh giá được chạy, không phải toàn bộ nội dung ISO hoặc mọi biến thể của mỗi control. |
| 6. Agent/ReAct | Một phần | Qwen chọn công cụ, luật đánh giá và VERIFY; không phải 56 lần Qwen tự suy luận phân loại hoặc chứng minh ReAct ưu việt. |
| 7. Khắc phục | Một phần | A.6.3/A.7.2 đóng thử; A.8.13 đóng ở lượt sửa riêng; A.8.8 giữ REWORK; A.6.5/A.8.28/A.8.32 còn NEEDS_INFORMATION. |
| 8. UI/UX | Một phần | Có reload, xuất, hai kích thước kiểm và trường phân loại mô phỏng; chưa mọi nút × vai trò/mọi kích thước. |
| 9. Sửa lỗi | Đã thực hiện | Bốn lỗi sản phẩm ở đợt trước và một lỗi viện dẫn SARIF mới; tách lỗi runner. |
| 10. Báo cáo | Một phần | JSON đủ 56, PDF/Excel cho các ca sâu và tổng hợp; chưa PDF/Excel riêng cho toàn bộ 56 control. |
| 11. Video | Một phần | MP4 7:48,20; đã kiểm hình đầu/giữa/cuối, thêm lời dự kiến/SRT. Không có trong clip đầy đủ phỏng vấn, OCR hoặc cập nhật Linux A.8.8; xem minh chứng riêng. |
| 12. Thống kê | Một phần | Có số mẫu/phương pháp/giới hạn, không dùng 56/56 làm độ đúng thực tế; chưa có nhãn chuyên gia hoặc thời gian thao tác người thật. |
| 13. Test/Git | Đã thực hiện | Tận dụng 2.082 Python, PostgreSQL 8/8, JavaScript 46/46 đúng bản trước; hồi quy mới và CI đúng SHA được ghi riêng. |
| 14. Bảo toàn | Đã thực hiện | Không phục hồi rác, không đổi zlib1g/DB vận hành, không VM, không đổi gói chấm hoặc AC. |
| 15. Bộ bàn giao | Đã thực hiện trong phạm vi công bố | HTML/Excel/PDF/JSON/ảnh/video/hướng dẫn và giới hạn; không gọi toàn bộ nghiệp vụ doanh nghiệp đã được nghiệm thu đủ. |

## Video và lời thuyết minh

Giữ nguyên `ABC-Nghiem-thu-CoNhan.mp4`; các đoạn 0:00–3:30, 3:30–5:00, 5:00–7:48,20 thuộc ba DB thử khác nhau. Đã rà 25 khung ảnh, mã ghi hình và luồng đăng nhập ngoài phần quay; không phát hiện mật khẩu/token hoặc dữ liệu nhân viên thật trong phạm vi đã rà. Đây không phải chứng nhận kiểm duyệt từng frame.

Đã phát trên Edge, seek ở giây 2/236/467, reload và kiểm hash không đổi; video 1280×720, đúng 468,20 giây. Có 39 đoạn phụ đề SRT/VTT và trang xem phụ đề, không mux hoặc ghi đè video gốc. Minh chứng: `work/ABC_Acceptance/07_Ket_qua_truoc_sau/video-playback-proof.json`.

Lời dự kiến ở [abc-video-narration-1220.json](abc-video-narration-1220.json) dùng mốc sự kiện và hình thật. Clip vẫn chứa A.8.13 trước sửa, được giải thích đúng trong lời. Không sửa clip để che kết quả chưa đạt. Chưa tạo giọng nói AI hoặc ghi thời lượng diễn tập của Toàn.

## Mở bộ bàn giao cuối

- `work/ABC_Acceptance/01_Bao_cao_tong_hop/ABC_Ban_giao_cuoi.html`.
- `work/ABC_Acceptance/06_Video_Demo/ABC-Nghiem-thu.vi.srt` và `Loi-thuyet-minh-ABC.md`.
- [Runner và giới hạn từng luồng](archive/verification/ABC_NGHIEM_THU_NGHIEP_VU_1220.md).

**Có thể đóng băng chức năng để chuẩn bị bảo vệ nguyên mẫu lab sau khi CI bản sửa đạt.** Không nên gọi đã hoàn tất kiểm toán 56 control hoặc triển khai sản xuất. Không cần chạy benchmark mới để chốt bộ ABC; còn chờ nguồn thật/thẩm quyền, chuyên gia AC06 0/27 và A.8.8 0/2, quyền nguồn ISO/ánh xạ AC03 và môi trường VM AC11. Checklist giữ **11/15 PASS**.
