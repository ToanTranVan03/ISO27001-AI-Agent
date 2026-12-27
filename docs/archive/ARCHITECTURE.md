# Kiến trúc

## Bản React/FastAPI hiện hành · 12/12/2026

Phần triển khai được bảo vệ là `backend/main.py`, `agent_core/graph_builder.py`
và `frontend-react/src`. Prototype typed trong `src/compliance_ai` là đường
riêng; mô tả luồng xác định bên dưới không phủ định ReAct của ứng dụng React.
Mục tiêu là hỗ trợ đánh giá có căn cứ và khắc phục có kiểm soát, không cấp chứng
nhận. Danh mục gốc26 mã/20họ; mở rộng56 mã/113 tiêu chí nghiên cứu;18 probe
Docker đại diện. Không gọi rubric nghiên cứu là toàn văn ISO được cấp phép.

```mermaid
flowchart LR
 UI[React] --> API[FastAPI xác thực tenant và vai trò]
 API --> G[LangGraph]
 G <--> Q[Ollama Qwen cục bộ]
 G --> R[Reader và bộ luật]
 API <--> DB[(PostgreSQL)]
 R --> E[Bản gốc và hash]
```

```mermaid
flowchart TD
 P[PLAN] --> D[REACT_DECIDE: Qwen chọn]
 D --> O[REACT_OBSERVE: công cụ đọc]
 O --> D
 D --> E[EVALUATE]
 E --> V[VERIFY]
 V -->|đủ căn cứ hoặc hết điều kiện| R[REPORT]
 V -->|thiếu nguồn| C[REACT_RECONSIDER]
 C -->|còn công cụ và ngân sách; tối đa một vòng| D
 C -->|không đủ điều kiện| R
 O -->|lượt bổ sung| EE[REACT_REEVALUATE]
 EE --> V
```

```mermaid
flowchart LR
 S[Nguồn trong đợt] --> H[Hash và chất lượng đọc]
 H --> T[Thu theo công cụ được cấp quyền]
 T --> E[Rubric hoặc model theo adapter]
 E --> V[VERIFY kiểm căn cứ và phạm vi]
 V --> B[Báo cáo và phát hiện]
```

```mermaid
flowchart LR
 F[Phát hiện] --> P[Kế hoạch đúng đích và nguồn]
 P --> A[Người có quyền duyệt]
 A --> X[Công cụ hoặc người thực hiện]
 X --> M[Đọc lại cùng đích]
 M --> R[Biên nhận trước và sau]
```

```mermaid
flowchart LR
 R[Biên nhận và nguồn mới] --> Q[Agent đề nghị REQUEST_REVIEW]
 Q --> H[Người xác minh khác người làm]
 H -->|còn thiếu| W[REWORK]
 W --> E[Bổ sung nguồn và đánh giá lại]
 E --> H
 H -->|đủ căn cứ theo hồ sơ| C[Kết luận xác minh được lưu]
```

```mermaid
flowchart LR
 E[Nộp nguồn] --> A[Đánh giá theo tiêu chí]
 A --> H[Người đánh giá thẩm định có viện dẫn]
 H --> D[Người phụ trách quyết định áp dụng]
 D --> S[Dòng SoA và bản xuất truy ngược]
```

Qwen chọn công cụ và nhận xét ngữ nghĩa; reader/bộ luật so dữ kiện, thời điểm,
phạm vi; VERIFY chặn căn cứ thiếu/sai. Model không tự ký, phê duyệt hoặc xác nhận
hành vi con người. Bỏ model vẫn còn quản lý hồ sơ và luật, nhưng mất lựa chọn
công cụ/nhận xét bằng model. Workflow đọc hết có thể đạt cùng kết quả; hiệu quả
ReAct phải đo, không suy từ tên thuật toán. [Thực nghiệm](../EXPERIMENT.md).

Đóng góp là kiểm soát vòng thu–đánh giá–khắc phục–đo lại, nguồn truy được và
ranh giới quyết định. Không tuyên bố vượt workflow tuyến tính khi số đo chưa
chứng minh. C06 và T02 là ca sai để bảo vệ cơ chế rà/VERIFY, không xóa khỏi báo cáo.

## Mô tả prototype và triển khai theo giai đoạn trước

FastAPI cung cấp giao diện HTTP tiếng Việt và OpenAPI. Cấu hình lấy từ môi trường hoặc tệp `.env` cục bộ. Kiểm tra `/health` xác nhận API phục vụ yêu cầu. Trạng thái sẵn sàng của kho dữ liệu được kiểm tra riêng.

PostgreSQL 16 cùng pgvector chạy trên địa chỉ loopback qua Docker Compose. API chạy độc lập bằng Uvicorn để tiện phát triển trên Windows. Tắt LAB và dùng SIMULATION cho các chức năng nghiệp vụ khi chúng được triển khai.

Tham khảo [pgvector](https://github.com/pgvector/pgvector) và [Alembic](https://alembic.sqlalchemy.org/en/latest/tutorial.html).

## Luồng hiện có

Đánh giá dùng LangGraph với bước thu quan sát, ba node people/hardware/software rồi tính điểm và lưu báo cáo. Kết quả có workflow_steps để truy lại đường xử lý. Đây là điều phối theo luồng xác định; chưa phải supervisor LLM tự chọn công cụ. API lập kế hoạch, Policy Gate, phê duyệt, thực thi và xác minh làm việc qua sổ hành động PostgreSQL tách khỏi kết luận tuân thủ.

Phỏng vấn có một lượt hỏi bổ sung. Mặc định chấm theo cụm từ; người thử nghiệm có thể chọn Ollama khi backend được cấu hình. Provider chỉ kết nối máy cục bộ, không theo redirect hoặc proxy; đầu ra theo schema và trích dẫn phải nằm trong câu trả lời. Model lỗi hoặc yêu cầu thẩm định không được suy ra đạt. Trích dẫn khớp văn bản chưa bảo đảm model diễn giải đúng, nên cần đánh giá chuyên gia.

Medium endpoint actions lưu snapshot và cần phê duyệt độc lập. Rollback do người duyệt yêu cầu, chỉ khôi phục khi revision, postcondition và policy vẫn khớp; đọc lại và ghi bằng chứng trước khi trả ROLLED_BACK. Luồng hiện chỉ thay đổi dữ liệu mô phỏng. Checkpoint worker, giám sát liên tục và adapter VM đầy đủ còn thiếu.
