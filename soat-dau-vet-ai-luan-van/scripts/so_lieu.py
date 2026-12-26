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
