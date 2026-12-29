# Truy vết 20 ca M4 chưa khớp · Seed 91211

Lượt `5fece2fd-98de-4904-a78a-477c3fb8a09d` dùng Qwen2.5:7b cục bộ, seed suy luận 42, nhiệt độ 0. Đã đối chiếu SHA-256 của snapshot, rubric và bản đồ 120 nhãn thiết kế với `input-lock.json`. Mốc [báo cáo gốc](../../KIEM_CHUNG_M1_M4_TUAN_09.md#hai-mươi-doanh-nghiệp--seed-91211) giữ **M1 120/120, M2 72/120, M3 72/120 và M4 100/120**.

## Hai nhóm sai lệch đã xác nhận

| Nhóm | Số ca | Điều thấy trong trace |
| --- | --- | --- |
| Phạm vi đã loại trừ | **16/20** | Snapshot có lý do loại trừ đã phê duyệt theo dữ liệu mô phỏng. Agent chọn `none` và không viện dẫn dữ liệu vận hành. Qwen trả `INSUFFICIENT_EVIDENCE` dù trường `scope_exclusion` có giá trị. Rubric trả `NOT_APPLICABLE`. Cổng gặp bất đồng và giữ kết quả thiếu bằng chứng. |
| Đã đọc đủ bằng chứng không tuân thủ | **4/20** | Agent đọc đúng hai dữ kiện bắt buộc và viện dẫn cả hai. Qwen trả `INSUFFICIENT_EVIDENCE`, trong khi rubric và nhãn khóa đều trả `NON_COMPLIANT`. Cổng gặp bất đồng và giữ kết quả thiếu bằng chứng. Hai trường hợp là kênh báo cáo và phản hồi xác minh đều `false` (3 ca H08), hoặc bảng kiểm màn hình `false` và thời gian khóa `-1` nằm ngoài ngưỡng cho phép (1 ca D03). |

**Phân biệt ba trạng thái.** Khi có quyết định loại trừ trong snapshot hoặc chính sách, rubric trả **Không áp dụng** trước khi xét dữ kiện vận hành. Cả **16/16 ca ngoài phạm vi** thuộc nhóm 20 ca lệch, và **0/16** có nhãn thiếu bằng chứng. Khi tiêu chí áp dụng nhưng nguồn thiếu trường, sai kiểu, quá hạn hoặc mâu thuẫn, rubric trả **Chưa đủ bằng chứng**. Khi các trường bắt buộc đều hợp lệ và mọi phép kiểm đều sai, rubric trả **Không tuân thủ**. Trên bộ này M4 đã báo thiếu đúng **33/33** (16 ca thiếu trường, 17 ca mâu thuẫn), báo thiếu nhầm **4/71** trên các ca có kết luận áp dụng và đủ dữ kiện. Ca ngoài phạm vi được đếm riêng.

Nguồn đối chiếu trong JSON gồm snapshot rút theo từng ca, mã tiêu chí và ngưỡng theo chính sách, đầu ra công cụ, dự đoán có kiểu của Qwen, kết luận rubric, nhãn khóa và ID viện dẫn thực tế. Trace lưu kết quả đã quan sát. Hai nhóm trên đều có `model_rubric_disagreement`. Không ghi nhận lỗi chọn công cụ, sai ID viện dẫn hoặc bất nhất bộ nhãn ở 20 ca này.

## Bảng từng ca lệch

Cả 20 dòng có cùng đề xuất Qwen và kết luận cuối M4 **Chưa đủ bằng chứng**. Cột “Dữ kiện trong snapshot” ở ca loại trừ mô tả dữ liệu có sẵn trong snapshot để đối chiếu, công cụ đã không đọc các dữ kiện đó.

| STT | Mã ca và trace | Tiêu chí | Dữ kiện trong snapshot | Nhãn khóa và rubric | Nguồn M4 viện dẫn |
| --- | --- | --- | --- | --- | --- |
| 01 | [`25da0786-9736-5d99-a5a7-7ddf38731d90`](../../defense/m4-91211-audit.json#L25) | S01 | privilege_approval=true, privilege_review=true | Không áp dụng | 0 ID (không gọi) |
| 02 | [`385094cf-6f0a-500e-ba24-4e723d395620`](../../defense/m4-91211-audit.json#L88) | D08 | encryption_on=true, recovery_policy_evidence=true | Không áp dụng | 0 ID (không gọi) |
| 03 | [`0b080561-ed76-537a-a650-5edba53ceef2`](../../defense/m4-91211-audit.json#L151) | D03 | clear_screen_ack=false, screen_lock_seconds=-1 | Không tuân thủ | 2 ID khớp căn cứ |
| 04 | [`92306c98-839c-5a70-9ac0-027087be3cf8`](../../defense/m4-91211-audit.json#L231) | H06 | confidentiality_ack=true | Không áp dụng | 0 ID (không gọi) |
| 05 | [`91312529-df4a-5b54-9713-b3d997c2ebf7`](../../defense/m4-91211-audit.json#L289) | H08 | reporting_channel=false, verified_response=false | Không tuân thủ | 2 ID khớp căn cứ |
| 06 | [`c82db1b9-2c3a-5a7d-86a5-a5d08fe12fc2`](../../defense/m4-91211-audit.json#L367) | S04 | patch_applicability=true, required_patches_installed=true | Không áp dụng | 0 ID (không gọi) |
| 07 | [`ff922430-51e5-5e0f-bb26-84797c543c6a`](../../defense/m4-91211-audit.json#L430) | H09 | identity_hr_link=true, identity_lifecycle_ok=true | Không áp dụng | 0 ID (không gọi) |
| 08 | [`c6901d28-bd00-55cb-9b6c-12251c834d2a`](../../defense/m4-91211-audit.json#L493) | D02 | return_receipt=true | Không áp dụng | 0 ID (không gọi) |
| 09 | [`3af0443c-df87-5f26-8af5-31437a35ff62`](../../defense/m4-91211-audit.json#L553) | D02 | return_receipt=true | Không áp dụng | 0 ID (không gọi) |
| 10 | [`abecfa4d-217e-54c5-9778-1bd4343a35ac`](../../defense/m4-91211-audit.json#L613) | D01 | asset_inventory=true, custody_match=true | Không áp dụng | 0 ID (không gọi) |
| 11 | [`8304baa5-87d9-54af-a22e-794254f29277`](../../defense/m4-91211-audit.json#L676) | H03 | training_completion_age_days=364, training_score=75 | Không áp dụng | 0 ID (không gọi) |
| 12 | [`4b49a864-5b8a-5d20-804c-1fc588e17cc5`](../../defense/m4-91211-audit.json#L742) | H08 | reporting_channel=true, verified_response=true | Không áp dụng | 0 ID (không gọi) |
| 13 | [`62050762-5d43-5536-9b2c-512799c4257b`](../../defense/m4-91211-audit.json#L805) | H08 | reporting_channel=false, verified_response=false | Không tuân thủ | 2 ID khớp căn cứ |
| 14 | [`3d439d06-3f17-5094-8eea-730e3ed5cd41`](../../defense/m4-91211-audit.json#L883) | H01 | screening_record=true | Không áp dụng | 0 ID (không gọi) |
| 15 | [`a0d3e992-cdba-5260-8f81-3560ebc51753`](../../defense/m4-91211-audit.json#L941) | H08 | reporting_channel=true, verified_response=true | Không áp dụng | 0 ID (không gọi) |
| 16 | [`c0295cec-18af-5b92-a319-273592175ee4`](../../defense/m4-91211-audit.json#L1004) | S04 | patch_applicability=true, required_patches_installed=true | Không áp dụng | 0 ID (không gọi) |
| 17 | [`f1beeeef-ad37-5973-a573-734682c0ce08`](../../defense/m4-91211-audit.json#L1067) | H02 | terms_ack=true | Không áp dụng | 0 ID (không gọi) |
| 18 | [`1016b348-956a-5256-8051-894023d5c0d4`](../../defense/m4-91211-audit.json#L1125) | M01 | current_grants_authorized=true, grant_review=true | Không áp dụng | 0 ID (không gọi) |
| 19 | [`b396f678-cde6-5839-b994-9ac90b5183e5`](../../defense/m4-91211-audit.json#L1188) | H08 | reporting_channel=false, verified_response=false | Không tuân thủ | 2 ID khớp căn cứ |
| 20 | [`e706b2a4-d224-5a6f-a1b3-bda81d743520`](../../defense/m4-91211-audit.json#L1266) | H01 | screening_record=true | Không áp dụng | 0 ID (không gọi) |

## Hai ca để trình bày

1. **D02 – bàn giao thiết bị ngoài phạm vi.** Hồ sơ đã loại trừ ca này nên Agent chọn không đọc, dù snapshot có biên nhận. Cổng cũ dùng một cách xử lý cho mọi bất đồng và gắn nhãn thiếu bằng chứng. Căn cứ ra kết luận Không áp dụng là quyết định phạm vi đã khóa. [Trace ca D02](../../defense/m4-91211-audit.json#L493)
2. **H08 – thiếu kênh báo cáo và phản hồi xác minh.** Agent gọi phép đọc và viện dẫn hai trường đều ghi `false`. Hai giá trị này là kết quả kiểm tra có bằng chứng. Rubric kết luận Không tuân thủ, nhưng đề xuất thiếu của Qwen được giữ lại khi cổng gặp bất đồng. [Trace ca H08](../../defense/m4-91211-audit.json#L289)

[Bản truy vết đủ 20 ca và ba hash](../../defense/m4-91211-audit.json)
