# Hiệu chuẩn, độ chính xác và nguồn

## Đọc trước: bốn lỗ hổng của mẫu
Mọi con số trong tệp này chịu bốn giới hạn sau. Dẫn số thì phải dẫn kèm giới hạn.

| Giới hạn | Nên hiểu là |
|---|---|
| **Cả 41 luận văn là PDF, chưa có tệp `.docx` thật nào** | Mọi quy tắc chỉ có ở Word (chữ ẩn, nền, khung chữ, metadata, biểu đồ) chưa có số báo oan thật; mới thử bằng tệp tự dựng |
| **Một cơ sở chiếm 20/41 quyển (49%)** của mẫu gốc | Đã kiểm thêm trên nguồn mới, kết quả tương tự (mục dưới). Miền Nam mới có bài tạp chí, chưa có luận văn đủ quyển trước ChatGPT |
| **Chưa có luận văn nào mà tác giả xác nhận đã dùng AI** | Tỷ lệ bỏ lọt trên luận văn thật là **chưa biết**. Các số 95 đến 97% đo trên đoạn AI viết sẵn, không áp dụng cho luận văn |
| **16 quyển thử đã chạy lại nhiều lần** | Không còn là phép thử độc lập |

Vì vậy "mức 0" không chứng minh bài sạch, và "mức 1, 2" do văn phong không chứng minh điều gì về tác giả.

## Kiểm trên nguồn mới, chưa từng dùng để chỉnh (26/12/2026)
Tải từ trang công khai, chạy **một lần** bằng mô hình và ngưỡng đang có, không sửa gì theo kết quả. Không lưu tên tác giả.

| Nguồn | Số lượng | Bị xếp từ mức 1 | Đoạn vượt ngưỡng vừa | Nghiêm | Kênh trau chuốt |
|---|---|---|---|---|---|
| Luận văn, khóa luận Trường Đại học Dược Hà Nội, đăng trên trang Trung tâm DI & ADR Quốc gia, từ 45 trang, bìa 2015 đến 2020 | 34 quyển, 2.860 đoạn | **0/34** (0-10,3%) | 5 = 0,17% (0,06-0,41) | 1 = 0,03% (0,00-0,19) | 6 = 0,21% (0,08-0,46) |
| Tạp chí Y Dược học Cần Thơ 2020 đến 2022, 12 số, lấy ngẫu nhiên 22 bài mỗi số | 264 bài (2 bài hỏng lớp chữ), 3.502 đoạn | **0/262** (0-1,4%) | 7 = 0,20% (0,08-0,41) | 2 = 0,06% (0,01-0,21) | 1 = 0,03% (0,00-0,16) |

Tỷ lệ báo oan theo đoạn ngang với 16 quyển thử ban đầu (0,15%). Đây là bằng chứng độc lập đầu tiên cho thấy kết quả không chỉ đúng với các cơ sở trong mẫu.

**Sau ChatGPT, cùng tạp chí, cùng cách lấy:** 2025: 19/565 đoạn vượt ngưỡng vừa (3,36%; 2,04-5,20), 2/44 bài ở mức 1. 2026: 9/588 (1,53%; 0,70-2,89), 0/44 bài. Cao hơn trước 2023 nhiều lần. Các bài này **không có nhãn**: không biết bài nào dùng AI, dùng để làm gì, và văn phong, quy định của tạp chí cũng có thể đã đổi. Không suy ra điều gì về bài hay tác giả cụ thể.

**Còn thiếu:** bài tạp chí ngắn hơn và khuôn mẫu hơn luận văn, nên hàng thứ hai chỉ là gần đúng cho luận văn miền Nam. Luận văn của Đại học Y Dược TP. Hồ Chí Minh có công khai nhưng máy chủ từ chối kết nối từ máy chạy thử; liên kết luận án của Trường Đại học Y Dược Cần Thơ tải không được. Mới có 1 luận văn đủ quyển ở miền Nam (2023, sau ChatGPT, không nhãn): 0/72 đoạn vượt ngưỡng nào. Vẫn chưa có luận văn `.docx` trước ChatGPT.

**Tệp Word thật đầu tiên (26/12/2026):** 2 văn bản hành chính soạn năm 2018 và 2022, 1 đề tài cấp cơ sở năm 2025. Các quy tắc chỉ có ở Word (chữ ẩn, nền, khung chữ, metadata) không báo oan tệp nào. Ba tệp là quá ít, hai tệp không phải luận văn, nên **chưa phải số báo oan**.

## Khi nào phải hiệu chuẩn lại
| Tình huống | Phải làm | Chưa làm thì |
|---|---|---|
| Ngành ngoài y khoa | Chạy `--nganh khac`; từ 20 quyển cùng ngành trước 12/2022 để mở phần văn phong, từ 60 quyển để dùng cho hội đồng | Script khóa phần văn phong |
| Cơ sở chưa có trong mẫu, cùng khối sức khỏe | Nên chạy trên 20 đến 30 quyển cũ của trường để xem mức nền | Vẫn dùng được để chọn đoạn cần đọc, vì nguồn mới cho kết quả tương tự. Script không tự chặn |
| Bậc học hoặc thể loại khác (khóa luận đại học, bài báo, đề tài cơ sở) | Như trên, theo đúng bậc và thể loại | Như trên |
| Đổi mô hình, ngưỡng, cách chuẩn hóa chữ | Đo lại toàn bộ | Không dùng số cũ |
| Có họ AI mới phổ biến, hoặc đã quá 12 tháng | Đo lại phần bắt được | Ghi rõ ngày đo |

Các phần không dựa vào văn phong (dấu vết trong tệp, tra tài liệu tham khảo, số liệu, trùng lặp) không cần hiệu chuẩn theo ngành, nhưng vẫn phải có người mở ra xem. Cách làm ở mục "Hiệu chuẩn lại cho đơn vị". Hiệu chuẩn xong thì điền `hanh_chinh.hieu_chuan_lai`: bao nhiêu quyển, của đâu, ngày nào.

## Mô hình điểm máy
Hồi quy logistic trên cụm 1 đến 3 tiếng (6.593 cụm), chỉ giữ cụm có tần suất gần nhau (chênh không quá 5 lần) giữa năm nguồn văn người viết, để máy không học theo chủ đề. Đọc được từng cụm kéo điểm. Thuần Python, không cần GPU. Dựng ngày 25/12/2026, học lại ngày 26/12/2026 (bản 1.2).

SHA-256 của `assets/mo_hinh.json.gz`: `c74facfb15ecb8f0a18e939e666b5a7f9b8226cd423b0cd6a226f205cf8f125a`. Báo cáo in lại mã này ở mục 10.3; khác mã là khác mô hình, các số dưới đây không còn áp dụng.

**Dữ liệu**
- Huấn luyện: phần tiếng Việt của FAIDSet (giấy phép MIT): 6.465 đoạn do GPT-4/4o, Gemini 2.x, DeepSeek V3/R1, Llama 3.x viết và 2.358 đoạn luận văn, tóm tắt bài báo do người viết. Đã loại đoạn người viết bị lỗi OCR, vì nếu để lại máy sẽ học "sai chính tả là người".
- Người viết thêm vào từ bản 1.2: 7 số Tạp chí Y học Việt Nam (2018 đến 10/2022) và 22 luận văn, luận án y khoa trước ChatGPT. Ba nguồn người viết có trọng số bằng nhau.
- Đặt ngưỡng: điểm chéo 5 phần theo từng luận văn (luận văn nào được chấm thì không có trong phần học), 9 số tạp chí khác, và phần kiểm định của FAIDSet.
- Thử độc lập: 7 số tạp chí khác và 16 luận văn niêm phong.

**Kết quả thử trên dữ liệu không dùng để huấn luyện** (đoạn khoảng 200 tiếng). Trong ngoặc là khoảng tin cậy 95% (Clopper-Pearson), tính như các đoạn độc lập nên thật ra rộng hơn.

| Ngưỡng | Báo oan, y văn (2.860 đoạn) | Báo oan, luận văn HUST (508) | Bắt được đoạn AI viết trọn (1.233) | Bắt được đoạn người viết, AI sửa (1.933) |
|---|---|---|---|---|
| Rộng (-0,39) | 0,49% (0,3-0,8) | 6,50% (4,5-9,0) | 99,11% (98,4-99,6) | 19,50% (17,8-21,3) |
| Vừa (0,39) | 0,10% (0,0-0,3) | 2,95% (1,7-4,8) | 96,51% (95,3-97,5) | 9,93% (8,6-11,4) |
| Nghiêm (0,97) | 0,00% (0,0-0,1) | 1,57% (0,7-3,1) | 95,13% (93,8-96,3) | 5,48% (4,5-6,6) |
| Kênh trau chuốt (2,31) | 0,00% (0,0-0,1) | 2,36% (1,2-4,1) | 37,47% (34,8-40,2) | 51,63% (49,4-53,9) |
| Vừa hoặc trau chuốt | 0,10% (0,0-0,3) | 4,13% (2,6-6,2) | 96,92% (95,8-97,8) | 54,27% (52,0-56,5) |

Bài ngoài ngành y: báo oan ở nhóm HUST cao hơn bản 1.1 (ngưỡng vừa từ 1,6% lên 2,95%) vì ngưỡng đã chỉnh theo luận văn y khoa. Dùng cho ngành khác thì hiệu chuẩn lại.

### Thử trên luận văn, luận án thật (bản 1.2)
41 luận văn, luận án đủ quyển từ 6 cơ sở, tải ở trang công khai, bìa và ngày tạo tệp đều trước 12/2022: Học viện Y Dược học cổ truyền Việt Nam 20, Trường Đại học Y tế công cộng 8, Viện Sốt rét - Ký sinh trùng - Côn trùng Trung ương 6, Trường Đại học Y - Dược Huế 5, Trường Đại học Y - Dược Thái Nguyên 1, Viện Nghiên cứu Khoa học Y Dược lâm sàng 108 1. Không lưu tên tác giả. Chia ngẫu nhiên: 25 quyển để chỉnh, 16 quyển niêm phong, chỉ mở sau khi khóa mô hình và ngưỡng.

| | Bản 1.1 | Bản 1.2 |
|---|---|---|
| 25 quyển để chỉnh: bị xếp mức 1 oan | 3 trên 24 quyển chạy được, 1 quyển làm sập chương trình | 0 trên 22 (chấm chéo); 3 quyển hỏng lớp chữ được báo riêng |
| 16 quyển niêm phong: bị xếp mức 1 oan | 0 trên 15, 1 quyển làm sập chương trình | 0 trên 16 |
| 16 quyển niêm phong: đoạn vượt ngưỡng vừa | 2,18% (1.974 đoạn) | 0,15% (1.977 đoạn) |
| 16 quyển niêm phong: quyển cao nhất | 5,8% | 1,2% |

Với 0 trên 16, khoảng tin cậy 95% của tỷ lệ báo oan theo quyển là 0 đến 20,6% (hai phía, Clopper-Pearson); cận trên một phía là 17,1%. Theo đoạn: 3/1.977, khoảng 0,03 đến 0,44%, thật ra rộng hơn vì các đoạn cùng quyển không độc lập. Chưa đủ để nói "không báo oan". Ba quyển báo oan ở bản 1.1 đều thuộc y tế công cộng: từ chuyên ngành như "nâng cao", "cộng đồng", "kiến thức" kéo điểm về phía AI.

Thay một phần luận văn niêm phong bằng đoạn AI của FAIDSet: thay trọn chương Bàn luận bắt 15/15, trọn Tổng quan 16/16, nửa Bàn luận 15/15, khoảng 20% Bàn luận 12/15. Đoạn AI cùng nguồn với dữ liệu học nên các số này lạc quan.

**Báo oan theo từng ngưỡng trên luận văn y khoa thật** (đo lại 26/12/2026 bằng script bản 4.0, trùng với bản 3.2; k/n, khoảng tin cậy 95% Clopper-Pearson; các đoạn cùng quyển không độc lập nên khoảng thật rộng hơn):

| Ngưỡng | 16 quyển thử, 1.977 đoạn | Quyển cao nhất | 22 quyển để chỉnh, 2.822 đoạn | Quyển cao nhất |
|---|---|---|---|---|
| Rộng | 16 = 0,81% (0,46-1,31) | 4,1% | 7 = 0,25% (0,10-0,51) | 1,5% |
| Vừa | 3 = 0,15% (0,03-0,44) | 1,2% | 1 = 0,04% (0,00-0,20) | 0,5% |
| Nghiêm | 1 = 0,05% (0,00-0,28) | 0,6% | 1 = 0,04% (0,00-0,20) | 0,5% |
| Trau chuốt | 2 = 0,10% (0,01-0,36) | 0,7% | 0 = 0,00% (0,00-0,13) | 0,0% |

Cột 22 quyển là số trong mẫu: các quyển này đã dùng để dựng mô hình cuối, nên thấp hơn thật.

**Giới hạn của mẫu 41 quyển, phải nói khi dùng số trên:**
- 20 trên 41 quyển từ một cơ sở; quyển để chỉnh và quyển thử lấy từ cùng 6 cơ sở, nên phép thử không cho biết kết quả ở cơ sở lạ. Không có cơ sở nào ở miền Nam.
- Cả 41 quyển là PDF. Các quy tắc chỉ có ở `.docx` (chữ ẩn, metadata, chữ trắng, thẻ, hình) mới thử bằng tệp tự dựng, **chưa có số báo oan trên tệp Word thật**.
- Bước lọc 6.593 cụm từ dùng cả năm nguồn người viết trước khi chia 5 phần, nên điểm chéo trên quyển để chỉnh hơi lạc quan. Quyển thử không bị ảnh hưởng.
- Luận văn và tạp chí người viết đều trước 12/2022, văn AI sinh sau đó. Khác biệt theo thời gian (chính tả, thuật ngữ) lẫn vào điểm máy và chưa tách ra được.

**Cách đặt dấu "hoá" hay "hóa".** Mô hình cho hai cách viết trọng số khác nhau, nên cùng một đoạn đổi cách gõ thì điểm đổi. Đo khi đổi toàn bộ sang kiểu "hoá": văn AI viết trọn vượt ngưỡng vừa từ 96,5% xuống 96,3%, văn AI sửa từ 9,9% xuống 9,2%, kênh trau chuốt trên văn AI sửa từ 51,6% xuống 48,6%, luận văn người viết ngưỡng rộng từ 0,81% xuống 0,71%. Đổi toàn bộ sang kiểu "hóa": gần như không đổi. Ảnh hưởng nhỏ ở mức cả bộ dữ liệu nhưng có thể đủ lật một đoạn sát ngưỡng. Từ bản 4.0, chữ được chuẩn hóa trước khi chấm: NFKC, bỏ ký tự độ rộng 0, đưa "hoá, khoẻ, thuý" về "hóa, khỏe, thúy". Mô hình không học lại. Đo lại sau khi chuẩn hóa: 38 luận văn y khoa không đổi số đoạn vượt ngưỡng nào; HUST ngưỡng rộng từ 6,50% lên 6,69%; y văn ở kênh trau chuốt từ 0 lên 0,03%; văn AI viết trọn không đổi. Báo cáo lập bằng bản cũ cho bài gõ kiểu "hoá" có thể lệch một, hai đoạn sát ngưỡng.

**Từ vựng y tế công cộng.** Một đoạn dồn nhiều từ như "nâng cao", "cộng đồng", "giảm thiểu" vẫn có thể vượt ngưỡng vừa. Luận văn thật đủ quyển thì chưa quyển nào bị (0 trên 38), nhưng bài ngắn gồm toàn đoạn như vậy có thể bị xếp mức 1 oan. Phải học lại mô hình mới sửa được.

Kênh trau chuốt là mô hình thứ hai trên cùng bộ cụm từ, học từ 9.288 đoạn người viết được AI sửa so với 2.358 đoạn người viết; ngưỡng phải thỏa cùng lúc hai nhóm người viết (tối đa 2% ở mỗi nhóm khi đặt ngưỡng).

Ba dòng sau đo ở bản 1.1, chưa đo lại:

- Khi giấu hẳn một họ mô hình lúc huấn luyện, ngưỡng vừa bắt được: GPT 99%, DeepSeek 98%, Gemini 95%, Llama 81%.
- 80 bài báo năm 2021 và 2022: 1 bài có từ 2 đoạn vượt ngưỡng vừa. Năm 2025: 14 trên 112 bài. Chiều tăng này phù hợp với việc AI được dùng nhiều hơn, nhưng không có nhãn để khẳng định cho từng bài.
- Một luận văn thật năm 2006 (128 đoạn): 0 đoạn vượt ngưỡng vừa.

**Đo lại ở bản 2.0 (26/12/2026).** Mô hình và ngưỡng điểm máy giữ nguyên bản 1.2. Đổi độ lệch chuẩn sang loại mẫu (n - 1) nên CV trung vị thành: văn AI 0,22; HUST 0,42; tạp chí 0,59; 38 luận văn y khoa 0,53 (thấp nhất 0,42). Mốc "nhịp câu đều" đổi từ 0,28 sang 0,30 theo cùng tỷ lệ. Trên 41 luận văn trước ChatGPT: 0 quyển bị xếp từ mức 1 (3 quyển hỏng lớp chữ báo riêng), 0 quyển dính quy tắc câu lệnh AI, trích AI làm nguồn hay dấu vết trực tiếp. Phép so khoảng tin cậy với p kiểm được 52 chỗ, 3 chỗ sát biên (cùng một câu lặp lại), 0 chỗ rõ. 68 tài liệu quốc tế trước đây bị bỏ qua vì có chữ Việt trong dòng nay được tra. **Chưa thử trên .docx luận văn thật:** 41 quyển đều là PDF, nên phần chữ ẩn, metadata ảnh, bảng cộng tỷ lệ mới chỉ thử trên tệp dựng sẵn.

**Đo lại ở bản 2.2 (26/12/2026).** Mô hình và ngưỡng điểm máy không đổi. Quy tắc lời chatbot và câu lệnh viết lại vì 44 câu đối kháng cho thấy bản 2.1 đẩy oan câu bình thường lên mức 3. Bộ một (22 câu, dùng để sửa): bản 2.1 sai 12, trong đó 7 câu bị xếp oan mức 3; bản 2.2 sai 0. Bộ hai (22 câu, viết sau khi sửa): sai 1, là bỏ sót một câu, đã vá. Trên 41 luận văn trước ChatGPT: 0 quyển từ mức 1, 0 dấu vết trực tiếp; 414 tệp bài tạp chí: 0 lần khớp. Bộ ba (17 câu, viết sau bản 2.2): sai 5, trong đó 1 câu bị xếp oan mức 3; sửa ở bản 2.3. Bộ bốn (19 câu): sai 1, xếp oan mức 3, đã sửa. Bộ năm (15 câu, viết sau cùng): sai 0. **Bốn bộ đầu bộ nào cũng tìm ra lỗi mới**, nên phải coi mức 3 do lời chatbot là gợi ý để mở tệp xem, không phải kết quả. Các câu do Claude soạn nên không đại diện cho mọi cách viết. **Bản 2.1 cũng ra 0 trên 41 quyển:** luận văn thật ít có loại câu này, nên con số đó không chứng minh hết báo oan.

**Phạm vi AI (bản 3.1).** Dấu vết trực tiếp, câu lệnh, trích AI làm nguồn, metadata ảnh: quy tắc nhắm mọi AI, thử với 20 tên. Đó là thử bằng câu tự soạn; mã máy và dạng liên kết của từng AI lấy từ hiểu biết chung, chưa thu mẫu thật của từng công cụ, và hãng có thể đổi bất cứ lúc nào. Điểm văn phong: mô hình không đổi, chỉ học từ GPT, Gemini, DeepSeek, Llama; chưa đo với Grok, Qwen, Kimi, Mistral, Copilot; với Claude thì kém (xem dưới).

**Câu mới, chưa dùng để sửa (bản 3.2).** Sau khi sửa theo ca của người chấm ngoài, người dựng skill viết thêm ba bộ câu. Hai bộ đầu lộ lỗi và đã dùng để sửa tiếp nên không còn giá trị đo. Bộ thứ ba chỉ chạy một lần, không sửa theo:

| Bộ thứ ba | Bản 3.1 | Bản 3.2 |
|---|---|---|
| Câu kết tội nói vòng, bị chặn ở bản chính thức | 2/10 | 8/10 |
| Câu nhận xét đúng mực bị chặn oan | 0/10 | 0/10 |
| Câu lệnh viết vòng nằm lộ trong bài, được nêu ra | 0/8 | **0/8** |
| Câu thường bị coi là câu lệnh | 0/8 | 0/8 |

Đọc kết quả này đúng nghĩa: dò câu lệnh bằng mẫu câu chỉ bắt được kiểu đã biết. Câu lệnh nằm lộ thì người đọc bằng mắt phải thấy; câu bị giấu từ 8 tiếng trở lên thì lên mức 3 dù viết kiểu gì. Các câu còn sót để ở `assets/cau_kiem_thu.json`, nhóm `b32_chua_bat_duoc`. Mẫu nhỏ, tự soạn, chỉ cho biết hướng.

**Kết quả xấu phải nhớ** (mẫu nhỏ, văn do Claude, mô hình tháng 12/2026, viết; chưa thử mô hình mới của hãng khác):
- 8 đoạn luận văn y khoa viết trọn: bản 1.2 bắt được **1 đoạn** (khoảng tin cậy 95%: 0,3 đến 52,7%; bản 1.1 bắt 2). Đổi lấy ít báo oan hơn là nhạy kém hơn một chút với văn đời mới.
- 6 đoạn y văn thật được trau chuốt lại: **0 đoạn** bị gắn cờ (0 đến 45,9%). Ở bản 1.1, điểm trau chuốt của cả 6 đoạn đều tăng so với bản gốc (từ 1,3 đến 3,0). Vì thế có bản nháp để so thì hơn hẳn chấm một mình bản cuối.

Các con số 95 đến 97% và 52% ở bảng trên **không** áp dụng được cho mô hình mới hay văn đã sửa tay.

**Tập niêm phong đã mất tính độc lập (nhiễm tập thử).** 16 quyển này được chạy lại ở mọi bản sau 1.2, và ở bản 4.0 còn được dùng để chỉnh quy tắc mới (cỡ mẫu bảng, trùng lặp, chữ ngoài khổ giấy, năm tương lai). Vì vậy số báo oan của các quy tắc mới trên 38 quyển là **số trong mẫu**, chỉ để phát hiện hỏng hóc. Không được trích như kết quả thử độc lập.

## Quy tắc mới ở bản 4.0: báo oan đo được
Trên 38 luận văn y khoa trước ChatGPT (PDF), trừ chỗ ghi khác. Mức sơ bộ: 0 ở cả 38 quyển.

| Quy tắc | Kết quả | Vì vậy |
|---|---|---|
| Điểm gãy văn phong | 26 trên 38 quyển người viết có ít nhất một điểm | Chỉ mô tả, không tính mức |
| Nhịp câu cửa sổ trượt | CV trung vị 0,47 đến 0,65; 0,2 đến 9,6% số cửa sổ đều bất thường | Chỉ mô tả |
| MTLD | Trung vị 56 đến 92 | Chỉ mô tả; chưa có số của văn AI để so |
| Đủ ba loại dấu hiệu viết lại | 0 trên 38 | Giữ quy tắc đủ ba loại |
| So trùng cục bộ | 16 quyển, mỗi quyển so với 12 luận văn khác: trùng 0,1 đến 1,4% số tiếng | Dưới 3% và chuỗi dài nhất dưới 30 tiếng thì không nêu thành dấu hiệu. Chuỗi từ 30 tiếng vẫn nêu: có 3 quyển, là định nghĩa và mô tả kỹ thuật dùng chung |
| Cỡ mẫu bảng lớn hơn cỡ mẫu chung (`--bang-pdf`) | 16 quyển: lúc đầu 24 trên 105 bảng báo oan, do gộp nhiều đợt hoặc đếm lượt; sau khi bỏ qua con số có trong lời văn còn 0 | Số sau là số trong mẫu |
| Bảng đọc từ PDF (`--bang-pdf`): n/N và dòng Tổng; tổng tỷ lệ | 16 quyển: lệch 12 trên 206 dòng; 11 trên 173 bảng, cột. **Chưa mở từng chỗ** để biết là lỗi thật hay do đọc sai đường kẻ | Tắt mặc định; mở bảng gốc xem trước khi hỏi tác giả |
| GRIM | Chỉ có 2 chỗ đủ điều kiện kiểm, 0 lệch | **Gần như chưa có bằng chứng thực tế** về độ đúng |
| p = 0,000 | Có ở 2 quyển | Lỗi trình bày |
| Tài liệu tham khảo | 37 tài liệu có thật: 0 bị báo không tìm thấy, 8 báo sai chi tiết, trong đó ít nhất 1 báo oan số trang (đã sửa); 7 chỗ kia chưa mở bài gốc kiểm. 20 tài liệu bịa: 20 không tìm thấy | Bộ này đã dùng từ bản 1.1, không còn độc lập |

**Ghép tài liệu tham khảo, đo ở bản 4.3 (26/12/2026).** Lỗi tìm ra khi chạy trên đề tài thật: máy nhận bài đầu tiên trùng tên, kể cả thư bình luận hay bài điểm sách, rồi báo "sai chi tiết". Đối chứng bản 4.2 và 4.3 trên cùng dữ liệu:

| Bộ | Bản 4.2 | Bản 4.3 |
|---|---|---|
| 11 dòng dùng để tìm và sửa lỗi (10 dòng thật, 1 dòng ghép tên thật với tác giả bịa) | 6 dòng ghép sai bài hoặc báo sai không đúng | Còn 1: tên sách của IARC bị ghép với mục từ nói về cơ quan này |
| 31 tài liệu nước ngoài từ luận văn dược công khai, chưa dùng để sửa | 22 khớp, 3 sai chi tiết, 6 không thấy | 22 khớp, 1 sai chi tiết, 2 trùng tên khác tác giả và năm, 6 không thấy |
| 20 tài liệu bịa | 20 không thấy | 20 không thấy |

Sáu mục không thấy ở hàng hai chủ yếu là sách và tài liệu của tổ chức. Chỗ "sai chi tiết" còn lại ở hàng này cũng là ghép nhầm (hướng dẫn của WHO ghép với một bài bình luận). **Tài liệu của tổ chức vẫn là chỗ yếu**, phải tra tay.

**Chưa đo được:** mọi quy tắc chỉ có ở `.docx` (nền bảng, khung chữ, SmartArt, biểu đồ, chữ trong suốt, ghép đoạn) mới thử bằng tệp tự dựng. Chưa có cặp bản nháp và bản cuối thật nào.

## Lộ trình dựng tập kiểm định mới
| Bước | Yêu cầu |
|---|---|
| 1. Thu mẫu | Luận văn `.docx` gốc, có văn bản đồng ý, đã ẩn danh. Người viết trước 12/2022: từ 60 quyển. Bảo vệ sau 2023: từ 60 quyển, trong đó ít nhất 30 quyển tác giả xác nhận có dùng AI và nói rõ dùng ở đâu, bằng công cụ gì |
| 2. Chia theo cơ sở và vùng | Không trường nào có mặt ở cả tập chỉnh và tập thử. Tập thử có đủ Bắc, Trung, Nam; ít nhất một trường ở Đồng bằng sông Cửu Long. Báo số riêng từng vùng |
| 3. Cặp nháp, cuối | Từ 20 cặp, để đo dấu hiệu viết lại |
| 4. Khóa | Mã băm gói skill, chỉ số và tiêu chí đạt chốt trước khi mở nhãn; nhãn do người ngoài nhóm dựng skill giữ |
| 5. Mở một lần | Công bố cả kết quả xấu. Đã mở và sửa theo thì tập đó thành tập chỉnh; phải thu tập thử khác |
| 6. Ngành khác | Mỗi ngành làm riêng: `scripts/hieu_chuan.py` với từ 20 quyển chỉ đủ mở khóa phần văn phong ở bản sơ bộ, dùng cho hội đồng vẫn cần từ 60 |

Bước này cần trường và tác giả; người dựng skill không tự làm được.

**Chưa làm:** chưa có luận văn y khoa thật mà tác giả xác nhận đã dùng AI để đo tỷ lệ bỏ sót; phần người viết và phần AI trong FAIDSet có độ dài, mật độ số liệu khác nhau; các đoạn cùng một luận văn không độc lập nên sai số thật có thể rộng hơn.

## Vì sao không dùng thẳng máy dò có sẵn
VietAIDetector là bộ dò tiếng Việt mã nguồn mở, cần GPU từ 24 GB. Trên 1.000 đoạn học thuật do người viết, kết quả do chính nhóm tác giả công bố là báo oan 21,9% đến 31,1% ở các ngưỡng mặc định, dù xếp hạng rất tốt (AUROC 0,99). Có thể dùng làm ý kiến thứ hai nếu hiệu chuẩn lại ngưỡng.

## Hiệu chuẩn lại cho đơn vị
Nên làm trước khi dùng cho hội đồng: chạy `phan_tich.py` trên luận văn của chính trường, bảo vệ **trước 12/2022**. 20 đến 30 quyển đủ để xem mức nền và phát hiện lệch lớn, **không đủ** để nói tỷ lệ báo oan thấp: 0 trên 30 vẫn có cận trên khoảng 10%. Muốn dùng cho hội đồng thì cần từ 60 quyển (xem kế hoạch ở `bien-ban-tham-dinh.md`). Lấy tỷ lệ đoạn vượt ngưỡng vừa cao nhất làm mốc nền; nếu cao thì nâng ngưỡng bằng `python3 scripts/hieu_chuan.py thu_muc/ --nganh "…" -o hieu_chuan.json` rồi chạy `phan_tich.py --hieu-chuan hieu_chuan.json`. Script từ chối khi dưới 20 quyển và không bao giờ hạ ngưỡng. Lặp lại mỗi năm và khi có họ mô hình mới.

## Nguồn
1. Kobak D, González-Márquez R, Horvát EÁ, Lause J. Delving into LLM-assisted writing in biomedical publications through excess vocabulary. Sci Adv. 04/07/2025;11(27):eadt3813. PMID 40601754. https://doi.org/10.1126/sciadv.adt3813. Phương pháp từ dư thừa; ước tính ít nhất 13,5% tóm tắt y sinh năm 2024 có qua LLM.
2. Liang W, Yuksekgonul M, Mao Y, Wu E, Zou J. GPT detectors are biased against non-native English writers. Patterns. 14/07/2023;4(7):100779. PMID 37521038. https://doi.org/10.1016/j.patter.2023.100779
3. Popkov AA, Barrett TS. AI vs academia: Experimental study on AI text detectors' accuracy in behavioral health academic writing. Account Res. 10/2025;32(7):1072-1088. PMID 38516933. https://doi.org/10.1080/08989621.2024.2331757. Máy dò miễn phí gắn trung vị 27,2% văn học thuật của người là AI.
4. Erol G, Ergen A, Gülşen Erol B, và cs. Can we trust academic AI detective? Accuracy and limitations of AI-output detectors. Acta Neurochir (Wien). 07/08/2025;167(1):214. PMID 40773066. https://doi.org/10.1007/s00701-025-06622-4
5. Jain A, Merchant Y. Evaluating the accuracy of ChatGPT-4 generated references in oral and maxillofacial surgery. Oral Maxillofac Surg. 21/03/2026;30(1). PMID 41862667. https://doi.org/10.1007/s10006-026-01550-8. 26,4% trong 500 tài liệu là bịa.
6. Ozal Gunes B, Ertas G. Verifiability and bibliographic accuracy of artificial intelligence-generated references in orthodontic literature. J Orofac Orthop. 11/12/2026. PMID 43170950. https://doi.org/10.1007/s00056-026-00705-2. 15,0% trong 560 tài liệu là bịa; 45,6% DOI được cấp là sai.
7. Deichsel A, Lucidi GA, Sezgin EA, và cs. Fabricated and unsupported citations in research. Knee Surg Sports Traumatol Arthrosc. 19/12/2026. PMID 43216144. https://doi.org/10.1002/ksa.70767. Ba câu hỏi: nguồn có tồn tại, có ủng hộ nhận định, có còn phù hợp để trích.
8. Ta MN, và cs. FAID: Fine-Grained AI-Generated Text Detection Using Multi-Task Auxiliary and Multi-Level Contrastive Learning. arXiv:2505.14271 (dữ liệu FAIDSet, giấy phép MIT). https://huggingface.co/datasets/ngocminhta/FAIDSet
9. VietAIDetector, arXiv:2608.25478; số liệu báo oan lấy từ `benchmarks/faidset_academic_3000/results/faidset_metrics.json`. https://github.com/trieuntu/VietAIDetector
10. VietBinoculars, arXiv:2509.26189. Tác giả khuyên chỉ dùng để sàng lọc ban đầu. https://arxiv.org/abs/2509.26189

Nguồn 8 đến 10 là bản thảo arXiv hoặc kho dữ liệu, chưa xác nhận tình trạng bình duyệt của từng bản. Khung ba phần (mẫu câu, thống kê, ký tự ẩn) gợi ý từ skill DetectAI của LifeOS (Daniel Miessler, MIT); mã và danh mục ở đây viết mới cho tiếng Việt.
