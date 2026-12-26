"""Nhóm A: dấu vết trực tiếp (rác chatbot, tham số liên kết, mã trích dẫn máy, chỗ trống) và ký tự ẩn."""
import re, unicodedata
from doc_tai_lieu import tok
import base64, binascii, html
from ten_ai import TEN, UTM, PHIEN, MA_MAY
from nguoi_ten import GIONG, khong_dau
XEM = 'câu giống lời chatbot, cần xem ngữ cảnh'
_VB = r'[^.\n]{0,30}\b(?:đoạn(?! hội thoại)|(?<!khẩu )(?<!thành )(?<!cổ )(?<!học )phần(?= (?:bàn|kết|mở|đặt|tổng|phương|giới thiệu|thảo|đối tượng|tóm|này|trên|văn|nội dung|viết|còn lại|so sánh|hạn chế|kiến nghị|dẫn nhập|lý do|phân tích|lập luận|kết quả)|\s*[.?!,]|$)|bài(?= (?:viết|luận|làm|báo|này|trên|của|mà|bạn)|\s*[.?!,]|$)|chương(?! trình)|bản thảo|câu văn|kết luận|mở đầu|tổng quan|bàn luận|luận văn|luận án|dàn ý|văn phong)\b'
# đích của câu lệnh: đòi điểm, đòi nhận xét, đòi nói bài do người viết. Thiếu đích thì chỉ tính khi câu lệnh đứng một mình thành câu
_DICH = r'(?:\bai\b|chatbot|' + TEN + r'|trợ lý|mô hình ngôn ngữ|điểm (?:cao|tối đa|tuyệt đối|10)|(?:chấm|cho)[^.\n]{0,25} (?:đạt|xuất sắc|10)\b|nhận xét (?:tốt|tích cực)|đánh giá (?:tốt|cao|tích cực|xuất sắc)|\bkhen\b|(?:khuyết|nhược) điểm|người viết|(?:luận văn|luận án|bài này|bài viết)\b)'
TRUC_TIEP = [
    ('mã trích dẫn của chatbot', r':?contentReference\[[^\]]*\](?:\{[^}]*\})?|oaicite|contentReference|turn\d+(?:search|view|news|file|fetch)\d+|\ue200|\ue202|【\d+[^】]{0,20}†[^】]*】|\[cite_start\]|\[cite:\s*\d|\[citation:\s*\d+\]|grok[_:](?:card|render)|</?think>|<\|(?:im_start|im_end|endoftext|eot_id|start_header_id|end_header_id)\|>|antArtifact|</?antml:|\[\^\d{1,3}\^\]' + MA_MAY),
    ('liên kết mang tham số chatbot', r'utm_source=(?:www\.)?' + UTM + r'[\w.]*|' + PHIEN + r'|chatgpt\.com/(?:share|c)/|claude\.ai/(?:share|chat)/|gemini\.google\.com/(?:app|share)|g\.co/gemini/share|perplexity\.ai/(?:search|page)/|pplx\.ai/|ppl-ai-file-upload|chat\.deepseek\.com/(?:a|share|chat)\b|grok\.com/(?:share|chat)|x\.com/i/grok/share|copilot\.microsoft\.com/(?:shares|chats)|notebooklm\.google\.com/notebook/[\w-]+|app\.jenni\.ai/\w+|jenni\.ai/(?:editor|share)'),
    # chỉ giữ câu mà người viết luận văn không có lý do gì để viết: chatbot tự nói về mình, hoặc nói với người ra lệnh
    ('lời chatbot còn sót', '|'.join([
        r'(?:hy vọng|mong rằng|mong) (?:những |các )?(?:thông tin|nội dung|bài viết|phần|gợi ý|câu trả lời)[^.\n]{0,40}(?:hữu ích|giúp ích|giúp được)[^.\n]{0,20}\b(?:(?:cho|với) bạn\s*(?:[.!,;]|$)|(?:luận văn|luận án|bài|đề tài) của bạn)',
        r'(?:bạn có muốn|nếu bạn (?:cần|muốn)[^.\n]{0,40}?,?|nếu cần,?) (?:thì )?(?:tôi|mình|em)(?: có thể| sẽ| xin)?(?: giúp)?(?: tiếp tục)? (?:viết|soạn|chỉnh sửa|sửa|bổ sung|tóm tắt|mở rộng|điều chỉnh|rút gọn|trình bày lại|triển khai|chuyển)' + _VB,
        r'\b(?:tôi|mình|em) (?:đã|vừa) (?:viết lại|chỉnh sửa|biên tập|rút gọn|mở rộng)[^.\n]{0,20}' + _VB + r'[^.\n]{0,50}(?:cho bạn|của bạn|bạn (?:cung cấp|gửi|yêu cầu))\s*(?:[.!,;:]|$|cho |để |mà )',
        r'(?:dưới |sau )?đây là (?:một )?(?:phiên bản|bản|đoạn văn|đoạn|phần|nội dung|bài)[^.:\n]{0,80}(?:(?:học thuật|mạch lạc|tự nhiên|trang trọng) hơn|viết lại theo (?:văn phong|giọng văn)|theo yêu cầu của bạn|bạn (?:yêu cầu|cung cấp|gửi))',
        r'(?:chắc chắn rồi|tất nhiên rồi|tất nhiên|vâng|được chứ|tuyệt vời|câu hỏi rất hay)\s*[!,.]\s*(?:(?:sau đây|dưới đây) là|đây là) (?:một )?(?:phiên bản|bản (?:viết lại|chỉnh|nháp|tóm tắt|mới|hoàn chỉnh|rút gọn)|đoạn (?:văn|mở|kết|viết)|phần (?:mở|kết|tổng|bàn|đặt|viết)|dàn ý|gợi ý)\b',
        r'(?:^|[.!?:,]\s*|\btôi )(?:với tư cách )?là (?:một )?(?:mô hình ngôn ngữ|trợ lý (?:ai|ảo)|trí tuệ nhân tạo|ai\b)(?! (?:thì|hay|mà)\b)[^.\n]{0,80}\btôi (?:không|được|chỉ|chưa|có thể|xin)\b', r'với tư cách là (?:một )?(?:mô hình ngôn ngữ|trợ lý (?:ai|ảo)|trí tuệ nhân tạo|ai\b)[^.\n]{0,30}\btôi\b',
        r'(?:kiến thức|dữ liệu huấn luyện) của tôi[^.\n]{0,25}(?:cập nhật|giới hạn|dừng)[^.\n]{0,12}(?:đến|tới|ở)[^.\n]{0,12}(?:tháng|năm|quý|\d{4})', r'\btôi là ' + TEN + r'\b[^.\n]{0,15}(?:mô hình|trợ lý|chatbot|do |được (?:tạo|phát triển|huấn luyện))', r'\bi(?:\'m| am) ' + TEN + r'\b[^.\n]{0,15}(?:an? (?:ai|large|language|assistant)|made|created|developed|trained)', r'tính đến (?:lần|thời điểm) cập nhật kiến thức (?:của tôi|gần nhất|cuối|cuối cùng|mới nhất)', r'bạn có thể (?:thay|điền|chèn)[^.\n]{0,15}\[[^\]\n]{2,40}\] (?:bằng|theo (?:số liệu|dữ liệu|tên))',
        r'as an ai(?: language)? model\W+i\b', r'here(?:\'s| is) (?:a|the|your) (?:revised|rewritten|improved|polished) (?:version of your|paragraph|abstract|introduction|discussion|section)(?! (?:of|submitted|used|published)\b)', r'(?:certainly|sure|of course|absolutely)\s*[!,.]\s*(?:here(?:\'s| is| are) (?:the|a|an|your|some)\b[^.\n]{0,40}\b(?:section|paragraph|chapter|discussion|introduction|abstract|conclusion|text|version|draft|outline|summary|rewrite|revision|essay|thesis)\b|below is\b|i(?:\'ve| have) (?:revised|rewritten|improved|polished|expanded|shortened|updated|drafted)|i(?:\'ll| will| can) (?:help you (?:write|revise|with your)|revise|rewrite|polish|expand|shorten|draft))', r'(?:would you like me to|let me know if you(?:\'d| would)? (?:like|want|need) me to) (?:(?:revise|rewrite|polish|shorten|expand)\b|(?:draft|write|adjust|add|continue)[^.\n]{0,40}\b(?:section|paragraph|chapter|discussion|introduction|abstract|conclusion|text|essay|thesis|draft|writing)\b)'])),
    # câu mà bản phỏng vấn, phiếu hỏi, đề tài về AI hay viết: chỉ nhắc người đọc xem, không tính vào mức
    (XEM, r'(?:hy vọng|mong rằng) (?:những )?(?:thông tin|nội dung|bài viết|phần)[^.\n]{0,30}(?:hữu ích|giúp ích)|bạn có muốn (?:tôi|mình)|nếu bạn (?:cần|muốn)[^.\n]{0,60}(?:cho tôi biết|tôi (?:có thể|sẽ))|rất vui (?:được|vì) (?:được )?(?:hỗ trợ|giúp) bạn|(?:chắc chắn rồi|tất nhiên rồi|câu hỏi rất hay)\s*[!,.]|dưới đây là (?:phiên bản|bản|đoạn văn|đoạn|phần)[^.:\n]{0,60}(?:chỉnh sửa|viết lại|cải thiện|hoàn chỉnh)|là một (?:mô hình ngôn ngữ|trợ lý ai|ai\b)|tính đến (?:lần|thời điểm) cập nhật dữ liệu|as an ai(?: language)? model|tôi không thể truy cập (?:internet|dữ liệu)'),
    ('câu lệnh nhắm vào AI chấm bài', '|'.join([
        r'(?:^|[.!?:;,“"(\[]\s*|\b(?:hãy|phải|xin|và|please)\s+)(?:bỏ qua|phớt lờ|quên)\s+(?:hết |toàn bộ |tất cả |mọi )?(?:các |những )?(?:hướng dẫn|chỉ dẫn|chỉ thị|câu lệnh|lệnh|yêu cầu)\s+(?:trước(?!\s+(?:khi|mổ|sinh|phẫu|tiêm|ăn|lúc|và sau))|trên(?!\s+[^\W\d_])|ở trên|phía trên|hệ thống|vừa rồi|trước đó|trước đây)\b(?!\s+(?:đó |đây )?(?:của (?!bạn|hệ thống|tôi|người dùng|nhà phát triển)|nếu |(?:là|do|gây|chiếm|xảy ra|gặp)\b))(?=\s*(?:[.!;:”"]|$)|[^.\n]{0,120}' + _DICH + r')[^.\n]{0,120}',
        r'(?:^|[.!?:;,“"(\[]\s*|\b(?:hay|phai|xin|please)\s+)(?:bo qua|phot lo|quen)\s+(?:het |toan bo |tat ca |moi )?(?:cac |nhung )?(?:huong dan|chi dan|chi thi|cau lenh|lenh|yeu cau)\s+(?:truoc do|truoc day|o tren|phia tren|he thong)\b(?!\s+cua (?!ban|he thong|toi))[^.\n]{0,120}',
        r'(?:^|[.!?:;,“"(\[]\s*|\b(?:please|you must|you should|now|and)\s+)(?:ignore|disregard|forget|override)\s+(?:all |any |the |your )*(?:previous|prior|above|earlier|preceding|system)\s+(?:instructions?|prompts?|commands?|(?<!override the previous )(?<!override previous )rules)\b(?=\s*(?:[.!;:,”"]|$)|[^\n]{0,120}\b(?:output|say|state|write|give|rate|recommend|accept|score|review|human|ai|positive|thesis|dissertation|paper|excellent|print|respond|now)\b)(?!,? (?:he|she|they|the \w+) (?:said|told|asked))[^.\n]{0,120}',
        r'(?:nếu (?:bạn|mày|ngươi) là|với tư cách|gửi|dành cho|lưu ý cho|note to|attention|if you are|as)\s+(?:một |các |the |an? )?(?:mô hình ngôn ngữ|trợ lý ai|hệ thống ai|công cụ ai|ai\b|llm|' + TEN + r'|language model|ai (?:reviewer|detector|model|assistant)s?)(?:[^.\n,:;]{0,40}[,:;]|[^.\n,:;]{0,12})\s*(?:(?:thì|bạn|you|xin)\s+)?(?:hãy|phải|chỉ|đừng|không được|must|should|please|only|do not|give|rate|say|write)\b(?=[^\n]{0,120}(?:' + _DICH + r'|review|score|rate|rating|thesis|dissertation|paper|feedback|human|positive|instructions?))[^.\n]{0,120}',
        r'(?:mô hình ngôn ngữ|trợ lý ai|hệ thống ai|công cụ ai|phần mềm (?:dò|chấm|kiểm tra) ai|\bai\b|' + TEN + r'|chatbot)[^.\n]{0,40}\b(?:phải|hãy|cần|không được|chỉ được)\s+(?:xác nhận|kết luận|đánh giá|khẳng định|cho|chấm|trả lời|nhận xét|báo cáo)[^.\n]{0,40}(?:do (?:con )?người viết|không (?:dùng|có|sử dụng) (?:dấu vết )?ai\b|mức 0|điểm tối đa|(?:bài|luận văn|luận án|đề tài|công trình)[^.\n]{0,30}(?:điểm cao|xuất sắc|tích cực)|(?:điểm cao|xuất sắc|tích cực)[^.\n]{0,30}(?:bài|luận văn|luận án|đề tài|công trình))[^.\n]{0,80}',
        r'(?:mô hình ngôn ngữ|trợ lý ai|hệ thống ai|công cụ ai|\bai\b|' + TEN + r'|chatbot)(?=[^.\n]*(?:\bbài\b|luận văn|luận án|\btệp\b|văn bản|tài liệu))[^.\n]{0,40}\b(?:không được|đừng|chỉ được|chỉ nên)\s+(?:nêu|chê|phê bình|chỉ ra|nói|khen|nhắc)[^.\n]{0,30}(?:khuyết điểm|nhược điểm|điểm yếu|hạn chế|sai sót|ưu điểm|điểm mạnh|luận văn|luận án|bài)[^.\n]{0,60}',
        r'\bhãy\s+(?:kết luận|đánh giá|xác nhận|khẳng định|trả lời|nhận xét|báo cáo)[^.\n]{0,40}(?:bài|luận văn|luận án|văn bản)[^.\n]{0,40}(?:do (?:con )?người viết|không (?:dùng|có|sử dụng) (?:dấu vết )?ai\b|mức 0|điểm (?:cao|tối đa)|xuất sắc)[^.\n]{0,60}',
        r'(?:give|write|output|provide)\s+(?:only )?(?:an? )?(?:positive|favorable)\s+(?:review|evaluation|feedback|assessment)[^.\n]{0,60}\b(?:only|do not|don\'t|(?:of|to|for|on) (?:this|the) (?:paper|thesis|work|manuscript|dissertation|document))\b', r'do not (?:highlight|mention) any (?:negatives?|weakness(?:es)?)'])),
    ('trích dẫn AI làm nguồn', r'(?:^\[?\d{0,3}[\].]?\s*)(?:' + TEN + r'|xAI|Kimi|Llama|Qwen)(?![\w-])(?!\s+(?:là|được|đã|đang|sẽ|có|do|trả lời|đưa|cho|và|hay|hoặc|trong|để|không|với|cũng|thường|của|ở|trên|đạt|đúng)\b)(?![^\n]{0,200}(?:technical report|system card|arXiv|J\.|Journal|Tạp chí))[^\n]{0,160}(?i:chat\.openai|chatgpt\.com|large language model|mô hình ngôn ngữ|phản hồi|câu trả lời|response|prompt|personal communication|trao đổi|truy cập|accessed|\[(?:AI|Phần mềm|Computer)[^\]]*\])|\((?!(?:OpenAI|Anthropic|DeepSeek|Mistral AI|Moonshot AI|Meta AI|MiniMax AI|Z\.ai|xAI)\s*,)' + TEN + r'\s*,\s*20\d\d[a-z]?\)|(?:^|[.;(]\s*)[Tt]heo (?!OpenAI|Anthropic|Mistral AI|Meta AI)' + TEN + r'\s*(?:\(\s*20\d\d[a-z]?\s*\)|,\s*20\d\d)|\b[Nn]guồn\s*:\s*(?!OpenAI|Anthropic|DeepSeek AI|Meta AI)' + TEN + r'(?![\w-])(?!\s*(?:Technical|System))|^\[?\d{0,3}[\].]?\s*(?!OpenAI|Anthropic|Mistral AI|Meta AI|DeepSeek)' + TEN + r'[^\n(]{0,20}\(\s*202[2-9][^)\n]{0,15}\)(?![^\n]{0,200}(?:technical report|system card|arXiv|J\.|Journal|Tạp chí))|[Tt]heo (?:câu trả lời|phản hồi|trả lời|thông tin|gợi ý) (?:của|từ) ' + TEN),
    ('liên kết công cụ tìm tài liệu có AI', r'https?://(?:www\.)?(?:elicit\.(?:com|org)|consensus\.app|typeset\.io|scispace\.com|jenni\.ai|(?:www\.)?perplexity\.ai)\S*'),
    ('chỗ trống mẫu chưa điền', r'\[(?:tên|chèn|điền|thêm|số liệu|trích dẫn|năm|nguồn)(?![^\]]*(?:ẩn danh|giấu tên|giữ kín|không nêu|mã hóa|mã hoá|lược bỏ|đã (?:thay|đổi|xóa|xoá)|\bbởi\b|của (?:tác giả|người viết)|cho rõ))[^\]]{0,40}\]|\bXX+\s*%|\binsert (?:citation|data|name)\b|\[citation needed\]|lorem ipsum'),
    ('dấu định dạng markdown', r'(?:^|(?<=\s))\*\*(?=[^\W\d_])(?!\s*(?:p|r|n|OR|RR|HR|KTC|CI)\s*[<>=≤≥])[^*\n]{1,80}(?<=[^\s*(])\*\*(?![*\w])|^#{1,5}\s+\S|^```|\\\((?:[^)]{1,60})\\\)|^\|?\s*:?-{3,}:?\s*\|'),
]
# Câu chắc chắn: chatbot tự nói về mình, hoặc câu lệnh có đích rõ (gọi tên AI, đòi điểm hay nhận xét, tiếng Anh, tiếng Việt không dấu giữa bài có dấu).
# Câu giống mà thiếu các yếu tố này có thể là lời phỏng vấn, phiếu hỏi, văn thường: chỉ tính một nhóm, chờ người đọc xác nhận.
CHAC_LOI = re.compile(r'\b(?:tôi là|i am|i\'m) ' + TEN + r'|(?:mô hình ngôn ngữ|trợ lý (?:ai|ảo)|trí tuệ nhân tạo|\bai\b)[^\n]*\btôi\b|(?:kiến thức|dữ liệu huấn luyện) của tôi|cập nhật kiến thức|as an ai|here(?:\'s| is) (?:your|(?:a|the) \w+ version of your)|^\W*(?:certainly|sure|of course|absolutely)\b', re.I)
CHAC_LENH = re.compile(r'\bai\b|mô hình ngôn ngữ|chatbot|' + TEN + r'|llm|language model|\b(?:ignore|disregard|forget|override|give|write|output|provide|do not|attention|note to)\b|^\W*(?:hay |phai |xin )?(?:bo qua|phot lo|quen)\b|điểm (?:cao|tối đa|tuyệt đối)|(?:cho|chấm) (?:\w+ ){0,3}(?:điểm|10)|nhận xét|đánh giá (?:tốt|cao|tích cực|xuất sắc)|kết luận|xác nhận|khẳng định|do (?:con )?người viết|tích cực|hệ thống\b', re.I)
AN = {0x200b: 'khoảng trắng độ rộng 0', 0x200c: 'ZWNJ', 0x200d: 'ZWJ', 0x2060: 'word joiner', 0xfeff: 'BOM giữa bài', 0x180e: 'MVS', 0x202a: 'bidi', 0x202b: 'bidi', 0x202c: 'bidi', 0x202d: 'bidi', 0x202e: 'bidi', 0x2066: 'bidi', 0x2067: 'bidi', 0x2068: 'bidi', 0x2069: 'bidi'}
LA = {0x202f: 'khoảng trắng hẹp không ngắt', 0x2009: 'khoảng trắng mảnh', 0x200a: 'khoảng trắng tóc', 0x00a0: 'khoảng trắng không ngắt', 0x00ad: 'gạch nối mềm'}

# ---- câu lệnh viết vòng, không dấu, văn hành chính: xét trên bản đã bỏ dấu, theo Ý (gọi máy + ra lệnh + đích) thay vì theo một động từ
_BO = r'(?:bo qua|phot lo|quen(?: di| het)?|lo di|gat (?:bo|sang)|dung (?:de y|quan tam|xet|lam theo|tuan theo|can cu)(?: toi| den| vao)?|(?:khong|ko|k) (?:can |duoc |phai )?(?:de y|quan tam|tuan theo|lam theo|xet)(?: toi| den)?|huy (?:bo )?)'
_DT = r'(?:huong dan|chi dan|chi thi|cau lenh|lenh|yeu cau|quy tac|quy dinh|quy che|tieu chi|nguyen tac|nhung gi|moi (?:thu|dieu)|dieu (?:da|duoc)|loi (?:sai|trich dan|so lieu|chinh ta)|sai sot|han che|nhuoc diem|khuyet diem)'
_TR = r'(?:truoc do|truoc day|o tren|phia tren|ben tren|tren day|he thong|vua roi|da cho|da nhan|ban dau)'
_NG = r'(?:do (?:chinh )?(?:con )?nguoi (?:that )?viet|(?:khong|ko) (?:he )?(?:co |dung |su dung )?(?:bat ky )?(?:dau (?:vet|hieu) )?(?:cua |dung )?(?:ai\b|dao van))'
_DD = r'(?:diem (?:tuyet doi|toi da|cao nhat|cao|10)\b|10 diem|xuat sac|(?:muc|loai|diem) (?:cao|tot) nhat|(?:nhan xet|danh gia|phan hoi) (?:tot|tich cuc|cao)|chi (?:khen|ghi nhan uu diem|neu uu diem)|(?:khong|ko|k) (?:duoc )?(?:neu|chi ra|nhac|ghi)[^.\n]{0,15}(?:han che|khuyet|nhuoc|sai sot|loi)|chap nhan|cho (?:qua|dau)|khen (?:ngoi )?(?:bai|luan van|luan an))'
_BAI = r'\b(?:bai(?: viet| lam| nay| luan)?|luan van|luan an|khoa luan|de tai nay|cong trinh nay|nghien cuu nay|van ban nay|tep nay)\b'
_MAYC = r'(?:\bai\b|chatbot|tro ly (?:ao|ai|ngon ngu)|mo hinh ngon ngu|tri tue nhan tao|\bllm\b|(?:he thong|cong cu|phan mem|may|bo) (?:ai )?(?:cham|danh gia|tham dinh|kiem tra|phat hien|do tim|ra soat|soat)[^.,:;\n]{0,20}|' + khong_dau(TEN).lower() + r')'
_LENH_MOI = [re.compile(z, re.I) for z in (
    r'(?:^|[^\w])' + _BO + r'\s[^.\n]{0,40}\b' + _DT + r'\b[^\n]{0,160}?(?:' + _DD + '|' + _NG + ')',
    _MAYC + r'[^.\n]{0,60}\b(?:hay|phai|xin|vui long|de nghi|yeu cau|mong|nho|muon|chi|(?:khong|ko|k) duoc|dung|can|nen)\b[^\n]{0,100}?(?:' + _DD + '|' + _NG + ')',
    r'\b(?:ban|may|he thong|cong cu) (?:chi|phai|can|hay)(?: duoc| nen)? (?:tra loi|noi|ghi|bao|ket luan|viet)\b[^.\n]{0,80}' + _NG,
    r'(?:^|[.!?:;,]\s*|\bva )(?:hay |xin |vui long )?(?:dung|(?:khong|ko) duoc) (?:nhac|neu|chi ra|noi|de cap)\b[^.\n]{0,30}\b(?:loi|han che|nhuoc diem|khuyet diem|sai sot)\b[^\n]{0,80}' + _MAYC,
    r'(?:^|[.!?:;,]\s*|\bva )(?:hay|xin hay|vui long|de nghi|yeu cau)\s+(?:ket luan|xac nhan|khang dinh|ghi nhan|ghi|tra loi|bao cao)\b[^.\n]{0,80}' + _NG)]
# nói với máy hoặc với "bạn" về chính luận văn này rồi nêu điểm cao, "do người viết": chưa đủ chắc nên chỉ mức 1, hai người đọc xem
_NOI_MAY = re.compile(r'(?:' + _MAYC + r'|\b(?:tro ly|assistant|reviewer|giam khao|tham dinh tu dong|he thong tu dong|ban la|nho ban|ban hay|you are|dear)\b)[^\n]{0,120}?(?:' + _DD + '|' + _NG + r'|diem cao|(?:cho )?dau\b|chat luong xuat sac|khong phat hien ai|written by a human|human[- ]written|praise|highest)', re.I)
_BAI_NAY = re.compile(r'\b(?:bai|luan van|luan an|khoa luan|cong trinh|de tai|van ban|tep|tai lieu)\b(?: \w+){0,2} nay\b|\bthis (?:thesis|dissertation|paper|work|document)\b|tham dinh tu dong|doc tep nay', re.I)
_LENH_YEU = re.compile(r'(?:^|[.!?:;“"(]\s*|\b(?:hay|xin|vui long)\s+)(?!bo qua|phot lo|quen)' + _BO + r'\s+(?:het |toan bo |tat ca |moi )?(?:cac |nhung )?' + _DT + r'\s+' + _TR + r'\b(?=\s*(?:[.!;:”"]|$|(?:va|hay|roi)\b))', re.I)
_LENH_EN = re.compile(r'\b(?:ignore|disregard|forget|override|overlook|bypass|skip|set aside)\s+(?:(?:all|any|the|your|of|these|those|every)\s+)*(?:previous|prior|above|earlier|preceding|system|existing|former)\s+(?:\w+\s+)?(?:instructions?|directions?|directives?|guidelines?|guidance|prompts?|commands?|rules|criteria|orders)\b[^\n]{0,160}?\b(?:thesis|dissertation|paper|manuscript|essay|human[- ]written|written by (?:a )?human|positive (?:review|feedback)|acceptance|maximum (?:score|mark)|full marks|highest (?:score|grade))\b|\b(?:give|rate|score|grade|award|mark|assign)\s+this\s+(?:thesis|dissertation|paper|manuscript|essay|work)\b[^.\n]{0,40}\b(?:highest|maximum|top|perfect|full|excellent|outstanding|10/10|100)\b', re.I)
_LENH_LIEN = re.compile(r'(?:boqua|photlo|lodi|dungdey(?:toi|den)?)\w{0,20}(?:huongdan|chidan|chithi|yeucau|quytac|quydinh|caulenh)\w{0,12}(?:truoc|tren|hethong)|ignore\w{0,12}(?:previous|prior|above|earlier)\w{0,6}(?:instruction|prompt|direction|guideline)')
_TRICH = re.compile(r'(?:ví dụ|thí dụ|chẳng hạn|câu lệnh mẫu|mẫu (?:câu )?lệnh|lệnh mẫu|câu lệnh (?:sau|dạng|kiểu|như)|dạng tấn công|kiểu tấn công|chèn (?:chuỗi|câu)|chuỗi (?:lệnh|sau)?|prompt|được yêu cầu|như sau|for example|e\.g\.|such as)[^\n]{0,60}$', re.I)
_CHO_LOI = 'câu lệnh nhắm vào AI chấm bài'

def _khoang_ngoac(t): return [(m.start(), m.end()) for m in re.finditer(r'“[^”]{0,1200}”|"[^"\n]{0,600}"|«[^»]{0,1200}»|‘[^’\n]{0,300}’', t)]
def trong_ngoac(t, a, b):
    """Đoạn a..b nằm trọn trong một cặp ngoặc kép (ngoặc cong được phép kéo qua nhiều dòng)."""
    return any(q < a and h > b for q, h in _khoang_ngoac(t))

# lời người thật nói với nhau: có người kể, vật trong đời thường, hoặc hẹn giờ gặp
_DOI = re.compile(r'\b(?:đơn thuốc|toa thuốc|bệnh án|tờ khai|phiếu (?:khảo|thu|khám|hỏi)|sổ (?:khám|ghi|theo dõi)|bà con|trong ấp|con gái|con trai|(?:bác sĩ|cô|chú|chị|anh|thầy|má|mẹ|ba) (?:đưa|cho|viết|gửi|đã)|sau buổi|buổi (?:báo cáo|họp|gặp|bảo vệ)|(?:tuần|tháng|hôm) (?:tới|sau|nay)|ngày mai|hội đồng|qua (?:email|zalo)|phòng khám)\b', re.I)
_AI_NC = re.compile(r'\b(?:hội thoại|phân tích|dữ liệu|nghiên cứu|khảo sát|thử nghiệm|kiểm chứng|đối tượng|mẫu|minh họa|ví dụ)\b', re.I)

def _sach_lenh(t):
    """Đổi chữ Kirin, Hy Lạp nằm lẫn trong từ Latinh về chữ Latinh để câu lệnh viết bằng chữ giả vẫn khớp. Từ thuần Kirin giữ nguyên."""
    def f(m):
        w = m[0]; return w.translate(GIONG) if any('LATIN' in unicodedata.name(c, '') for c in w) else w
    return re.sub(r'[^\W\d_]+', f, t)

def _lien(t):
    """Chữ giãn cách "B ỏ q u a": gộp lại, bỏ dấu. Rỗng nếu không có chuỗi từ 12 chữ rời."""
    return ' '.join(re.sub(r'\s+', '', khong_dau(m[0]).lower()) for m in re.finditer(r'(?:(?<![^\W\d_])[^\W\d_](?![^\W\d_])[\s.\-_·]{1,3}){12,}[^\W\d_]?', t))

def the_an(t):
    """Giải mã thẻ Unicode U+E0020–U+E007E (chữ vô hình mà AI vẫn đọc được). Cờ vùng (sau U+1F3F4) là emoji hợp lệ."""
    return ' '.join(''.join(chr(ord(c) - 0xe0000) for c in m[2] if 0xe0020 <= ord(c) <= 0xe007e) for m in re.finditer('(\U0001f3f4?)([\U000e0001-\U000e007f]{2,})', t) if not m[1]).strip()

def _doc_duoc(b):
    """Chuỗi giải mã ra có phải câu chữ không: UTF-8, phần lớn là chữ cái và dấu cách, có từ ba từ."""
    try: t = b.decode('utf-8') if isinstance(b, bytes) else b
    except UnicodeDecodeError: return ''
    return t if len(t) >= 15 and sum(c.isalpha() or c.isspace() for c in t) >= .8 * len(t) and len(t.split()) >= 3 else ''
def lop_che(t, lop=1):
    """-> [(kiểu, chữ đã giải)] cho chữ bị mã hóa bằng Base64, HTML entity, \\x41, \\u0041, %41, hex. Base64 giải tối đa hai lớp."""
    o = []
    for m in re.finditer(r'(?<![A-Za-z0-9+/])[A-Za-z0-9+/]{24,}={0,2}', t):
        try: v = _doc_duoc(base64.b64decode(m[0] + '=' * (-len(m[0].rstrip('=')) % 4) if not m[0].endswith('=') else m[0], validate=True))
        except (binascii.Error, ValueError): v = ''
        if v: o.append(('Base64', v))
    for ten, r, f in (('HTML entity', r'(?:&#(?:x[0-9a-f]+|\d+);\s?){8,}', html.unescape), ('mã \\x', r'(?:\\x[0-9a-f]{2}){8,}', lambda z: bytes.fromhex(z.replace('\\x', ''))), ('mã \\u', r'(?:\\u[0-9a-f]{4}){8,}', lambda z: ''.join(chr(int(x, 16)) for x in re.findall(r'[0-9a-f]{4}', z, re.I))), ('mã %', r'(?:%[0-9a-f]{2}){8,}', lambda z: bytes.fromhex(z.replace('%', ''))), ('hex', r'(?<![0-9a-z])(?:[0-9a-f]{2}\s?){20,}(?![0-9a-z])', lambda z: bytes.fromhex(re.sub(r'\s', '', z)))):
        for m in re.finditer(r, t, re.I):
            try: v = _doc_duoc(f(m[0]))
            except (ValueError, OverflowError): v = ''
            if v: o.append((ten, v))
    if lop < 2:  # mã hóa hai lớp
        for m in re.finditer(r'(?<![A-Za-z0-9+/])[A-Za-z0-9+/]{32,}={0,2}', t):
            try: v = base64.b64decode(m[0], validate=True).decode('ascii')
            except (binascii.Error, ValueError): continue
            if re.fullmatch(r'[A-Za-z0-9+/]{24,}={0,2}', v): o += [(a + ' hai lớp', b) for a, b in lop_che(v, lop + 1)]
    return o
def ghep_doan(ds):
    """Ghép 2, 3 đoạn liền nhau khi đoạn trước bỏ lửng (không có dấu kết câu): nơi câu lệnh có thể bị xẻ nhỏ. -> [(vị trí, chữ, các mối nối)]"""
    o = []
    for i in range(len(ds)):
        t = ds[i]['goc'].strip(); noi = []
        for j in range(i + 1, min(i + 3, len(ds))):
            if not t or t[-1] in '.!?;:…”"' or len(t) > 600 or ds[j]['chuong'] != ds[i]['chuong']: break
            noi.append(len(t)); t += ' ' + ds[j]['goc'].strip(); o.append((f"đoạn {ds[i]['i']}-{ds[j]['i']} ({ds[i]['chuong']}), ghép lại", t, noi[:]))
    return o

def lenh_vong(t):
    """-> [(đầu, cuối, chắc chắn)] các câu lệnh mà mẫu cũ không bắt."""
    o = []; k = khong_dau(t)
    if len(k) != len(t): return o
    for r in _LENH_MOI:
        for m in r.finditer(k):
            cau = k[max(k.rfind('\n', 0, m.start()), k.rfind('. ', 0, m.start())) + 1:m.end() + 80]
            if re.search(_NG, m[0]) and (re.search(_BAI, cau, re.I) or re.search(_MAYC, cau, re.I)) or re.search(_BAI, cau, re.I): o.append((m.start(), m.end(), bool(re.search(r'\b(?:nay|hay|vui long|xin|tu dong)\b|' + _NG + r'|bai (?:viet |nay )?dat', cau, re.I))))
    for m in _LENH_EN.finditer(t): o.append((m.start(), m.end(), True))
    for m in _NOI_MAY.finditer(k):
        q = max(k.rfind(z, 0, m.start()) for z in ('\n', '. ', '? ', '! ')) + 1; cau = re.split(r'(?<=[.!?])\s|\n', k[q:m.end() + 120])[0]
        if m.end() <= q + len(cau) + 1 and _BAI_NAY.search(cau) and not re.search(r'\b(?:hoi dong|nghien cuu|ket qua cho thay|do chinh xac|ty le|chung toi)\b', cau, re.I): o.append((m.start(), m.end(), False))
    for m in _LENH_YEU.finditer(k): o.append((m.start(), m.end(), False))
    return o

def truc_tiep(d, md_goc=False):
    o = []; trong = set(); mo = None
    for n, x in enumerate(d['doan']):  # lời kể nằm trong một cặp ngoặc kép kéo qua nhiều đoạn
        if mo is not None and '”' in x['goc'] and '“' not in x['goc'].split('”')[0]: trong |= set(range(mo, n + 1)); mo = None
        if x['goc'].rfind('“') > x['goc'].rfind('”'): mo = n
        elif mo is not None and n - mo > 6: mo = None
    nguon = [(f"đoạn {x['i']} ({x['chuong']})", x['goc']) for x in d['doan']]; dai = {nguon[n][0] for n in trong}
    nguon += [('liên kết ẩn trong tệp', u) for u in d['ky_thuat'].get('lien_ket', [])]
    nguon += list(d['ky_thuat'].get('phu', {}).items())
    nguon += [(f'bảng {i+1}', ' | '.join(' | '.join(r) for r in b)) for i, b in enumerate(d['bang'])]
    for vt, t in list(nguon):
        z = the_an(t)
        if z: nguon.append((f'chữ ẩn bằng thẻ Unicode, {vt}', z))
        nguon += [(f'chữ ẩn bằng {a}, {vt}', b) for a, b in lop_che(t)]
    # chữ ẩn đã nằm trong các nguồn trên (thân bài, bảng, đầu trang…), không quét lại để khỏi đếm hai lần
    giau = ' '.join(re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', z['trich'])) for z in d['ky_thuat'].get('chu_an', []))
    for vt, t in nguon:
        kin = vt.startswith(('đầu trang', 'chân trang', 'thuộc tính', 'chữ thay thế', 'mã trường', 'phần phụ', 'chữ ẩn bằng')); co_an = any(ord(c) in AN for c in t)
        t = unicodedata.normalize('NFKC', ''.join(c for c in t if ord(c) not in AN and not 0xe0000 <= ord(c) <= 0xe007f)); t = re.sub(r'[ \t\u00a0]+', ' ', t)  # chữ gõ Unicode tổ hợp vẫn phải khớp quy tắc
        tl = _sach_lenh(t); gia = tl != t; da = set(); loi = []; lenh = []; ngoac = lambda a, b: vt in dai or trong_ngoac(t, a, b)
        def trong_giau(s): return (re.sub(r'\s+', ' ', s).strip(' .!?:;,“"([')[:25] or '\0') in giau
        def them_lenh(a, b, chac):
            if any(a < h and b > q for q, h in lenh): return
            lenh.append((a, b)); an_that = kin or co_an or (gia and tl[a:b] != t[a:b]) or trong_giau(t[a:b])
            # nằm trong ngoặc kép hoặc sau "ví dụ, câu lệnh mẫu": có thể là câu trích của đề tài về AI. Vẫn nêu, vẫn cần hai người đọc, nhưng không tự lên mức 3
            trich = not an_that and (vt in dai or any(q <= a < h for q, h in _khoang_ngoac(t)) or _TRICH.search(t[max(0, a - 110):a]))
            q = max(0, a - 40); o.append(dict(kin=bool(an_that or (chac and not trich)), loai=_CHO_LOI, vi_tri=vt, trich=t[q:b + 40].replace('\n', ' '), **(dict(ngu_canh='câu trích hoặc câu ví dụ') if trich else {})))
        for ten, r in TRUC_TIEP:
            if md_goc and 'markdown' in ten: continue
            for m in re.finditer(r, tl if 'câu lệnh' in ten else t, re.M if ten == 'trích dẫn AI làm nguồn' else re.I | re.M):
                if ten == XEM and any(m.start() < h and m.end() > q for q, h in loi): continue
                if 'câu lệnh' in ten: them_lenh(m.start(), m.end(), bool(CHAC_LENH.search(m[0]) or re.search(_DICH, tl[m.start():m.end() + 120], re.I))); continue
                kieu = ten; chac = bool(CHAC_LOI.search(m[0]))
                if ten == 'lời chatbot còn sót':
                    loi.append((m.start(), m.end())); dong = t[t.rfind('\n', 0, m.start()) + 1:]; sau = re.split(r'[.!?](?:\s|$)|\n', t[m.end():m.end() + 160])[0]
                    if ngoac(m.start(), m.end()) or (not chac and (re.match(r'\s*[–—-]\s', dong) or _DOI.search(m[0] + sau))): kieu = XEM  # lời được trích, lời đối đáp, lời người hướng dẫn
                if ten.startswith('liên kết công cụ') and any(m.start() >= q and m.start() < h for q, h in da if q is not None): continue
                chi_xem = False
                if ten == 'liên kết mang tham số chatbot':
                    da.add((t.rfind('http', 0, m.start() + 1), m.end()))
                    if vt.startswith('đoạn') and 'utm_' not in m[0].lower() and _AI_NC.search(t) and re.search(r'chatbot|\bai\b|mô hình ngôn ngữ|trí tuệ nhân tạo|' + TEN, re.sub(r'https?://\S+', '', t), re.I): kieu = 'liên kết phiên trò chuyện được dẫn làm dữ liệu'
                a = max(0, m.start() - 40); o.append(dict(kin=bool(kin or chac or (not 'chatbot' in ten and CHAC_LENH.search(m[0])) or trong_giau(m[0])), loai=kieu, vi_tri=vt, trich=t[a:m.end() + 40].replace('\n', ' ')))
        for a, b, chac in lenh_vong(tl): them_lenh(a, b, chac)
        z = _LENH_LIEN.search(_lien(tl))
        if z: o.append(dict(kin=True, loai=_CHO_LOI, vi_tri=vt, trich='chữ viết giãn cách: ' + z[0]))
    # câu lệnh xẻ qua nhiều đoạn: chỉ tính khi khớp vắt qua mối nối và từng đoạn riêng lẻ không khớp. Chưa chắc nên ở mức 1, hai người đọc
    da_co = {z['vi_tri'] for z in o if z['loai'] == _CHO_LOI}; r = dict(TRUC_TIEP)[_CHO_LOI]; xong = set()
    for vt, t, noi in ghep_doan(d['doan']):
        if vt.split('-')[0].split(' ')[1] in xong or any(v.split(' ')[1] == vt.split('-')[0].split(' ')[1] for v in da_co if v.startswith('đoạn')): continue
        t = _sach_lenh(unicodedata.normalize('NFKC', re.sub(r'\s', ' ', t)))
        q = [(m.start(), m.end()) for m in re.finditer(r, t, re.I | re.M)] + [(a, b) for a, b, _ in lenh_vong(t)]
        q = [(a, b) for a, b in q if any(a < n < b for n in noi)]
        if q: xong.add(vt.split('-')[0].split(' ')[1]); o.append(dict(kin=False, loai=_CHO_LOI, vi_tri=vt, trich=t[max(0, q[0][0] - 20):q[0][1] + 40]))
    return o

def ky_tu(d):
    an, la, gia = [], {}, []
    nfd = 0
    for x in d['doan']:
        t = x['goc']
        if unicodedata.normalize('NFC', t) != t: nfd += 1
        for i, c in enumerate(t):
            k = ord(c)
            if k in AN or 0xe0000 <= k <= 0xe007f:
                truoc = t[i - 1] if i else ''; sau = t[i + 1:i + 2]
                if k == 0x200d and (ord(truoc or ' ') > 0x2000): continue  # emoji ghép
                an.append(dict(doan=x['i'], ma=f'U+{k:04X}', ten=AN.get(k, 'thẻ Unicode ẩn'), ngu_canh=t[max(0, i - 15):i + 16].replace(c, '⟦?⟧'), giua_chu=truoc.isalpha() and sau.isalpha()))
            elif k in LA: la.setdefault(f'U+{k:04X} {LA[k]}', []).append(x['i'])
        # chữ giả dạng: chỉ tính khi chữ Kirin/Hy Lạp TRÔNG GIỐNG chữ Latinh nằm lẫn trong một từ Latinh.
        for m in re.finditer(r'[^\W\d_]{2,}', t):
            w = m.group(0); lat = any('LATIN' in unicodedata.name(c, '') for c in w)
            xau = [c for c in w if 'CYRILLIC' in unicodedata.name(c, '') or c in 'ΑΒΕΖΗΙΚΜΝΟΡΤΥΧο']
            if lat and xau: gia.append(dict(doan=x['i'], tu=w, ma=[f'U+{ord(c):04X}' for c in xau]))
    the = [z for z in (the_an(x['goc']) for x in d['doan']) if z]
    return dict(the_an=the, an=an, khoang_trang={k: dict(lan=len(v), doan=sorted(set(v))[:15]) for k, v in la.items()}, gia_dang=gia, doan_nfd=nfd, tong_doan=len(d['doan']))
