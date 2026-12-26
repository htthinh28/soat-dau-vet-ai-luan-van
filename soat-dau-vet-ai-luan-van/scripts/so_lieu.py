"""Nhóm B: kiểm số học n/N (%), cỡ mẫu, bảng cộng 100%."""
import re, collections, math
so = lambda s: float(s.replace(' ', '').replace(',', '.'))
def _hop(n, N, p, dec):
    """p có thể ra từ n/N khi làm tròn dec chữ số không (cho sai thêm 1 đơn vị cuối do làm tròn)."""
    return N > 0 and abs(n / N * 100 - p) <= 1.01 * 10 ** (-dec)
def phan_tram(d):
    o = []; kiem = 0
    for x in d['doan']:
        if x['chuong'] in ('BỎ', 'TLTK'): continue
        # chỉ nhận dạng liền nhau: "173/295 người bệnh (58,6%)", "173/295 người bệnh, chiếm 58,6%"
        for m in re.finditer(r'(?<![\d.,/])(\d{1,5})\s*/\s*(\d{1,5})(?![\d/])(?:(?! và | so với | gần | trên | dưới | còn )[^\d%.,;:()]){0,40}(?:\(\s*(?:chiếm |tỷ lệ |tỉ lệ )*|,?\s*(?:chiếm|đạt)(?: tỷ lệ| tỉ lệ)?\s+)(\d{1,3}(?:[.,]\d{1,2})?)\s*%', x['t']):
            n, N, p = int(m[1]), int(m[2]), so(m[3])
            if n > N or N < 10 or (n <= 12 and 1990 <= N <= 2040) or (n == 20 and N % 10 == 0 and re.search('thị lực', x['t'][max(0, m.start() - 80):m.start()], re.I)): continue  # bỏ phân số nhỏ, tháng/năm, thị lực 20/x
            kiem += 1; dec = len(re.split('[.,]', m[3])[1]) if re.search('[.,]', m[3]) else 0
            if not _hop(n, N, p, dec): o.append(dict(vi_tri=f"đoạn {x['i']} ({x['chuong']})", trich=m[0], dung=round(n / N * 100, max(dec, 1))))
    return dict(da_kiem=kiem, sai=o)
def co_mau(d):
    c = collections.defaultdict(list)
    for x in d['doan']:
        if x['chuong'] in ('BỎ', 'TLTK', 'Tổng quan'): continue
        for m in re.finditer(r'(?:cỡ mẫu|(?<![\w])[nN]\s*=|tổng số|gồm|có|trên)\s*(?:là\s*|cuối cùng\s*(?:là\s*)?)?(\d{2,5})\s*(người bệnh|bệnh nhân|đối tượng|trường hợp|mẫu|phiếu|nhân viên|điều dưỡng|sinh viên|học sinh)?', x['t']):
            if m[0][:1] in 'nN' or m[2] or m[0].startswith('cỡ'): c[int(m[1])].append(f"{x['i']} ({x['chuong']})")
    return {str(k): v[:10] for k, v in sorted(c.items(), key=lambda z: -len(z[1]))[:12]}
def bang(d):
    """Cột có dòng Tổng: cộng số nguyên phía trên có khớp không. Chỉ báo để xem lại, vì bảng nhiều nhóm biến có thể lệch hợp lệ."""
    o = []; kiem = 0
    for i, b in enumerate(d['bang']):
        for r, h in enumerate(b):
            if h and re.match(r'(tổng( cộng)?|total)\s*$', h[0].strip(), re.I) and r >= 3:
                for c in range(1, len(h)):
                    m = re.match(r'(\d+)\s*(?:\(|$)', h[c]); 
                    if not m: continue
                    v = [re.match(r'(\d+)\s*(?:\(|$)', b[k][c]) if c < len(b[k]) else None for k in range(1, r)]
                    v = [int(z[1]) for z in v if z]
                    if len(v) >= 2:
                        kiem += 1
                        if int(m[1]) and sum(v) % int(m[1]):  # bội số: cột gồm nhiều nhóm biến
                            o.append(dict(bang=i + 1, cot=c + 1, tong_ghi=int(m[1]), tong_cong=sum(v)))
    return dict(da_kiem=kiem, lech=o)

def tong_phan_tram(d):
    """Bảng .docx có dòng hoặc cột Tổng ghi 100%: cộng các tỷ lệ thành phần. Bảng gộp nhiều nhóm biến thì tổng phải gần một bội số của 100."""
    o = []; kiem = 0; pt = lambda v: (lambda m: so(m[1]) if m else None)(re.search(r'(\d{1,3}(?:[.,]\d{1,2})?)\s*%?\s*\)?\s*$', v.strip()) if re.search(r'%|\(', v) or re.fullmatch(r'\s*\d{1,3}(?:[.,]\d{1,2})\s*|\s*100\s*', v) else None)
    la_tong = lambda v: re.match(r'(tổng( cộng| số)?|total)\b', v.strip(), re.I) and len(v) < 25
    def xet(v, i, cho):
        nonlocal kiem
        v = [z for z in v if z is not None]
        if len(v) < 2 or any(z > 100 for z in v): return
        kiem += 1; t = sum(v); b = max(1, round(t / 100)) * 100
        if abs(t - b) > max(1.0, .06 * len(v)): o.append(dict(bang=i + 1, cho=cho, tong=round(t, 1), so_dong=len(v)))
    for i, b in enumerate(d['bang']):
        for r, h in enumerate(b):
            if h and la_tong(h[0]) and r >= 3:
                for c in range(1, len(h)):
                    if pt(h[c]) is not None and abs(pt(h[c]) - 100) < .05: xet([pt(b[k][c]) for k in range(1, r) if c < len(b[k])], i, f'cột {c + 1}')
        if b and len(b[0]) >= 4 and la_tong(b[0][-1]):
            for r, h in enumerate(b[1:], 2):
                if len(h) == len(b[0]) and pt(h[-1]) is not None and abs(pt(h[-1]) - 100) < .05: xet([pt(z) for z in h[1:-1]], i, f'dòng {r}')
    return dict(da_kiem=kiem, lech=o)
_S = r'(\d{1,3}(?:[.,]\d{1,3})?)'
def ktc_p(d):
    """OR/RR/HR kèm KTC 95% và p: tính p gần đúng từ KTC (z = ln(ước lượng)/SE, SE = ln(trên/dưới)/3,92) rồi so với p ghi trong bài.
    Chỉ gọi là mâu thuẫn rõ khi lệch xa ngưỡng 0,05; lệch sát biên thường do p lấy từ phép kiểm khác (chi bình phương, Fisher)."""
    o = []; kiem = 0
    r = (r'\b(a?OR|a?RR|a?HR|a?PR)\b\s*(?:hiệu chỉnh\s*)?[=:]?\s*' + _S + r'\s*[,;(\[]*\s*(?:(?:với |và )?(?:KTC|CI|khoảng tin cậy)\s*(?:\(?\s*95\s*%\s*\)?)?|95\s*%\s*(?:KTC|CI))\s*[:=;,]?\s*[(\[]?\s*(?:từ\s*)?' + _S +
         r'\s*(?:-|–|—|;|đến|to|,\s)\s*' + _S + r'\s*[)\]]*\s*[,;.]?\s*(?:với |và )?\(?\s*p\s*([<>=≤≥])\s*(0?[.,]\d+)')
    for x in d['doan']:
        if x['chuong'] in ('BỎ', 'TLTK'): continue
        for m in re.finditer(r, x['t'], re.I):
            u, a, b, p = so(m[2]), so(m[3]), so(m[4]), so('0' + m[6] if m[6][0] in '.,' else m[6])
            if not 0 < a < b: continue
            kiem += 1; trong = a <= 1 <= b; nho = (m[5] in '<≤' and p <= .05) or (m[5] == '=' and p < .05); lon = (m[5] in '>≥' and p >= .05) or (m[5] == '=' and p > .05)
            ngoai = u < a * .98 or u > b * 1.02
            if not (ngoai or (trong and nho) or (not trong and lon)): continue
            z = abs(math.log(a * b) / 2) / (math.log(b / a) / 3.92); pk = math.erfc(z / math.sqrt(2))
            ro = ngoai or (nho and pk > .10) or (lon and pk < .02)
            o.append(dict(vi_tri=f"đoạn {x['i']} ({x['chuong']})", trich=m[0], muc='rõ' if ro else 'sát biên', p_tinh=round(pk, 3),
                          ly_do='ước lượng nằm ngoài khoảng tin cậy' if ngoai else 'KTC 95% chứa 1 nhưng ghi p < 0,05' if trong else 'KTC 95% không chứa 1 nhưng ghi p > 0,05'))
    return dict(da_kiem=kiem, lech=o)
def co_mau_khai(d):
    """Cỡ mẫu được tuyên bố bằng lời; nhiều số khác nhau thì cần đối chiếu (có thể hợp lệ: mẫu dự kiến, mẫu thu được, mẫu phân tích)."""
    c = collections.OrderedDict()
    for x in d['doan']:
        if x['chuong'] in ('BỎ', 'TLTK', 'Tổng quan'): continue
        for m in re.finditer(r'(?:cỡ mẫu|mẫu nghiên cứu|nghiên cứu (?:được thực hiện |thực hiện |tiến hành )?(?:trên|ở|gồm))\s*(?:cuối cùng |cần thiết |tối thiểu |thu được )?(?:là|gồm|có|=|:|n\s*=)?\s*(\d{2,5})(?!\d|[.,/]\d|\s*%| tháng| năm| ngày| tuổi)', x['t'], re.I): c.setdefault(int(m[1]), []).append(f"đoạn {x['i']} ({x['chuong']})")
    return {str(k): v[:5] for k, v in c.items()}

# ---- bản 4.0
_NGUYEN = r'(?:tuổi|điểm|lần|ngày|năm tuổi|số con|bữa)'
def grim(d):
    """GRIM (Brown, Heathers 2017): trung bình của N số nguyên phải là k/N. Chỉ áp khi đại lượng đếm bằng số nguyên và N nhỏ hơn 10^(số lẻ), nếu không phép kiểm luôn đạt.
    Lệch chưa phải là sai: tuổi tính theo tháng, điểm lấy trung bình nhiều mục, thiếu dữ liệu đều cho kết quả như vậy."""
    o = []; kiem = 0
    for x in d['doan']:
        if x['chuong'] in ('BỎ', 'TLTK', 'Tổng quan'): continue
        for c in re.split(r'(?<=[.;!?])\s+(?=[A-ZĐÀ-Ỹ])', x['t']):
            n = [int(z) for z in re.findall(r'(?<![\w])[nN]\s*=\s*(\d{1,4})(?![\d.,]\d)', c)]
            if len(set(n)) != 1 or n[0] < 5: continue
            for m in re.finditer(r'(tuổi|điểm|số (?:lần|ngày|con))[^.;=\d]{0,30}trung bình[^.;\d]{0,20}?(\d{1,3}[.,](\d{1,2}))(?!\d)|trung bình[^.;\d]{0,20}?(\d{1,3}[.,](\d{1,2}))(?:\s*±\s*\d+(?:[.,]\d+)?)?\s*' + _NGUYEN, c, re.I):
                v, le = (m[2], m[3]) if m[2] else (m[4], m[5]); N = n[0]; dec = len(le)
                if N >= 10 ** dec: continue
                kiem += 1; g = so(v)
                if not any(abs(round(k / N + e, dec) - g) < 10 ** -dec / 2 for k in (math.floor(g * N), math.ceil(g * N)) for e in (1e-9, -1e-9)): o.append(dict(vi_tri=f"đoạn {x['i']} ({x['chuong']})", trich=m[0], N=N, gan_nhat=[round(math.floor(g * N) / N, dec), round(math.ceil(g * N) / N, dec)]))
    khop = lambda g, N, dec: any(abs(round(k / N + e, dec) - g) < 10 ** -dec / 2 for k in (math.floor(g * N), math.ceil(g * N)) for e in (1e-9, -1e-9))
    for i, b in enumerate(d['bang'], 1):  # bảng có cột n và cột trung bình của đại lượng đếm nguyên
        if len(b) < 2: continue
        cn = next((c for c, h in enumerate(b[0]) if re.fullmatch(r'\s*(?:n|N|số (?:người|lượng|ca|NB|BN))\s*', h)), None); ct = [c for c, h in enumerate(b[0]) if re.search(r'trung bình', h, re.I) and re.search(r'tuổi|điểm|số (?:lần|ngày|con)', h, re.I)]
        for h in b[1:]:
            if cn is None or cn >= len(h) or not re.fullmatch(r'\s*\d{1,4}\s*', h[cn]) or int(h[cn]) < 5: continue
            for c in ct:
                m = re.match(r'\s*(\d{1,3}[.,](\d{1,2}))(?!\d)', h[c]) if c < len(h) else None
                if not m or int(h[cn]) >= 10 ** len(m[2]): continue
                kiem += 1; N = int(h[cn]); g = so(m[1]); dec = len(m[2])
                if not khop(g, N, dec): o.append(dict(vi_tri=f'bảng {i}', trich=f'{b[0][c]}: {h[c].strip()}', N=N, gan_nhat=[round(math.floor(g * N) / N, dec), round(math.ceil(g * N) / N, dec)]))
    return dict(da_kiem=kiem, lech=o)
def p_khong(d):
    """p = 0,000: phần mềm làm tròn, phải ghi p < 0,001. Lỗi trình bày, không phải dấu hiệu vi phạm."""
    nguon = [(f"đoạn {x['i']} ({x['chuong']})", x['t']) for x in d['doan'] if x['chuong'] not in ('BỎ', 'TLTK')] + [(f'bảng {i}', ' | '.join(c for h in b for c in h)) for i, b in enumerate(d['bang'], 1)]
    return [dict(vi_tri=a, trich=m[0]) for a, t in nguon for m in re.finditer(r'\bp\s*(?:-?value\s*)?=\s*0?[.,]0{3,}(?!\d)', t, re.I)]
def co_mau_bang(d):
    """N ghi ở đầu bảng so với cỡ mẫu lớn nhất nêu bằng lời. Nhỏ hơn là phân tích dưới nhóm, hợp lệ; lớn hơn thì phải hỏi (có thể đếm theo mắt, theo lượt khám)."""
    k = [int(z) for z in co_mau_khai(d)]; o = []; kiem = 0
    for i, b in enumerate(d['bang'], 1):
        v = [int(m) for h in b[:2] for c in h for m in re.findall(r'(?<!\w)[Nn]\s*=\s*(\d{2,5})(?!\d)', c)]
        if not v or not k: continue
        kiem += 1
        noi = ' '.join(x['t'] for x in d['doan'] if x['chuong'] not in ('TLTK', 'BỎ'))  # số này đã được nói tới trong lời (240 mắt, tổng 710 người ở hai đợt) thì không báo
        if max(v) > max(k) and not re.search(r'(?<![\d.,])' + str(max(v)) + r'(?![\d]|[.,]\d)', noi): o.append(dict(bang=i, N_bang=max(v), N_chung=max(k)))
    return dict(da_kiem=kiem, lech=o)
def bang_markdown(t):
    """Bảng dạng | a | b | trong tệp .md, .txt."""
    o = []; b = []
    for l in t.split('\n') + ['']:
        if re.match(r'\s*\|.*\|\s*$', l):
            if not re.fullmatch(r'[\s|:-]+', l): b.append([re.sub(r'\*\*', '', c).strip() for c in l.strip().strip('|').split('|')])
        elif b:
            if len(b) >= 2: o.append(b)
            b = []
    return o
