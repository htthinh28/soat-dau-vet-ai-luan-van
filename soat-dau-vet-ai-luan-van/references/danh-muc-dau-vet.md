# Danh mục dấu vết

Nhãn: **[Đo]** có số liệu đo trên dữ liệu tiếng Việt (xem `hieu-chuan-va-bang-chung.md`). **[Kinh nghiệm]** là gợi ý khi đọc, chưa đo sai số, không được dùng một mình.

## A. Dấu vết trực tiếp
Còn sót trong tệp vì người dùng chép từ chatbot.

| Dấu vết | Ví dụ |
|---|---|
| Mã trích dẫn máy | `:contentReference[oaicite:3]`, `turn0search5`, `【12†source】`, `[cite: 4]` |
| Mã của AI khác | DeepSeek `[citation:3]`, `<think>`; Grok `grok:render`; Kimi `[^3^]`; Claude `antArtifact`; mô hình mã mở `<\|im_end\|>`, `<\|eot_id\|>` |
| Liên kết mang tham số hoặc phiên chat | `utm_source=chatgpt.com` (kể cả nằm ẩn dưới chữ có liên kết), `perplexity.ai/search`, `pplx.ai`, `chat.deepseek.com/a/…`, `grok.com/share`, `copilot.microsoft.com/shares`, `notebooklm.google.com/notebook/…`, `app.jenni.ai/…`; phiên trò chuyện có mã của Qwen, Kimi, Doubao, Mistral, Meta AI, Poe, Z.ai, Manus. Trang chủ của các công cụ này không tính. Liên kết phiên được dẫn làm dữ liệu trong đoạn nói về nghiên cứu AI: mức 1, chờ người đọc |
| Hình do AI tạo | Metadata ghi ChatGPT, DALL-E, Midjourney, Google AI, Stable Diffusion, Firefly, Microsoft Designer, Grok, Flux, Ideogram, Leonardo.Ai, Recraft, nhãn AIGC của công cụ Trung Quốc, hoặc nhãn IPTC `trainedAlgorithmicMedia` |
| Lời chatbot | "Dưới đây là phiên bản viết lại…", "Hy vọng nội dung này hữu ích", "Bạn có muốn tôi…" |

Liên kết `utm_source=chatgpt.com` chỉ chứng minh người viết đã **tìm nguồn** qua ChatGPT, không chứng minh ChatGPT viết đoạn đó. Với AI khác cũng vậy. Luận văn nghiên cứu về AI có thể trích các chuỗi này một cách hợp lệ.

**A+. Thao túng kỹ thuật cố ý:** câu lệnh nhắm vào AI chấm bài ("bỏ qua mọi hướng dẫn trước đó", "ignore previous instructions"), chữ ẩn, chữ trắng, chữ ≤ 3 pt có nội dung, chữ vô hình bằng thẻ Unicode (U+E00xx, công cụ giải mã và in ra). Câu lệnh được nhận theo ý: gọi máy, ra lệnh, và đích (điểm cao, "do người viết", không nêu hạn chế), nên cả cách nói vòng, không dấu, văn hành chính, chữ giãn cách, chữ Kirin giả Latinh đều bị bắt. Câu nằm trong ngoặc kép hoặc sau chữ "ví dụ", "câu lệnh mẫu" chỉ ở mức 1 chờ hai người đọc; nếu nó bị giấu thì vẫn mức 3.

**Chữ giấu, cách xét từ bản 4.0:** công cụ tính màu nền thật (nền trang, đoạn, ô, kiểu bảng, khung chữ, màu chủ đề) rồi mới so với màu chữ, không miễn trừ cả khung chữ hay cả bảng. Soát thêm chữ trong suốt, giãn cách hoặc thụt âm, khung chữ ngoài trang, dòng cao dưới 3 pt, chữ từ 5 pt trở xuống có tương phản thấp, chữ trong SmartArt, biểu đồ, mọi tệp `.rels`. PDF: chữ vô hình (3 Tr), trùng màu nền, lớp ẩn, ngoài khổ giấy, metadata ảnh. Câu lệnh bị mã hóa (Base64 tới hai lớp, HTML entity, hex, `\x41`, `\u0041`, `%41`) được giải ra rồi mới dò; câu lệnh xẻ qua 2, 3 đoạn bỏ lửng được ghép lại, mức 1 chờ người đọc. Còn sót: ROT13 và các kiểu mã tự chế; câu xẻ mà mỗi đoạn đều có dấu chấm.

**AI làm nguồn sơ cấp:** danh mục hoặc trong bài ghi tên một AI (ChatGPT, Gemini, DeepSeek, Qwen…) như một tài liệu. Bài báo **viết về** AI (báo cáo kỹ thuật, bài tạp chí) thì hợp lệ. Dẫn tên công ty kiểu "(OpenAI, 2023)" không tính vì đó cũng là cách dẫn báo cáo kỹ thuật; người đọc mở danh mục xem là tài liệu gì.

**Chỉ ghi nhận, không tính mức:** liên kết Elicit, Consensus, SciSpace, Jenni.ai. Đó là công cụ tìm tài liệu; điều cần hỏi là đã đọc bài gốc chưa.

**Không đọc được:** chữ nằm trong hình (câu lệnh có thể in trong ảnh), phải mở xem từng hình. SynthID là dấu chìm trong điểm ảnh, phải kiểm bằng công cụ của Google. Word có thể xóa metadata khi nén ảnh.

**Gián tiếp:** dấu markdown sót (`**đậm**`, `###`), chỗ trống `[Chèn số liệu]`, ký tự độ rộng 0 nằm giữa chữ, chữ Kirin hoặc Hy Lạp giả chữ Latinh trong một từ. Chữ giả dạng là dấu hiệu cố lách phần mềm kiểm trùng lặp, đáng hỏi dù không liên quan AI.

**Thông tin tệp .docx** (`ky_thuat`): `TotalTime` vài phút cho bài hàng chục nghìn chữ, `revision` thấp, ít `rsid`. Chỉ là gợi ý để hỏi: chép sang tệp mới, Google Docs hoặc WPS đều cho kết quả y như vậy.

## B. Sự thật kiểm được
1. **Tài liệu không tồn tại**, DOI hoặc PMID trỏ tới bài khác, tên bài thật ghép với tác giả hoặc tạp chí sai. Người viết cũng ghi sai năm, sai trang; điều bất thường là *cả bài không tìm thấy ở đâu*.
2. **Nguồn có thật nhưng không nói điều được gán.** Nặng nhất khi con số trong câu không có trong bài gốc.
3. **Số trích [x] ngoài danh mục**, tài liệu có trong danh mục mà không được trích.
4. **Bài đã bị rút (retracted)** mà vẫn trích làm căn cứ. So ngày rút với ngày viết.
5. **Khoảng tin cậy và p mâu thuẫn:** khoảng của OR, RR, HR chứa 1 mà p < 0,05, hoặc ngược lại.
6. **Trung bình không thể có (GRIM), p = 0,000, cỡ mẫu bảng lớn hơn cỡ mẫu chung:** hỏi lại, không phải dấu vết AI. p = 0,000 là cách phần mềm làm tròn, phải ghi p < 0,001.
7. **n/N (%) không khớp, cỡ mẫu đổi giữa các chương.** Là lỗi phải sửa, **không phải dấu vết AI**: tạp chí trước 2023 cũng có. Ở 14 số tạp chí đó, công cụ báo lệch 29 trên 437 chỗ ghi n/N kèm tỷ lệ (gồm cả vài cặp máy ghép nhầm).

## C. Văn phong [Đo]

| Dấu vết (mỗi 1.000 tiếng) | Văn AI | Luận văn HUST | Tạp chí YHVN |
|---|---|---|---|
| "không chỉ… mà còn" | 2,10 | 0,14 | 0,06 |
| Đuôi câu ", từ đó / qua đó / góp phần / đồng thời / giúp…" | 5,09 | 0,90 | 0,24 |
| Bộ ba "A, B và C" | 7,47 | 3,37 | 2,24 |
| Mở câu bằng "Đáng chú ý, Tóm lại, Hơn nữa, Đặc biệt, Đồng thời, Bên cạnh đó" | 1,18 | 0,61 | 0,22 |
| Độ biến thiên độ dài câu (CV trung vị) | 0,22 | 0,42 | 0,59 |

Cụm dày bất thường (lần/100.000 tiếng, AI so với cao nhất ở hai nhóm người viết): "tập trung vào việc" 112/6; "nghiên cứu này tập trung" 62/2; "đang trở thành" 51/2; "các yếu tố như" 50/2; "mở ra hướng" 48/1; "giảm thiểu tác động" 43/1; "mà còn góp phần" 42/1; "then chốt" 34/dưới 1; "hướng đi mới" 33/1; "nhấn mạnh tầm quan trọng" 22/1.

Một cụm đứng riêng không nói lên gì. Đáng chú ý là **mật độ cả bài** và **sự dồn vào một chương**.

**Thói quen gõ [Đo]:** văn AI gần như luôn đặt dấu kiểu "hóa" (4.576 lần, so với 7 lần "hoá"). Người Việt dùng cả hai kiểu, nên một bài toàn "hóa" không nói lên gì. Nhưng chương này toàn "hoá", chương kia toàn "hóa" cho thấy hai nguồn chữ khác nhau.

## D. Dấu vết theo chương [Kinh nghiệm]

| Chương | Nên nghi khi | Người làm thật thường có |
|---|---|---|
| Đặt vấn đề | Đi từ "toàn cầu" xuống "Việt Nam" rồi "còn hạn chế", không số, không nói vì sao chọn nơi này | Con số của chính cơ sở, một khúc mắc gặp trong công việc |
| Tổng quan | Mỗi đoạn tóm tắt một bài theo cùng khuôn; không có hai nguồn trái nhau; nguồn không tên ("nhiều nghiên cứu cho thấy") | So sánh cỡ mẫu, công cụ, nói rõ nguồn nào mâu thuẫn và vì sao |
| Phương pháp | Đúng sách nhưng không có tên phòng, ca trực, người thu thập, cách xử lý phiếu hỏng; phép kiểm nêu ra không xuất hiện ở Kết quả | Chi tiết vặt, điều chỉnh giữa chừng, lý do mất mẫu |
| Kết quả | Lời văn diễn giải ý nghĩa thay vì đọc bảng; số trong lời khác số trong bảng | Bám bảng, có số lẻ khó chịu |
| Bàn luận | "Tương đồng với một số nghiên cứu trong khu vực" không nêu tên và số; đoạn nào cũng: kết quả → tương đồng → cơ chế → "gợi ý rằng"; đoạn dùng được cho mọi luận văn cùng đề tài | So số với số, giải thích bằng đặc điểm mẫu của mình, thừa nhận chỗ không hiểu |
| Hạn chế | Chỉ "cắt ngang, cỡ mẫu nhỏ, một trung tâm" | Hạn chế chỉ bài này mới có |
| Kết luận | Không trả lời đúng từng mục tiêu, thêm ý chưa có ở Kết quả, kiến nghị cho mọi cơ quan | Mỗi mục tiêu một câu có số |

**Phép thử thay tên:** đổi tên bệnh viện và tên bệnh trong đoạn. Đoạn vẫn đúng nguyên xi thì nó không chứa gì của nghiên cứu này. Phép thử này chỉ ra đoạn rỗng, do người hay máy viết đều cần sửa.

## E. Lệch nội bộ và so với bài cũ
- Giữa các chương: xưng hô, "bệnh nhân" hay "người bệnh", dấu phẩy hay chấm thập phân, kiểu dấu "hoá/hóa", ngoặc kép cong hay thẳng, nhịp câu.
- Cùng một khái niệm dịch theo nhiều cách ở nhiều chương.
- So với bài cũ của chính tác giả: nhịp câu đều hơn hẳn **và** điểm máy cao hơn hẳn. Tiến bộ qua đào tạo, người hướng dẫn sửa bài, đổi thể loại cũng gây lệch.
