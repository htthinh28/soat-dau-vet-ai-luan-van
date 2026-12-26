"""Điểm máy + chỉ số văn phong + cụm từ. Thuần Python, chạy hoàn toàn trên máy, không gửi văn bản đi đâu."""
import re, gzip, json, math, os, collections, statistics as st
from doc_tai_lieu import tok, cau
with gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'mo_hinh.json.gz'), 'rt', encoding='utf-8') as _f: _M = json.load(_f)
_I = {g: i for i, g in enumerate(_M['vocab'])}
NGUONG = _M['nguong']

def _ng(t):
    o = []
    for c in re.split(r"[.,;:!?()\[\]\n\"“”]+", t.lower()):
        w = re.findall(r"[^\W\d_]+", c)
        for n in (1, 2, 3): o += [' '.join(w[i:i + n]) for i in range(len(w) - n + 1)]
    return o

def diem(t, k=6):
    """(điểm, các cụm ≥2 tiếng kéo điểm về phía AI)."""
    c = collections.Counter(g for g in _ng(t) if g in _I)
    v = {g: (1 + math.log(n)) * _M['idf'][_I[g]] for g, n in c.items()}
    nm = math.sqrt(sum(x * x for x in v.values())) or 1
    p = {g: x / nm * _M['coef'][_I[g]] for g, x in v.items()}
    top = [g for g, x in sorted(p.items(), key=lambda z: -z[1]) if ' ' in g and x > 0]
    gon = []
    for g in top:
        if not any(g in h or h in g for h in gon): gon.append(g)
        if len(gon) == k: break
    return sum(p.values()) + _M['b'], gon

def diem_tc(t):
    """Kênh 2: điểm nghi trau chuốt (người viết, AI sửa). Ngưỡng NGUONG_TC."""
    c = collections.Counter(g for g in _ng(t) if g in _I)
    v = {g: (1 + math.log(n)) * _M['idf'][_I[g]] for g, n in c.items()}
    nm = math.sqrt(sum(x * x for x in v.values())) or 1
    return sum(x / nm * _M['coef_tc'][_I[g]] for g, x in v.items()) + _M['b_tc']
NGUONG_TC = _M['nguong_tc']
GIOI_HAN = ('Điểm máy học từ văn của GPT-4/4o, Gemini 2.x, DeepSeek V3/R1, Llama 3.x; chưa đo riêng với các AI khác (Claude, Grok, Qwen, Kimi, Mistral…). Với mô hình đời mới độ nhạy thấp: chỉ bắt 1/8 đoạn viết trọn và 0/6 đoạn trau chuốt trong phép thử ngày 26/12/2026. '
            'Không có cờ không có nghĩa là không dùng AI.')

def muc(d): return 'nghiêm' if d > NGUONG['nghiem'] else 'vừa' if d > NGUONG['vua'] else 'rộng' if d > NGUONG['rong'] else ''

# Mẫu cấu trúc: (tên, regex, mật độ/1.000 tiếng ở văn AI, ở luận văn HUST, ở Tạp chí Y học VN 2018-10/2022)
CAU_TRUC = [
    ('không chỉ… mà còn', r'không (?:chỉ|những|đơn thuần)[^.;]{3,160}?mà (?:còn|là|cả)', 2.10, .14, .06),
    ('đuôi câu nối thêm (", từ đó/qua đó/góp phần/đồng thời/giúp…")', r', (?:từ đó|qua đó|góp phần|đồng thời|giúp|nhằm|tạo điều kiện|mở ra)', 5.09, .90, .24),
    ('liệt kê bộ ba "A, B và C"', r'(?:[^\W\d_]+ ){0,4}[^\W\d_]+, (?:[^\W\d_]+ ){0,4}[^\W\d_]+,? và ', 7.47, 3.37, 2.24),
    ('từ nối mở câu (Đáng chú ý, Tóm lại, Hơn nữa, Đặc biệt, Đồng thời, Bên cạnh đó)', r'(?:^|[.!?] )(?:Đáng chú ý|Tóm lại|Hơn nữa|Đặc biệt|Đồng thời|Bên cạnh đó)', 1.18, .61, .22),
]
# Cụm sáo: (cụm, số lần/100.000 tiếng: AI, HUST, y văn)
CUM = [('then chốt', 34, .3, .4), ('mở ra hướng', 48, .6, .1), ('hướng đi mới', 33, .6, .1), ('tập trung vào việc', 112, 6.1, .2),
       ('không chỉ giúp', 72, 1, .3), ('mà còn góp phần', 42, 1.3, .3), ('nghiên cứu này tập trung', 62, 2, .1), ('đang trở thành', 51, 2, .7),
       ('các yếu tố như', 50, 1.3, 1.8), ('nhấn mạnh tầm quan trọng', 22, 1, .2), ('giảm thiểu tác động', 43, 1, .1), ('giảm thiểu rủi ro', 33, 1.5, .1),
       ('đóng góp vào việc', 17, .1, .3), ('tăng cường khả năng', 30, .8, .6), ('góp phần vào', 34, 1.7, 1), ('nghiên cứu mới đây', 17, .1, .2),
       ('đang đối mặt', 17, .8, .1), ('quý giá', 12, .6, .1), ('phối hợp chặt chẽ', 13, .1, .3), ('bền vững và', 17, .1, .1), ('mở ra tiềm năng', 10, .6, .1), ('tóm lại', 22, 1, .9)]

# CV độ dài câu dùng độ lệch chuẩn mẫu (n - 1). Trung vị đo lại 26/12/2026: văn AI 0,22; luận văn HUST 0,42; Tạp chí YHVN 0,59; 38 luận văn y khoa 0,53 (thấp nhất 0,42).
def chi_so(t):
    n = len(tok(t)) or 1; x = [len(tok(s)) for s in cau(t)]
    o = {'tieng': n, 'so_cau': len(x), 'tb_cau': round(st.mean(x), 1) if x else 0,
         'cv_cau': round(st.stdev(x) / st.mean(x), 2) if len(x) >= 5 else None,
         'so_lieu_1000': round(len(re.findall(r'\d+(?:[.,]\d+)?', t)) / n * 1000, 1)}
    o['cau_truc'] = {k: round(len(re.findall(r, t)) / n * 1000, 2) for k, r, *_ in CAU_TRUC}
    return o

def tim_cum(vx):
    o = []
    for c, a, h, m in CUM:
        v = [x['i'] for x in vx for _ in re.finditer(r'(?<!\w)' + c + r'(?!\w)', x['t'].lower())]
        if v: o.append(dict(cum=c, lan=len(v), doan=v[:12], ai=a, hust=h, yvan=m))
    n = sum(len(tok(x['t'])) for x in vx) or 1
    for x in o: x['mat_do'] = round(x['lan'] / n * 1e5, 1)
    return sorted(o, key=lambda x: -x['lan'] * math.log(x['ai'] / max(x['hust'], x['yvan'], .1)))

def tim_cau_truc(vx):
    n = sum(len(tok(x['t'])) for x in vx) or 1; o = []
    for ten, r, a, h, m in CAU_TRUC:
        v = [(x['i'], z.group(0).strip()[:140]) for x in vx for z in re.finditer(r, x['t'])]
        o.append(dict(mau=ten, lan=len(v), mat_do=round(len(v) / n * 1000, 2), ai=a, hust=h, yvan=m, vi_du=v[:6]))
    return o
