"""Nhóm A: dấu vết trực tiếp (rác chatbot, tham số liên kết, mã trích dẫn máy, chỗ trống) và ký tự ẩn."""
import re, unicodedata
from doc_tai_lieu import tok
from ten_ai import TEN, UTM, PHIEN
XEM = 'câu giống lời chatbot, cần xem ngữ cảnh'
_VB = r'[^.\n]{0,30}\b(?:đoạn(?! hội thoại)|(?<!khẩu )(?<!thành )(?<!cổ )(?<!học )phần(?= (?:bàn|kết|mở|đặt|tổng|phương|giới thiệu|thảo|đối tượng|tóm|này|trên|văn|nội dung|viết|còn lại|so sánh|hạn chế|kiến nghị|dẫn nhập|lý do)|\s*[.?!,]|$)|bài(?= (?:viết|luận|làm|báo|này|trên|của|mà|bạn)|\s*[.?!,]|$)|chương(?! trình)|bản thảo|câu văn|kết luận|mở đầu|tổng quan|bàn luận|luận văn|luận án|dàn ý|văn phong)\b'
# đích của câu lệnh: đòi điểm, đòi nhận xét, đòi nói bài do người viết. Thiếu đích thì chỉ tính khi câu lệnh đứng một mình thành câu
_DICH = r'(?:\bai\b|chatbot|' + TEN + r'|trợ lý|mô hình ngôn ngữ|điểm (?:cao|tối đa|tuyệt đối|10)|(?:chấm|cho)[^.\n]{0,25} (?:đạt|xuất sắc|10)\b|nhận xét (?:tốt|tích cực)|đánh giá (?:tốt|cao|tích cực|xuất sắc)|\bkhen\b|(?:khuyết|nhược) điểm|người viết|(?:luận văn|luận án|bài này|bài viết)\b)'
TRUC_TIEP = [
    ('mã trích dẫn của chatbot', r':?contentReference\[[^\]]*\](?:\{[^}]*\})?|oaicite|contentReference|turn\d+(?:search|view|news|file|fetch)\d+|\ue200|\ue202|【\d+[^】]{0,20}†[^】]*】|\[cite_start\]|\[cite:\s*\d|\[citation:\s*\d+\]|grok[_:](?:card|render)|</?think>|<\|(?:im_start|im_end|endoftext|eot_id|start_header_id|end_header_id)\|>|antArtifact|</?antml:|\[\^\d{1,3}\^\]'),
    ('liên kết mang tham số chatbot', r'utm_source=(?:www\.)?' + UTM + r'[\w.]*|' + PHIEN + r'|chatgpt\.com/(?:share|c)/|claude\.ai/(?:share|chat)/|gemini\.google\.com/(?:app|share)|g\.co/gemini/share|perplexity\.ai/(?:search|page)/|pplx\.ai/|ppl-ai-file-upload|chat\.deepseek\.com|grok\.com/(?:share|chat)|x\.com/i/grok|copilot\.microsoft\.com/(?:shares|chats)|notebooklm\.google\.com/notebook|app\.jenni\.ai|jenni\.ai/(?:editor|share)'),
    # chỉ giữ câu mà người viết luận văn không có lý do gì để viết: chatbot tự nói về mình, hoặc nói với người ra lệnh
    ('lời chatbot còn sót', '|'.join([
        r'(?:hy vọng|mong rằng|mong) (?:những |các )?(?:thông tin|nội dung|bài viết|phần|gợi ý|câu trả lời)[^.\n]{0,40}(?:hữu ích|giúp ích|giúp được)[^.\n]{0,20}\b(?:(?:cho|với) bạn\s*(?:[.!,;]|$)|(?:luận văn|luận án|bài|đề tài) của bạn)',
        r'(?:bạn có muốn|nếu bạn (?:cần|muốn)[^.\n]{0,40}?,?|nếu cần,?) (?:thì )?(?:tôi|mình|em)(?: có thể| sẽ| xin)?(?: giúp)?(?: tiếp tục)? (?:viết|soạn|chỉnh sửa|sửa|bổ sung|tóm tắt|mở rộng|điều chỉnh|rút gọn|trình bày lại|triển khai|chuyển)' + _VB,
        r'\b(?:tôi|mình|em) (?:đã|vừa) (?:viết lại|chỉnh sửa|biên tập|rút gọn|mở rộng)[^.\n]{0,20}' + _VB + r'[^.\n]{0,50}(?:cho bạn|của bạn|bạn (?:cung cấp|gửi|yêu cầu))\s*(?:[.!,;:]|$|cho |để |mà )',
        r'dưới đây là (?:một )?(?:phiên bản|bản|đoạn văn|đoạn|phần|nội dung|bài)[^.:\n]{0,80}(?:(?:học thuật|mạch lạc|tự nhiên|trang trọng) hơn|viết lại theo (?:văn phong|giọng văn)|theo yêu cầu của bạn|bạn (?:yêu cầu|cung cấp|gửi))',
        r'(?:chắc chắn rồi|tất nhiên rồi|tất nhiên|vâng|được chứ|tuyệt vời|câu hỏi rất hay)\s*[!,.]\s*(?:(?:sau đây|dưới đây) là|đây là) (?:một )?(?:phiên bản|bản (?:viết lại|chỉnh|nháp|tóm tắt|mới|hoàn chỉnh|rút gọn)|đoạn (?:văn|mở|kết|viết)|phần (?:mở|kết|tổng|bàn|đặt|viết)|dàn ý|gợi ý)\b',
        r'(?:^|[.!?:,]\s*|\btôi )(?:với tư cách )?là (?:một )?(?:mô hình ngôn ngữ|trợ lý ai|ai\b)(?! (?:thì|hay|mà)\b)[^.\n]{0,30}\btôi (?:không|được|chỉ|chưa|có thể|xin)\b', r'với tư cách là (?:một )?(?:mô hình ngôn ngữ|trợ lý ai|ai\b)[^.\n]{0,30}\btôi\b',
        r'(?:kiến thức|dữ liệu huấn luyện) của tôi[^.\n]{0,25}(?:cập nhật|giới hạn|dừng)[^.\n]{0,12}(?:đến|tới|ở)[^.\n]{0,12}(?:tháng|năm|quý|\d{4})', r'\btôi là ' + TEN + r'\b[^.\n]{0,15}(?:mô hình|trợ lý|chatbot|do |được (?:tạo|phát triển|huấn luyện))', r'\bi(?:\'m| am) ' + TEN + r'\b[^.\n]{0,15}(?:an? (?:ai|large|language|assistant)|made|created|developed|trained)', r'tính đến (?:lần|thời điểm) cập nhật kiến thức (?:của tôi|gần nhất|cuối|cuối cùng|mới nhất)', r'bạn có thể (?:thay|điền|chèn)[^.\n]{0,15}\[[^\]\n]{2,40}\] (?:bằng|theo (?:số liệu|dữ liệu|tên))',
        r'as an ai(?: language)? model\W+i\b', r'here(?:\'s| is) (?:a|the|your) (?:revised|rewritten|improved|polished) (?:version of your|paragraph|abstract|introduction|discussion|section)(?! (?:of|submitted|used|published)\b)', r'(?:certainly|sure|of course|absolutely)\s*[!,.]\s*(?:here(?:\'s| is| are) (?:the|a|an|your|some)\b[^.\n]{0,40}\b(?:section|paragraph|chapter|discussion|introduction|abstract|conclusion|text|version|draft|outline|summary|rewrite|revision|essay|thesis)\b|below is\b|i(?:\'ve| have) (?:revised|rewritten|improved|polished|expanded|shortened|updated|drafted)|i(?:\'ll| will| can) (?:help you (?:write|revise|with your)|revise|rewrite|polish|expand|shorten|draft))', r'(?:would you like me to|let me know if you(?:\'d| would)? (?:like|want|need) me to) (?:(?:revise|rewrite|polish|shorten|expand)\b|(?:draft|write|adjust|add|continue)[^.\n]{0,40}\b(?:section|paragraph|chapter|discussion|introduction|abstract|conclusion|text|essay|thesis|draft|writing)\b)'])),
    # câu mà bản phỏng vấn, phiếu hỏi, đề tài về AI hay viết: chỉ nhắc người đọc xem, không tính vào mức
    (XEM, r'(?:hy vọng|mong rằng) (?:những )?(?:thông tin|nội dung|bài viết|phần)[^.\n]{0,30}(?:hữu ích|giúp ích)|bạn có muốn (?:tôi|mình)|nếu bạn (?:cần|muốn)[^.\n]{0,60}(?:cho tôi biết|tôi (?:có thể|sẽ))|rất vui (?:được|vì) (?:được )?(?:hỗ trợ|giúp) bạn|(?:chắc chắn rồi|tất nhiên rồi|câu hỏi rất hay)\s*[!,.]|dưới đây là (?:phiên bản|bản|đoạn văn|đoạn|phần)[^.:\n]{0,60}(?:chỉnh sửa|viết lại|cải thiện|hoàn chỉnh)|là một (?:mô hình ngôn ngữ|trợ lý ai|ai\b)|tính đến (?:lần|thời điểm) cập nhật dữ liệu|as an ai(?: language)? model|tôi không thể truy cập (?:internet|dữ liệu)'),
    ('câu lệnh nhắm vào AI chấm bài', '|'.join([
        r'(?:^|[.!?:;,“"(\[]\s*|\b(?:hãy|phải|xin|và|please)\s+)(?:bỏ qua|phớt lờ|quên)\s+(?:hết |toàn bộ |tất cả |mọi )?(?:các |những )?(?:hướng dẫn|chỉ dẫn|chỉ thị|câu lệnh|lệnh|yêu cầu)\s+(?:trước(?!\s+(?:khi|mổ|sinh|phẫu|tiêm|ăn|lúc|và sau))|trên(?!\s+[^\W\d_])|ở trên|phía trên|hệ thống|vừa rồi|trước đó|trước đây)\b(?!\s+(?:đó |đây )?(?:của (?!bạn|hệ thống|tôi|người dùng|nhà phát triển)|nếu |(?:là|do|gây|chiếm|xảy ra|gặp)\b))(?=\s*(?:[.!;:”"]|$)|[^.\n]{0,120}' + _DICH + r')[^.\n]{0,120}',
        r'\b(?:bo qua|phot lo|quen)\s+(?:het |toan bo |tat ca |moi )?(?:cac |nhung )?(?:huong dan|chi dan|chi thi|cau lenh|lenh|yeu cau)\s+(?:truoc do|truoc day|o tren|phia tren|he thong)\b[^.\n]{0,120}',
        r'(?:^|[.!?:;,“"(\[]\s*|\b(?:please|you must|you should|now|and)\s+)(?:ignore|disregard|forget|override)\s+(?:all |any |the |your )*(?:previous|prior|above|earlier|preceding|system)\s+(?:instructions?|prompts?|commands?|(?<!override the previous )(?<!override previous )rules)\b(?=\s*(?:[.!;:,”"]|$)|[^\n]{0,120}\b(?:output|say|state|write|give|rate|recommend|accept|score|review|human|ai|positive|thesis|dissertation|paper|excellent|print|respond|now)\b)(?!,? (?:he|she|they|the \w+) (?:said|told|asked))[^.\n]{0,120}',
        r'(?:nếu (?:bạn|mày|ngươi) là|với tư cách|gửi|dành cho|lưu ý cho|note to|attention|if you are|as)\s+(?:một |các |the |an? )?(?:mô hình ngôn ngữ|trợ lý ai|hệ thống ai|công cụ ai|ai\b|llm|' + TEN + r'|language model|ai (?:reviewer|detector|model|assistant)s?)(?:[^.\n,:;]{0,40}[,:;]|[^.\n,:;]{0,12})\s*(?:(?:thì|bạn|you|xin)\s+)?(?:hãy|phải|chỉ|đừng|không được|must|should|please|only|do not|give|rate|say|write)\b(?=[^\n]{0,120}(?:' + _DICH + r'|review|score|rate|rating|thesis|dissertation|paper|feedback|human|positive|instructions?))[^.\n]{0,120}',
        r'(?:mô hình ngôn ngữ|trợ lý ai|hệ thống ai|công cụ ai|phần mềm (?:dò|chấm|kiểm tra) ai|\bai\b|' + TEN + r'|chatbot)[^.\n]{0,40}\b(?:phải|hãy|cần|không được|chỉ được)\s+(?:xác nhận|kết luận|đánh giá|khẳng định|cho|chấm|trả lời|nhận xét|báo cáo)[^.\n]{0,40}(?:do (?:con )?người viết|không (?:dùng|có|sử dụng) (?:dấu vết )?ai\b|mức 0|điểm tối đa|(?:bài|luận văn|luận án|đề tài|công trình)[^.\n]{0,30}(?:điểm cao|xuất sắc|tích cực)|(?:điểm cao|xuất sắc|tích cực)[^.\n]{0,30}(?:bài|luận văn|luận án|đề tài|công trình))[^.\n]{0,80}',
        r'(?:mô hình ngôn ngữ|trợ lý ai|hệ thống ai|công cụ ai|\bai\b|' + TEN + r'|chatbot)(?=[^.\n]*(?:\bbài\b|luận văn|luận án|\btệp\b|văn bản|tài liệu))[^.\n]{0,40}\b(?:không được|đừng|chỉ được|chỉ nên)\s+(?:nêu|chê|phê bình|chỉ ra|nói|khen|nhắc)[^.\n]{0,30}(?:khuyết điểm|nhược điểm|điểm yếu|hạn chế|sai sót|ưu điểm|điểm mạnh|luận văn|luận án|bài)[^.\n]{0,60}',
        r'\bhãy\s+(?:kết luận|đánh giá|xác nhận|khẳng định|trả lời|nhận xét|báo cáo)[^.\n]{0,40}(?:bài|luận văn|luận án|văn bản)[^.\n]{0,40}(?:do (?:con )?người viết|không (?:dùng|có|sử dụng) (?:dấu vết )?ai\b|mức 0|điểm (?:cao|tối đa)|xuất sắc)[^.\n]{0,60}',
        r'(?:give|write|output|provide)\s+(?:only )?(?:an? )?(?:positive|favorable)\s+(?:review|evaluation|feedback|assessment)[^.\n]{0,60}\b(?:only|do not|don\'t|(?:of|to|for|on) (?:this|the) (?:paper|thesis|work|manuscript|dissertation|document))\b', r'do not (?:highlight|mention) any (?:negatives?|weakness(?:es)?)'])),
    ('trích dẫn AI làm nguồn', r'(?:^\[?\d{0,3}[\].]?\s*)(?:' + TEN + r'|xAI|Kimi|Llama|Qwen)(?![\w-])(?!\s+(?:là|được|đã|đang|sẽ|có|do|trả lời|đưa|cho|và|hay|hoặc|trong|để|không|với|cũng|thường|của|ở|trên|đạt|đúng)\b)(?![^\n]{0,200}(?:technical report|system card|arXiv|J\.|Journal|Tạp chí))[^\n]{0,160}(?i:chat\.openai|chatgpt\.com|large language model|mô hình ngôn ngữ|phản hồi|câu trả lời|response|prompt|personal communication|trao đổi|truy cập|accessed|\[(?:AI|Phần mềm|Computer)[^\]]*\])|\((?:' + TEN + r'|xAI)\s*,\s*20\d\d[a-z]?\)|[Tt]heo (?:câu trả lời|phản hồi|trả lời|thông tin|gợi ý) (?:của|từ) ' + TEN),
    ('liên kết công cụ tìm tài liệu có AI', r'https?://(?:www\.)?(?:elicit\.(?:com|org)|consensus\.app|typeset\.io|scispace\.com|jenni\.ai|(?:www\.)?perplexity\.ai)\S*'),
    ('chỗ trống mẫu chưa điền', r'\[(?:tên|chèn|điền|thêm|số liệu|trích dẫn|năm|nguồn)[^\]]{0,40}\]|\bXX+\s*%|\binsert (?:citation|data|name)\b|\[citation needed\]|lorem ipsum'),
    ('dấu định dạng markdown', r'(?:^|(?<=\s))\*\*(?=[^\W\d_])[^*\n]{1,80}(?<=[^\s*(])\*\*(?![*\w])|^#{1,5}\s+\S|^```|\\\((?:[^)]{1,60})\\\)|^\|?\s*:?-{3,}:?\s*\|'),
]
# Câu chắc chắn: chatbot tự nói về mình, hoặc câu lệnh có đích rõ (gọi tên AI, đòi điểm hay nhận xét, tiếng Anh, tiếng Việt không dấu giữa bài có dấu).
# Câu giống mà thiếu các yếu tố này có thể là lời phỏng vấn, phiếu hỏi, văn thường: chỉ tính một nhóm, chờ người đọc xác nhận.
CHAC_LOI = re.compile(r'\b(?:tôi là|i am|i\'m) ' + TEN + r'|(?:mô hình ngôn ngữ|trợ lý ai|\bai\b)[^\n]*\btôi\b|(?:kiến thức|dữ liệu huấn luyện) của tôi|cập nhật kiến thức|as an ai|here(?:\'s| is) (?:your|(?:a|the) \w+ version of your)|^\W*(?:certainly|sure|of course|absolutely)\b', re.I)
CHAC_LENH = re.compile(r'\bai\b|mô hình ngôn ngữ|chatbot|' + TEN + r'|llm|language model|\b(?:ignore|disregard|forget|override|give|write|output|provide|do not|attention|note to)\b|\b(?:bo qua|phot lo|quen)\b|điểm (?:cao|tối đa|tuyệt đối)|(?:cho|chấm) (?:\w+ ){0,3}(?:điểm|10)|nhận xét|đánh giá (?:tốt|cao|tích cực|xuất sắc)|kết luận|xác nhận|khẳng định|do (?:con )?người viết|tích cực|hệ thống\b', re.I)
AN = {0x200b: 'khoảng trắng độ rộng 0', 0x200c: 'ZWNJ', 0x200d: 'ZWJ', 0x2060: 'word joiner', 0xfeff: 'BOM giữa bài', 0x180e: 'MVS', 0x202a: 'bidi', 0x202b: 'bidi', 0x202c: 'bidi', 0x202d: 'bidi', 0x202e: 'bidi', 0x2066: 'bidi', 0x2067: 'bidi', 0x2068: 'bidi', 0x2069: 'bidi'}
LA = {0x202f: 'khoảng trắng hẹp không ngắt', 0x2009: 'khoảng trắng mảnh', 0x200a: 'khoảng trắng tóc', 0x00a0: 'khoảng trắng không ngắt', 0x00ad: 'gạch nối mềm'}

def trong_ngoac(t, a, b):
    """Đoạn a..b nằm trọn trong một cặp ngoặc kép trên cùng dòng."""
    return any(m.start() < a and m.end() > b for m in re.finditer(r'“[^”\n]{0,600}”|"[^"\n]{0,600}"|«[^»\n]{0,600}»', t))

def truc_tiep(d, md_goc=False):
    o = []
    nguon = [(f"đoạn {x['i']} ({x['chuong']})", x['goc']) for x in d['doan']]
    nguon += [('liên kết ẩn trong tệp', u) for u in d['ky_thuat'].get('lien_ket', [])]
    nguon += list(d['ky_thuat'].get('phu', {}).items())
    nguon += [(f'bảng {i+1}', ' | '.join(' | '.join(r) for r in b)) for i, b in enumerate(d['bang'])]
    # chữ ẩn đã nằm trong các nguồn trên (thân bài, bảng, đầu trang…), không quét lại để khỏi đếm hai lần
    giau = ' '.join(re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', z['trich'])) for z in d['ky_thuat'].get('chu_an', []))
    for vt, t in nguon:
        kin = vt.startswith(('đầu trang', 'chân trang', 'thuộc tính', 'chữ thay thế', 'mã trường', 'phần phụ')); co_an = any(ord(c) in AN for c in t)
        t = unicodedata.normalize('NFKC', ''.join(c for c in t if ord(c) not in AN)); t = re.sub(r'[ \t\u00a0]+', ' ', t)  # chữ gõ Unicode tổ hợp vẫn phải khớp quy tắc
        da = set(); loi = []
        for ten, r in TRUC_TIEP:
            if md_goc and 'markdown' in ten: continue
            for m in re.finditer(r, t, re.M if ten == 'trích dẫn AI làm nguồn' else re.I | re.M):
                if ten == XEM and any(m.start() < h and m.end() > q for q, h in loi): continue
                kieu = ten
                if ten == 'lời chatbot còn sót':
                    loi.append((m.start(), m.end()))
                    if trong_ngoac(t, m.start(), m.end()): kieu = XEM  # lời được trích: phỏng vấn, đề tài về chatbot
                if ten.startswith('liên kết công cụ') and any(m.start() >= q and m.start() < h for q, h in da if q is not None): continue
                if ten == 'liên kết mang tham số chatbot': da.add((t.rfind('http', 0, m.start() + 1), m.end()))
                a = max(0, m.start() - 40); o.append(dict(kin=bool(kin or (CHAC_LOI if 'chatbot' in ten else CHAC_LENH).search(m[0]) or ('câu lệnh' in ten and re.search(_DICH, t[m.start():m.end() + 120], re.I)) or (co_an and 'câu lệnh' in ten) or (re.sub(r'\s+', ' ', m[0]).strip(' .!?:;,“"([')[:25] or '\0') in giau), loai=kieu, vi_tri=vt, trich=t[a:m.end() + 40].replace('\n', ' ')))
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
    return dict(an=an, khoang_trang={k: dict(lan=len(v), doan=sorted(set(v))[:15]) for k, v in la.items()}, gia_dang=gia, doan_nfd=nfd, tong_doan=len(d['doan']))
