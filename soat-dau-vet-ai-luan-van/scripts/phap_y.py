"""Pháp y tệp: tìm chữ có trong tệp mà mắt thường không thấy. Màu nền được giải thật (ô, kiểu bảng, khung chữ, bảng màu chủ đề), không miễn trừ theo loại khung."""
import collections, re, warnings
import xml.etree.ElementTree as ET
from doc_chung import tok
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'; A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'; W14 = '{http://schemas.microsoft.com/office/word/2010/wordml}'
KHONG_RO = '?'  # nền là hình, chuyển sắc: không kết luận được bằng mã
_HEX = re.compile('[0-9A-Fa-f]{6}$'); TEN_MAU = dict(black='000000', white='FFFFFF', red='FF0000', blue='0000FF', green='008000', yellow='FFFF00', gray='808080', silver='C0C0C0', navy='000080', darkBlue='00008B', darkRed='8B0000', darkGreen='006400', darkGray='A9A9A9', lightGray='D3D3D3', cyan='00FFFF', magenta='FF00FF', darkCyan='008B8B', darkMagenta='8B008B', darkYellow='808000')
_THEME = dict(background1='lt1', bg1='lt1', text1='dk1', tx1='dk1', background2='lt2', bg2='lt2', text2='dk2', tx2='dk2', light1='lt1', dark1='dk1', light2='lt2', dark2='dk2', hyperlink='hlink', followedHyperlink='folHlink')

def _rgb(h): return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
def _hex(v): return ''.join(f'{max(0, min(255, round(c))):02X}' for c in v)
def tuong_phan(a, b):
    """Tỷ số tương phản WCAG, 1 là trùng màu, 21 là đen trên trắng."""
    def l(h): return sum(k * (c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4) for k, c in zip((.2126, .7152, .0722), (x / 255 for x in _rgb(h))))
    x, y = sorted((l(a), l(b))); return (y + .05) / (x + .05)
def kho_thay(chu, nen, co=24):
    """co: cỡ chữ tính bằng nửa pt. Chữ bình thường: chỉ khi gần như trùng màu nền. Chữ từ 5 pt trở xuống: khi tương phản thấp."""
    if not chu or not nen or KHONG_RO in (chu, nen): return False
    t = tuong_phan(chu, nen); return t < 1.3 or (co <= 10 and t < 3)

class NguCanh:
    """Bảng màu chủ đề, kiểu chữ, kiểu bảng, khổ giấy của một tệp .docx."""
    def __init__(self, z, doc_xml):
        self.mau = dict(lt1='FFFFFF', dk1='000000'); ten = z.namelist(); self.kieu = {}; self.co_md = 22
        for t in ten:
            if re.fullmatch(r'word/theme/theme\d*\.xml', t):
                s = next((e for e in doc_xml(z, t).iter(A + 'clrScheme')), None)
                for e in s if s is not None else []:
                    c = e.find(A + 'srgbClr'); y = e.find(A + 'sysClr'); v = c.get('val') if c is not None else y.get('lastClr') if y is not None else None
                    if v and _HEX.match(v): self.mau[e.tag.split('}')[-1]] = v.upper()
                break
        if 'word/styles.xml' in ten:
            r = doc_xml(z, 'word/styles.xml'); d = r.find(f'{W}docDefaults/{W}rPrDefault/{W}rPr/{W}sz')
            if d is not None and (d.get(W + 'val') or '').isdigit(): self.co_md = int(d.get(W + 'val'))
            for s in r.iter(W + 'style'): self.kieu[s.get(W + 'styleId')] = s
    def chu_de(self, ten, tint=None, shade=None):
        h = self.mau.get(_THEME.get(ten, ten))
        if not h: return None
        v = _rgb(h)
        if tint: k = int(tint, 16) / 255; v = [c * k + 255 * (1 - k) for c in v]
        if shade: k = int(shade, 16) / 255; v = [c * k for c in v]
        return _hex(v)
    def mau_chu(self, rp):
        """Màu chữ khai trong rPr; None nếu không khai, 'auto' nếu để tự động (Word tự đổi trắng đen theo nền nên luôn thấy)."""
        c = rp.find(W + 'color') if rp is not None else None
        if c is None: return None
        if c.get(W + 'themeColor'): return self.chu_de(c.get(W + 'themeColor'), c.get(W + 'themeTint'), c.get(W + 'themeShade')) or 'auto'
        v = c.get(W + 'val') or 'auto'; return v.upper() if _HEX.match(v) else 'auto'
    def to_nen(self, sh, nen):
        """Màu nền sau khi phủ w:shd lên nen; giữ nguyên nen nếu shd không tô."""
        if sh is None: return nen
        f = self.chu_de(sh.get(W + 'themeFill'), sh.get(W + 'themeFillTint'), sh.get(W + 'themeFillShade')) if sh.get(W + 'themeFill') else (sh.get(W + 'fill') or 'auto')
        f = f.upper() if f and _HEX.match(f) else None; k = sh.get(W + 'val') or 'clear'; c = sh.get(W + 'color') or 'auto'; c = c.upper() if _HEX.match(c) else '000000'
        if k == 'solid': return c
        m = re.fullmatch(r'pct(\d+)', k)
        if m: p = int(m[1]) / 100; n = _rgb(f or (nen if nen != KHONG_RO else 'FFFFFF')); return _hex([a * p + b * (1 - p) for a, b in zip(_rgb(c), n)])
        return f or nen
    def chuoi(self, i):
        """Kiểu i rồi các kiểu cha."""
        o = []
        while i and i in self.kieu and len(o) < 12: s = self.kieu[i]; o.append(s); b = s.find(W + 'basedOn'); i = b.get(W + 'val') if b is not None else None
        return o
    def tu_kieu(self, i, lay):
        for s in self.chuoi(i):
            v = lay(s.find(W + 'rPr'))
            if v is not None: return v
    def o_bang(self, i, dk):
        """(shd, màu chữ) mà kiểu bảng i áp cho ô ở các vị trí dk, vị trí hẹp trước."""
        sh = mc = None
        for t in dk + [None]:
            for s in self.chuoi(i):
                g = s if t is None else next((e for e in s.findall(W + 'tblStylePr') if e.get(W + 'type') == t), None)
                if g is None: continue
                if sh is None: x = g.find(f'{W}tcPr/{W}shd'); sh = x if x is not None and (x.get(W + 'themeFill') or _HEX.match(x.get(W + 'fill') or '') or (x.get(W + 'val') or 'clear') not in ('clear', 'nil')) else None
                if mc is None: mc = self.mau_chu(g.find(W + 'rPr'))
        return sh, mc

_bat = lambda e: e is not None and (e.get(W + 'val') or '1').lower() not in ('0', 'false', 'off')
def _so(e, k):
    try: return int(float(e.get(k)))
    except (TypeError, ValueError): return None
def _to_dml(nc, e, nen):
    """Nền của một hình DrawingML (spPr); nen là nền phía sau."""
    for c in e if e is not None else []:
        t = c.tag.split('}')[-1]
        if t == 'noFill': return nen
        if t in ('gradFill', 'blipFill', 'pattFill', 'grpFill'): return KHONG_RO
        if t == 'solidFill': return mau_dml(nc, c, nen)[0]
    return None
def mau_dml(nc, sf, nen='FFFFFF'):
    """(màu sau khi trộn với nền, độ đục 0..1) của a:solidFill."""
    for c in sf:
        t = c.tag.split('}')[-1]; v = c.get('val') or c.get(W14 + 'val') or ''
        h = v.upper() if t == 'srgbClr' and _HEX.match(v) else (c.get('lastClr') or '000000') if t == 'sysClr' else nc.chu_de(v) if t == 'schemeClr' else TEN_MAU.get(v) if t == 'prstClr' else None
        if not h: return KHONG_RO, 1
        duc = 1; r = _rgb(h)
        for b in c:
            k = b.tag.split('}')[-1]; x = _so(b, 'val')
            if x is None: continue
            x /= 1e5
            if k == 'alpha': duc = x
            elif k == 'lumMod' or k == 'shade': r = [y * x for y in r]
            elif k == 'lumOff': r = [y + 255 * x for y in r]
            elif k == 'tint': r = [y * x + 255 * (1 - x) for y in r]
        if duc < 1 and nen != KHONG_RO: r = [y * duc + n * (1 - duc) for y, n in zip(r, _rgb(nen or 'FFFFFF'))]
        return _hex(r), duc
    return KHONG_RO, 1

def nen_trang(nc, root):
    """Màu nền cả trang (Design > Page Color)."""
    b = root.find(W + 'background')
    if b is None: return 'FFFFFF'
    if len(b): return KHONG_RO
    v = nc.chu_de(b.get(W + 'themeColor'), b.get(W + 'themeTint'), b.get(W + 'themeShade')) if b.get(W + 'themeColor') else b.get(W + 'color') or ''
    return v.upper() if v and _HEX.match(v) else 'FFFFFF'
def quet_docx(nc, goc, noi, kho=(12240, 15840, 1800, 1800), nen0='FFFFFF'):
    """-> [dict(noi, kieu, t, nghi)]. nghi=True: chữ trắng nằm trên khung trong suốt trong tệp có hình nổi, có thể vẫn nhìn thấy, để người đọc xem."""
    an = []; dem = [0]; PW, PH, ML, MR = kho; cha = {c: p for p in goc.iter() for c in p}
    hinh_noi = any(e.tag.split('}')[-1] == 'pic' for a in goc.iter() if a.tag.endswith('}anchor') for e in a.iter()) or any(e.tag.endswith('}imagedata') for e in goc.iter())
    def ngoai_trang(e):
        """Hình neo (wp:anchor) hoặc VML nằm trọn ngoài khổ giấy."""
        if e.tag.endswith('}anchor'):
            E = 635; ex = next((c for c in e if c.tag.endswith('}extent')), None); cx, cy = (_so(ex, 'cx') or 0, _so(ex, 'cy') or 0) if ex is not None else (0, 0)
            for k, lon, dai, le in (('positionH', PW * E, cx, ML * E), ('positionV', PH * E, cy, 1440 * E)):
                q = next((c for c in e if c.tag.endswith('}' + k)), None); of = next((c for c in q if c.tag.endswith('}posOffset')), None) if q is not None else None
                if of is None or not re.fullmatch(r'\s*-?\d+\s*', of.text or ''): continue
                x = int(of.text) + (0 if q.get('relativeFrom') == 'page' else le)
                if x + dai <= 0 or (x >= lon and (k == 'positionH' or q.get('relativeFrom') in ('page', 'margin'))): return True
        s = e.get('style') if e.tag.split('}')[-1] in ('shape', 'rect', 'roundrect', 'oval') else None
        if s and 'position:absolute' in s.replace(' ', ''):
            f = lambda k: (lambda m: float(m[1]) * dict(pt=1, **{'in': 72, 'cm': 28.35, 'mm': 2.835, 'px': .75, '': 1})[m[2] or '']) (m) if (m := re.search(r'(?:^|;)\s*' + k + r'\s*:\s*(-?[\d.]+)(pt|in|cm|mm|px)?', s)) else 0
            return f('margin-left') + f('width') <= -ML / 20 or f('margin-left') >= PW / 20 or f('margin-top') >= PH / 20
        return False
    def di(e, nen, trong_khung, ps, mc_bang, ly_ngoai, ind):
        t = e.tag; n = t.split('}')[-1]
        if n in ('Fallback', 'instrText', 'delText'): return
        if n == 'anchor' or (n in ('shape', 'rect', 'roundrect', 'oval') and 'vml' in t):
            if ngoai_trang(e): ly_ngoai = 'khung chữ nằm ngoài khổ giấy'
            if 'vml' in t and e.get('fillcolor'): v = e.get('fillcolor').split()[0].lstrip('#'); v = v if _HEX.match(v) else ''.join(c * 2 for c in v) if re.fullmatch('[0-9A-Fa-f]{3}', v) else TEN_MAU.get(v, KHONG_RO); nen = v.upper() if e.get('filled') not in ('f', 'false') else nen
        if n in ('wsp', 'sp'):
            sp = next((c for c in e if c.tag.endswith('}spPr')), None); f = _to_dml(nc, sp, nen)
            if f is None:  # không khai: theo kiểu hình
                r = next((x for x in e.iter() if x.tag == A + 'fillRef'), None); f = (mau_dml(nc, r, nen)[0] if len(r) else nen) if r is not None and r.get('idx') not in (None, '0') else nen
            trong_khung = f == nen; nen = f
        if t == W + 'tbl':
            pr = e.find(W + 'tblPr'); st = pr.find(W + 'tblStyle') if pr is not None else None; i = st.get(W + 'val') if st is not None else None; lk = pr.find(W + 'tblLook') if pr is not None else None
            try: bit = int(lk.get(W + 'val') or '0', 16) if lk is not None else 0x04A0
            except ValueError: bit = 0x04A0
            co = lambda ten, b: (lk.get(W + ten) in ('1', 'true')) if lk is not None and lk.get(W + ten) is not None else bool(bit & b)
            nen_b = nc.to_nen(pr.find(W + 'shd') if pr is not None else None, nen); hang = [h for h in e.iter(W + 'tr') if _bang_cua(h, cha) is e]
            for a, h in enumerate(hang):
                ch = h.find(f'{W}trPr/{W}trHeight'); thap = ch is not None and ch.get(W + 'hRule') == 'exact' and (_so(ch, W + 'val') or 999) <= 60
                oo = [c for c in h.iter(W + 'tc') if _bang_cua(c, cha) is e]
                for b, c in enumerate(oo):
                    dk = []; hh = a == 0 and co('firstRow', 0x20); cc = b == 0 and co('firstColumn', 0x80)
                    if hh and cc: dk.append('nwCell')
                    if hh: dk.append('firstRow')
                    if a == len(hang) - 1 and co('lastRow', 0x40): dk.append('lastRow')
                    if cc: dk.append('firstCol')
                    if b == len(oo) - 1 and co('lastColumn', 0x100): dk.append('lastCol')
                    if not co('noHBand', 0x200) and not hh: dk.append(f"band{1 + (a - co('firstRow', 0x20)) % 2}Horz")
                    if not co('noVBand', 0x400) and not cc: dk.append(f"band{1 + (b - co('firstColumn', 0x80)) % 2}Vert")
                    sh, mc = nc.o_bang(i, dk) if i else (None, None); x = c.find(f'{W}tcPr/{W}shd')
                    for y in c: di(y, nc.to_nen(x, nc.to_nen(sh, nen_b)), False, ps, mc, ly_ngoai or ('hàng bảng cao ≤ 3 pt, chữ bị che' if thap else ''), ind)
            return
        if t == W + 'p':
            dem[0] += 1; pp = e.find(W + 'pPr'); s = pp.find(W + 'pStyle') if pp is not None else None; ps = s.get(W + 'val') if s is not None else None
            nen = nc.to_nen(pp.find(W + 'shd') if pp is not None else None, nen); ind = pp.find(W + 'ind') if pp is not None else None
            fp = pp.find(W + 'framePr') if pp is not None else None
            if fp is not None and not ly_ngoai:
                x = (_so(fp, W + 'x') or 0) + (0 if fp.get(W + 'hAnchor') == 'page' else ML); y = _so(fp, W + 'y') or 0
                if x + (_so(fp, W + 'w') or 2000) <= 0 or x >= PW or (fp.get(W + 'vAnchor') == 'page' and y >= PH): ly_ngoai = 'khung đoạn nằm ngoài khổ giấy'
            if ind is not None and not ly_ngoai and not trong_khung:
                l = _so(ind, W + 'left'); l = l if l is not None else _so(ind, W + 'start') or 0; r = _so(ind, W + 'right') or _so(ind, W + 'end') or 0
                chu = ''.join(x.text or '' for x in e.iter(W + 't')); trai = ML + l; phai = PW - MR - r; rong = min(max(0, phai - trai), len(chu) * 105)
                if chu.strip() and (phai <= 0 or trai >= PW or trai + rong <= 0): ly_ngoai = 'thụt lề đẩy chữ ra ngoài trang'
        if t == W + 'r':
            chu = ''.join(x.text or '' for x in e if x.tag == W + 't')
            if chu.strip():
                rp = e.find(W + 'rPr'); rs = rp.find(W + 'rStyle') if rp is not None else None; rs = rs.get(W + 'val') if rs is not None else None
                def tim(lay):
                    for v in (lay(rp), nc.tu_kieu(rs, lay), nc.tu_kieu(ps, lay)):
                        if v is not None: return v
                the = lambda k: (lambda q: (None if q is None or q.find(W + k) is None else q.find(W + k)))
                co = tim(lambda q: _so(q.find(W + 'sz'), W + 'val') if q is not None and q.find(W + 'sz') is not None else None) or nc.co_md
                mc = tim(nc.mau_chu) or mc_bang or 'auto'; ly = ly_ngoai
                hl = rp.find(W + 'highlight') if rp is not None else None; nr = nc.to_nen(rp.find(W + 'shd') if rp is not None else None, nen)
                if hl is not None and hl.get(W + 'val') not in (None, 'none'): nr = TEN_MAU.get(hl.get(W + 'val'), KHONG_RO)
                v = tim(the('vanish')); w = tim(the('w')); g = tim(the('spacing')); nghi = False
                if not ly and _bat(v): ly = 'chữ ẩn (w:vanish)'
                if not ly and w is not None and (w.get(W + 'val') or '').rstrip('%').isdigit() and int(w.get(W + 'val').rstrip('%')) <= 10: ly = 'chữ ép bề ngang ≤ 10%'
                if not ly and g is not None and (_so(g, W + 'val') or 0) <= -3 * co: ly = 'chữ ép chồng lên nhau (khoảng cách âm)'  # -0,3 lần cỡ chữ; đơn vị 1/20 pt so với 1/2 pt
                if not ly and co <= 6: ly = 'cỡ chữ ≤ 3 pt'
                if not ly and rp is not None and any((_so(x, W14 + 'val') or 0) >= 90000 for y in rp.iter(W14 + 'textFill') for x in y.iter(W14 + 'alpha')): ly = 'chữ trong suốt'
                if not ly and mc != 'auto' and kho_thay(mc, nr, co):
                    ly = 'chữ màu trắng' if nr == 'FFFFFF' and min(_rgb(mc)) >= 0xE6 else 'chữ nhỏ, màu mờ' if tuong_phan(mc, nr) >= 1.3 else 'chữ trùng màu nền'; nghi = trong_khung and hinh_noi
                if ly:
                    if an and an[-1]['_d'] == dem[0] and an[-1]['kieu'] == ly: an[-1]['t'] += chu
                    else: an.append(dict(noi=noi, kieu=ly, t=chu, nghi=nghi, _d=dem[0]))
        if t == A + 'r':  # chữ trong SmartArt, biểu đồ, hình vẽ
            chu = ''.join(x.text or '' for x in e.iter(A + 't')); rp = e.find(A + 'rPr'); sf = rp.find(A + 'solidFill') if rp is not None else None; ly = ly_ngoai
            if chu.strip() and rp is not None:
                m, duc = mau_dml(nc, sf, nen) if sf is not None else (None, 1); co = (_so(rp, 'sz') or 1800) // 50
                if not ly and duc <= .1: ly = 'chữ trong suốt'
                if not ly and co <= 6: ly = 'cỡ chữ ≤ 3 pt'
                if not ly and nen not in (None, KHONG_RO) and not noi.startswith('biểu đồ') and m and kho_thay(m, nen, co): ly = 'chữ trùng màu nền'
            if ly and chu.strip(): an.append(dict(noi=noi, kieu=ly, t=chu, nghi=noi.startswith(('sơ đồ', 'biểu đồ')) and ly == 'chữ trùng màu nền', _d=dem[0]))
        for c in e: di(c, nen, trong_khung, ps, mc_bang, ly_ngoai, ind)
    di(goc, nen0, False, None, None, '', None); return an
def _bang_cua(e, cha):
    e = cha.get(e)
    while e is not None and e.tag != W + 'tbl': e = cha.get(e)
    return e

def kho_giay(body):
    s = next(iter([x for x in body.iter(W + 'sectPr')][-1:]), None); a = s.find(W + 'pgSz') if s is not None else None; b = s.find(W + 'pgMar') if s is not None else None
    g = lambda e, k, m: (_so(e, W + k) if e is not None else None) or m
    return g(a, 'w', 11906), g(a, 'h', 16838), g(b, 'left', 1440), g(b, 'right', 1440)

# ---------------------------------------------------------------- PDF
def quet_pdf(p, metadata_anh, may_anh, toi_da_trang=1500):
    """-> dict(chu_an, anh_metadata, so_anh, gioi_han_pdf, lop_ocr, lien_ket). Cần PyMuPDF; thiếu thì chỉ dò được dấu 3 Tr và lớp ẩn bằng pypdf, có ghi giới hạn."""
    try:
        with warnings.catch_warnings(): warnings.simplefilter('ignore'); import pymupdf as F
    except ImportError: return _pdf_du_phong(p)
    o = dict(chu_an=[], anh_metadata=[], so_anh=0, lop_ocr=0); F.TOOLS.mupdf_display_errors(False)
    try: d = F.open(p)
    except Exception: return dict(gioi_han_pdf='PyMuPDF không mở được tệp: chưa soát chữ vô hình, lớp ẩn, chữ trùng nền.')
    def them(i, ly, chu, nghi=False):
        q = o['chu_an'][-1] if o['chu_an'] else None
        if q and q['noi'] == f'trang {i + 1}' and q['kieu'] == ly: q['t'] += ' ' + chu
        else: o['chu_an'].append(dict(noi=f'trang {i + 1}', kieu=ly, t=chu, nghi=nghi))
    try: tat = [x for x, v in (d.get_ocgs() or {}).items() if not v.get('on', True)]
    except Exception: tat = []
    anh = set()
    for i, g in enumerate(d):
        if i >= toi_da_trang: o['gioi_han_pdf'] = f'chỉ soát {toi_da_trang} trang đầu'; break
        try: vet = g.get_texttrace(); R = g.rect
        except Exception: continue
        nghi_mau = [s for s in vet if s['type'] == 3 or s.get('opacity', 1) < .1 or s['size'] <= 3 or min(_mau_pdf(s)) >= 0xE6 or (s['size'] <= 5 and min(_mau_pdf(s)) >= 0x80) or not R.intersects(F.Rect(s['bbox']))]
        mau_la = [s for s in vet if s not in nghi_mau and s['type'] != 3 and max(_mau_pdf(s)) > 60] if len(vet) < 4000 else []
        ve = im = None
        if nghi_mau or mau_la:
            try: ve = [(x.get('seqno', 0), x['rect'], x['fill']) for x in g.get_drawings() if x.get('fill') and x.get('fill_opacity', 1) > .5]; im = [F.Rect(x['bbox']) for x in g.get_image_info()]
            except Exception: ve, im = [], []
            for s in nghi_mau + mau_la:
                chu = ''.join(chr(c[0]) for c in s['chars']); b = F.Rect(s['bbox'])
                if len(tok(chu)) < 1: continue
                tam = F.Point((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2); tren_anh = any(q.contains(tam) for q in im)
                if s['type'] == 3 or s.get('opacity', 1) < .1:
                    if tren_anh: o['lop_ocr'] += len(tok(chu)); continue  # lớp chữ OCR nằm dưới ảnh quét: bình thường
                    them(i, 'chữ vô hình (3 Tr hoặc độ đục 0)', chu)
                elif not R.intersects(b): them(i, 'chữ nằm ngoài khổ giấy', chu)
                elif s['size'] <= 3 and len(tok(chu)) >= 3: them(i, 'cỡ chữ ≤ 3 pt', chu)
                elif not tren_anh:
                    n = 'FFFFFF'
                    for q, r, f in ve:
                        if q < s['seqno'] and r.contains(tam): n = _hex([c * 255 for c in (f if len(f) == 3 else [f[0]] * 3)])
                    if kho_thay(_hex(_mau_pdf(s)), n, round(s['size'] * 2)): them(i, 'chữ trùng màu nền' if n != 'FFFFFF' else 'chữ màu trắng', chu)
        for x in g.get_images(full=True): anh.add(x[0])
    if tat:  # bật mọi lớp đang tắt trên một bản sao trong bộ nhớ rồi so chữ
        try:
            c = d.pdf_catalog(); k = d.xref_get_key(c, 'OCProperties'); goc, dau = (int(k[1].split()[0]), '') if k[0] == 'xref' else (c, 'OCProperties/')
            for ten in ('OFF', 'AS'): d.xref_set_key(goc, dau + 'D/' + ten, '[]')
            e = F.open(stream=d.tobytes())
            goc_ = F.open(p)
            for i in range(min(len(d), toi_da_trang)):
                moi = [z for z in e[i].get_text().split('\n') if z.strip()]; cu = collections.Counter(z for z in goc_[i].get_text().split('\n')) if moi else {}
                an = [z for z in moi if not cu.get(z)]
                if an: them(i, 'chữ trong lớp ẩn (OCG tắt)', ' '.join(an))
        except Exception: o['gioi_han_pdf'] = 'có lớp ẩn (OCG) nhưng không đọc được chữ bên trong; mở bằng Acrobat xem bảng Layers'
    o['so_anh'] = len(anh)
    for x in sorted(anh)[:3000]:
        try:
            m = metadata_anh(d.xref_stream_raw(x) or b'') if 'DCTDecode' in d.xref_object(x) else ''; k = d.xref_get_key(x, 'Metadata')
            if k[0] == 'xref': m += (d.xref_stream(int(k[1].split()[0])) or b'').decode('latin-1')
            t = [n for n, r in may_anh if re.search(r, m, re.I)]
            if t: o['anh_metadata'].append(dict(tep=f'ảnh số {x} trong PDF', loai='AI', dau_hieu='; '.join(t)))
        except Exception: pass
    try: o['xmp'] = (d.get_xml_metadata() or '')[:200000]
    except Exception: pass
    return o
def _mau_pdf(s):
    c = [float(z) for z in s.get('color') or (0,)]
    if len(c) == 4: c = [(1 - z) * (1 - c[3]) for z in c[:3]]
    return [round(255 * min(1, max(0, z))) for z in (c * 3 if len(c) == 1 else c[:3])]
def _pdf_du_phong(p):
    o = dict(gioi_han_pdf='Chưa cài PyMuPDF (pip install pymupdf): không soát được chữ trùng màu nền, chữ ngoài trang, ảnh nhúng trong PDF. "Không ghi nhận" ở các mục đó nghĩa là chưa kiểm.')
    try:
        import pypdf; r = pypdf.PdfReader(p); v = []
        for i, g in enumerate(r.pages, 1):
            c = g.get_contents()
            if c is not None and re.search(rb'(?<![\d.])3\s+Tr\b', c.get_data()): v.append(i)
        if v: o['gioi_han_pdf'] += f" Có lệnh vẽ chữ vô hình (3 Tr) ở {len(v)} trang, trang đầu là {v[0]}: có thể là lớp OCR của bản quét, cần mở xem."
        if '/OCProperties' in r.trailer['/Root'] and r.trailer['/Root']['/OCProperties'].get('/D', {}).get('/OFF'): o['gioi_han_pdf'] += ' Có lớp đang tắt (OCG): mở bằng Acrobat xem bảng Layers.'
    except Exception: pass
    return o
