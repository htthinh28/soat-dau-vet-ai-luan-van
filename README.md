# Soát dấu vết AI và liêm chính học thuật trong luận văn tiếng Việt

Dùng được với mọi trợ lý AI đọc tệp và chạy được Python (ChatGPT, Gemini, Claude, Grok, DeepSeek, Copilot, Qwen, Cursor…), và dò dấu vết của mọi AI, không riêng hãng nào. Bản hiện tại: **5.0**.

> Đây là kết quả sàng lọc kỹ thuật, không phải kết luận cuối cùng về việc sử dụng AI hay vi phạm liêm chính. Quyết định thuộc về hội đồng sau khi xem xét giải trình của tác giả và bằng chứng gốc.

**Mục đích: chỉ ra chỗ chưa tốt để tác giả và hội đồng xem lại, làm rõ hoặc sửa. Không dùng kết quả này để bác bỏ hay đánh giá không đạt bất kỳ luận văn nào.**

**Phạm vi dùng: sàng lọc, chỉ ra chỗ cần xem lại. Đã qua kiểm thử tự động, chưa có thẩm định độc lập.**

## Dùng thế nào
1. Đưa tệp `.skill` trong `goi/` cho trợ lý AI (cài làm skill, hoặc đính kèm vào cửa sổ chat).
2. Đính kèm luận văn, gõ câu mẫu:

> **soát xét dấu vết AI**

3. Nhận báo cáo Word 10 mục. Không phải cài gì, không phải khai gì.

AI chưa từng cài skill này thì gõ: *"Giải nén tệp .skill, đọc SKILL.md rồi soát xét dấu vết AI cho tệp đính kèm."*

Tự chạy trên máy (Python 3.8 trở lên, thư viện tự cài): `python3 soat-dau-vet-ai-luan-van/scripts/soat.py "luan_van.docx"`. Cách này văn bản không rời máy, chỉ dòng tài liệu tham khảo được gửi đi tra.

Dùng được với trợ lý AI nào đọc được tệp và chạy được mã Python. Chưa thử cài thật trên từng nền tảng. Bài tải lên cửa sổ chat là đã rời máy: nên bỏ trang bìa, tên người và thông tin người bệnh trước.

| Thư mục | Nội dung |
|---|---|
| `soat-dau-vet-ai-luan-van/` | Mã nguồn skill, bắt đầu từ `SKILL.md`; thay đổi ở `CHANGELOG.md` |
| `goi/` | Gói `.skill` để cài hoặc gửi cho AI thẩm định |
| `tham-dinh/` | Prompt thẩm định và prompt sửa lỗi, thang điểm 24 mục, script vòng lặp |

## Thẩm định thêm (không bắt buộc)
Prompt và thang điểm ở `tham-dinh/`, kế hoạch thẩm định trên luận văn thật ở `soat-dau-vet-ai-luan-van/references/bien-ban-tham-dinh.md`. Chưa bản nào đạt thẩm định độc lập, nên skill chỉ dùng để chỉ ra chỗ cần xem lại, không làm căn cứ kết luận về một người.

## Tự kiểm
```bash
pip install python-docx pypdf pymupdf
python3 soat-dau-vet-ai-luan-van/scripts/tu_kiem.py             # ca nội bộ, phải đạt hết
python3 soat-dau-vet-ai-luan-van/scripts/tu_kiem_doi_khang.py   # ca đối kháng, còn 2 ca rớt đã công bố
```

**Không đưa luận văn, `ket_qua.json` hay báo cáo soát lên kho này.** `.gitignore` đã chặn các tệp đó.

## Nguồn dữ liệu
Mô hình điểm máy học từ phần tiếng Việt của FAIDSet (giấy phép MIT, https://huggingface.co/datasets/ngocminhta/FAIDSet), Tạp chí Y học Việt Nam và luận văn y khoa công khai trước 12/2022. Kho chỉ chứa trọng số theo cụm từ, không chứa văn bản gốc. Ý tưởng khung ba phần tham khảo skill DetectAI của LifeOS (Daniel Miessler, MIT). Kho này chưa chọn giấy phép.
