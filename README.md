# Soát dấu vết AI và liêm chính học thuật trong luận văn tiếng Việt

Dùng được với mọi trợ lý AI đọc tệp và chạy được Python (ChatGPT, Gemini, Claude, Grok, DeepSeek, Copilot, Qwen, Cursor…), và dò dấu vết của mọi AI, không riêng hãng nào. Bản hiện tại: **4.5**.

> Đây là kết quả sàng lọc kỹ thuật, không phải kết luận cuối cùng về việc sử dụng AI hay vi phạm liêm chính. Quyết định thuộc về hội đồng sau khi xem xét giải trình của tác giả và bằng chứng gốc.

**Mục đích: chỉ ra chỗ chưa tốt để tác giả và hội đồng xem lại, làm rõ hoặc sửa. Không dùng kết quả này để bác bỏ hay đánh giá không đạt bất kỳ luận văn nào.**

**Phạm vi dùng: sàng lọc, chỉ ra chỗ cần xem lại. Đã qua kiểm thử tự động, chưa có thẩm định độc lập.**

| Thư mục | Nội dung |
|---|---|
| `soat-dau-vet-ai-luan-van/` | Mã nguồn skill, bắt đầu từ `SKILL.md`; thay đổi ở `CHANGELOG.md` |
| `goi/` | Gói `.skill` để cài hoặc gửi cho AI thẩm định |
| `tham-dinh/` | Prompt thẩm định và prompt sửa lỗi, thang điểm 24 mục, script vòng lặp |

## Hai cửa trước khi dùng
1. **Vòng lặp AI thẩm định:** ba vòng độc lập liên tiếp, ba hãng khác nhau, AI hãng nào cũng được trừ hãng đã dựng bản đang chấm (bản này: Anthropic); vòng nào cũng từ 95/100, không mục liệt. Rớt thì sửa và làm lại từ vòng 1. Qua thì được dùng thử, ra bản sơ bộ. Xem `tham-dinh/PROMPT_THAM_DINH_AI.md`.
2. **Người thẩm định trên luận văn thật:** theo kế hoạch ở `soat-dau-vet-ai-luan-van/references/bien-ban-tham-dinh.md`. **Hiện không triển khai bước này**, nên skill chỉ dùng để chỉ ra chỗ cần xem lại, không làm căn cứ kết luận về một người.

## Cách nạp vào từng loại AI
| Loại | Cách làm |
|---|---|
| Có chỗ cài skill | Cài tệp `.skill` trong `goi/` (là tệp ZIP; nơi nào đòi `.zip` thì đổi đuôi) |
| Trợ lý lập trình trên máy | Tải kho về, mở thư mục; tệp `AGENTS.md` chỉ sang `SKILL.md` |
| Cửa sổ chat | Đính kèm tệp `.skill`, viết: "Giải nén, đọc SKILL.md rồi làm theo". Luận văn tải lên là đã rời máy, xem nguyên tắc 5 trong SKILL.md |
| AI không chạy được mã | Người dùng tự chạy script trên máy; AI chỉ giúp đọc phần kết quả được phép gửi |

Chưa thử cài thật trên từng nền tảng.

## Tự kiểm
```bash
pip install python-docx pypdf pymupdf
python3 soat-dau-vet-ai-luan-van/scripts/tu_kiem.py             # ca nội bộ, phải đạt hết
python3 soat-dau-vet-ai-luan-van/scripts/tu_kiem_doi_khang.py   # ca đối kháng, còn 2 ca rớt đã công bố
```

**Không đưa luận văn, `ket_qua.json` hay báo cáo soát lên kho này.** `.gitignore` đã chặn các tệp đó.

## Nguồn dữ liệu
Mô hình điểm máy học từ phần tiếng Việt của FAIDSet (giấy phép MIT, https://huggingface.co/datasets/ngocminhta/FAIDSet), Tạp chí Y học Việt Nam và luận văn y khoa công khai trước 12/2022. Kho chỉ chứa trọng số theo cụm từ, không chứa văn bản gốc. Ý tưởng khung ba phần tham khảo skill DetectAI của LifeOS (Daniel Miessler, MIT). Kho này chưa chọn giấy phép.
