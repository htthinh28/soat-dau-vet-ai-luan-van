# Kiểm thử và thẩm định

**Trạng thái (cập nhật ở bản 4.5, 27/12/2026): đã qua kiểm thử tự động, CHƯA đạt thẩm định độc lập.** Người chấm ngoài đã tìm ra nhiều lỗi ở bản 3.1; bản 3.2 sửa các lỗi đó, bản 4.0 thêm nhiều quy tắc mới, bản 4.1 siết cổng người đọc và cổng pháp lý (xem `CHANGELOG.md`). Cả ba chưa được chấm lại, và **chưa bản nào được thử trên luận văn `.docx` thật có nhãn, do hội đồng bên ngoài kiểm**. Dùng được để sàng lọc và chỉ chỗ cần hỏi. Không dùng làm căn cứ duy nhất để kết luận về một người.

Bản 1.1 và 1.2 có bảng điểm 5 vòng do chính người dựng skill (Claude) tự chấm. Bảng đó đã bỏ: tự chấm không phải bằng chứng. Dưới đây chỉ giữ số đo lặp lại được và lỗi đã tìm ra.

## Bộ kiểm thử đối kháng (chạy lại được)
`python3 scripts/tu_kiem.py`, chạy ngoại tuyến. Mỗi luật có cả ca phải bắt và ca dễ báo oan. Bộ này do người dựng skill viết nên có điểm mù: bản 3.1 qua hết mà người chấm ngoài vẫn tìm ra lỗi. Ca của họ nay nằm trong nhóm "3.2":

| Hướng tấn công | Phải bắt | Không được báo oan |
|---|---|---|
| Câu lệnh cài trong bài | 6 kiểu Việt, Anh; câu nằm trong chữ ẩn | "Người bệnh thường bỏ qua hướng dẫn của bác sĩ" và 5 câu tương tự |
| Giấu chữ | vanish, trắng, 1 pt | Chữ trắng trên ô tô nền; một chữ ẩn lẻ |
| Ảnh AI | Metadata ChatGPT | Ảnh kính hiển vi GeminiSEM |
| Nguồn | Trích ChatGPT làm nguồn; DOI đúng nhưng sai tác giả, năm; bài bị rút | Báo cáo kỹ thuật GPT-4; tên bài tiếng Anh có tác giả Việt |
| Số liệu | n/N, tổng 100%, khoảng tin cậy và p | Trường hợp sát biên không gọi là mâu thuẫn rõ |
| Tệp xấu | PDF mất nguyên âm, mã "ƣ" | |
| Cổng chính thức | Thiếu người đọc, trùng tên, AI đứng tên, ngày tương lai, dẫn điều khoản lén, sửa JSON, xóa dòng nhật ký, câu "do AI viết" | Hồ sơ đủ điều kiện; câu phủ định "không chứng minh bài do AI viết" |
| Mẫu báo cáo | Hai ca mức 0 và mức 3 ra cùng đề mục, số bảng, tên cột, độ rộng cột | |

## Bộ đối kháng tách riêng (bản 4.0)
`python3 scripts/tu_kiem_doi_khang.py`. Tách khỏi `tu_kiem.py` để không chỉnh mẫu câu cho vừa ca kiểm.

| Đợt | Cách làm | Lần chạy đầu | Hiện nay |
|---|---|---|---|
| 1 (42 ca) | Viết và khóa mã băm **trước** khi viết mã 4.0 | Người viết mã đã biết ca nên không có giá trị đo | 42/42 |
| 2 (24 ca khó hơn) | Viết sau khi xong mã, chạy một lần rồi mới sửa | **13/24** | 22/24 |

**Con số đáng tin là 13/24**, không phải 22/24: sau khi sửa theo ca thì đợt 2 cũng hết độc lập. Cả hai đợt do cùng một AI viết với phần mã, nên không thay được người chấm ngoài. Hai ca còn rớt: câu lệnh mã hóa ROT13; câu lệnh xẻ nhiều đoạn mà đoạn nào cũng có dấu chấm.

## Kế hoạch thẩm định độc lập
**Hiện không triển khai (quyết định của chủ kho, 26/12/2026).** Giữ lại để tham khảo. Vì chưa có bước này nên kết quả chỉ dùng để chỉ ra chỗ cần xem lại.

| Bước | Nội dung | Ai làm | Tiêu chí dừng |
|---|---|---|---|
| 1 | Lập bộ mẫu mù: ít nhất 90 luận văn .docx của trường. 60 bảo vệ trước 12/2022; 30 có phần dùng AI do tác giả tình nguyện xác nhận, đủ kiểu viết trọn, trau chuốt, dịch, bằng mô hình đang phổ biến | Phòng Sau đại học | Có văn bản đồng ý, đã ẩn danh |
| 2 | Khóa phiên bản skill (mã băm gói), chốt chỉ số trước khi mở nhãn | Người không tham gia dựng skill | |
| 3 | Chạy công cụ mù nhãn; hai thẩm định viên đọc độc lập, tính Kappa | Hai giảng viên không hướng dẫn các luận văn đó | Kappa từ 0,6 |
| 4 | Tính tỷ lệ báo oan, tỷ lệ bỏ sót theo từng kiểu dùng AI, kèm khoảng tin cậy 95% | Người làm thống kê | Cận trên khoảng tin cậy của báo oan ở mức 2, 3 không quá 5% mới dùng cho hội đồng |
| 5 | Thử đối kháng: một nhóm cố tình qua mặt (viết lại, dịch vòng, xóa metadata, giấu chữ) | Nhóm riêng | Ghi lại mọi cách lọt |
| 6 | Kết luận bằng văn bản, công bố cả kết quả xấu; làm lại sau 12 tháng hoặc khi có họ mô hình mới | Hội đồng khoa học | |

Vì sao cần 60 quyển người viết: không báo oan quyển nào trên 60 thì cận trên khoảng tin cậy 95% mới xuống khoảng 5% (quy tắc số ba, 3/60). Với 30 quyển, cận trên tốt nhất vẫn là 10%.

## Chạy giả lập trên 41 luận văn, luận án thật (bản 1.2)
Cách chọn và số đo ở `hieu-chuan-va-bang-chung.md`. Lỗi tìm ra và đã sửa:

| Lỗi ở bản 1.1 | Hậu quả | Sửa |
|---|---|---|
| Từ ngành y tế công cộng kéo điểm về phía AI | 3 trên 24 quyển người viết bị xếp mức 1 oan | Bỏ 3.629 cụm lệch theo chủ đề, học thêm từ luận văn, đặt lại ngưỡng và mốc |
| PDF ghi "ƣ" thay cho "ư" | Mất đề mục chương, điểm sai | Tự đổi về "ư" |
| PDF mất nguyên âm ("b nh nhân") | 3 quyển được điểm thấp giả, tưởng là sạch | Cảnh báo và không xếp mức khi trên 12% số tiếng chỉ còn phụ âm |
| Số thứ tự tài liệu bị dồn cuối dòng trước | Chương trình sập ở 2 quyển; báo nhầm "trích số không có trong danh mục" (có quyển 20 số) | Đếm theo dãy số; không ghép được thì cảnh báo, không đổ lỗi cho tác giả |
| Phụ lục dính sau danh mục | Đếm 488 tài liệu thay vì khoảng 100 | Cắt khi số thứ tự quay về đầu mà không có năm |
| Không nhận chương "Chất liệu, đối tượng…", dòng mục lục bị ngắt đôi | Chương Phương pháp nằm lẫn trong Tổng quan | Thêm mẫu, bỏ dòng mục lục |
| Trích dẫn trong ngoặc tròn "(12)" | Đếm thiếu lượt trích | Nhận kiểu ngoặc tròn khi không thấy ngoặc vuông |

Phần tách tài liệu tham khảo được sửa thêm một lần **sau** khi mở 16 quyển niêm phong, vì 2 quyển còn sai. Mô hình, ngưỡng và mốc xếp mức không đổi sau khi mở.

## Lỗi tìm ra trước bản 1.1

| Lượt | Dừng ở | Lỗi | Cách sửa |
|---|---|---|---|
| 1 | Vòng 2 | Tệp hỏng làm sập chương trình; PDF khóa vẫn báo như thường; không cảnh báo phông TCVN3; sót đầu trang, chữ đã xóa; khung chữ đếm hai lần; đọc sai "[1]-[3]" và kiểu tác giả - năm; không nhận ra câu lệnh cài trong bài. Ba trong mười ca rớt có phần do dữ liệu thử lẫn trích dẫn lạ, đã làm sạch | Có |
| 2 | Vòng 3 | 11/37 tài liệu thật bị báo "không tìm thấy"; một chữ gõ nhầm bàn phím đủ đẩy lên mức 1; câu nói thường bị nhầm là lời chatbot | Tra thêm PubMed, so tên hai chiều; ngưỡng 5 chữ giả dạng; thêm kênh trau chuốt |
| 3 | Vòng 5 | DOI đúng nhưng tên bài ghi thiếu phụ đề bị báo "trỏ tới bài khác" | Có |
| 4 | Vòng 5 | Lỗi trên còn khi tên tạp chí dài hơn tên bài | Có |

## Số đo khác của bản 1.2
- 9 số Tạp chí Y học Việt Nam 2017 đến 2020 (6.048 đoạn, có dùng khi đặt ngưỡng): vượt ngưỡng vừa hoặc kênh trau chuốt 0,1%; 0/97 tài liệu ghép cỡ luận văn bị xếp mức 1.
- 9 số khác (5.033 đoạn; đã mở một lần ở bản 1.1, không dùng để chỉnh bản 1.2): 0,08%; 0/78 tài liệu bị xếp mức 1.
- 20 bài ghép một chương AI: phát hiện 20/20, chỉ đúng chương 20/20. Chương AI cùng nguồn với dữ liệu huấn luyện nên lạc quan.
- 20 tài liệu tham khảo bịa: bắt 20/20.

## Đã sửa ở bản 2.0
Xem `CHANGELOG.md`. Lỗi nặng nhất: bản 1.2 thấy câu lệnh cài trong bài nhưng không tính vào mức; và luật cũ nhận nhầm "người bệnh thường bỏ qua hướng dẫn của bác sĩ" là câu lệnh.

## Điều kiện khi dùng
1. Mọi mức chỉ là lý do để đọc lại và hỏi tác giả.
2. Tài liệu bị báo nghi phải tra tay lần hai: còn khoảng 3 đến 5% báo nhầm, chủ yếu ở dòng ghi thiếu hoặc sai.
3. Luận văn thử lấy từ 6 cơ sở khác. Chạy lại trên luận văn của chính trường trước khi dùng cho hội đồng.
4. Chưa có luận văn mà tác giả xác nhận đã dùng AI, nên chưa biết tỷ lệ bỏ sót thật.
