# HIVEFIVE · ISO27001-AI-Agent

**Tên đề tài** — Xây dựng hệ thống AI Agent đánh giá tuân thủ an toàn thông tin theo tiêu chuẩn ISO/IEC 27001:2022.

**Nhóm thực hiện** — Nhóm 11.

## Video demo

**4 phút 54 giây, có thuyết minh.** [Xem trên YouTube](https://youtu.be/jIyFGoDJbEg) · [Bản dự phòng trên Google Drive](https://drive.google.com/file/d/18v1c_B6pmHSr5DdQAtPMwNYQdbphmwf3/view?usp=sharing) · [Kịch bản 5 phút và hồ sơ bảo vệ](docs/CHOT_BAO_VE_A88_A819_A816.md#kịch-bản-5-phút)

Video trình bày cách Agent chọn công cụ, thu thêm bằng chứng và đề nghị khắc phục. Người xem có thể lần từ kết luận về báo cáo, nguồn và biên nhận trước–sau.

## Mục tiêu và phạm vi

Hệ thống hỗ trợ người đánh giá thu thập bằng chứng, kiểm tra tiêu chí, theo dõi khắc phục và lập bản tuyên bố áp dụng dự thảo (SoA). Phạm vi quản lý gồm **56 control**, chia thành 8 control về con người (A.6), 14 về vật lý (A.7) và 34 về công nghệ (A.8). Các lượt demo kiểm chứng những tiêu chí đại diện trên lab cô lập. [Ma trận 56 control](docs/MA_TRAN_56_CONTROL.md)

## Chức năng chính

- **Quản lý hồ sơ theo đợt đánh giá.** Theo dõi doanh nghiệp, tiêu chí và tài sản theo phạm vi từng đợt. Lưu nguồn gốc, phiên bản và SHA-256 của bằng chứng để truy lại khi thẩm định.
- **Thu và đánh giá bằng chứng bằng ReAct.** Trong LangGraph, Agent chọn công cụ đọc được backend cho phép. Với A.8.8, Agent có thể đọc thêm một lần sau VERIFY nếu kết quả vẫn thiếu bằng chứng, còn ngân sách và có công cụ phù hợp. Báo cáo hiển thị công cụ, thời điểm, mã nguồn và căn cứ kết luận.
- **Khắc phục có phê duyệt và đo lại.** Chuyên viên duyệt đầu việc, người thực hiện hoặc công cụ lab làm theo kế hoạch. Người xác minh khác người thực hiện sẽ đối chiếu bằng chứng sau thay đổi. Báo cáo trước–sau truy được về cùng hồ sơ.
- **Thẩm định và xuất SoA.** Người đánh giá ghi kết quả từng tiêu chí. Người phụ trách xác định tính áp dụng và kế hoạch xử lý. Hệ thống xuất bản SoA dự thảo 56 dòng theo trạng thái hồ sơ.

## Kiến trúc

```mermaid
flowchart LR
    UI["React / Vite"] --> API["FastAPI"]
    API --> G["LangGraph"]
    G <--> M["Ollama / Qwen2.5:7b"]
    G <--> E["Bộ thu bằng chứng lab"]
    API --> D[("PostgreSQL")]
```

Mã giao diện ở `frontend-react/`, API ở `backend/`, luồng Agent ở `agent_core/` và bộ thu ở `evidence_collectors/`. Kiểm thử nằm trong `tests/` và `frontend-react/tests/`.

## Kết quả kiểm chứng

| Minh chứng | Kết quả |
| --- | --- |
| A.8.8 · Thu bổ sung | Lượt mặc định dùng đủ **3/3 lần đọc trước VERIFY**. Lượt thử có hướng dẫn dừng sớm đọc thêm phiên bản gói Debian sau VERIFY và vẫn kết luận **Chưa đủ bằng chứng**. |
| A.8.8 · Khắc phục | Ứng dụng mẫu được cập nhật từ **1.0.0 lên 1.1.0** trên cùng đích Linux. Agent đề nghị chuyển xác minh. Người xác minh ghi **Cải thiện một phần**, đưa đầu việc về **REWORK** vì còn thiếu lịch sử quét định kỳ và hồ sơ vá hệ điều hành trên VM. |
| A.8.19 · Đối chiếu kỹ thuật | **3/3 tình huống khớp** khi kiểm một gói Debian trên cùng tài sản bằng `dpkg-query` và danh mục đã chốt. |
| A.8.16 · Kiểm tra kết luận | Rubric chặn hai lượt của cùng một ca khi mô hình kết luận trái dữ kiện. |

Bộ lịch sử có **214/216 lượt khớp đáp án thiết kế** trên 108 ca. Chấm độc lập A.8.8 có **0/2 tiêu chí có nhãn hợp lệ**, tỷ lệ khớp chuyên gia để trống. SoA của đợt chính vẫn ở trạng thái dự thảo. [Báo cáo, minh chứng và các đầu vào còn chờ](docs/CHOT_BAO_VE_A88_A819_A816.md)

## Chạy cục bộ

Chuẩn bị môi trường Python, Node.js, Docker Desktop và Ollama. CI của repo dùng Python 3.11 và Node.js 24. Trước khi chạy lần đầu, chuẩn bị `.venv` và cấu hình `.env` theo DB cục bộ. Dùng cấu hình `INITIAL_ADMIN_*` trong `.env` cho tài khoản khởi tạo. [Hướng dẫn chạy trên máy](CHAY_LOCAL.md)

Từ thư mục gốc của repo, chạy trong PowerShell.

```powershell
docker compose -f docker-compose.enterprise-lab.yml up -d postgres
docker compose -f docker-compose.a8.yml up -d
npm.cmd --prefix frontend-react ci
npm.cmd --prefix frontend-react run build
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Mở [ứng dụng](http://127.0.0.1:8000) hoặc [API Docs](http://127.0.0.1:8000/docs). Khi sửa giao diện, chạy `npm.cmd --prefix frontend-react run dev -- --host 127.0.0.1 --port 5173 --strictPort` ở terminal khác và mở [giao diện phát triển](http://127.0.0.1:5173).

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m pytest -q
npm.cmd --prefix frontend-react run lint
npm.cmd --prefix frontend-react run build
```

Các bài kiểm thử PostgreSQL chuyên biệt chạy với DB thử cô lập. [Lệnh chạy và kết quả nghiệm thu](docs/IMPLEMENTATION_STATUS.md#tích-hợp-chọn-lọc-react-ngày-05122026)

## Tài liệu

- [Hướng dẫn sử dụng](HUONG_DAN.md) · [Tư vấn và khắc phục](docs/TU_VAN_VA_KHAC_PHUC_ISO.md)
- [Thu hồ sơ, thẩm định và duyệt SoA](docs/THU_HO_SO_VA_THAM_DINH_56.md) · [Hồ sơ giao chấm độc lập A.8.8](docs/BAN_GIAO_CHAM_DOC_LAP_A88_1201.md)
- [Nhật ký các tuần](ke_hoach_nhat_ky_tuan/README.md) · [Nhật ký tuần 8](ke_hoach_nhat_ky_tuan/TUAN_08.md)
