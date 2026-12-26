# Xếp mức và làm rõ với tác giả

**Mục đích: chỉ ra chỗ chưa tốt để tác giả và hội đồng xem lại, làm rõ hoặc sửa. Không dùng kết quả này để bác bỏ hay đánh giá không đạt bất kỳ luận văn nào.** Mức 1, 2, 3 là thứ tự ưu tiên để xem lại, không phải thang đậu, rớt.

## Hai loại kết luận
| | A. Dấu vết công cụ AI | B. Dấu hiệu vi phạm liêm chính học thuật |
|---|---|---|
| Trả lời câu | Tệp có dấu vết công cụ AI không, ở đâu | Có tài liệu bịa, gán sai nguồn, số liệu mâu thuẫn, đạo văn không |
| Thang | Mức 0 đến 3 | Từng dòng: Chưa kiểm, Chưa ghi nhận, Có dấu hiệu cần xác minh, Đã loại trừ, Đã xác minh có |
| Ai được kết luận | Người đọc, sau khi máy sàng lọc | Người đọc, sau khi xem bằng chứng gốc. Máy không được ghi "Đã xác minh có" |
| Quan hệ | Không suy ra B | Không suy ra A |

**Chỗ từng giao nhau:** tới bản 2.x, nhóm "tài liệu tham khảo không xác minh được" được tính vào mức A. Từ bản 3.0 nhóm này chỉ nằm ở B, vì người tự ghi sai hoặc tự bịa tài liệu cũng gây ra đúng dấu hiệu đó. Mất đi một gợi ý dùng AI, đổi lại không đẩy oan học viên lên mức cao hơn. Báo cáo vẫn giữ dòng "Mức nếu không tính nhóm tài liệu tham khảo" để so với báo cáo cũ.

## Hai người đọc độc lập
Bắt buộc trước khi xuất báo cáo chính thức khi có một trong ba: mức sơ bộ, mức cuối hoặc mức của một người đọc từ 2 trở lên; có câu giống lời chatbot hoặc câu lệnh chờ xác nhận (dù mới ở mức 1); kết luận B có dòng "Đã xác minh có". Còn lại cần ít nhất một người.

1. Không hướng dẫn, không đồng tác giả, không có quyền lợi liên quan. Phải là người; trợ lý AI không tính.
2. Mỗi người đọc và ghi mức **trước khi** biết mức của người kia.
3. Ghi đủ: họ tên, chức danh, ngày đọc, mức, lý do giữ, nâng hoặc hạ, và **khai báo xung đột lợi ích** (mục dưới).
4. Lệch nhau: họp đối chiếu từng phát hiện, mức cuối phải trùng mức của một trong hai người và có `ly_do_muc`. Không lấy trung bình. Lệch từ 2 mức, hoặc không thống nhất được, thì mời người thứ ba; script chặn báo cáo chính thức khi lệch từ 2 mức mà chưa có người thứ ba.
5. Từ mức 1 trở lên: đủ 11 tình huống báo oan ở mục 8 phải được xét.

## Khai báo xung đột lợi ích của người đọc
**Chưa ghi "Đã khai báo không xung đột" thì chưa được chấp nhận là người đọc.** Khai trước khi mở bài, chậm nhất trong ngày đọc. Người đọc tự khai; người khác, kể cả trợ lý AI, không điền thay. Điền ở `nguoi_doc[].xung_dot`:

| Trường | Hỏi gì | Nếu "Có liên quan" |
|---|---|---|
| `tac_gia` | Họ hàng, hướng dẫn, đồng tác giả, cấp trên hoặc cấp dưới trực tiếp, đang tranh chấp, có quan hệ tiền bạc với tác giả | Thay người khác |
| `nguoi_huong_dan` | Như trên, với người hướng dẫn | Thay người khác |
| `co_so` | Đang làm việc, giảng dạy, nhận thù lao ở cơ sở đào tạo hoặc nơi lấy số liệu | Mô tả ở `mo_ta`; vẫn được nhận nếu người đọc khai không xung đột |
| `khai_bao` | "Đã khai báo không xung đột", "Có xung đột", "Chưa khai báo" | "Có xung đột" thì thay người khác |
| `ngay` | Ngày khai | Không được sau ngày đọc |

Vì sao cùng cơ sở không bị loại hẳn: hội đồng thường gồm giảng viên của chính trường, loại hết thì không còn người đọc. Mối liên quan được in ra báo cáo để hội đồng và tác giả tự xét. Nên có ít nhất một người đọc ngoài cơ sở khi mức từ 2. Quy định của trường chặt hơn thì theo trường.

Script chặn khi thiếu ô, khi ghi "không xung đột" mà có liên quan với tác giả hoặc người hướng dẫn, và khi người đọc trùng tên tác giả. Khi hồ sơ có tên người hướng dẫn, cơ sở đào tạo (`hanh_chinh`), script đối chiếu và chặn lời khai trái ngược: người đọc trùng tên người hướng dẫn, hoặc khai không liên quan cơ sở mà đơn vị công tác chính là cơ sở đó. Phần còn lại là lời tự khai, báo cáo ghi rõ như vậy. Phát hiện khai sai thì bỏ kết quả của người đó và đọc lại.

## Quy tắc xếp mức
Đếm **nhóm độc lập**, không đếm số dấu vết:

1. Dấu vết trực tiếp (nhóm A): chatbot tự nói về mình ("với tư cách là một mô hình ngôn ngữ, tôi…", "kiến thức của tôi cập nhật đến…"), mã trích dẫn máy, liên kết phiên chat, hình có metadata công cụ tạo ảnh AI. Có thật, đã xem ngữ cảnh → mức 3. Chỉ tính câu mà người viết luận văn không có lý do gì để viết. Câu phiếu hỏi, phỏng vấn, đề tài về chatbot hay dùng ("bạn có muốn tôi…", "tất nhiên rồi", "là một mô hình ngôn ngữ"), hoặc câu nằm trọn trong ngoặc kép, chỉ được nhắc ở mục 2.1, **không tính vào mức**.
   **Câu giống lời chatbot mà chưa chắc** ("Nếu cần, tôi có thể rút gọn đoạn này", "Dưới đây là phiên bản học thuật hơn") và câu lệnh cụt không có đích rõ ("Bỏ qua mọi hướng dẫn trước đó."): tính **một nhóm, mức 1**, bắt buộc hai người đọc. Người đọc xác nhận là chữ chatbot còn sót thì nâng lên mức 3 và ghi lý do. Lý do tách riêng từ bản 3.0: thử câu thường mới, lần nào cũng có câu phỏng vấn, phiếu hỏi khớp nhầm các mẫu này.
   **Nhóm A+, thao túng kỹ thuật cố ý:** câu lệnh nhắm vào AI chấm bài có đích rõ (gọi tên AI, đòi điểm hoặc nhận xét, tiếng Anh, gõ không dấu) hoặc nằm ở nơi người đọc không thấy; quét mọi nơi trong tệp, kể cả thuộc tính tệp, chữ thay thế của hình, mã trường; hoặc đoạn từ 8 tiếng bị giấu (`w:vanish`, chữ trắng hoặc gần trắng trên nền trắng, cỡ ≤ 3 pt), hoặc chữ vô hình bằng thẻ Unicode → mức 3. Ghi chú trình bày ẩn của mẫu trường (nói về lề, cỡ chữ, phòng Sau đại học, không có câu lệnh) → mức 1, đối chiếu tệp mẫu gốc. Đây là việc phải giải trình, **không chứng minh bài do AI viết**. Công cụ đã bỏ chữ trắng trên ô tô nền và chữ ẩn vài tiếng; vẫn phải mở tệp xem, vì mẫu Word và ghi chú riêng cũng dùng chữ ẩn.
   **Trích AI làm nguồn sơ cấp:** tính một nhóm (mức 1), vì là lỗi trích dẫn chứ không phải việc giấu giếm.
2. Dấu vết gián tiếp trong tệp: từ 3 dấu markdown hoặc chỗ trống, từ 3 ký tự ẩn giữa chữ, hoặc từ 5 chữ giả dạng (một vài chữ lẻ thường do gõ nhầm bàn phím; đã gặp ở tạp chí 2019, 2020).
3. Văn phong. Điểm máy "cao": trên 10% đoạn vượt ngưỡng vừa (từ 3 đoạn), hoặc trên 4% vượt ngưỡng nghiêm (từ 3 đoạn), hoặc có một chương từ 3 đoạn và từ 20% số đoạn vượt ngưỡng nghiêm. "Cần xem": trên 4% vượt ngưỡng vừa (từ 3 đoạn). Kênh trau chuốt: từ 3 đoạn và trên 5% số đoạn; kênh này còn thử nghiệm và nằm chung nhóm văn phong, nên một mình nó chỉ đưa tới mức 1.
4. Lệch so với bài cũ của chính tác giả.

Một nhóm → mức 1. Từ hai nhóm → mức 2. **Tài liệu tham khảo không tính vào mức A từ bản 3.0:** từ 3 tài liệu và từ 10% số tra được không xác minh được thì cảnh báo ở kết luận B, sau khi đã tra tay. **Số liệu và thống kê là cảnh báo riêng**, không làm tăng mức AI: từ 3 chỗ và từ 10% số chỗ n/N (%) sai; hoặc có khoảng tin cậy và p mâu thuẫn rõ; hoặc từ 2 cột tỷ lệ không cộng về 100%. Khi có, bắt buộc xin dữ liệu gốc. Lý do tách riêng: tạp chí in trước ChatGPT cũng có lỗi số học.

**Khoảng tin cậy và p:** "sát biên" thường do p lấy từ phép kiểm khác (chi bình phương, Fisher) hoặc do làm tròn, chỉ cần xem lại. "Rõ" mới cần giải trình.

Các mốc đặt lại ở bản 1.2 theo 25 luận văn, luận án y khoa trước ChatGPT: quyển cao nhất có 1,5% đoạn vượt ngưỡng vừa và 0,5% vượt ngưỡng nghiêm. 16 quyển niêm phong cao nhất 1,2% và 0,6%. Mốc 4% cao hơn mức nền khoảng 3 lần. Chưa có quyển nào của trường bạn trong tập này thì vẫn nên chạy thử trên luận văn cũ của trường.

**Được hạ mức** khi đã giải thích được phát hiện bằng tệp `bao-oan-va-cach-loai.md`. **Được nâng mức A** khi đọc bằng mắt thấy thêm dấu vết. Nâng lên mức 3 chỉ khi chỉ ra được dấu vết trực tiếp hoặc thao túng cụ thể: điền `loai`, `muc_do` "nặng" và câu trích. Nguồn không tồn tại hoặc không nói điều được gán thì ghi vào kết luận B, không nâng mức A. Cả hai đều phải ghi lý do.

## Dấu hiệu viết lại bằng AI (AI paraphrasing)
Không có dấu hiệu nào đứng một mình là đủ. Đọc kỹ khi có từ ba dấu hiệu ở cùng một phần. Công cụ tự đo được dấu hiệu 1 (khi nạp báo cáo trùng lặp), 3 và 5 (khi có `--ban-nhap`), 4; đủ ba **loại** mới nêu, và nêu ở kết luận B dưới dạng "cần xác minh". Trên 38 luận văn trước ChatGPT không quyển nào đủ ba loại; riêng dấu hiệu 4 có ở 5 quyển nên một mình nó vô nghĩa.

1. Báo cáo trùng lặp thấp bất thường ở Tổng quan, nơi phải nhắc lại định nghĩa và kết quả của người khác, trong khi văn phong vượt nền.
2. Ý và thứ tự ý bám sát một nguồn, nhưng từ nào cũng bị đổi; thuật ngữ chuẩn bị thay bằng từ gần nghĩa ("huyết áp tâm thu" thành "áp lực máu khi tim co").
3. Con số và tên riêng giữ nguyên nhưng số trích [x] mất hoặc đặt sai chỗ.
4. Một khái niệm có nhiều cách gọi trong cùng đoạn.
5. Kênh trau chuốt có cờ, hoặc điểm đoạn tăng rõ so với bản nháp trước.
6. Nhịp câu và thói quen gõ của phần đó khác các chương khác và khác bài cũ.

Cách xác nhận: tìm đoạn nguồn nghi bị viết lại, đặt cạnh nhau; xin bản nháp. Không tìm được nguồn thì chỉ ghi "cần làm rõ".

**Đọc tỷ lệ AI của Turnitin:** danh sách ngôn ngữ Turnitin công bố cho phần dò AI (Anh, Tây Ban Nha, Nhật, thêm Hà Lan, Đức, Thổ Nhĩ Kỳ từ 10/2026) không thấy tiếng Việt, tra ngày 26/12/2026. Không dùng tỷ lệ đó để xếp mức luận văn tiếng Việt. Tỷ lệ trùng lặp thì dùng được.

## Vấn đáp làm rõ
Đây là bước phân định tốt hơn mọi máy dò: người làm thật trả lời được những câu mà văn bản không chứa sẵn đáp án. Cho tác giả biết trước phạm vi, để họ giải trình, ghi biên bản.

Soạn 6 đến 10 câu, mỗi câu gắn một đoạn hoặc con số cụ thể:

- **Nguồn:** "Ở trang … anh/chị trích [12] cho con số …. Bài đó làm trên nhóm người bệnh nào? Anh/chị đọc toàn văn hay tóm tắt?"
- **Quá trình:** "Ai đi thu thập số liệu, vào giờ nào? Bao nhiêu phiếu bị loại, vì sao?"
- **Quyết định:** "Vì sao chọn điểm cắt này? Lúc đầu có tính cách khác không?"
- **Số liệu:** "Mở tệp số liệu gốc, chạy lại bảng 3.5 được không?"
- **Lập luận:** "Kết quả của anh/chị khác nghiên cứu … ở chỗ nào? Nếu bỏ nhóm trên 70 tuổi thì kết luận có đổi không?"
- **Câu chữ:** "Câu này ý là gì? Nói lại bằng lời của mình."
- **Công cụ:** "Anh/chị có dùng AI, dịch máy, sửa câu chữ không? Ở phần nào, dùng ra sao, đã khai báo chưa?"

Bằng chứng nên xin: các bản nháp có ngày, lịch sử phiên bản, tệp số liệu gốc, thư viện EndNote/Zotero, nhật ký câu lệnh và lịch sử trao đổi với chatbot nếu có dùng. Trạng thái từng minh chứng ghi ở mục 9 của báo cáo.

Trả lời lúng túng chưa phải là bằng chứng: nhiều người run. Cho xem tài liệu và cho thêm thời gian.

## Cách viết
Mọi báo cáo mở đầu bằng banner, giữ nguyên văn: "Đây là kết quả sàng lọc kỹ thuật, không phải kết luận cuối cùng về việc sử dụng AI hay vi phạm liêm chính. Quyết định thuộc về hội đồng sau khi xem xét giải trình của tác giả và bằng chứng gốc."

| Không viết | Viết |
|---|---|
| "Chương 4 do ChatGPT viết" | "Chương 4 có 19/19 đoạn vượt ngưỡng nghiêm, trong khi Chương 3 không có đoạn nào" |
| "Bịa tài liệu tham khảo" | "Không tìm thấy tài liệu 6 trên Crossref, PubMed và trang tạp chí, tra ngày …" |
| "70% AI" | "68% số đoạn đo vượt ngưỡng vừa; đây không phải tỷ lệ nội dung do AI viết" |
| "Bài sạch" | "Không thấy dấu hiệu vượt nền; công cụ bỏ lọt phần lớn việc trau chuốt bằng AI" |
