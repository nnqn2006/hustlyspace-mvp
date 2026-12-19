# Data Dictionary & Quality Rules

## Core entities

| Entity | Purpose | Natural grain |
|---|---|---|
| `competition` | Một cuộc thi xuyên các mùa | 1 row / competition |
| `competition_edition` | Một mùa và phạm vi địa lý cụ thể | 1 row / season + geography |
| `competition_metric` | Một chỉ số cụ thể của một mùa, gắn đơn vị và population | 1 row / metric + edition |
| `competition_round` | Một vòng thi | 1 row / round + edition |
| `rubric_criterion` | Một tiêu chí rubric tại một stage | 1 row / criterion + stage + edition |
| `competition_outcome` | Kết quả/giải thưởng của một đội/dự án | 1 row / outcome |
| `data_source` | Tài liệu/bài công bố hỗ trợ các claims | 1 row / source |

## Critical metric fields

- `metric_key`: mã chỉ số, ví dụ `registered_teams`, `finalist_projects`.
- `value`: giá trị numeric; kết hợp `operator` để biểu diễn `>6,000` hoặc `>=...`.
- `unit`: đơn vị đếm; không bỏ trống.
- `stage`: giai đoạn mà con số thuộc về.
- `population_definition`: mô tả chính xác ai/cái gì được đếm.
- `geography_scope`: `Vietnam`, `Global`, hoặc scope cụ thể.
- `quality`: mức tin cậy/trạng thái xác minh.
- `derived`: metric được tính từ metric khác hay không.
- `formula`: công thức để tái lập metric dẫn xuất.
- `source_ids`: danh sách nguồn để audit.

## Quality labels

| Label | Meaning |
|---|---|
| `verified_primary` | Số liệu từ organizer/association/primary official source |
| `verified_government_portal` | Trang cổng thông tin cơ quan nhà nước ghi nhận |
| `organizer_series` | Chuỗi lịch sử do hiệp hội/organizer công bố |
| `corroborated` | Có từ hai nguồn phù hợp hoặc official + independent corroboration |
| `reported_media_based_on_officials` | Báo chí thuật lại phát biểu/số liệu của cơ quan/organizer |
| `media_reported` | Báo chí đưa tin; cần ghi scope và mẫu số rõ |
| `conflict_reported` | Nguồn đáng tin nhưng có xung đột với nguồn khác |
| `derived_same_unit` | Tự tính từ số liệu đầu vào tương thích cùng unit/scope/season |
| `official_webpage_undated` | Nguồn chính thức nhưng page không chỉ rõ edition/year |
| `not_published` | Không tìm thấy số liệu công khai; để null và không dùng 0 |

## Derived metric gate

Chỉ cho phép tính `selected / submitted` khi:
1. tử số và mẫu số cùng entity type (team/team hoặc project/project),
2. cùng season, geography, selection track and eligible cohort,
3. nguồn cho phép kết luận tử số là subset của mẫu số,
4. không có conflict đang mở cho cùng stage.

`projects -> finalist teams`, `individual applications -> finalist teams`, `university count -> teams`, `global teams -> national teams` are invalid conversions.

## Difficulty model (internal only)

- Level 1 Beginner: introductory, low prerequisite, simple deliverables.
- Level 2 Intermediate: structured business/functional task; basic domain skills.
- Level 3 Intermediate–Advanced: multiple stages and evaluated project/domain execution.
- Level 4 Advanced: prototype, market validation, specialist rubric or national/global progression.
- Level 5 Expert: substantial specialist research/modeling and expert presentation.

Store `difficulty_is_official=false` for this seed. Later version should make difficulty multi-dimensional: domain depth, deliverable complexity, competition selectivity, time commitment and experience prerequisite.
