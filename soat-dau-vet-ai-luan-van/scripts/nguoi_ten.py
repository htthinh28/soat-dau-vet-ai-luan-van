"""Họ tên người đọc, người chạy, người xác minh: có phải người không, có phải cùng một người không."""
import re, unicodedata
from ten_ai import TEN
# chữ Kirin, Hy Lạp trông giống chữ Latinh -> chữ Latinh
GIONG = str.maketrans('АВЕЅІЈКМНОРСТУХҮаеѕіјорсухԁԛԝһъмтнкгαοιυνρΑΒΕΖΗΙΚΜΝΟΡΤΥΧ', 'ABESIJKMHOPCTYXYaesijopcyxdqwhbmtnkraoiuvpABEZHIKMNOPTYX')
_DANH = {'gs', 'pgs', 'gsts', 'pgsts', 'ts', 'tskh', 'ths', 'cki', 'ckii', 'ck1', 'ck2', 'bs', 'bscki', 'bsckii', 'bsck1', 'bsck2', 'bsnt', 'ds', 'dsck1', 'dsck2', 'cn', 'ks', 'dd', 'nths', 'prof', 'dr', 'phd', 'md', 'msc', 'assoc'}
_CHU = ('phó giáo sư', 'giáo sư', 'tiến sĩ', 'tiến sỹ', 'thạc sĩ', 'thạc sỹ', 'bác sĩ', 'bác sỹ', 'dược sĩ', 'dược sỹ', 'cử nhân', 'kỹ sư', 'điều dưỡng', 'chuyên khoa ii', 'chuyên khoa i', 'chuyên khoa 2', 'chuyên khoa 1', 'khoa học', 'nội trú', 'ông', 'bà', 'thầy', 'cô', 'anh', 'chị', 'người đọc')
_TRAN = {'kimi', 'llama', 'poe', 'manus', 'minimax', 'xai', 'o1', 'o3', 'o4', 'bard', 'siri', 'alexa', 'kiki', 'ernie', 'mistral', 'phi', 'gemma'}
_MAY = re.compile(r'chat\s*gpt|gpt|gemini|claude|copilot|deepseek|grok|qwen|\b(?:ai|a\.i|llm|bot|robot|assistant|ảo)\b|chatbot|\bo[134](?:-?(?:mini|pro|preview))\b|trí tuệ nhân tạo|trợ lý|phần mềm|công cụ|hệ thống|mô hình|máy (?:tính|chấm|học)|\b' + TEN + r'\b', re.I)

def sach(t):
    """NFKC, bỏ ký tự không nhìn thấy, đổi chữ giả dạng về Latinh, gộp khoảng trắng."""
    t = ''.join(c for c in unicodedata.normalize('NFKC', str(t)) if unicodedata.category(c) not in ('Cf', 'Cc', 'Co', 'Cn')).translate(GIONG)
    return ' '.join(unicodedata.normalize('NFC', t).split())

khong_dau = lambda t: ''.join(c for c in unicodedata.normalize('NFD', str(t).replace('đ', 'd').replace('Đ', 'D')) if not unicodedata.combining(c))

def ten_goc(t):
    """Các tiếng của họ tên, đã bỏ học hàm, học vị, phụ chú ("đọc lần 2", số, ngoặc)."""
    t = re.sub(r'[(\[{].*?(?:[)\]}]|$)', ' ', sach(t)).lower(); t = re.sub(r'(?<=[^\W\d_])\.(?=\s|$)', ' ', t)
    manh = [z for z in re.split(r'\s[-–—]\s?|[,;/|:]', t) if z.strip()]; o = []
    for z in manh:
        z = ' '.join(re.sub(r'\b(?:gs|pgs|ts|ths|bs|cki+|bscki+)(?:\.|(?=\s|$))', lambda m: m[0].replace('.', ' '), z).replace('.', ' ').split())
        z = re.sub(r'\b(?:đọc|doc|lần|lan|thứ|thu)\s+(?:lần |lan |thứ |thu )?\d+\b|\blần (?:hai|ba|một)\b|\bbản \d+\b', ' ', z); z = ' '.join(re.sub(r'\d+', lambda m: m[0] if re.search(r'ck$', z[:m.start()]) else ' ', z).split())
        doi = True
        while doi:
            doi = False
            for c in _CHU:
                if z == c or z.startswith(c + ' '): z = z[len(c):].strip(); doi = True
            w = z.split()
            if w and khong_dau(w[0]) in _DANH: z = ' '.join(w[1:]); doi = True
            elif w and khong_dau(w[-1]) in _DANH - {'dd', 'ds', 'cn', 'ks'}: z = ' '.join(w[:-1]); doi = True
        if len(z.split()) > len(o): o = z.split()
    return o

def loi_nguoi(t):
    """'' nếu có vẻ là họ tên người; không thì lý do."""
    if not str(t).strip() or str(t).startswith('Chưa'): return 'thiếu họ tên'
    s = sach(t); g = ten_goc(t)
    if _MAY.search(s) or ' '.join(khong_dau(z) for z in s.lower().split()) in _TRAN or any(z in s.lower().replace(' ', '') for z in ('chatgpt', 'trítuệnhântạo')): return 'phải là người, không phải công cụ AI'
    if len(g) < 2: return 'phải ghi đủ họ và tên'
    if re.search(r'[^\W\d_]', ''.join(c for c in s if 'LATIN' not in unicodedata.name(c, ''))): return 'họ tên có ký tự lạ'
    return ''

def cung_nguoi(a, b):
    """Hai cách ghi có thể là một người: trùng tên; một bên bỏ dấu; một bên viết tắt họ, đệm. Khác dấu thật (Hùng, Hưng) là hai người."""
    x, y = ten_goc(a), ten_goc(b)
    if not x or not y: return True
    if sorted(x) == sorted(y): return True
    kx, ky = [khong_dau(z) for z in x], [khong_dau(z) for z in y]
    if sorted(kx) == sorted(ky) and (x == kx or y == ky): return True
    tat = lambda p, q: p == q or (min(len(p), len(q)) == 1 and p[0] == q[0])
    return kx[-1] == ky[-1] and len(kx) == len(ky) and len(kx[-1]) > 1 and all(map(tat, kx, ky)) and any(len(z) == 1 for z in kx[:-1] + ky[:-1]) and (x[-1] == y[-1] or x == kx or y == ky)
