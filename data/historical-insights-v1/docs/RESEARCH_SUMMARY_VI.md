# Research Summary (Vietnamese)

## Mục tiêu
Tập dữ liệu nền cho Historical Insight cần phản ánh ba loại thông tin: (1) độ phổ biến/quy mô, (2) cấu trúc tuyển chọn qua các vòng, (3) năng lực được đánh giá. 7 cuộc thi dưới đây được chọn để phủ nhiều nhóm ngành, không phải bảng top theo thứ hạng.

## Tổng quan dữ liệu

| Cuộc thi | Ngành | Cấp độ khó nội bộ | Dữ liệu nổi bật | Mức sẵn sàng |
|---|---|---:|---|---|
| DBC | Kinh doanh số, E-commerce, Marketing | 2 | 2025: 546 đội, 85 trường, 24 bán kết, 9 chung kết | Tốt cho funnel; thiếu scorecard trọng số |
| SV_STARTUP | Khởi nghiệp, đổi mới sáng tạo | 3 | 2025: 775 dự án/125 chung kết; 2026: 880/135 | Tốt; có rubric điểm chính thức cho mùa VIII, cần lọc nhóm giáo dục |
| VYLT | Logistics, Supply Chain | 3 | Dãy đội 2018–2024; 2026: 506 đội, 2,024 thí sinh, 12 chung kết | Rất tốt cho trend; số bán kết 54/55 đang conflict |
| BKI | Technology, Engineering, Startup | 4 | 2025: 189 dự án, 50 đội Grand Final | Trung bình; đơn vị thống kê khác nhau, rubric chủ yếu mô tả |
| L'Oréal Brandstorm | Marketing, Consumer Innovation | 4 | 2025 VN: >6,000 applications; Top 5 teams / 15 finalists | Trung bình; rubric global có, local funnel chưa rõ |
| CFA Institute Research Challenge | Finance, Equity Research | 5 | 2025/26 VN: 28 đội, 4 finalist, 2 đội đi khu vực | Tốt; có guideline report rubric, cần kiểm tra local addenda |
| Hult Prize | Social Entrepreneurship, Startup | 4 | Trang global ghi 15,000 teams tại Qualifiers; 5 giai đoạn | Tốt về cấu trúc/rubric, thiếu funnel riêng tại Việt Nam |

## Các nhận định nên dùng trên UI

- DBC: “Top 9 từ 546 đội đăng ký (mùa 2025)” là historical fact; có thể hiển thị tỷ lệ 1.65% như historical selection ratio khi chú thích rõ không phải xác suất cá nhân.
- SV_STARTUP: “125/775 dự án vào chung kết mùa 2025”; “135/880 mùa 2026”. Phải ghi rõ đây là pool nhiều khối giáo dục, không chỉ đại học.
- VYLT: hiển thị chuỗi số đội theo mùa 2018–2024; ở mùa 2026 hiển thị 12/506 vào chung kết, không hiển thị tỷ lệ bán kết vì số bán kết bị xung đột 54/55.
- BKI: hiển thị 189 projects và 50 Grand Final teams như hai số liệu riêng; không dựng tỷ lệ chuyển vòng.
- Brandstorm: hiển thị top 5 đội vào chung kết Vietnam 2025; số >6,000 là applications (reported), không phải teams.
- CFA RC: hiển thị 28 nationwide teams → 4 national finalists → 2 teams at subregional level, với scope và season rõ.
- Hult: hiển thị 5 giai đoạn và rubric progression; chỉ hiển thị 15,000 teams như global current-page reference chưa gắn season, hoặc tạm ẩn trong UI chính.

## Gợi ý nội dung Historical Insight trên Competition Detail

1. **Competition scale:** số đội/dự án/sinh viên/trường theo mùa, có tooltip định nghĩa đơn vị.
2. **Selection funnel:** entrant → semifinal → finalist → winner, chỉ khi có dữ liệu tương thích. Nếu không, hiển thị “Not publicly disclosed” thay vì nội suy.
3. **Season trend:** số lượng đội/dự án theo năm; nêu đây là registered submissions nếu có thể xác nhận.
4. **Evaluation rubric:** tiêu chí và tỷ trọng/điểm tối đa, tách rubric từng vòng và từng mùa.
5. **Previous winners:** đội, trường, giải thưởng, đường đi tiếp theo khi nguồn công bố.
6. **Typical deliverables:** report, deck, prototype, pitch, video; ghi rõ nguồn từ rulebook.
7. **Data freshness:** ngày nguồn được xuất bản và ngày Hustlyspace cập nhật.

## Khoảng trống dữ liệu cần ưu tiên thu thập tiếp

- Rubric/scorecard PDF bản chính thức của DBC theo từng mùa.
- SV_STARTUP: số liệu chỉ riêng khối sinh viên đại học và full rubric/source PDF bản gốc.
- VYLT: danh sách/biên bản xác nhận chính xác 54 hay 55 đội bán kết 2026; rubric scorecard có trọng số.
- BKI: thể lệ từng vòng, rubric có trọng số, số dự án theo từng phân khúc.
- Brandstorm: số lượng unique teams/entries và cut-off counts cho từng vòng tại Việt Nam; local rulebook/scorecard theo mùa.
- CFA RC: Vietnam local scorecard (written report, presentation, Q&A) và quy định năm 2025/26; official local season archive.
- Hult Prize: số lượng teams theo năm, theo country/campus và funnel qua từng stage; không lấy con số global current page gán cho Vietnam.

## Sự thận trọng khi dùng dữ liệu

Không hiển thị “chance of winning” vì tập seed chưa có dữ liệu cá nhân, team strengths, số lượng eligible applicants đồng nhất hoặc historical acceptance model đã hiệu chỉnh. Dùng “historical progression ratio” là đủ và chú thích rõ mẫu số.
