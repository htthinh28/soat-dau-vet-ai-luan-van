# Căn cứ và khai báo

## Cổng pháp lý: đọc trước khi dẫn bất kỳ điều khoản nào
**Tình trạng của tệp này: Chưa đủ điều kiện dẫn điều khoản.** Các điều, khoản dưới đây là ghi chú tra cứu nội bộ do trợ lý AI đọc. Không chép vào báo cáo chính thức khi chưa có người đối chiếu.

Trước khi dẫn, một người có trách nhiệm phải:
1. Mở bản đăng Công báo, đọc đúng điều, khoản, điểm; kiểm văn bản sửa đổi, thay thế và thời điểm áp dụng cho khóa học đó.
2. Lấy quy định nội bộ của cơ sở về liêm chính và dùng AI đang có hiệu lực, ghi ngày.
3. Điền `phap_ly` trong `nhan_xet.json`: `doi_chieu_cong_bao`, `quy_dinh_noi_bo` (dd/mm/yyyy), `nguoi_doi_chieu` (họ tên đầy đủ), `vai_tro_doi_chieu` (chức danh, đơn vị), `dieu_khoan_dan`.

**Cổng này chạy thế nào.** Người đối chiếu không bắt buộc để ra báo cáo; chỉ bắt buộc nếu muốn điều khoản được in ra. Báo cáo chính thức chỉ được dẫn điều khoản khi `phap_ly` có đủ **bốn thứ**: ngày đối chiếu Công báo, ngày quy định nội bộ, họ tên và chức danh một người thật.

| Tình huống | Bản sơ bộ | Bản chính thức |
|---|---|---|
| Không dẫn điều khoản nào | Xuất bình thường | Xuất bình thường, ghi "Chưa đủ điều kiện dẫn điều khoản" |
| Có dẫn, thiếu một trong bốn thứ, hoặc tên là tên AI | Thay bằng câu giữ lại | Thay bằng câu giữ lại, vẫn xuất |
| Có dẫn, đủ bốn thứ | In | In kèm tên, chức danh, hai ngày |

Script chỉ kiểm được là các ô đã điền và không phải tên AI. **Script không biết người đó có mở bản Công báo thật hay không**; người ký báo cáo chịu trách nhiệm về việc này. Trợ lý AI không được điền thay.

Đủ thì báo cáo ghi: **"đã đối chiếu bản Công báo ngày … và quy định nội bộ của cơ sở ngày …"**. Thiếu một ngày, hoặc thiếu họ tên, chức danh người đối chiếu, thì báo cáo ghi **"Chưa đủ điều kiện dẫn điều khoản"** và script giữ lại, không in điều khoản.

| Văn bản | Bản Công báo | Tình trạng đối chiếu của skill |
|---|---|---|
| Thông tư 49/2026/TT-BGDĐT | Số 421, ngày 20/07/2026: https://congbao.chinhphu.vn/van-ban/thong-tu-so-49-2026-tt-bgddt-470007/66964.htm | Trợ lý AI đã xem trực tiếp trang Công báo ngày 26/12/2026: Điều 10, khoản 3 Điều 18, Điều 22 khớp phần ghi dưới đây. **Chưa có người đối chiếu** |
| Thông tư 53/2026/TT-BGDĐT | Số 447, ngày 28/07/2026: https://congbao.chinhphu.vn/van-ban/thong-tu-so-53-2026-tt-bgddt-470098/67203.htm | Trợ lý AI đã xem trực tiếp trang Công báo ngày 26/12/2026: Điều 1, khoản 7 Điều 10, khoản 4 Điều 21, Điều 23, Điều 26, Điều 34. **Chưa có người đối chiếu** |
| Thông tư 95/2026/TT-BGDĐT | Chưa tra số Công báo; bản có dấu trên cổng Chính phủ: https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/11/95-bgddt.signed.pdf | Trợ lý AI đã xem trực tiếp Điều 17 đến 25 ngày 26/12/2026. **Chưa có người đối chiếu** |
| Thông tư 23/2021/TT-BGDĐT, 18/2021/TT-BGDĐT | Công báo số 809 + 810 và 669 + 670; chưa ghi được đường dẫn trực tiếp, tra theo số Công báo | Trợ lý AI đã xem các điều nêu ở bảng dưới. **Chưa có người đối chiếu** |
| Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15; Nghị định 356/2025/NĐ-CP | Chưa tra số Công báo | Nghị định: trợ lý AI đọc bản trên cơ sở dữ liệu văn bản của Bộ Tư pháp. Luật: mới đọc tên điều ở trang thứ cấp. **Chưa có người đối chiếu** |

## Thông tư 49/2026/TT-BGDĐT
Ban hành 30/06/2026, hiệu lực từ 15/08/2026 (khoản 1 Điều 22). Tóm tắt nội dung liên quan:

- **Khoản 1 Điều 10:** dùng công nghệ, AI phải trung thực, minh bạch, phản ánh đúng năng lực, kiểm chứng và giải trình được. AI là công cụ hỗ trợ, không thay trách nhiệm học thuật.
- **Khoản 2 Điều 10**, hành vi vi phạm: a) dùng công nghệ, AI để gian lận; b) đạo văn, dùng trái phép tài liệu, dữ liệu; c) giả mạo, làm sai lệch dữ liệu, kết quả; d) nhờ làm hộ, làm thay; **đ) không công bố hoặc công bố không đầy đủ việc dùng AI khi có yêu cầu theo quy định nội bộ và pháp luật**; e) hành vi khác theo quy định.
- **Điểm a khoản 3 Điều 10:** cơ sở phải ban hành quy định nội bộ về liêm chính, trong đó có quy trình xử lý.
- **Điểm b khoản 3 Điều 13; Điều 17** (đọc qua công cụ, trang thứ cấp, 26/12/2026): dùng dữ liệu và AI phải tôn trọng quyền riêng tư, bảo vệ dữ liệu cá nhân của người học; cơ sở phải phân công trách nhiệm, kiểm soát quyền truy cập, truy vết được, bảo đảm an ninh dữ liệu. Liên quan trực tiếp tới việc giữ `ket_qua.json` và báo cáo.
- **Điểm e khoản 3 Điều 18:** quy định nội bộ phải có quy định hoặc bộ quy tắc ứng xử về dùng AI.

**Hệ quả khi soát**
1. Dùng AI không mặc nhiên là vi phạm. Tài liệu bịa, số liệu sai lệch thuộc điểm b, c; không khai báo chỉ thuộc điểm đ **khi có yêu cầu**. Phải xin quy định nội bộ của trường trước.
2. Luận văn nộp trước 15/08/2026 xét theo quy định có hiệu lực khi đó.
3. Điều 1 và Điều 2 nói chung về cơ sở giáo dục đại học, giáo dục nghề nghiệp, **không nêu đích danh** thạc sĩ, tiến sĩ, chuyên khoa I, II. Với đào tạo chuyên khoa, hỏi phòng Sau đại học quy định áp dụng, đừng tự suy.

**Mức xác minh:** Điều 10, khoản 3 Điều 18 và Điều 22 đã xem trên bản đăng Công báo số 421, ngày 26/12/2026; các điều khác đọc qua công cụ tóm tắt. **Chưa có người đối chiếu và chưa kiểm văn bản sửa đổi sau đó.** Trước khi dẫn điều, khoản vào biên bản phải mở bản chính thức.

## Quy chế đào tạo thạc sĩ, tiến sĩ: chọn đúng văn bản theo khóa
**Thông tư 53/2026/TT-BGDĐT** (ban hành và có hiệu lực 30/06/2026, Công báo số 447 ngày 28/07/2026) đã **thay thế** Thông tư 23/2021/TT-BGDĐT (thạc sĩ) và Thông tư 18/2021/TT-BGDĐT (tiến sĩ). Đã được sửa đổi một phần bởi Thông tư 95/2026/TT-BGDĐT (ban hành và có hiệu lực 11/11/2026; riêng Điều 1 đến 9 từ 01/01/2027). **Điều 19 của Thông tư 95 sửa điều khoản chuyển tiếp**, nên bảng dưới theo bản đã sửa.

| Người học | Quy chế áp dụng |
|---|---|
| Khóa có thông báo tuyển sinh **trước 01/01/2027** | Tiếp tục theo TT 23/2021 (thạc sĩ), TT 18/2021 (tiến sĩ) cho tới khi hoàn thành khóa học: khoản 1 Điều 34 Quy chế kèm TT 53/2026, sửa bởi khoản 1 Điều 19 TT 95/2026 |
| Khóa có thông báo tuyển sinh từ 01/01/2027 | Quy chế kèm TT 53/2026, đã sửa bởi TT 95/2026 |
| Đã trúng tuyển, nhập học trước 01/01/2027 | Cơ sở đào tạo có thể quyết định áp dụng một số khoản của quy chế mới nếu có lợi cho người học: khoản 6 Điều 34 (bổ sung). Hỏi phòng Sau đại học |
| Chuyên khoa I, chuyên khoa II, bác sĩ nội trú | Quy chế kèm TT 53/2026 **không áp dụng** với chương trình đào tạo chuyên sâu cấp văn bằng bác sĩ nội trú, bác sĩ chuyên khoa (khoản 3 Điều 1). Hỏi phòng Sau đại học quy định đang dùng |

Về liêm chính, Quy chế kèm TT 53/2026 quy định: cơ sở đào tạo quy định trường hợp buộc thôi học khi vi phạm liêm chính học thuật (khoản 7 Điều 10); nghiên cứu sinh cam kết liêm chính về công bố và kết quả dùng trong luận án (điểm d khoản 4 Điều 21); luận án chỉ được bảo vệ khi không vi phạm liêm chính và đáp ứng kiểm soát trùng lặp **theo quy định của cơ sở** (điểm a khoản 1 Điều 23); xử lý khi phát hiện đạo văn, vi phạm liêm chính (điểm c khoản 2 Điều 26). Phần đã xem không đặt ngưỡng phần trăm trùng lặp hay phần trăm AI.

Với khóa còn theo quy chế cũ:

| Văn bản | Điều về liêm chính |
|---|---|
| TT 23/2021 (thạc sĩ), Công báo số 809 + 810 | Luận văn tuân thủ quy định của cơ sở về liêm chính học thuật (điểm c khoản 2 Điều 8). Buộc thôi học, thu hồi bằng trong ba trường hợp: gian lận; dùng kết quả của người khác hoặc sao chép, trích dẫn sai mà bỏ phần đó đi thì luận văn không đạt; nhờ, thuê làm hộ (khoản 3 Điều 16). Cơ sở quy định chi tiết việc xử lý (khoản 4 Điều 16), giám sát chống sao chép (điểm c khoản 1 Điều 17) |
| TT 18/2021 (tiến sĩ), Công báo số 669 + 670 | Nghiên cứu sinh tuân thủ quy định của cơ sở về liêm chính, ghi nhận và trích dẫn đầy đủ (khoản 4 Điều 12). Thu hồi bằng khi sao chép, trích dẫn sai mà bỏ phần đó đi thì luận án không đạt (điểm b khoản 5 Điều 21). Cơ sở giám sát chống sao chép, đặt chế tài (điểm d khoản 1 Điều 22) |

Hai quy chế cũ ban hành trước ChatGPT; các điều ở bảng trên không nhắc tới AI. Muốn coi việc dùng AI là vi phạm thì phải dựa vào quy định của cơ sở đào tạo.

**Mức xác minh (26/12/2026):** các điều nêu trên đã xem trực tiếp trên bản Công báo (TT 53/2026) và bản có dấu (TT 95/2026, Điều 17 đến 25). Các điều của TT 23/2021, TT 18/2021 trong bảng trên cũng đã xem trên trang Công báo điện tử; phần còn lại của hai văn bản này chưa đọc hết. Các điều khác đọc qua công cụ tóm tắt. Mọi trích dẫn vào biên bản phải do người mở lại bản chính.

## Tham chiếu chuẩn quốc tế
**Chỉ để tham khảo.** Các chuẩn này không thay pháp luật Việt Nam và quy định nội bộ của cơ sở đào tạo; khác nhau thì theo pháp luật và quy định nội bộ. Phần lớn viết cho bài báo hoặc dự án nghiên cứu, không viết cho luận văn. Không dùng một mình để kết luận ai vi phạm.

**Chỉ được dẫn vào báo cáo sau khi có người đối chiếu.** Người đó mở bản gốc, rồi điền `phap_ly.chuan_quoc_te` (tên chuẩn, phiên bản, mục, ngày) cùng họ tên, chức danh ở `nguoi_doi_chieu`, `vai_tro_doi_chieu`. Việc này không bắt buộc: chưa có thì báo cáo vẫn xuất, tên chuẩn được thay bằng "[chuẩn quốc tế chưa đối chiếu: giữ lại]".

Bảng dưới do trợ lý AI đọc qua công cụ tóm tắt ngày 26/12/2026. **Chưa có người đối chiếu.**

| Chuẩn | Phiên bản đã xem | Điểm liên quan |
|---|---|---|
| **COPE, Authorship and AI tools** (tuyên bố lập trường) | Rà soát 13/02/2023; trang ghi Version 1 đăng 20/08/2024. https://doi.org/10.24318/cCVRZBms | AI không được là tác giả. Dùng AI để viết, tạo hình, thu thập hoặc phân tích dữ liệu thì khai công cụ nào, dùng ra sao. Tác giả chịu trách nhiệm toàn bộ |
| **ICMJE Recommendations, mục V.A** | Cập nhật 01/2026. https://www.icmje.org/recommendations/browse/artificial-intelligence/ai-use-by-authors.html | Khai có dùng AI hay không và dùng ra sao; không ghi AI là tác giả; không dùng nội dung AI làm nguồn sơ cấp; không khai có thể phải đính chính, có trường hợp bị coi là sai phạm |
| **The European Code of Conduct for Research Integrity** (ALLEA) | Bản sửa đổi 2023, tháng 6/2023. https://doi.org/10.26356/ECOC | 3.1: sai phạm gồm bịa đặt, làm sai lệch, đạo văn; giấu việc dùng AI và tự đạo văn thuộc nhóm hành vi không chấp nhận được. 3.2: suy đoán vô tội, khai báo xung đột lợi ích, giữ kín, cho người bị nêu biết đủ nội dung và được trả lời. 2.8: người thẩm định cũng phải công khai việc dùng AI |
| **ERA Living Guidelines on the responsible use of generative AI in research** (Ủy ban châu Âu, Diễn đàn ERA) | **Bản thứ tư, 15/10/2026**; dự kiến sửa tiếp quý 3/2027. https://research-and-innovation.ec.europa.eu/document/download/2b6cf7e5-36ac-41cb-aab5-0d32050143dc_en?filename=ec_rtd_ai-guidelines.pdf | Không ràng buộc; tự ghi là đứng sau pháp luật và quy định của cơ sở. Khai việc dùng AI ở mức đáng kể; sửa chính tả, ngữ pháp thường không cần khai. Không đưa bản thảo chưa công bố, dữ liệu nhạy cảm, dữ liệu người khác lên hệ thống ngoài khi chưa có bảo đảm. Người thẩm định không giao việc phán xét cho AI. Có nói tới câu lệnh ẩn trong hồ sơ. Không thấy khuyến nghị nào về máy dò AI |
| **WAME, Chatbots and Scholarly Manuscripts** | Sửa 31/05/2023. https://wame.org/page3.php?id=106 | Chatbot không được là tác giả; tác giả phải minh bạch khi dùng |

"Living" nghĩa là tài liệu được sửa thường xuyên: trong năm 2026 hướng dẫn ERA đã có hai bản (tháng 5 và tháng 10). Luôn mở lại bản đang có hiệu lực và ghi đúng phiên bản.

## Kết luận B theo bốn nhóm hành vi
Khung của skill để báo cáo dễ đọc, **không phải phân loại của một văn bản duy nhất**. Ba nhóm đầu là định nghĩa sai phạm nghiên cứu ở mục 3.1 European Code of Conduct 2023, trùng với định nghĩa của Hoa Kỳ (42 CFR Part 93). Nhóm thứ tư: cùng mục 3.1 xếp việc giấu dùng AI là hành vi không chấp nhận được, **không** xếp ngang ba nhóm đầu; COPE, ICMJE, WAME yêu cầu khai báo; ở Việt Nam là điểm đ khoản 2 Điều 10 TT 49/2026, chỉ khi có yêu cầu.

| Nhóm | Dòng kết luận B | Công cụ chỉ ra được | Người phải làm trước khi ghi "Đã xác minh có" |
|---|---|---|---|
| Bịa đặt (Fabrication) | Tài liệu, dữ liệu, kết quả không có thật | Tài liệu không tìm thấy, năm ở tương lai | Tra tay lần hai, xin toàn văn, xin số liệu gốc |
| Làm sai lệch (Falsification) | Số liệu, trích dẫn bị sửa khác nguồn | n/N, GRIM, khoảng tin cậy và p, tập, trang | Chạy lại trên dữ liệu gốc; mở bài gốc |
| Đạo văn, tự đạo văn, viết lại bằng AI (Plagiarism) | Trùng nguồn, trùng bài cũ, viết lại không ghi nguồn | Mục 5.3, 5.4, 5.5 | Đặt hai đoạn cạnh nhau; xem quy định của trường về dùng lại bài của chính mình |
| Không khai báo dùng AI (Undisclosed AI use) | Có dấu vết công cụ AI mà không khai báo | Dấu vết trực tiếp ở kết luận A | Kiểm quy định có yêu cầu khai báo không; hỏi tác giả |

Tự đạo văn: European Code of Conduct xếp vào hành vi không chấp nhận được, tách khỏi đạo văn; nhiều nơi cũng xử lý khác nhau, và dùng lại bài đã đăng của chính đề tài thường được phép nếu ghi rõ. Theo quy định của trường.

Lỗi vô ý, khác biệt quan điểm khoa học không phải vi phạm. Công cụ không phân biệt được cố ý với vô ý.

## Trình tự bảo đảm quyền của tác giả
Khuyến nghị của skill, dựa trên các nguyên tắc ở mục 3.2 European Code of Conduct 2023; trường có quy trình riêng thì theo trường. **Tác giả được coi là không vi phạm cho tới khi có kết luận.**

1. **Báo cho tác giả** bằng văn bản: phát hiện nào, ở đâu, bằng chứng gì. Giao cả báo cáo, không chỉ kết luận.
2. **Cho thời gian giải trình** và nộp bản nháp, số liệu gốc, nhật ký câu lệnh. Chép nguyên văn lời giải trình vào mục 9.1.
3. **Người xét không có xung đột lợi ích,** và khai điều đó bằng văn bản trước khi đọc: không là người hướng dẫn, không là người tố cáo. Xem `quy-trinh-ket-luan.md`.
4. **Giữ kín** tới khi có kết luận; chỉ người có trách nhiệm được xem.
5. **Kết luận bằng văn bản, nêu lý do,** kể cả khi không có vi phạm. Có lời giải thích hợp lý chưa bị bác bỏ thì không kết luận vi phạm.
6. **Quyền khiếu nại:** ghi rõ nơi nhận, thời hạn. Giữ hồ sơ tới khi khiếu nại xong.

## Ma trận 3 tầng sử dụng AI (Đỏ, Vàng, Xanh)
**Khung tham khảo do skill đề xuất, không phải quy định pháp luật.** Không văn bản nào ở trên chia ba tầng như vậy. Trường có quy định riêng thì theo quy định đó và sửa trạng thái bằng trường `ma_tran_ai`.

| Số | Tầng | Việc dùng AI | Căn cứ gần nhất |
|---|---|---|---|
| 1 | ĐỎ | Tạo hoặc sửa số liệu, hình ảnh kết quả nghiên cứu | TT 49/2026, điểm c khoản 2 Điều 10 |
| 2 | ĐỎ | Tạo tài liệu tham khảo không có thật | TT 49/2026, điểm c khoản 2 Điều 10; ICMJE V.A |
| 3 | ĐỎ | Viết thay phần nội dung rồi nộp như của mình | TT 49/2026, điểm a khoản 2 Điều 10. Điểm d (nhờ làm hộ, làm thay) có áp dụng cho việc nhờ máy hay chỉ nhờ người: văn bản không nói rõ, hỏi pháp chế của cơ sở |
| 4 | ĐỎ | Dùng nội dung AI làm nguồn sơ cấp, ghi AI là tác giả | ICMJE V.A; COPE; WAME |
| 5 | ĐỎ | Giấu chữ, chèn câu lệnh để qua mặt việc kiểm tra | TT 49/2026, điểm a khoản 2 Điều 10 (suy luận) |
| 6 | VÀNG | Viết lại, trau chuốt, dịch đoạn văn | TT 49/2026, điểm đ khoản 2 Điều 10: khai báo khi có yêu cầu; ICMJE V.A |
| 7 | VÀNG | Viết mã phân tích thống kê, tóm tắt tài liệu | Như trên; COPE |
| 8 | VÀNG | Tạo hình minh họa, sơ đồ | Như trên; COPE |
| 9 | XANH | Sửa chính tả, ngữ pháp | Theo quy định của trường; nên khai nếu dùng AI tạo sinh |
| 10 | XANH | Tìm tài liệu, gợi ý từ khóa | Theo quy định của trường; phải đọc bài gốc |

## Bảo vệ dữ liệu cá nhân
Ghi chú tra cứu, **chưa có người đối chiếu bản Công báo**. Không chép vào báo cáo khi chưa đối chiếu.

- **Luật 91/2025/QH15 và Nghị định 356/2025/NĐ-CP** cùng có hiệu lực từ 01/01/2026; Nghị định 356 thay Nghị định 13/2023/NĐ-CP (Điều 42).
- **Tình trạng sức khỏe là dữ liệu cá nhân nhạy cảm** (điểm d khoản 1 Điều 4 Nghị định 356). Luận văn y khoa có bệnh án minh họa, danh sách người bệnh là chứa loại dữ liệu này; họ tên, mã học viên của tác giả là dữ liệu cá nhân.
- **Xử lý bằng AI, xử lý tự động** (Điều 10), **điện toán đám mây** (Điều 12), **chuyển dữ liệu ra nước ngoài** (Điều 17, 18: phải lập hồ sơ đánh giá tác động) đều có nghĩa vụ riêng. Phần lớn AI đám mây đặt máy chủ ở nước ngoài: đây là lý do skill cấm đưa luận văn lên đó nếu chưa ẩn danh.
- Việc cơ sở đào tạo soát luận văn dựa trên căn cứ nào (đồng ý của người học, quy chế, hợp đồng đào tạo) do pháp chế của cơ sở xác định trước khi dùng.

## Chính sách dữ liệu
Đây là mặc định của skill, không phải quy định pháp luật. Đơn vị có quy định riêng thì theo đơn vị.

1. **Mặc định cục bộ.** Script chạy trên máy của đơn vị.
2. **Cấm để AI đám mây đọc nội dung luận văn, mọi ngành**, trừ khi đã ẩn danh hoàn toàn (tác giả, người hướng dẫn, người bệnh, địa danh suy ra được người, metadata tệp). Người dùng tự tải bài lên thì script vẫn chạy, AI không đọc nội dung. Từ bản 4.5 skill không đòi văn bản cho phép; đơn vị nào có quy định phải xin phép thì theo quy định đó.
3. **Dòng tài liệu tham khảo** gửi Crossref, PubMed, OpenAlex khi dùng `--tra-mang`. Script dừng danh mục ở đề mục mới đầu tiên, chỉ gửi dòng có năm, DOI hoặc PMID, và giữ lại dòng có dấu hiệu thông tin người bệnh. Đo trên 38 luận văn: giữ lại 58 trên 3.868 dòng, phần lớn là dòng vỡ do PDF. Các dòng gửi đi vẫn cho thấy đề tài; đơn vị cấm thì chạy ngoại tuyến.
4. **Lưu giữ.** `ket_qua.json`, `nhan_xet.json` và báo cáo sơ bộ lưu tối đa 90 ngày kể từ lúc chạy (`--luu-ngay` đổi được), rồi xóa. Đang khiếu nại, tố cáo thì giữ tới khi có kết luận cuối. `nhat_ky.jsonl` và báo cáo chính thức lưu theo thời hạn hồ sơ bảo vệ của cơ sở. Kiểm tệp quá hạn: `python3 scripts/giam_sat.py --het-han thu_muc` (chỉ liệt kê, người có trách nhiệm tự xóa).
5. **Quyền truy cập.** Người chạy, hai người đọc độc lập, chủ tịch và thư ký hội đồng. Tác giả được xem báo cáo về bài của mình để giải trình. Không gửi qua nhóm chat. Trên Linux, macOS script tự đặt tệp chỉ chủ sở hữu đọc được; **trên Windows phải tự đặt quyền thư mục**.

## Phiếu khai báo sử dụng AI (tác giả tự điền đúng sự thật)
Theo mẫu của trường nếu trường có mẫu riêng.

**Ghi chú:** khai theo đúng quy định nội bộ của trường; việc không khai báo chỉ là vi phạm khi quy định yêu cầu.

> **PHIẾU KHAI BÁO SỬ DỤNG TRÍ TUỆ NHÂN TẠO TRONG LUẬN VĂN**
> 1. Họ tên, mã học viên: …… Khóa, chuyên ngành: …… Người hướng dẫn: ……
> 2. Tên đề tài: ……
> 3. Tôi ☐ không sử dụng ☐ có sử dụng công cụ AI. Nếu có, kê đủ:
>
> | STT | Công cụ, phiên bản | Thời gian dùng | Phần luận văn (chương, trang) | Việc đã nhờ AI làm | Tôi đã kiểm tra, sửa thế nào | Có lưu câu lệnh và kết quả |
> |---|---|---|---|---|---|---|
> | 1 | …… | từ …… đến …… | …… | …… | …… | ☐ có ☐ không |
>
> 4. Tôi ☐ có ☐ không đưa dữ liệu nghiên cứu lên công cụ AI. Nếu có: loại dữ liệu ……, đã bỏ thông tin định danh ☐ rồi ☐ chưa, được phép của …… số ……
> 5. Tôi cam kết: không dùng AI để tạo hoặc sửa số liệu, tạo tài liệu tham khảo; đã đọc bài gốc của mọi tài liệu trích; không ghi AI là tác giả hay nguồn sơ cấp; chịu trách nhiệm về toàn bộ nội dung và sẽ cung cấp bản nháp, số liệu gốc, nhật ký câu lệnh khi hội đồng yêu cầu.
> 6. Ghi chú: khai theo đúng quy định nội bộ của trường; việc không khai báo chỉ là vi phạm khi quy định yêu cầu.
> 7. Ngày …… Người khai (ký, ghi rõ họ tên) …… Ý kiến người hướng dẫn ……

**Đoạn ngắn đặt trong luận văn:** "Trong quá trình thực hiện, tôi đã dùng [công cụ, phiên bản] từ [tháng/năm] đến [tháng/năm] để [việc cụ thể, ở phần nào]. Tôi đã kiểm tra toàn bộ nội dung, đối chiếu tài liệu tham khảo với bài gốc và chịu trách nhiệm về luận văn." Nếu không dùng: "Tôi không sử dụng công cụ AI tạo sinh trong luận văn này."
