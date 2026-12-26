#!/usr/bin/env python3
"""Trùng lặp chạy trên máy: đối chiếu với bài cũ của tác giả, với nguồn hội đồng đưa, và so bản nháp với bản cuối. Không gửi gì đi.
Không thay Turnitin/DoIT: chỉ thấy trùng với đúng các tệp được đưa vào. Mọi kết quả thuộc kết luận B, không làm tăng mức AI."""
import collections, math, re, unicodedata
import doc_tai_lieu as D, van_phong as V
from doc_chung import tok
N = 6; CHUOI = 12  # shingle 6 tiếng; chỉ tính chuỗi trùng liền từ 12 tiếng: ngắn hơn thường là cụm thuật ngữ, tên bệnh viện, câu khuôn
_NGOAC = re.compile(r'“[^”]{20,2000}”|"[^"\n]{20,2000}"|«[^»]{20,2000}»')
_KHUON = re.compile(r'số liệu được (?:nhập|xử lý|phân tích)|khác biệt có ý nghĩa thống kê|hội đồng đạo đức|phần mềm spss|đồng ý tham gia nghiên cứu|bộ giáo dục và đào tạo|trường đại học|luận (?:văn|án) (?:thạc|tiến) s[ĩỹ]|người hướng dẫn|mã số', re.I)
chuan = lambda t: V.chuan_hoa(t).lower()
def _tieng(t): return tok(chuan(t))
def _doan(p):
    d = D.doc(p); return [x for x in d['doan'] if x['chuong'] not in ('BỎ', 'TLTK') and len(tok(x['t'])) >= 8]

def chi_muc(ds):
    """shingle -> tập (số tệp, số đoạn). Dùng tập chính xác thay MinHash: vài chục tệp thì vừa bộ nhớ và không có sai số ước lượng."""
    c = collections.defaultdict(set)
    for a, dd in enumerate(ds):
        for b, x in enumerate(dd):
            w = _tieng(x['t'])
            for i in range(len(w) - N + 1): c[tuple(w[i:i + N])].add((a, b))
    return c

def _chuoi_trung(w, cm):
    """Các khoảng tiếng [a, b) trong w trùng liền với một đoạn nguồn, dài từ CHUOI tiếng."""
    o = []; i = 0; n = len(w)
    while i <= n - N:
        noi = cm.get(tuple(w[i:i + N]))
        if not noi: i += 1; continue
        j = i + 1; giu = set(noi)
        while j <= n - N:
            q = giu & cm.get(tuple(w[j:j + N]), set())
            if not q: break
            giu = q; j += 1
        if j - 1 + N - i >= CHUOI: o.append((i, j - 1 + N, sorted(giu)[0])); i = j - 1 + N
        else: i += 1
    return o

def doi_chieu(vx, tep, loai):
    """-> dict(tep=[...], tieng, trung, ty_le, doan=[...]). Bỏ phần trong ngoặc kép có số trích ngay sau; đánh dấu câu khuôn."""
    if sum(x['chuong'] == 'Chưa rõ chương' for x in vx) < .5 * len(vx): vx = [x for x in vx if x['chuong'] != 'Chưa rõ chương']  # bìa, lời đầu: trùng tên trường là đương nhiên
    ds = [_doan(p) for p in tep]; cm = chi_muc(ds); tong = trung = 0; o = []; theo = collections.Counter()
    import os
    s3 = lambda w: {tuple(w[i:i + 3]) for i in range(len(w) - 2)}; ba = [[(s3(_tieng(y['t'])), y) for y in dd] for dd in ds]
    for x in vx:
        t = x['t']
        for m in reversed(list(_NGOAC.finditer(t))):
            if re.match(r'\s*[\[(]\s*(?:\d|[A-ZĐÀ-Ỹ])', t[m.end():m.end() + 6]): t = t[:m.start()] + ' ¦ ' + t[m.end():]
        for manh in t.split('¦'):
            w = _tieng(manh); tong += len(w)
            lien = _chuoi_trung(w, cm)
            # chép rồi đổi rải rác vài chữ: chuỗi liền bị cắt ngắn nhưng phần lớn cụm 3 tiếng vẫn còn trong MỘT đoạn nguồn
            if len(w) >= 25 and sum(b - a for a, b, _ in lien) < .5 * len(w):
                g = s3(w); c, s, y = max(((len(g & q) / len(g), i, y) for i, dd in enumerate(ba) for q, y in dd), key=lambda z: z[0], default=(0, 0, None))
                if c >= .5: n = round(c * len(w)); trung += n; theo[s] += n; o.append(dict(loai=loai, vi_tri=f"đoạn {x['i']} ({x['chuong']})", chuong=x['chuong'], tieng=n, trich='gần giống, đổi rải rác: ' + manh.strip()[:260], nguon=os.path.basename(tep[s]), doan_nguon=y['i'], khuon=False)); continue
            for a, b, (s, k) in lien:
                trung += b - a; theo[s] += b - a; o.append(dict(loai=loai, vi_tri=f"đoạn {x['i']} ({x['chuong']})", chuong=x['chuong'], tieng=b - a, trich=' '.join(w[a:b])[:300], nguon=os.path.basename(tep[s]), doan_nguon=ds[s][k]['i'], khuon=bool(_KHUON.search(' '.join(w[a:b])))))
    return dict(loai=loai, tep=[dict(tep=os.path.basename(p), tieng_trung=theo[i]) for i, p in enumerate(tep)], tieng=tong, trung=trung, ty_le=round(100 * trung / tong, 1) if tong else 0.0, doan=sorted(o, key=lambda z: -z['tieng']))

# ---- bản nháp và bản cuối
def _tfidf(ds):
    df = collections.Counter(g for w in ds for g in set(w)); n = len(ds)
    def f(w):
        c = collections.Counter(w); v = {g: (1 + math.log(k)) * math.log((1 + n) / (1 + df[g]) + 1) for g, k in c.items()}; m = math.sqrt(sum(x * x for x in v.values())) or 1
        return {g: x / m for g, x in v.items()}
    return [f(w) for w in ds]
_cos = lambda a, b: sum(x * b.get(g, 0) for g, x in a.items())
_jac = lambda a, b: len(a & b) / len(a | b) if a | b else 1.0
_TRICH = re.compile(r'\[\s*\d[\d\s,;–—-]*\]')
THUAT_NGU = [('bệnh nhân', 'người bệnh', 'ca bệnh'), ('tăng huyết áp', 'cao huyết áp', 'huyết áp cao'), ('đái tháo đường', 'tiểu đường'), ('đột quỵ', 'tai biến mạch máu não', 'tai biến mạch não'), ('đường huyết', 'glucose máu', 'đường máu'), ('yếu tố nguy cơ', 'nhân tố rủi ro', 'yếu tố rủi ro'), ('tuân thủ điều trị', 'chấp hành điều trị'), ('nhồi máu cơ tim', 'đau tim cấp'), ('nhân viên y tế', 'cán bộ y tế', 'đội ngũ y tế')]
_goi = lambda t: {n[0]: frozenset(z for z in n if z in t) for n in THUAT_NGU if any(z in t for z in n)}

def so_ban_nhap(vx, p):
    """Ghép mỗi đoạn bản cuối với đoạn nháp gần nghĩa nhất rồi đo phần chữ còn giữ. viet_lai: cùng ý (theo vị trí và từ khóa) mà chữ đổi phần lớn."""
    import os
    nh = _doan(p); cu = [x for x in vx if len(tok(x['t'])) >= 20]
    if not nh or not cu: return dict(tep=os.path.basename(p), doan=[], ghi_chu='Không đủ đoạn để so')
    wa, wb = [_tieng(x['t']) for x in cu], [_tieng(x['t']) for x in nh]; V_ = _tfidf(wa + wb); va, vb = V_[:len(wa)], V_[len(wa):]; sh = lambda w, n=3: {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}
    diem = [[_cos(a, b) for b in vb] for a in va]; ghep = {}
    # đoạn giữ nguyên làm mốc trước; đoạn còn lại chỉ được ghép với đoạn nháp chưa có chủ nằm giữa hai mốc: viết lại mạnh thì ít chữ chung, vị trí là chứng cứ chính
    for i, r in enumerate(diem):
        j = max(range(len(r)), key=r.__getitem__)
        if r[j] >= .6: ghep[i] = j
    co_chu = set(ghep.values()); o = []
    for i, x in enumerate(cu):
        j = ghep.get(i); theo_cho = False
        if j is None:
            lo = max([b for a, b in ghep.items() if a < i], default=-1); hi = min([b for a, b in ghep.items() if a > i], default=len(nh)); ung = [b for b in range(lo + 1, hi) if b not in co_chu and .5 <= len(wa[i]) / max(1, len(wb[b])) <= 2]
            if ung and (len(ghep) or len(nh) == len(cu)): j = max(ung, key=lambda b: diem[i][b]); theo_cho = True
            if j is None or diem[i][j] < .08: o.append(dict(vi_tri=f"đoạn {x['i']} ({x['chuong']})", i=x['i'], chuong=x['chuong'], doan_nhap=None, viet_lai=False, moi=True)); continue
            co_chu.add(j)
        a, b = x['t'], nh[j]['t']; jac = _jac(sh(wa[i]), sh(wb[j])); ca, cb = V.chi_so(a)['cv_cau'], V.chi_so(b)['cv_cau']; ta, tb = len(_TRICH.findall(a)), len(_TRICH.findall(b)); ga, gb = _goi(chuan(a)), _goi(chuan(b))
        lech = [f"{'/'.join(sorted(gb[k]))} → {'/'.join(sorted(ga[k]))}" for k in ga if k in gb and ga[k] != gb[k]]
        o.append(dict(vi_tri=f"đoạn {x['i']} ({x['chuong']})", i=x['i'], chuong=x['chuong'], doan_nhap=nh[j]['i'], jaccard=round(jac, 2), cosine=round(diem[i][j], 2), viet_lai=jac < .3 and len(wa[i]) >= 25, moi=False, ghep_theo_vi_tri=theo_cho, d_diem=round(V.diem(a)[0] - V.diem(b)[0], 2), d_tc=round(V.diem_tc(a) - V.diem_tc(b), 2), d_cv=round(ca - cb, 2) if ca is not None and cb is not None else None, trich_mat=max(0, tb - ta), thuat_ngu=lech, trich=a[:200], trich_nhap=b[:200]))
    v = [z for z in o if z['viet_lai']]; tb = lambda k: round(sum(z[k] for z in v if z[k] is not None) / max(1, sum(z[k] is not None for z in v)), 2) if v else None
    return dict(tep=os.path.basename(p), doan=o, so_doan=len(o), so_viet_lai=len(v), so_moi=sum(z['moi'] for z in o), d_diem_tb=tb('d_diem'), d_tc_tb=tb('d_tc'), d_cv_tb=tb('d_cv'), trich_mat=sum(z['trich_mat'] for z in v), thuat_ngu=sorted({t for z in v for t in z['thuat_ngu']}))

def dau_viet_lai(k, vx):
    """Hội tụ dấu hiệu viết lại. Không phân biệt được viết lại bằng AI, bằng dịch vòng hay bằng tay: chỉ để chọn đoạn cần hỏi, không tính vào mức A."""
    o = []; tq = [x for x in vx if x['chuong'] == 'Tổng quan']; n = sum(len(tok(x['t'])) for x in tq); tl = k.get('trung_lap') or {}; cb = k.get('trung_cuc_bo') or {}; nh = k.get('ban_nhap') or {}
    s = tl.get('ty_le_trung_lap'); tq_tr = [z for z in cb.get('doan', []) if z['chuong'] == 'Tổng quan']
    if n >= 400 and ((s is not None and s < 5) or (cb.get('so_nguon', 0) >= 3 and sum(z['tieng'] for z in tq_tr) < .01 * n)): o.append('trùng lặp thấp bất thường ở Tổng quan')
    w = [z for z in k['doan_do'] if z['chuong'] == 'Tổng quan']
    if not k.get('khoa_van_phong') and ((nh.get('so_viet_lai', 0) >= 1 and ((nh.get('d_diem_tb') or 0) > 1 or (nh.get('d_tc_tb') or 0) > 1)) or (len(w) >= 5 and sum(bool(z['muc'] in ('vừa', 'nghiêm') or z['nghi_tc']) for z in w) >= max(2, .1 * len(w)))): o.append('điểm văn phong hoặc trau chuốt tăng')
    t = chuan(' '.join(x['t'] for x in tq)); nhieu = [g for g in THUAT_NGU if sum(len(re.findall(r'(?<!\w)' + z + r'(?!\w)', t)) >= 2 for z in g) >= 3]
    if nh.get('thuat_ngu') or nhieu: o.append('lệch cách gọi thuật ngữ' + (': ' + '; '.join(nh['thuat_ngu'][:3]) if nh.get('thuat_ngu') else ''))
    if nh.get('trich_mat', 0) >= 1: o.append(f"mất {nh['trich_mat']} số trích so với bản nháp")
    if (nh.get('d_cv_tb') or 0) <= -.15: o.append('nhịp câu đều hơn hẳn bản nháp')
    nhom = len({'trùng lặp' if z.startswith('trùng') else 'điểm' if z.startswith(('điểm', 'nhịp')) else 'thuật ngữ, trích dẫn' for z in o})
    return dict(dau_hieu=o, so_loai=nhom, co=nhom >= 3)
