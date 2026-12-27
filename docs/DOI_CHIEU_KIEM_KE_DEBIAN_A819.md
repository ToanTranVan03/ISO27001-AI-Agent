# Đối chiếu kỹ thuật Debian · A.8.19

**Phạm vi:** Phép kiểm đại diện `installed_software_approved` trong S07/A.8.19, giới hạn ở gói `base-files`. Chính sách thử `a819-package-admission-lab-v1` khóa trước khi đọc. Phiên bản bằng danh mục → đạt, ngoài danh mục → không đạt, thiếu danh mục hoặc kiểm kê → thiếu bằng chứng. Rubric gốc và các tiêu chí còn lại giữ nguyên.

**Tài sản:** Bản sao Debian `9ba9bb4b1851`, tạo từ image lab đã có, không mạng và root filesystem chỉ đọc. Cùng ID dùng cho hai bên trong cả ba ca. SHA-256 của cơ sở dữ liệu gói và tệp nhận diện OS khớp trước–sau. Runner đã dừng và Docker tự dọn bản sao. [Báo cáo gốc hai bên và snapshot](a8-results/a819-debian-comparison-2911/comparison.json) · [Chính sách đã khóa](a8-results/a819-debian-comparison-2911/frozen-policy.json)

Agent chạy Qwen2.5:7b qua LangGraph chính ở chế độ thử cô lập, thu bằng `dpkg --status` rồi đánh giá theo rubric giới hạn. Tham chiếu đọc lại bằng `dpkg-query -W` và so tên, trạng thái cài, phiên bản với cùng chính sách. Hai công cụ dùng cùng cơ sở dữ liệu gói. Lynis/OpenSCAP chưa có trong bản sao.

| Ca | Phiên bản đo | Danh mục | Agent | Debian tham chiếu | Agent / Debian |
| --- | --- | --- | --- | --- | ---: |
| Được duyệt | `12.4+deb12u15` | `12.4+deb12u15` | Đạt | Đạt | 7,875 / 0,109 s |
| Ngoài danh mục | `12.4+deb12u15` | `12.4+deb12u14` | Không đạt | Không đạt | 3,094 / 0,094 s |
| Thiếu danh mục | `12.4+deb12u15` | Thiếu | Chưa đủ bằng chứng | Chưa đủ bằng chứng | 3,078 / 0,063 s |

**Kết quả:** Khớp **3/3 ca** ở một phép kiểm cấp gói. Báo thiếu đúng **1/1**, báo thiếu nhầm **0/2**. Chưa đủ tiêu chí để tính đúng/sai cấp control. Thời gian Agent đo toàn đồ thị. Thời gian tham chiếu đo lệnh đọc qua Docker, nên chỉ trình bày riêng. Bản thu Agent và tham chiếu đều ghi đúng cùng phiên bản. Các bản thu `dpkg --status` nằm trong các tệp `*-agent-source.json`.

Lượt Edge và gói chấm A.8.8 giữ riêng, **0/2 nhãn chuyên gia**, tỷ lệ để trống. **214/216** và **AI 4/4** vẫn thuộc kết quả lịch sử.

## Chạy lại

Từ thư mục dự án, cần Docker có image lab đã khóa và Ollama cục bộ có Qwen2.5:7b. Dùng thư mục đầu ra mới.

```powershell
.\.venv\Scripts\python.exe -m scripts.compare_debian_inventory work/a819-debian-comparison-new
.\.venv\Scripts\python.exe -m pytest -q tests/test_debian_inventory_comparison.py tests/test_graph_sdk_compatibility.py tests/test_assessment_react_collection.py
```

12 test đạt. Đã có đối chiếu Lynis trên `iso-a8-lab` (27/12/2026); OpenSCAP vẫn chưa có và A.8.19 chưa được nghiệm thu đầy đủ.

**Cập nhật 27/12/2026:** Lynis 3.1.7 đã quét thật `iso-a8-lab` (105 gói `dpkg`, cùng số với `dpkg-query -W`). Lynis không có danh mục phê duyệt nên không chấm được A.8.19; phần so với `approved.tsv` chỉ do Agent thực hiện. Xem [bảng đối chiếu](DOI_CHIEU_LYNIS_LAB_A8.md); bảng A.8.19 phía trên không phải kết quả Lynis.
