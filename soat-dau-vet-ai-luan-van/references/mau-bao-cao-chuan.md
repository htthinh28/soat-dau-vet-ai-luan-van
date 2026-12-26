# Mẫu báo cáo chuẩn (bản 3.0)

Mọi báo cáo dùng đúng mẫu này, dù mức 0 hay 3, có hay không có `nhan_xet.json`, có mạng hay ngoại tuyến. `scripts/lap_bao_cao.py` xuất tự động; `scripts/tu_kiem.py` kiểm hai ca đối lập ra cùng mẫu. Muốn đổi mẫu thì sửa script, tệp này và ca kiểm cùng lúc.

## Thể thức
- A4; lề trái 3 cm, phải 2 cm, trên 2 cm, dưới 2 cm. Times New Roman toàn bộ: thân 12 pt, bảng 10,5 pt, chân trang 9 pt.
- Đề mục và viền trên bảng `#1B365D`; nền dòng tiêu đề bảng `#E8EEF5`. Không dùng màu khác.
- Số trang giữa lề trên, từ trang 2. Chân trang: `Mã hồ sơ | Tệp | SHA-256 (12 ký tự đầu) | Phiên bản công cụ v3.0 | BẢN SƠ BỘ hoặc CHÍNH THỨC`.

## Quy ước trạng thái
| Ghi | Khi nào |
|---|---|
| Không ghi nhận | Đã kiểm, không thấy |
| Chưa thực hiện — [lý do] | Chưa kiểm |
| Không áp dụng | Không kiểm được với loại tệp hoặc tình huống này |
| Chưa cung cấp | Thiếu thông tin do người nộp hoặc đơn vị giữ |
| Chưa xét | Người đọc chưa xem tình huống đó. Không được tự đổi thành "Đã xét" |

Sáu nhóm ở mục 1 dùng: **Đạt** (không vượt ngưỡng đo, không phải xác nhận sạch), **Cảnh báo**, **Vi phạm kỹ thuật** (thao túng tệp), **Chưa kiểm**.

## Cấu trúc
Mở đầu, theo thứ tự: **banner bắt buộc** (nguyên văn, đóng khung), khung tên cơ quan, tiêu đề, dòng loại báo cáo, bảng hành chính 10 dòng.

Banner: "Đây là kết quả sàng lọc kỹ thuật, không phải kết luận cuối cùng về việc sử dụng AI hay vi phạm liêm chính. Quyết định thuộc về hội đồng sau khi xem xét giải trình của tác giả và bằng chứng gốc."

| Mục | Bảng cố định (tên cột) |
|---|---|
| 1. Kết luận sàng lọc và ma trận đối chiếu quy định | 1.1 Kết luận A, mức AI: Kết luận, Nội dung (6 dòng, có dòng "Khả năng vô can cần loại trừ trước"); Nhóm kiểm định, Trạng thái, Ghi chú · 1.2 Kết luận B, liêm chính, 8 dòng cố định: Dấu hiệu, Trạng thái, Căn cứ, Người xác minh · 1.3: Số, Tầng, Việc dùng AI, Trạng thái; Căn cứ pháp lý, Nội dung |
| 2. Dấu vết trực tiếp, thao túng kỹ thuật và ký tự trong tệp | 2.1 và 2.2: Loại, Vị trí, Trích · 2.3: Thuộc tính, Giá trị, Cách đọc |
| 3. Phân tích văn phong và đối chiếu bài cũ | Ngưỡng điểm máy (5 cột) · Chỉ số (6 cột) · Vị trí, Mức, Trích đầu đoạn, Cụm kéo điểm lên |
| 4. So sánh tính đồng nhất giữa các chương | 7 cột theo chương |
| 5. Kiểm định tài liệu tham khảo, trích dẫn và đối chiếu trùng lặp | 5.1: Nội dung kiểm, Kết quả · 5.2: Kết quả tra, Số tài liệu; Số, Tài liệu ghi trong luận văn, Kết quả tra · 5.3: Thông số, Giá trị |
| 6. Kiểm định tính nhất quán số liệu và thống kê | Phép kiểm, Đã kiểm, Lệch, Trạng thái · Loại, Vị trí, Ghi trong bài, Tính lại / nhận xét |
| 7. Kết quả đọc thẩm định bằng mắt (chuyên gia) | 7.1: Người đọc, Chức danh đơn vị, Ngày đọc, Mức, Lý do, Độc lập · 7.2: Vị trí, Trích dẫn, Dấu vết, Mức độ, Cách giải thích khác |
| 8. Các cách giải thích khác và yếu tố gây báo oan đã xét | Tình huống, Trạng thái, Căn cứ / ghi chú (11 tình huống cố định, thêm được dòng) |
| 9. Câu hỏi vấn đáp làm rõ với tác giả và yêu cầu minh chứng | Danh sách đánh số · Minh chứng, Trạng thái (6 minh chứng cố định, thêm được dòng) |
| 10. Hạng mục chưa xác minh, giới hạn báo cáo và kiến nghị tiếp theo | 10.1: Hạng mục chưa xác minh, Lý do; Việc cần làm, Người phụ trách, Thời hạn · 10.2 Giới hạn và độ tin cậy: Nội dung, Số đo và cách hiểu · 10.3 Chuỗi giám sát và lưu giữ dữ liệu: Thông tin, Giá trị · ba ô chữ ký |
| Phụ lục. Danh sách đầy đủ các phát hiện bị rút gọn | STT, Mục, Vị trí, Nội dung |

Bảng ở 2.1, 2.2, 3, 5.2, 6 chỉ hiện một số dòng đầu và luôn ghi "Hiển thị N / Tổng số M phát hiện". Khi M > N, toàn bộ M dòng nằm ở Phụ lục.

## Bản sơ bộ và báo cáo chính thức
Mặc định là bản sơ bộ, ghi ở đầu trang và chân trang, kèm số điều kiện còn thiếu. `--chinh-thuc` chỉ xuất khi đủ:

1. Tên cơ quan, mã hồ sơ, ngành, người chạy.
2. Nhật ký và `ket_qua.json` nguyên vẹn.
3. Đã đọc bằng mắt; có mức cuối. Từ mức 2, hoặc có vi phạm liêm chính đã xác minh: hai người đọc độc lập hợp lệ.
4. Từ mức 1: đã xét đủ 11 tình huống báo oan.
5. Đã khai việc dùng AI đám mây; nếu có thì đủ ẩn danh và văn bản cho phép.
6. Không dẫn điều khoản khi chưa đối chiếu Công báo và quy định nội bộ.

Câu "do AI viết", "X% AI", "gian lận", "chắc chắn" bị chặn ở **cả bản sơ bộ**.

## Điền `nhan_xet.json`
Chạy `python3 scripts/nhan_xet.py --mau nhan_xet.json` để có tệp trống. Thiếu trường thì script điền mặc định và nhắc; sai kiểu hoặc sai giá trị thì dừng, báo đúng trường sai. Mức cuối khác mức sơ bộ mà thiếu `ly_do_muc` thì báo cáo ghi rõ "Chưa ghi lý do — phải bổ sung trước khi ký".
