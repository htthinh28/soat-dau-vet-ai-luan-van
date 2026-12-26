"""Đọc luận văn (.docx/.pdf/.txt/.md) thành các đoạn có gắn chương; lấy dấu vết kỹ thuật của tệp .docx."""
import html, pathlib, re, struct, unicodedata, zipfile, zlib, collections, subprocess, shutil, os
import xml.etree.ElementTree as ET

from doc_chung import tok
import phap_y as PY
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
CHUONG = [
    ('BỎ', r'mục lục|danh mục|lời cam đoan|lời cảm ơn|phụ lục|chữ viết tắt|abstract\b|summary\b'),
    ('TLTK', r'tài liệu tham khảo|references\b'),
    ('Tóm tắt', r'tóm tắt'),
    ('Đặt vấn đề', r'đặt vấn đề|mở đầu|lý do chọn đề tài'),
    ('Tổng quan', r'tổng quan|cơ sở lý (?:luận|thuyết)'),
    ('Phương pháp', r'(?:đối tượng|phương pháp)[^.]{0,40}(?:phương pháp|nghiên cứu)|phương pháp$'),
    ('Kết quả', r'kết quả(?: nghiên cứu)?(?: và bàn luận)?$|kết quả nghiên cứu'),
    ('Bàn luận', r'bàn luận|thảo luận'),
    ('Kết luận', r'kết luận|kiến nghị|khuyến nghị'),
]

def chuan_chu(t):
    """NFC; 'ƣ/Ƣ' (lỗi mã hóa rất hay gặp trong PDF tiếng Việt) -> 'ư/Ư'; bỏ ký hiệu vùng riêng của phông Symbol/Wingdings."""
    t = unicodedata.normalize('NFC', unicodedata.normalize('NFD', t).replace('\u01a2', 'U\u031b').replace('\u01a3', 'u\u031b')) if '\u01a3' in t or '\u01a2' in t else unicodedata.normalize('NFC', t)
    return re.sub('[\ue000-\uf8ff]', ' ', t)

_PP = r'(?:đối tượng|phương pháp)[^.]{0,40}(?:phương pháp|nghiên cứu)|phương pháp$|đối tượng$'

def nhan_chuong(d, kieu=''):
    """Trả tên chương nếu dòng d là đề mục cấp chương, không thì None."""
    s = d.strip()
    if re.match(r'(?:[\dIVX]+[.\s]*)?TÀI LIỆU THAM\b', s) and len(tok(s)) < 8 and not re.search(r'\.{4,}|\s\d{1,3}$', s): return 'TLTK'
    if not s or len(tok(s)) > 16 or re.search(r'\.{4,}|…{2,}|\t\s*\d+$|\s\d{1,3}$', s) or s[-1] in '.,;:':
        return None
    # đề mục nhiều cấp (2.1. ĐỐI TƯỢNG NGHIÊN CỨU): chỉ đổi chương khi số đầu khớp cấu trúc thường gặp
    m = re.match(r'([1-5])\.\d+(?:\.\d+)*\.?\s+(.+)', s)
    if m:
        l = m[2].strip()
        if not l.isupper(): return None
        if m[1] == '2' and re.match(_PP, l.lower()): return 'Phương pháp'
        return None
    loi = re.sub(r'^(?:chương\s+[\divx]+|[ivx]+|\d+)\s*[.:\-–]*\s*', '', s, flags=re.I).strip()
    hoa = loi.isupper() or bool(re.match(r'chương\s+[\divx]+', s, re.I)) or bool(re.match(r'(heading|tiêu đề)\s*1$', kieu, re.I))
    if not hoa:
        return None
    for ten, mau in CHUONG:
        if re.match(mau, loi.lower()):
            return ten
    if re.search(_PP, loi.lower()) and (re.match(r'chương', s, re.I) or re.match(r'(?:chất|vật|nguyên) liệu|đối tượng|thiết kế', loi.lower())): return 'Phương pháp'
    return None

# đề mục nhỏ hợp lệ bên trong danh mục tài liệu; gặp đề mục nào khác thì danh mục đã hết
_TRONG_TLTK = re.compile(r'(?:[ivx\d]+\s*[.)]\s*|[a-c]\s*[.)]\s*)?(?:(?:các |phần )?(?:tài liệu|sách|báo|bài báo|luận (?:văn|án)|tạp chí|trang)?\s*(?:tham khảo\s*)?(?:bằng )?(?:tiếng|nước|trong nước|website|web\b|internet|điện tử|văn bản|online)|vietnamese|english|french|web)', re.I)
def het_tltk(s, kieu=''):
    """Dòng s có phải đề mục mới sau danh mục tài liệu không (BỆNH ÁN MINH HỌA, PHIẾU THU THẬP…). Bỏ sót chỗ này thì phần sau bị coi là tài liệu và gửi lên mạng."""
    s = re.sub(r'^#+\s*|\*\*', '', s.strip()); n = len(tok(s))
    if not n or n > 16 or _TRONG_TLTK.match(s) or re.search(r'(?:19|20)\d\d', s): return False
    if re.match(r'(?:phụ lục|bệnh án|phiếu|mẫu|danh sách|bảng (?:câu hỏi|kiểm|thu thập)|bộ câu hỏi|biên bản|giấy|đơn|thông tin (?:bệnh nhân|người bệnh)|hồ sơ|hành chính|phần hành chính|họ (?:và )?tên)\b', s, re.I) and s[-1] not in '.;,': return 2  # chắc chắn là phần khác
    if re.match(r'(?:heading|tiêu đề)\s*[1-3]$', kieu, re.I): return 2
    chu = [c for c in s if c.isalpha()]
    return n >= 2 and sum(c.isupper() for c in chu) >= .8 * len(chu) and not re.match(r'\[?\d{1,3}[\].]', s) and s[-1] not in '.,;:'

MAY_ANH = [  # (tên, mẫu tìm trong phần metadata, không tìm trong điểm ảnh)
    ('ChatGPT / OpenAI', r'chatgpt|dall[\W_]?e\b|openai|gpt-image'), ('Midjourney', r'midjourney'), ('Google AI', r'made with google ai|google (?:gemini|imagen)|synthid'),
    ('Stable Diffusion', r'stable ?diffusion|comfyui|automatic1111|\bsteps: \d+, sampler'), ('Adobe Firefly', r'firefly'), ('Microsoft Designer / Bing', r'bing image creator|microsoft designer'), ('Grok', r'\bgrok\b|\bx\.ai\b'), ('Flux', r'black forest labs|\bflux[.-]1'), ('Ideogram', r'ideogram'), ('Leonardo.Ai', r'leonardo\.ai'), ('Recraft', r'recraft'),
    ('nhãn AIGC (chuẩn GB 45438-2025, công cụ của Trung Quốc)', r'aigc[\s\S]{0,60}?label(?:\W|quot|x22)+1\b'), ('nhãn nguồn số "do AI tạo" (IPTC)', r'trainedAlgorithmicMedia'),
]
def metadata_anh(b):
    """Lấy phần metadata của PNG, JPEG, WebP (không đọc điểm ảnh). Trả chuỗi latin-1."""
    o = []
    try:
        if b[:8] == b'\x89PNG\r\n\x1a\n':
            i = 8
            while i + 8 <= len(b):
                n = int.from_bytes(b[i:i + 4], 'big'); k = b[i + 4:i + 8]; v = b[i + 8:i + 8 + n]
                if k in (b'tEXt', b'iTXt', b'zTXt', b'eXIf', b'caBX'):
                    if k in (b'zTXt', b'iTXt'):
                        for j in range(len(v)):
                            if v[j:j + 1] == b'\x78':
                                try: v = v[:j] + zlib.decompressobj().decompress(v[j:], 2_000_000); break
                                except zlib.error: pass
                    o.append((b'C2PA ' if k == b'caBX' else b'') + v)
                i += 12 + n
        elif b[:2] == b'\xff\xd8':
            i = 2
            while i + 4 <= len(b) and b[i] == 0xff and b[i + 1] != 0xda:
                n = int.from_bytes(b[i + 2:i + 4], 'big')
                if b[i + 1] in (0xe1, 0xeb, 0xed, 0xfe): o.append((b'C2PA ' if b[i + 1] == 0xeb and b'c2pa' in b[i:i + 2 + n] else b'') + b[i + 4:i + 2 + n])
                i += 2 + max(2, n)
        elif b[:4] == b'RIFF' and b[8:12] == b'WEBP':
            i = 12
            while i + 8 <= len(b):
                n = int.from_bytes(b[i + 4:i + 8], 'little')
                if b[i:i + 4] in (b'EXIF', b'XMP ', b'C2PA'): o.append((b'C2PA ' if b[i:i + 4] == b'C2PA' else b'') + b[i + 8:i + 8 + n])
                i += 8 + n + n % 2
    except (IndexError, ValueError): pass
    t = b' '.join(o); return (t + b' ' + t.replace(b'\0', b'')).decode('latin-1')
def soat_anh(z):
    o = []
    for ten in z.namelist():
        if not ten.startswith('word/media/') or z.getinfo(ten).file_size > 60_000_000: continue
        m = metadata_anh(z.read(ten)); may = [n for n, r in MAY_ANH if re.search(r, m, re.I)]
        if may: o.append(dict(tep=ten.split('/')[-1], loai='AI', dau_hieu='; '.join(may)))
        elif 'C2PA ' in m: o.append(dict(tep=ten.split('/')[-1], loai='C2PA', dau_hieu='có chứng thực nguồn gốc C2PA nhưng không ghi do AI tạo (máy ảnh, Photoshop cũng gắn)'))
    return o, sum(t.startswith('word/media/') for t in z.namelist())

def _xml(z, ten):
    b = z.read(ten)
    # soát cả tệp, kể cả UTF-16; bản trước chỉ soát 4.000 byte đầu nên chèn chú thích dài là qua
    if re.search(rb'<!\s*(?:DOCTYPE|ENTITY)', b.replace(b'\0', b''), re.I): raise SystemExit('Tệp .docx có khai báo DTD bất thường, không mở vì lý do an toàn. Xin lại tệp gốc từ tác giả.')
    return ET.fromstring(b)

_MAC_DINH = re.compile(r'\s*(?:word document|generated by python-docx|python-docx|microsoft office user|user|admin|normal\.dotm?|document\d*|0|none)?\s*', re.I)
def _dinh_danh(z, root):
    """Tên các ô metadata còn chữ có thể lộ tác giả (chỉ ghi tên ô, không ghi nội dung)."""
    o = set()
    for ten, the in (('docProps/core.xml', ('creator', 'lastModifiedBy', 'title', 'subject', 'description', 'keywords', 'category', 'contentStatus')), ('docProps/app.xml', ('Company', 'Manager', 'HyperlinkBase'))):
        if ten in z.namelist(): o |= {y.tag.split('}')[-1] for y in _xml(z, ten).iter() if y.tag.split('}')[-1] in the and y.text and not _MAC_DINH.fullmatch(y.text)}
    if 'docProps/custom.xml' in z.namelist() and any(y.text and y.text.strip() for y in _xml(z, 'docProps/custom.xml').iter()): o.add('thuộc tính tự đặt')
    if any(y.get(W + 'author') for y in root.iter() if y.get(W + 'author')): o.add('tên người sửa trong Track Changes')
    if 'word/comments.xml' in z.namelist() and any(y.get(W + 'author') for y in _xml(z, 'word/comments.xml').iter()): o.add('tên người bình luận')
    return sorted(o)

HONG = 'Tệp .docx hỏng một phần, không đọc hết được. Mở bằng Word, chọn sửa tệp, lưu lại thành .docx rồi chạy lại.'
def _docx(p):
    try: z = zipfile.ZipFile(p)
    except zipfile.BadZipFile: raise SystemExit('Không mở được tệp .docx: tệp hỏng, có mật khẩu, hoặc là .doc đổi đuôi. Mở bằng Word rồi lưu lại thành .docx.')
    if 'word/document.xml' not in z.namelist(): raise SystemExit('Tệp .docx thiếu phần nội dung (word/document.xml). Mở bằng Word rồi lưu lại.')
    if sum(i.file_size for i in z.infolist() if i.filename.endswith(('.xml', '.rels'))) > 250_000_000: raise SystemExit('Phần chữ của tệp .docx giải nén quá lớn (trên 250 MB), không mở vì lý do an toàn.')
    doan = []; bang = []
    root = _xml(z, 'word/document.xml'); body = root.find(W + 'body')
    if body is None: raise SystemExit(HONG)
    ten_kieu = {}
    if 'word/styles.xml' in z.namelist():
        for y in _xml(z, 'word/styles.xml').iter(W + 'style'): n = y.find(W + 'name'); ten_kieu[y.get(W + 'styleId')] = n.get(W + 'val') if n is not None else ''
    def chu(e):
        o = []
        def di_chu(x):
            if x.tag.endswith('}Fallback'): return  # bản sao của khung chữ cho Word cũ
            if x.tag == W + 't': o.append(x.text or '')
            elif x.tag == W + 'tab': o.append('\t')
            elif x.tag in (W + 'br', W + 'cr'): o.append('\n')
            for y in x: di_chu(y)
        di_chu(e); return ''.join(o)
    def di(e):
        for c in e:
            if c.tag == W + 'p':
                k = c.find(f'{W}pPr/{W}pStyle')
                rs = [r.get(W + 'rsidR') for r in c.iter(W + 'r') if r.get(W + 'rsidR')]
                fo = {f.get(W + 'ascii') for f in c.iter(W + 'rFonts') if f.get(W + 'ascii')}
                doan.append(dict(t=chu(c), kieu=ten_kieu.get(k.get(W + 'val'), '') if k is not None else '', rsid=c.get(W + 'rsidR') or '', rs=len(set(rs)), font=sorted(fo)))
            elif c.tag == W + 'tbl':
                bang.append([[chu(o).strip() for o in h.iter(W + 'tc')] for h in c.iter(W + 'tr')])
            elif c.tag in (W + 'sdt', W + 'sdtContent'): di(c)
    di(body)
    kt = {}
    # chữ có trong tệp mà mắt không thấy: xem phap_y.py
    an = []; nc = PY.NguCanh(z, _xml); kho = PY.kho_giay(body); quet_an = lambda goc, noi: an.extend(PY.quet_docx(nc, goc, noi, kho, nen0)); nen0 = PY.nen_trang(nc, root)
    quet_an(body, 'thân bài')
    def lay(ten, the):
        if ten in z.namelist():
            for e in _xml(z, ten).iter():
                k = e.tag.split('}')[-1]
                if k in the and e.text: kt[k] = e.text
    lay('docProps/app.xml', {'TotalTime', 'Application', 'AppVersion', 'Words', 'Template'})
    lay('docProps/core.xml', {'creator', 'lastModifiedBy', 'revision', 'created', 'modified'})
    kt['dinh_danh'] = _dinh_danh(z, root)
    if 'word/settings.xml' in z.namelist():
        kt['so_rsid'] = len(re.findall(rb'<w:rsid ', z.read('word/settings.xml')))
    kt['lien_ket'] = sorted({html.unescape(u) for t in z.namelist() if t.endswith('.rels') for u in re.findall(r'''Target\s*=\s*["'](https?:[^"']+)["']''', z.read(t).decode('utf8', 'ignore'), re.I)})  # mọi tệp .rels: thân bài, đầu trang, chân trang, chú thích, bình luận, hình
    kt['phu'] = {}
    xoa = ' '.join(x.text or '' for x in root.iter(W + 'delText'))
    if xoa.strip(): kt['phu']['chữ đã xóa trong Track Changes'] = xoa[:200000]
    for ten in z.namelist():
        g = re.fullmatch(r'word/(footnotes|endnotes|comments|header\d*|footer\d*)\.xml', ten)
        if g:
            r = _xml(z, ten); t = chu(r); quet_an(r, g[1])
            nhan = {'f': 'chân trang', 'h': 'đầu trang', 'e': 'chú thích cuối', 'c': 'bình luận'}[g[1][0]] if g[1] != 'footnotes' else 'chú thích chân trang'
            if t.strip(): kt['phu'][f'{nhan} ({g[1]}.xml)'] = t[:200000]  # mỗi tệp một khóa, không ghi đè nhau
    # nơi người đọc không thấy: thuộc tính tệp, chữ thay thế của hình, mã trường, phần XML phụ
    phu = [y.get(z) for y in root.iter() for z in ('descr', 'title', 'alt') if y.get(z)]
    if phu: kt['phu']['chữ thay thế của hình (alt)'] = '\n'.join(phu)[:200000]
    ma = ' '.join(y.text or '' for y in root.iter(W + 'instrText')) + ' ' + ' '.join(y.get(W + 'instr') or '' for y in root.iter(W + 'fldSimple'))
    if ma.strip(): kt['phu']['mã trường trong thân bài'] = ma[:200000]
    for ten in z.namelist():
        if not ten.endswith('.xml') or re.match(r'word/(?:document|styles|settings|webSettings|fontTable|numbering|footnotes|endnotes|comments|header\d*|footer\d*)\.xml', ten) or ten.startswith('['): continue
        g = _xml(z, ten); t = '\n'.join([y.text for y in g.iter() if y.text and y.text.strip() and y.tag.split('}')[-1] not in ('creator', 'lastModifiedBy', 'created', 'modified')] + [v for y in g.iter() for v in y.attrib.values() if ' ' in v.strip()])
        if t.strip(): kt['phu'][{'docProps/core.xml': 'thuộc tính tệp (tiêu đề, từ khóa, ghi chú)', 'docProps/app.xml': 'thuộc tính tệp (ứng dụng)', 'docProps/custom.xml': 'thuộc tính tự đặt của tệp'}.get(ten, f'phần phụ {ten}')] = t[:200000]
    for ten in z.namelist():
        g = re.fullmatch(r'word/(diagrams/drawing|charts/chart)\d*\.xml', ten)
        if g: an.extend(PY.quet_docx(nc, _xml(z, ten), ('sơ đồ ' if 'diag' in ten else 'biểu đồ ') + ten.split('/')[-1], kho))
    kt['chu_an'] = [dict(**(dict(nghi=True) if x.get('nghi') else {}), noi=x['noi'], kieu=x['kieu'], tieng=len(tok(x['t'])), trich=x['t'].strip()[:2000]) for x in an]
    kt['anh_metadata'], kt['so_anh'] = soat_anh(z)
    kt['doi_track'] = len(list(root.iter(W + 'ins'))) + len(list(root.iter(W + 'del')))
    return doan, bang, kt

def _pdf(p):
    if shutil.which('pdftotext'):
        r = subprocess.run(['pdftotext', p, '-'], capture_output=True)
        if r.returncode: raise SystemExit('Không đọc được PDF: tệp hỏng hoặc có mật khẩu. Xin bản không khóa, tốt nhất là tệp .docx gốc.')
        t = chuan_chu(r.stdout.decode('utf8', 'ignore'))
    else:
        try: import pypdf
        except ImportError: raise SystemExit('Thiếu công cụ đọc PDF: cài poppler (pdftotext) hoặc chạy pip install pypdf.')
        try: t = '\f'.join((x.extract_text() or '') for x in pypdf.PdfReader(p).pages)
        except Exception: raise SystemExit('Không đọc được PDF: tệp hỏng hoặc có mật khẩu.')
    kt = {}
    try:
        import pypdf
        m = pypdf.PdfReader(p).metadata or {}
        kt = {k.strip('/'): str(v) for k, v in m.items()}
        kt['dinh_danh'] = [k for k in ('Author', 'Title', 'Subject', 'Keywords', 'Creator') if kt.get(k, '').strip() and not _MAC_DINH.fullmatch(kt[k]) and not (k == 'Creator' and re.search(r'word|office|acrobat|adobe|latex|tex\b|pdf|writer|wps|google|canva|print|scan|chrome|quartz|indesign|libre', kt[k], re.I))]
        ph = '\n'.join(str(v) for k, v in m.items() if k not in ('/Author', '/CreationDate', '/ModDate', '/Producer'))
        if ph.strip(): kt['phu'] = {'thuộc tính tệp PDF': ph[:200000]}
        kt['lien_ket'] = [str(a['/A']['/URI']) for x in pypdf.PdfReader(p).pages for a in (z.get_object() for z in x.get('/Annots') or []) if '/A' in a and '/URI' in a['/A']][:5000]
    except Exception: pass
    tl = False; trang = t.split('\f'); so = collections.Counter(l.strip() for x in trang for l in x.split('\n') if l.strip())
    doan = []; buf = ''
    for x in trang:
        for l in x.split('\n'):
            s = l.strip()
            if not s:
                if buf and buf[-1] in '.!?:;': doan.append(buf); buf = ''
                continue
            if re.fullmatch(r'[\divxlc]+', s, re.I) or (so[s] > max(4, len(trang) // 6) and len(tok(s)) < 14): continue
            if tl and het_tltk(s):
                if buf: doan.append(buf)
                doan.append(s); buf = ''; continue
            if tl and re.match(r'\[?\d{1,3}[\].]\s*\S', s) and buf: doan.append(buf); buf = ''
            if nhan_chuong(s):
                tl = nhan_chuong(s) == 'TLTK'
                if buf: doan.append(buf)
                doan.append(s); buf = ''; continue
            if re.match(r'(\d+\.){1,4}\d*\.?\s+\D', s) and len(tok(s)) < 16:
                if buf: doan.append(buf)
                doan.append(s); buf = ''; continue
            buf = (buf + ' ' + s).strip()
    if buf: doan.append(buf)
    q = PY.quet_pdf(p, metadata_anh, MAY_ANH); xmp = q.pop('xmp', '')
    if xmp.strip(): kt.setdefault('phu', {})['thuộc tính XMP của PDF'] = re.sub(r'<[^>]+>', ' ', xmp)
    q['chu_an'] = [dict(**(dict(nghi=True) if x.get('nghi') else {}), noi=x['noi'], kieu=x['kieu'], tieng=len(tok(x['t'])), trich=' '.join(x['t'].split())[:2000]) for x in q.get('chu_an', [])]; kt.update(q)
    kt['so_trang'] = len([x for x in trang if x.strip()])
    if sum(len(tok(x)) for x in trang) < 40 * max(1, kt['so_trang']): kt['canh_bao'] = 'PDF gần như không có lớp chữ: cần OCR (vie) trước; chữ OCR làm sai điểm máy và phần ký tự.'
    return [dict(t=d, kieu='', rsid='', rs=0, font=[]) for d in doan], [], kt

def bang_pdf(p, toi_da=600):
    """Bảng có đường kẻ trong PDF (PyMuPDF). Chậm (khoảng 0,2 giây mỗi trang) và hay sai với bảng không kẻ, ô gộp: chỉ để gợi ý chỗ cộng lại bằng tay."""
    try: import pymupdf as F
    except ImportError: raise SystemExit('--bang-pdf cần PyMuPDF: pip install pymupdf')
    o = []
    for g in list(F.open(p))[:toi_da]:
        try: o += [[[' '.join(chuan_chu(c or '').split()) for c in h] for h in b.extract()] for b in g.find_tables().tables if b.row_count >= 2 and b.col_count >= 2]
        except Exception: continue
    return o
def doc(p):
    """-> dict(doan=[{i,t,chuong,...}], bang, ky_thuat, tltk=[...])"""
    if not os.path.isfile(p): raise SystemExit(f'Không thấy tệp: {p}')
    d = os.path.splitext(p)[1].lower()
    try:
        with open(p, 'rb') as f: f.read(1)
    except PermissionError: raise SystemExit(f'Không có quyền đọc tệp: {p}. Kiểm quyền của tệp, hoặc đóng chương trình đang mở tệp rồi chạy lại.')
    except OSError as e: raise SystemExit(f'Không đọc được tệp {p}: {e.strerror}')
    if d == '.docx':
        try: doan, bang, kt = _docx(p)
        except (zipfile.BadZipFile, ET.ParseError, zlib.error, NotImplementedError, EOFError, KeyError, OSError, ValueError, RuntimeError, OverflowError, struct.error, LookupError): raise SystemExit(HONG)
    elif d == '.pdf': doan, bang, kt = _pdf(p)
    elif d in ('.txt', '.md', '.markdown'):
        raw = pathlib.Path(p).read_text(encoding='utf-8', errors='replace'); import so_lieu; bang = so_lieu.bang_markdown(raw); kt = {}
        doan = [dict(t=x, kieu='', rsid='', rs=0, font=[]) for x in re.split(r'\n\s*\n|\n(?=[A-ZĐÀ-Ỹ\d])', raw)]
    else: raise SystemExit(f'Chưa hỗ trợ {d}. Đổi sang .docx, .pdf, .txt hoặc .md (tệp .doc: mở bằng Word rồi lưu thành .docx).')
    ch = 'Chưa rõ chương'; ra = []; tl = []; so_cuoi = 0; tung = False
    for i, x in enumerate(doan):
        x['goc'] = x['t']; x['t'] = chuan_chu(x['t']).replace('\u00a0', ' ').strip()
        if not x['t']: continue
        dm = re.sub(r'^#+\s*|\*\*', '', x['t'])
        n = nhan_chuong(dm, x['kieu'])
        # dòng mục lục bị ngắt làm hai: dòng ngay sau là phần chấm dẫn trang
        if n and any(re.search(r'\.{6,}|…{3,}', y['t']) for y in doan[i + 1:i + 3]): n = None
        if n == 'TLTK' and so_cuoi >= 8 and ch != 'TLTK': n = 'BỎ'  # danh mục in lại trong tóm tắt, phụ lục: chỉ tính danh mục đầu
        if ch == 'TLTK' and not n and het_tltk(dm, x['kieu']): ch = 'BỎ'; tung = het_tltk(dm, x['kieu']) != 2; x['de_muc'] = True; x['i'] = len(ra) + 1; x['chuong'] = ch; ra.append(x); continue  # phần sau danh mục: không đo văn phong, không coi là tài liệu, không gửi đi
        g = re.match(r'\[?(\d{1,3})[\].]\s*\S', x['t'])
        if n: tung = False
        elif tung and ch == 'BỎ' and g and so_cuoi and int(g[1]) == so_cuoi + 1 and re.search(r'(?:19|20)\d\d', x['t']) and not re.search(r'sinh năm|bệnh án|nhập viện|vào viện|tuổi', x['t'], re.I): ch = 'TLTK'; tung = False  # dòng in hoa lạc giữa danh mục: số tài liệu vẫn nối tiếp thì danh mục chưa hết
        if ch == 'TLTK' and g: so_cuoi = int(g[1])
        if n: ch = n; x['de_muc'] = True
        else: x['de_muc'] = len(tok(x['t'])) < 16 and x['t'][-1] not in '.;:!?'
        x['i'] = len(ra) + 1; x['chuong'] = ch; ra.append(x)
        if ch == 'TLTK' and not n: tl.append(x['t'])
    if not os.path.basename(p).lower().endswith('.pdf') or 'canh_bao' not in kt:
        tat = ' '.join(x['t'] for x in ra); w = re.findall(r'\S+', tat)
        cu = sum(bool(re.search(r'[a-zA-Z][®µ¸¶·¹¨¾»¼½Æ©ÊÇÈÉËÌÐ§×ÖÒÓÔØÞßãä«¬­]|[®§][a-zA-Zµ¸¹Ò-ÞÆÊ]', x)) for x in w)
        if len(w) > 50 and cu / len(w) > .15: kt['canh_bao'] = 'Văn bản dùng phông cũ (TCVN3/VNI), chữ chưa phải Unicode: chuyển mã bằng Unikey (TCVN3 hoặc VNI sang Unicode) rồi chạy lại. Kết quả văn phong lần này không dùng được.'
    # lớp chữ PDF hỏng phông: mất nguyên âm, còn trơ phụ âm ("b nh nhân", "k t quả") -> n-gram không khớp, điểm máy thấp giả
    w = re.findall(r'[^\W\d_]+', ' '.join(x['t'] for x in ra if x['chuong'] not in ('TLTK', 'BỎ')).lower())
    mat = sum(bool(re.fullmatch(r'[bcdđghklmnpqrstvx]{1,3}', x)) for x in w)
    if len(w) > 300 and mat / len(w) > .12 and 'canh_bao' not in kt:
        kt['canh_bao'] = f'Lớp chữ của tệp bị mất ký tự ({mat / len(w) * 100:.0f}% số tiếng chỉ còn phụ âm), thường do phông trong PDF. Điểm văn phong không dùng được: xin tệp .docx gốc hoặc OCR lại rồi chạy lại.'
    return dict(doan=ra, bang=bang, ky_thuat=kt, tltk=tl)

def van_xuoi(d):
    """Chỉ lấy văn xuôi tiếng Việt cần đánh giá văn phong."""
    dau = set('ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ')
    o = []
    for x in d['doan']:
        t = x['t']; al = [c for c in t.lower() if c.isalpha()]
        if x['chuong'] in ('BỎ', 'TLTK') or x['de_muc'] or len(tok(t)) < 8: continue
        if sum(c in dau for c in al) / max(1, len(al)) < .08: continue
        if sum(c.isdigit() for c in t) / len(t) > .2: continue
        o.append(x)
    return o

def cau(t): return [s for s in re.split(r'(?<=[.!?;])\s+(?=[A-ZĐÀ-Ỹ0-9"“(\-])', t) if len(tok(s)) > 1]

def cua_so(vx, n=200):
    """Ghép các đoạn liền nhau trong cùng chương thành cửa sổ khoảng n tiếng (đúng cỡ đã hiệu chuẩn)."""
    ra = []; c = []; k = 0; ch = None; a = None
    def dong():
        nonlocal c, k, a
        if c and k >= 100: ra.append(dict(chuong=ch, tu=a, den=b, tieng=k, t=' '.join(c)))
        c = []; k = 0; a = None
    b = None
    for x in vx:
        if x['chuong'] != ch: dong(); ch = x['chuong']
        for s in cau(x['t']):
            if a is None: a = x['i']
            b = x['i']; c.append(s); k += len(tok(s))
            if k >= n: dong()
    dong(); return ra
