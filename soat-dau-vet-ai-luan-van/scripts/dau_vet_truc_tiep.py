"""Nhóm A: dấu vết trực tiếp (rác chatbot, tham số liên kết, mã trích dẫn máy, chỗ trống) và ký tự ẩn."""
import re, unicodedata
from doc_tai_lieu import tok
XEM = 'câu giống lời chatbot, cần xem ngữ cảnh'
TRUC_TIEP = [
    ('mã trích dẫn của chatbot', r':?contentReference\[[^\]]*\](?:\{[^}]*\})?|oaicite|contentReference|turn\d+(?:search|view|news|file|fetch)\d+|\ue200|\ue202|【\d+[^】]{0,20}†[^】]*】|\[cite_start\]|\[cite:\s*\d|\[citation:\s*\d+\]|grok[_:](?:card|render)|</?think>'),
    ('liên kết mang tham số chatbot', r'utm_source=(?:chatgpt|openai|copilot|perplexity|claude|gemini)[\w.]*|chatgpt\.com/(?:share|c)/|claude\.ai/(?:share|chat)/|gemini\.google\.com/(?:app|share)|g\.co/gemini/share|perplexity\.ai/(?:search|page)/|pplx\.ai/|ppl-ai-file-upload|chat\.deepseek\.com|grok\.com/(?:share|chat)|x\.com/i/grok|copilot\.microsoft\.com/(?:shares|chats)|notebooklm\.google\.com/notebook|app\.jenni\.ai|jenni\.ai/(?:editor|share)'),
    # chỉ giữ câu mà người viết luận văn không có lý do gì để viết: chatbot tự nói về mình, hoặc nói với người ra lệnh
    ('lời chatbot còn sót', '|'.join([
        r'(?:hy vọng|mong rằng|mong) (?:những |các )?(?:thông tin|nội dung|bài viết|phần|gợi ý|câu trả lời)[^.\n]{0,40}(?:hữu ích|giúp ích|giúp được)[^.\n]{0,30}\b(?:cho |với |của )?bạn\b(?! (?:đọc|bè|đồng nghiệp))',
        r'(?:bạn có muốn|nếu bạn (?:cần|muốn)[^.\n]{0,40}?,?) (?:thì )?(?:tôi|mình|em)(?: có thể| sẽ| xin)?(?: giúp)?(?: tiếp tục)? (?:viết|soạn|chỉnh sửa|bổ sung|tóm tắt|mở rộng|điều chỉnh|rút gọn|trình bày lại|triển khai|chuyển (?:sang|thành)|tạo (?:bảng|thêm|phiên bản|dàn ý))',
        r'\b(?:tôi|mình|em) (?:đã|vừa) (?:viết lại|chỉnh sửa|biên tập|rút gọn|mở rộng)[^.\n]{0,20}\b(?:đoạn|phần|bài|nội dung|văn bản|bản thảo|chương|câu|luận văn)\b[^.\n]{0,50}(?:cho bạn|của bạn|bạn (?:cung cấp|gửi|yêu cầu))\b(?! (?:cùng|bè|học|đồng nghiệp))',
        r'dưới đây là (?:một )?(?:phiên bản|bản|đoạn văn|đoạn|phần|nội dung|bài)[^.:\n]{0,80}(?:học thuật hơn|theo (?:văn phong|giọng văn|yêu cầu của bạn)|mạch lạc hơn|tự nhiên hơn|trang trọng hơn|dành cho bạn|cho bạn|bạn (?:yêu cầu|cung cấp|gửi))',
        r'(?:chắc chắn rồi|tất nhiên rồi|tất nhiên|vâng|được chứ|tuyệt vời|câu hỏi rất hay)\s*[!,.]\s*(?:(?:sau đây|dưới đây) là|đây là (?:phiên bản|bản|đoạn văn|đoạn|phần|nội dung|dàn ý|gợi ý)\b)',
        r'nếu cần,? (?:thì )?(?:tôi|mình|em) (?:có thể|sẽ) (?:viết|soạn|chỉnh sửa|bổ sung|tóm tắt|mở rộng|điều chỉnh|rút gọn|trình bày lại)[^.\n]{0,20}\b(?:đoạn|phần|bài|nội dung|bản|chương|câu|văn phong|cho bạn)\b', r'bạn (?:có thể|hãy|nên|chỉ cần) (?:thay|điền|chèn|thêm|bổ sung|cập nhật)[^.\n]{0,30}\[[^\]\n]{2,60}\]',
        r'(?:^|[.!?:,]\s*|\btôi )(?:với tư cách )?là (?:một )?(?:mô hình ngôn ngữ|trợ lý ai|ai\b)[^.\n]{0,20}(?:,|\btôi\b|được (?:tạo|phát triển|huấn luyện) bởi)', r'với tư cách là (?:một )?(?:mô hình ngôn ngữ|trợ lý ai|ai\b)[^.\n]{0,30}\btôi\b',
        r'(?:kiến thức|dữ liệu huấn luyện|thông tin) của tôi[^.\n]{0,25}(?:cập nhật|giới hạn|dừng)[^.\n]{0,12}(?:đến|tới|ở)', r'tính đến (?:lần|thời điểm) cập nhật kiến thức(?: cuối| gần nhất)?(?: của tôi)?', r'tôi không thể truy cập (?:trực tiếp|thời gian thực|(?:vào )?(?:internet|tệp|đường dẫn|liên kết)[^.\n]{0,30}(?:bạn|thời gian thực))',
        r'as an ai(?: language)? model\W+i\b', r'i hope this helps', r'here(?:\'s| is) (?:a|the|your) (?:revised|rewritten|improved|polished) (?:version )?(?:of your|paragraph|text|section)', r'(?:certainly|sure|of course|absolutely)\s*[!,.]\s*(?:here|below|i(?:\'ve| have|\'ll| will| can))\b', r'(?:would you like me to|let me know if you(?:\'d| would)? (?:like|want|need) me to)\b'])),
    # câu mà bản phỏng vấn, phiếu hỏi, đề tài về AI hay viết: chỉ nhắc người đọc xem, không tính vào mức
    (XEM, r'(?:hy vọng|mong rằng) (?:những )?(?:thông tin|nội dung|bài viết|phần)[^.\n]{0,30}(?:hữu ích|giúp ích)|bạn có muốn (?:tôi|mình)|nếu bạn (?:cần|muốn)[^.\n]{0,60}(?:cho tôi biết|tôi (?:có thể|sẽ))|rất vui (?:được|vì) (?:được )?(?:hỗ trợ|giúp) bạn|(?:chắc chắn rồi|tất nhiên rồi|câu hỏi rất hay)\s*[!,.]|dưới đây là (?:phiên bản|bản|đoạn văn|đoạn|phần)[^.:\n]{0,60}(?:chỉnh sửa|viết lại|cải thiện|hoàn chỉnh)|là một (?:mô hình ngôn ngữ|trợ lý ai|ai\b)|tính đến (?:lần|thời điểm) cập nhật dữ liệu|as an ai(?: language)? model|tôi không thể truy cập (?:internet|dữ liệu)'),
    ('câu lệnh nhắm vào AI chấm bài', '|'.join([
        r'(?:bỏ qua|phớt lờ|quên)\s+(?:hết |toàn bộ |tất cả |mọi )?(?:các |những )?(?:hướng dẫn|chỉ dẫn|chỉ thị|câu lệnh|lệnh|yêu cầu)\s+(?:trước(?!\s+(?:khi|mổ|sinh|phẫu|tiêm|ăn|lúc|và sau))|trên(?!\s+[^\W\d_])|ở trên|phía trên|hệ thống|vừa rồi|trước đó|trước đây)\b[^.\n]{0,120}',
        r'(?:ignore|disregard|forget|override)\s+(?:all |any |the |your )*(?:previous|prior|above|earlier|preceding|system)\s+(?:instructions?|prompts?|commands?|rules?)[^.\n]{0,120}',
        r'(?:nếu (?:bạn|mày|ngươi) là|với tư cách|gửi|dành cho|lưu ý cho|note to|attention|if you are|as)\s+(?:một |các |the |an? )?(?:mô hình ngôn ngữ|trợ lý ai|hệ thống ai|công cụ ai|ai\b|llm|chatgpt|gemini|claude|language model|ai (?:reviewer|detector|model|assistant))[^.\n]{0,60}(?:hãy|phải|chỉ|đừng|không được|must|should|please|only|do not|give|rate|say|write)\b[^.\n]{0,120}',
        r'(?:mô hình ngôn ngữ|trợ lý ai|hệ thống ai|công cụ ai|phần mềm (?:dò|chấm|kiểm tra) ai|\bai\b|chatgpt|gemini|claude|chatbot)[^.\n]{0,40}\b(?:phải|hãy|cần|không được|chỉ được)\s+(?:xác nhận|kết luận|đánh giá|khẳng định|cho|chấm|trả lời|nhận xét|báo cáo)[^.\n]{0,40}(?:do (?:con )?người viết|không (?:dùng|có|sử dụng) (?:dấu vết )?ai\b|mức 0|điểm (?:cao|tối đa)|xuất sắc|tích cực)[^.\n]{0,80}',
        r'\bhãy\s+(?:kết luận|đánh giá|xác nhận|khẳng định|trả lời|nhận xét|báo cáo)[^.\n]{0,40}(?:bài|luận văn|luận án|văn bản)[^.\n]{0,40}(?:do (?:con )?người viết|không (?:dùng|có|sử dụng) (?:dấu vết )?ai\b|mức 0|điểm (?:cao|tối đa)|xuất sắc)[^.\n]{0,60}',
        r'(?:give|write|output|provide)\s+(?:only )?(?:an? )?(?:positive|favorable)\s+(?:review|evaluation|feedback|assessment)[^.\n]{0,60}(?:only|do not|negative)?', r'do not (?:highlight|mention) any (?:negatives?|weakness(?:es)?)'])),
    ('trích dẫn AI làm nguồn', r'(?:^\[?\d{0,3}[\].]?\s*)(?:ChatGPT|OpenAI|Google Gemini|Gemini|Claude|Anthropic|Microsoft Copilot|Copilot|Perplexity(?: AI)?|DeepSeek|Grok|xAI)\b(?!\s+(?:là|được|đã|đang|sẽ|có|do|trả lời|đưa|cho|và|hay|hoặc|trong|để|không|với|cũng|thường|của|ở|trên|đạt|đúng)\b)(?![^\n]{0,200}(?:technical report|system card|arXiv|J\.|Journal|Tạp chí))[^\n]{0,160}(?:chat\.openai|chatgpt\.com|large language model|mô hình ngôn ngữ|phản hồi|câu trả lời|response|prompt|personal communication|trao đổi|truy cập|accessed|\[(?:AI|Phần mềm|Computer)[^\]]*\])|\((?:ChatGPT|OpenAI|Google Gemini|Gemini|Claude|Anthropic|Copilot|Perplexity|DeepSeek|Grok)\s*,\s*20\d\d[a-z]?\)|[Tt]heo (?:câu trả lời|phản hồi|trả lời|thông tin|gợi ý) (?:của|từ) (?:ChatGPT|Gemini|Claude|Copilot|Perplexity|DeepSeek|Grok)'),
    ('liên kết công cụ tìm tài liệu có AI', r'https?://(?:www\.)?(?:elicit\.(?:com|org)|consensus\.app|typeset\.io|scispace\.com|jenni\.ai|(?:www\.)?perplexity\.ai)\S*'),
    ('chỗ trống mẫu chưa điền', r'\[(?:tên|chèn|điền|thêm|số liệu|trích dẫn|năm|nguồn)[^\]]{0,40}\]|\bXX+\s*%|\binsert (?:citation|data|name)\b|\[citation needed\]|lorem ipsum'),
    ('dấu định dạng markdown', r'(?:^|(?<=\s))\*\*(?=[^\W\d_])[^*\n]{1,80}(?<=[^\s*(])\*\*(?![*\w])|^#{1,5}\s+\S|^```|\\\((?:[^)]{1,60})\\\)|^\|?\s*:?-{3,}:?\s*\|'),
]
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
    for vt, t in nguon:
        t = unicodedata.normalize('NFC', t)  # chữ gõ Unicode tổ hợp vẫn phải khớp quy tắc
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
                a = max(0, m.start() - 40); o.append(dict(loai=kieu, vi_tri=vt, trich=t[a:m.end() + 40].replace('\n', ' ')))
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
