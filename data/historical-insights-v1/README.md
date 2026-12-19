# Hustlyspace Historical Insights – Seed Data Pack v1.0

**Ngày đóng gói:** 19/12/2026  
**Mục tiêu:** bộ seed ban đầu để thiết kế backend cho Competition Intelligence / Historical Insight / Personalized Matching / Skill Gap Analysis.

## 1. Nội dung gói

- `data/competitions_seed.json`: cấu trúc dữ liệu tổng hợp theo cuộc thi và mùa thi; có eligibility, độ khó nội bộ, vòng thi, rubric, outcomes, metrics và source IDs.
- `data/historical_metrics.csv`: các chỉ số lịch sử đã flatten để import hoặc kiểm tra.
- `data/competition_rounds.csv`: cấu trúc vòng thi theo edition.
- `data/rubric_criteria.csv`: tiêu chí đánh giá, trọng số/điểm tối đa nếu có tài liệu chính thức.
- `data/sources.csv`: source registry và ghi chú provenance.
- `schema/postgres_schema.sql`: schema PostgreSQL/Supabase-friendly, chưa có lệnh insert dữ liệu.
- `docs/DATA_DICTIONARY.md`: định nghĩa field, quy tắc dữ liệu và quality labels.
- `docs/RESEARCH_SUMMARY_VI.md`: tóm tắt các cuộc thi, số liệu nổi bật, giới hạn dữ liệu và hướng dùng trong UI.

## 2. Bộ cuộc thi

1. DBC – Digital Business Contest (Vietnam)
2. SV_STARTUP – Học sinh, sinh viên với ý tưởng khởi nghiệp (Vietnam)
3. VYLT – Vietnam Young Logistics Talents (Vietnam)
4. Bach Khoa Innovation (Vietnam)
5. L'Oréal Brandstorm (Vietnam national final + global rules)
6. CFA Institute Research Challenge (Vietnam national + global format)
7. EF Hult Prize (global benchmark; Vietnam-specific funnel not captured)

Danh sách này được chọn để phủ các lĩnh vực kinh doanh số, khởi nghiệp, logistics, đổi mới công nghệ, marketing/consumer innovation, finance và social entrepreneurship. Đây **không phải bảng xếp hạng phổ biến chính thức**.

## 3. Cấp độ khó

Mức 1–5 do Hustlyspace tự phân loại để thử matching, không phải nhãn do ban tổ chức công bố. Lý do phân loại nằm ở từng record trong JSON. Có thể hiệu chỉnh sau khi đội product thống nhất rubric nội bộ.

## 4. Quy tắc dùng Historical Insight

1. Không trộn đơn vị: `teams`, `projects`, `people`, `applications`, `universities` là các population khác nhau.
2. Chỉ tính tỷ lệ khi tử số và mẫu số có cùng đơn vị, cùng mùa, cùng geography scope và định nghĩa đối tượng.
3. Tỷ lệ qua vòng là thống kê mô tả của một mùa, không phải xác suất cá nhân vào chung kết hoặc chiến thắng.
4. `null` là chưa có dữ liệu đáng tin cậy; không được thay bằng 0.
5. Giữ `source_ids`, `quality`, `population_definition`, `stage`, `unit` cho mọi metric.
6. Luôn phân biệt dữ liệu Việt Nam với dữ liệu toàn cầu.
7. Với rubric không có trọng số chính thức, lưu tên tiêu chí nhưng `max_points = null`.
8. Các số liệu từ bài báo hoặc trang tổ chức có thể được cập nhật; cần refresh trước khi public UI.

## 5. Những điểm cần chú ý khi seed

- **DBC 2025:** 546 đội, 85 trường; 24 đội vào bán kết, Top 9 vào chung kết. Tỷ lệ tính được: 24/546 = 4.40%; 9/546 = 1.65%.
- **SV_STARTUP 2025:** 775 dự án, 125 chung kết. **2026:** 880 dự án, 135 chung kết. Hai mẫu số bao gồm nhiều khối giáo dục; phải dùng `participant_segment` khi lọc chỉ sinh viên đại học.
- **VYLT:** có chuỗi số đội 2018–2024. Mùa 2026 có 506 đội / 2,024 thí sinh ở vòng tuyển trường; 12 đội vào chung kết. Số bán kết khác nhau giữa thông báo 54 và bài tổng kết 55; flag conflict, không tính semifinal conversion.
- **BKI 2025:** 189 registered projects, 50 Grand Final teams. Không tính tỷ lệ 50/189 vì khác đơn vị.
- **Brandstorm Vietnam 2025:** bài báo ghi hơn 6,000 applications, chung kết có 5 đội / 15 thí sinh. Không dùng 5/6,000 làm selection rate vì khác đơn vị; rubric đang dùng là quy tắc quốc tế 2025/26, phải giữ scope.
- **CFA Research Challenge Vietnam 2025/26:** 28 đội trên toàn quốc; 4 đội chung kết; 2 đội đi tiếp cấp khu vực. Có thể tính tỷ lệ theo đơn vị đội: 4/28 = 14.29%, 2/28 = 7.14%.
- **Hult Prize:** trang chính thức hiển thị 15,000 teams ở vòng qualifiers toàn cầu nhưng không ghi rõ năm mùa trong trang được thu thập; lưu `reference_only`, không coi là số mùa 2026 hay số liệu Việt Nam.

## 6. Khuyến nghị backend architecture

- `competitions`: dữ liệu chuẩn của cuộc thi (tên, organizer, domain, difficulty level).
- `competition_editions`: dữ liệu theo mùa/địa lý.
- `competition_metrics`: thống kê theo edition với đơn vị, population, quality, formula, source.
- `competition_rounds`: cấu trúc vòng và deliverables.
- `rubric_criteria`: rubric theo edition + stage.
- `competition_outcomes`: kết quả / giải thưởng / đội đạt hạng.
- `data_sources`: nguồn gốc của từng claim.
- Có thể thêm bảng `skill_taxonomy` và `rubric_skill_mapping` ở bước kế tiếp để chuyển rubric criteria thành skill requirements phục vụ matching và skill-gap.

## 7. Giới hạn

Đây là **seed dataset v1.0**, không phải một kho dữ liệu hoàn chỉnh hay dữ liệu API/live. Chưa có score-level data của từng đội, raw entrant records, danh sách tất cả thí sinh hoặc danh sách đăng ký chi tiết. Nhiều cuộc thi chưa công bố rubric numeric. Cần liên hệ organizer / lấy booklet và scorecard theo từng mùa để nâng độ sâu.

## 8. Newly added aggregate metrics

DBC 2022–2025 cumulative totals are now included as a separate aggregate edition: >1,600 teams, >8,300 students, nearly 90 universities and >40 business partners. These are not annual counts. CFA Institute 2025 global participation metrics are sourced to the official 2026 factsheet: 7,000+ students, 1,100+ universities, 120 local challenges, 150+ CFA Societies and nearly 100 countries.
