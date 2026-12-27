# Mẫu báo cáo chuẩn (áp dụng từ bản 4.4)

Mọi báo cáo dùng đúng mẫu này, dù mức 0 hay 3, có hay không có `nhan_xet.json`, có mạng hay ngoại tuyến. Từ bản 4.4, `scripts/phan_tich.py` kiểm xong là tự lập báo cáo `.docx` theo mẫu này (bản sơ bộ), đặt cạnh `ket_qua.json`; `scripts/lap_bao_cao.py` lập lại khi đã có nhận xét của người đọc; `scripts/tu_kiem.py` kiểm hai ca đối lập ra cùng mẫu. Muốn đổi mẫu thì sửa script, tệp này và ca kiểm cùng lúc.

## Thể thức
- A4; lề trái 3 cm, phải 2 cm, trên 2 cm, dưới 2 cm. Times New Roman toàn bộ: thân 12 pt, bảng 10,5 pt, chân trang 9 pt.
- Đề mục và viền trên bảng `#1B365D`; nền dòng tiêu đề bảng `#E8EEF5`. Không dùng màu khác.
- Số trang giữa lề trên, từ trang 2. Chân trang: `Mã hồ sơ | Tệp | SHA-256 (12 ký tự đầu) | Phiên bản công cụ v[số bản đang chạy] | BẢN SƠ BỘ hoặc CHÍNH THỨC`.

## Quy ước trạng thái
| Ghi | Khi nào |
|---|---|
| Không ghi nhận | Đã kiểm, không thấy |
| Chưa thực hiện — [lý do] | Chưa kiểm |
| Không áp dụng | Không kiểm được với loại tệp hoặc tình huống này |
| Chưa cung cấp | Thiếu thông tin do người nộp hoặc đơn vị giữ |
| Chưa xét | Người đọc chưa xem tình huống đó. Không được tự đổi thành "Đã xét" |

Sáu nhóm ở mục 1 dùng: **Không ghi nhận**, **Không vượt nền**, **Không ghi nhận lỗi** (phép đo không thấy gì, không phải xác nhận không dùng AI), **Cần xem** (có dấu lẻ, chưa đủ tính mức), **Cần đối chiếu** (nhiều cỡ mẫu), **Cảnh báo**, **Cần giải trình** (có chữ giấu hoặc câu lệnh trong tệp), **Chưa kiểm**. Từ bản 3.2 bỏ hai nhãn "Đạt" và "Vi phạm kỹ thuật" vì dễ bị đọc thành lời chứng nhận hoặc lời kết tội.

## Cấu trúc
Mở đầu, theo thứ tự: **banner bắt buộc** (nguyên văn, đóng khung), khung tên cơ quan, tiêu đề, dòng loại báo cáo, bảng hành chính 10 dòng.

Banner: "Đây là kết quả sàng lọc kỹ thuật, không phải kết luận cuối cùng về việc sử dụng AI hay vi phạm liêm chính. Quyết định thuộc về hội đồng sau khi xem xét giải trình của tác giả và bằng chứng gốc."

Ngay dưới banner là câu mục đích: "Mục đích: chỉ ra chỗ chưa tốt để xem lại, làm rõ hoặc sửa. Không dùng kết quả này để bác bỏ hay đánh giá không đạt bất kỳ luận văn nào." Câu đề nghị đánh trượt, bác bỏ, "không đạt" bị chặn ở cả hai bản.

| Mục | Bảng cố định (tên cột) |
|---|---|
| 1. Kết luận sàng lọc và ma trận đối chiếu quy định | 1.1 Kết luận A, mức AI: Kết luận, Nội dung (6 dòng, có dòng "Khả năng vô can cần loại trừ trước"); Nhóm kiểm định, Trạng thái, Ghi chú · 1.2 Kết luận B, liêm chính, 10 dòng cố định, mỗi dòng ghi nhóm hành vi trong ngoặc vuông ([Bịa đặt], [Làm sai lệch], [Đạo văn], [Không khai báo AI]…): Dấu hiệu, Trạng thái, Căn cứ, Người xác minh · 1.3: Số, Tầng, Việc dùng AI, Trạng thái; Căn cứ pháp lý, Nội dung (4 dòng, dòng cuối là chuẩn quốc tế, chỉ tham khảo) |
| 2. Dấu vết trực tiếp, thao túng kỹ thuật và ký tự trong tệp | 2.1 và 2.2: Loại, Vị trí, Trích · 2.3: Thuộc tính, Giá trị, Cách đọc |
| 3. Phân tích văn phong và đối chiếu bài cũ | Ngưỡng điểm máy (5 cột) · Chỉ số (6 cột) · chỉ số mô tả: nhịp câu cửa sổ trượt, MTLD, điểm gãy (không tính mức) · Vị trí, Mức, Trích đầu đoạn, Cụm kéo điểm lên |
| 4. So sánh tính đồng nhất giữa các chương | 7 cột theo chương |
| 5. Kiểm định tài liệu tham khảo, trích dẫn và đối chiếu trùng lặp | 5.1: Nội dung kiểm, Kết quả · 5.2: Kết quả tra, Số tài liệu; Số, Tài liệu ghi trong luận văn, Kết quả tra · 5.3: Thông số, Giá trị · 5.4 Trùng lặp với bài cũ và nguồn được đưa vào (chạy trên máy) · 5.5 So với bản nháp và dấu hiệu viết lại. Không có tệp để so thì hai mục này vẫn có, ghi "Chưa thực hiện" |
| 6. Kiểm định tính nhất quán số liệu và thống kê | Phép kiểm, Đã kiểm, Lệch, Trạng thái · Loại, Vị trí, Ghi trong bài, Tính lại / nhận xét |
| 7. Kết quả đọc thẩm định bằng mắt (chuyên gia) | 7.1: Người đọc, Chức danh đơn vị, Ngày đọc, Mức, Lý do, Độc lập, Xung đột lợi ích · 7.2: Vị trí, Trích dẫn, Dấu vết, Mức độ, Cách giải thích khác |
| 8. Các cách giải thích khác và yếu tố gây báo oan đã xét | Tình huống, Trạng thái, Căn cứ / ghi chú (11 tình huống cố định, thêm được dòng) |
| 9. Câu hỏi vấn đáp làm rõ với tác giả và yêu cầu minh chứng | Danh sách đánh số · Minh chứng, Trạng thái (6 minh chứng cố định, thêm được dòng) · 9.1 Giải trình của tác giả, giao báo cáo và quyền khiếu nại: Nội dung, Ghi nhận (6 dòng) |
| 10. Hạng mục chưa xác minh, giới hạn báo cáo và kiến nghị tiếp theo | 10.1: Hạng mục chưa xác minh, Lý do; Việc cần làm, Người phụ trách, Thời hạn · 10.2 Giới hạn và độ tin cậy: Nội dung, Số đo và cách hiểu · 10.3 Chuỗi giám sát và lưu giữ dữ liệu: Thông tin, Giá trị · ba ô chữ ký |
| Phụ lục. Danh sách đầy đủ các phát hiện bị rút gọn | STT, Mục, Vị trí, Nội dung |

Bảng ở 2.1, 2.2, 3, 5.2, 6 chỉ hiện một số dòng đầu và luôn ghi "Hiển thị N / Tổng số M phát hiện". Khi M > N, toàn bộ M dòng nằm ở Phụ lục.

## Bản sơ bộ và báo cáo chính thức
Mặc định là bản sơ bộ, ghi ở đầu trang và chân trang, kèm số điều kiện còn thiếu. `--chinh-thuc` chỉ xuất khi đủ:

1. Tên cơ quan, mã hồ sơ, ngành (khớp với `--nganh` lúc chạy), người chạy (họ tên đầy đủ, không phải AI).
2. Nhật ký, tệp chốt, `ket_qua.json`, tệp luận văn gốc, mô hình và script khớp mã băm lúc chạy.
3. Đã đọc bằng mắt; có mức cuối. Từ mức 2, có câu giống lời chatbot hoặc câu lệnh chờ xác nhận, hoặc có vi phạm liêm chính đã xác minh: hai người đọc độc lập hợp lệ (họ tên đầy đủ, chức danh, ngày không trước ngày chạy, đã ghi "Đã khai báo không xung đột"). Lệch từ 2 mức: thêm người thứ ba. Nâng lên mức 3: phải có phát hiện loại "Dấu vết trực tiếp" hoặc "Thao túng kỹ thuật", mức "nặng".
4. Từ mức 1: đã xét đủ 11 tình huống báo oan; đã yêu cầu tác giả giải trình.
5. Đã khai việc dùng AI đám mây; nếu có thì metadata sạch tên, và văn bản cho phép có số hiệu, ngày, đơn vị ký; nên ghi thêm SHA-256 của bản quét văn bản đó ở `du_lieu.bam_van_ban_cho_phep` (script kiểm đúng dạng mã, không kiểm được nội dung văn bản).
6. (Không chặn báo cáo.) Không in điều khoản, số hiệu, tên văn bản khi chưa đối chiếu Công báo và quy định nội bộ; phải có họ tên, chức danh người đối chiếu. Chuẩn quốc tế (COPE, ICMJE, WAME, European Code of Conduct, ERA) cũng vậy, và chỉ để tham khảo. Cả hai bản tự thay bằng câu "giữ lại".
7. "Đã xác minh có", "Đã loại trừ" ở kết luận B có tên người và căn cứ.

Câu "do AI viết", "X% AI", "gian lận", "chắc chắn" bị chặn ở **cả bản sơ bộ**, trong mọi ô chữ kể cả tên đề tài, chức danh; cả cách nói vòng, tiếng Anh, phần trăm viết bằng chữ. Trích nguyên văn từ luận văn được miễn khi câu đó có thật trong tệp. Bộ lọc dựa trên mẫu câu nên vẫn có thể lọt cách nói mới: người ký chịu trách nhiệm đọc lại.

## Điền `nhan_xet.json`
Chạy `python3 scripts/nhan_xet.py --mau nhan_xet.json` để có tệp trống. Thiếu trường thì script điền mặc định và nhắc; sai kiểu hoặc sai giá trị thì dừng, báo đúng trường sai. Mức cuối khác mức sơ bộ mà thiếu `ly_do_muc` thì báo cáo ghi rõ "Chưa ghi lý do — phải bổ sung trước khi ký".
