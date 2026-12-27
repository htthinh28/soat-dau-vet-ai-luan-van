"""Nhóm B: đối chiếu [x] trong bài với danh mục; tra DOI/PMID/tên bài qua Crossref, PubMed, dự phòng OpenAlex (chỉ gửi dòng tham khảo, không gửi nội dung luận văn)."""
import giam_sat as GS
import os, re, json, time, urllib.request, urllib.parse, urllib.error, difflib, unicodedata
def tach(tl):
    t = '\n'.join(tl)
    # PDF hay dồn số thứ tự xuống cuối dòng trước ("... Hà Nội 4.\nHoàng ..."): đưa về đầu mục khi số đó nối tiếp dãy đang đếm
    ra = []; vt = truoc = 0
    for m in re.finditer(r'(?m)^\s*\[?(\d{1,3})[\].]\s+(?=\S)|(?<![-–])[ ]+(\d{1,3})\.[ ]*\n(?=\s*[^\W\d_“"\[])|(?<![-–])[ ]+(\d{1,3})\.[ ]*\n(?=\s*[“"\[])', t):
        if m[1]: truoc = int(m[1]); continue
        n = int(m[2] or m[3])
        if truoc < n <= truoc + 2 and not re.search(r'(?:tr|pp?|số|No)\.?\s*$', t[max(0, m.start() - 6):m.start()], re.I): ra += [t[vt:m.start()], f'\n{n}. ']; vt = m.end(); truoc = n
    t = ''.join(ra) + t[vt:]
    a = [m.start() for m in re.finditer(r'(?m)^\s*\[?\d{1,3}[\].]\s+(?=\S)', t)]
    if len(a) >= 3:
        v = [t[i:j].strip() for i, j in zip(a, a[1:] + [len(t)])]
        o = []
        for x in v:
            m = re.match(r'\[?(\d{1,3})[\].]\s*(.*)', x, re.S)
            if m: o.append((int(m[1]), re.sub(r'\s+', ' ', m[2])))
        # phụ lục dính sau danh mục: số thứ tự quay về đầu mà các mục sau phần lớn không có năm xuất bản
        for i in range(8, len(o)):
            if o[i][0] <= 7 and o[i][0] < o[i - 1][0]:
                g = [bool(re.search(r'(?:19|20)\d\d', x)) for _, x in o[i:i + 6]]
                if sum(g) < len(g) / 2: return o[:i]
        return o
    return [(i + 1, re.sub(r'\s+', ' ', x)) for i, x in enumerate(z for z in tl if len(z) > 25)]
def trich(d, co=frozenset()):
    v = []
    for x in d['doan']:
        if x['chuong'] in ('TLTK', 'BỎ'): continue
        for m in re.finditer(r'\[\s*(\d{1,3}(?:\s*[-–—−,;]\s*\d{1,3})*)\s*\]', y := re.sub(r'(\d)\]\s*[-–—−]\s*\[(\d)', r'\1-\2', x['t'])):
            so = [int(q) for q in re.findall(r'\d+', m[1])]
            # [18; 72] ngay sau "trung vị", "KTC"… là khoảng số liệu, không phải số trích
            if re.fullmatch(r'\s*(\d+),\d+\s*(?:[-–—]|đến|;)\s*(\d+),\d+\s*', m[0].strip('[]')) and so != sorted(so): continue  # [18,5 - 24,9] là khoảng số thập phân
            if len(so) == 2 and co and not set(so) <= co and re.search(r'(?:trung vị|tứ phân vị|IQR|KTC|\bCI\b|khoảng|dao động|min|max|điểm|tuổi|thang|giá trị|mức)[^\[\]]{0,40}$', y[:m.start()], re.I): continue
            for p in re.split(r'[,;]', m[1]):
                z = [int(q) for q in re.findall(r'\d+', p)]
                v += [(n, x['i']) for n in (range(z[0], z[1] + 1) if len(z) == 2 and z[0] < z[1] < z[0] + 40 else z) if n]
    return v
def trich_ngoac(d, toi_da):
    """Kiểu Vancouver viết trong ngoặc tròn: (12), (3, 5), (7-9)."""
    v = []
    for x in d['doan']:
        if x['chuong'] in ('TLTK', 'BỎ'): continue
        for m in re.finditer(r'(?<=[^\W\d_][ .,;])\((\d{1,3}(?:\s*[-–—−,;]\s*\d{1,3})*)\)', x['t']):
            for p in re.split(r'[,;]', m[1]):
                z = [int(q) for q in re.findall(r'\d+', p)]
                v += [(n, x['i']) for n in (range(z[0], z[1] + 1) if len(z) == 2 and z[0] < z[1] < z[0] + 40 else z) if 0 < n <= toi_da]
    return v
def doi_chieu(d):
    ds = tach(d['tltk']); so = [n for n, _ in ds]; tr = trich(d, frozenset(so)); tl = [n for n, t in ds if nam_tuong_lai(t)]
    if ds and len({n for n, _ in tr}) < .35 * len(ds):
        tn = trich_ngoac(d, max(so))
        if len({n for n, _ in tn}) > max(.5 * len(ds), len({n for n, _ in tr})): tr = tn
    co = {n for n, _ in tr}; dau = []
    for n, _ in tr:
        if n not in dau: dau.append(n)
    chuan = {}
    for n, t in ds:
        chuan.setdefault(re.sub(r'\W+', '', t.lower())[:90], []).append(n)
    # kiểu tác giả - năm: (Nguyễn Văn A, 2019), Kobak và cs. (2025)
    tn = [m for x in d['doan'] if x['chuong'] not in ('TLTK', 'BỎ') for m in re.findall(r'([A-ZĐÀ-Ỹ][^\W\d_]+)[^()\d;]{0,40}?,?\s*\(?((?:19|20)\d\d)[a-d]?\s*[;)]', x['t'])]
    if tn and not tr:
        ho = {(h.lower(), y) for h, y in tn}; bo = [n for n, t in ds if not any(h in t.lower() and y in t for h, y in ho)]
        return dict(kieu='tác giả - năm', nam_tuong_lai=tl, so_tai_lieu=len(ds), so_lan_trich=len(tn), khong_co_trong_danh_muc=sorted({f'{h} {y}' for h, y in tn if ds and not any(h.lower() in t.lower() and y in t for _, t in ds)}),
                    khong_duoc_trich=[], can_xem_co_the_chua_trich=bo, trung=[v for v in chuan.values() if len(v) > 1], theo_thu_tu_xuat_hien=None)
    if ds and len(co - set(so)) >= 10 and len(co - set(so)) > .2 * len(co):  # phần lớn là do lớp chữ PDF tách số khỏi mục, không phải lỗi của tác giả
        return dict(kieu='số', nam_tuong_lai=tl, so_tai_lieu=len(ds), so_lan_trich=len(tr), khong_co_trong_danh_muc=[], khong_duoc_trich=[], trung=[], theo_thu_tu_xuat_hien=None,
                    canh_bao=f'Không ghép được danh mục với số trích ({len(co - set(so))}/{len(co)} số không khớp): tệp có thể tách số thứ tự khỏi tài liệu hoặc danh mục bị thiếu. Đối chiếu tay hoặc dùng tệp .docx.')
    return dict(kieu='số', nam_tuong_lai=tl, so_tai_lieu=len(ds), so_lan_trich=len(tr), khong_co_trong_danh_muc=sorted(co - set(so)) if so else [], khong_duoc_trich=sorted(set(so) - co) if tr else [],
                trung=[v for v in chuan.values() if len(v) > 1], theo_thu_tu_xuat_hien=dau == sorted(dau) if dau else None)
THU = os.environ.get('CROSSREF_MAILTO', '')  # địa chỉ thư khai với Crossref (polite pool); đặt bằng --email hoặc biến môi trường
def _j(u, lan=5):
    for k in range(lan):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'soat-dau-vet-ai-luan-van/' + GS.PHIEN_BAN + (f' (mailto:{THU})' if THU else '')}), timeout=20) as r: return json.load(r), 200
        except urllib.error.HTTPError as e:
            if e.code == 404: return None, 404
            time.sleep(2 + 3 * k)  # 429, 5xx: chờ rồi thử lại
        except Exception: time.sleep(1 + k)
    return None, 0
kg = lambda s: re.sub(r'[^a-z0-9 ]', ' ', unicodedata.normalize('NFD', re.sub('<[^>]+>', '', s).lower().replace('đ', 'd')).encode('ascii', 'ignore').decode())
_BO = {'the', 'of', 'and', 'in', 'a', 'an', 'for', 'with', 'on', 'to', 'by', 'from', 'at'}
def _giong(ten, dong):
    a = set(kg(ten).split()) - _BO; b = set(kg(dong).split())
    return len(a & b) / max(1, len(a))
def _manh(dong):
    """Các mảnh có thể là tên bài: phần trong ngoặc kép, hoặc các mảnh giữa dấu chấm."""
    m = re.search(r'["“”]([^"“”]{15,})["“”]', dong)
    if m: return [m[1]]
    x = re.sub(r'https?://\S+|doi:\S+|10\.\d{4,9}/\S+', ' ', dong)
    return [z for z in re.split(r'\.\s+|\?\s+|\(\d{4}\)[,.]?\s*', x) if not re.search(r'\d{4}\s*[;:]', z)]
def ten_bai(dong): return max(_manh(dong), key=lambda z: len([w for w in kg(z).split() if len(w) > 3]), default='')
_tu = lambda s: [w for w in kg(s).split() if w not in _BO]
def _thu_tu(ten, dong):
    """Phần từ của tên bài xuất hiện trong dòng theo ĐÚNG THỨ TỰ (0 đến 1). Tên ghép từ các từ thật nhưng xáo trộn thì thấp."""
    a, b = _tu(ten), _tu(dong)
    return sum(m.size for m in difflib.SequenceMatcher(None, a, b, False).get_matching_blocks()) / max(1, len(a))
def _doi_tu(ten, dong):
    """Có từ khóa bị thay bằng từ khác nghĩa ở giữa tên bài không ("metformin" thành "insulin", "type 1" thành "type 2"). Lỗi gõ, khác chính tả Anh - Mỹ không tính."""
    a, b = _tu(ten), _tu(dong); op = difflib.SequenceMatcher(None, a, b, False).get_opcodes()
    for k, (loai, i, i2, j, j2) in enumerate(op):
        if loai != 'replace' or i2 - i != j2 - j or i2 - i > 2 or k == len(op) - 1 or (k == 0 and j > 0): continue
        for x, y in zip(a[i:i2], b[j:j2]):
            if x.isdigit() and y.isdigit() or len(x) > 3 and len(y) > 3 and not (x.isdigit() or y.isdigit()) and difflib.SequenceMatcher(None, x, y).ratio() < .7: return True
    return False
def _la_bai(ten, tac_gia, dong):
    """Tên tìm được có phải bài trong dòng không: khớp xuôi, hoặc khớp ngược (tên ghi thiếu, bị cắt) kèm đúng họ tác giả. Cả hai đều xét thứ tự từ và từ khóa bị thay."""
    if len(kg(ten).split()) < 4 or _doi_tu(ten, dong): return False
    if _giong(ten, dong) >= .85 and _thu_tu(ten, dong) >= .7: return True
    ho = [h for h in (kg(x).strip() for x in tac_gia) if len(h) > 1]
    if not any(h.split()[-1] in kg(dong).split() for h in ho): return False
    dau = kg(ten); c = set(dau.split())
    for m in _manh(dong):
        t = [w for w in kg(m).split() if w not in _BO]
        if len(t) >= 4 and sum(w in c or (len(w) > 2 and w == t[-1] and (' ' + w) in dau) for w in t) / len(t) >= .85 and _thu_tu(m, ten) >= .7: return True
    return False
def _pubmed(dong):
    t0 = [w for w in kg(ten_bai(dong)).split() if len(w) > 3 and w not in _BO]
    if len(t0) < 3: return None, True
    # tìm đủ từ trước; không thấy thì bỏ từ cuối (tên bài trong danh mục hay bị cắt cụt giữa từ)
    for t in ([t0[:9]] + ([t0[:-1][:9]] if 4 <= len(t0) <= 9 else [])):
        z, ok = _pubmed_tim(t, dong)
        if z or not ok: return z, ok
    return None, True
def _pubmed_tim(t, dong):
    e = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
    j, c = _j(e + 'esearch.fcgi?db=pubmed&retmode=json&retmax=5&term=' + urllib.parse.quote(' AND '.join(w + '[ti]' for w in t))); time.sleep(.4)
    if not j: return None, False
    ids = j.get('esearchresult', {}).get('idlist', [])
    if not ids: return None, True
    j, c = _j(e + 'esummary.fcgi?db=pubmed&retmode=json&id=' + ','.join(ids)); time.sleep(.4)
    if not j: return None, False
    for i in ids:
        z = j['result'].get(i, {}); tg = [a['name'].rsplit(' ', 1)[0] for a in z.get('authors', [])]
        if _la_bai(z.get('title', ''), tg, dong): return dict(ten=z['title'], nam=z.get('pubdate', '')[:4], ho=tg[0] if tg else '', ma='PMID ' + i, rut=_rut_pm(z), tap=_tap_pm(z)), True
    return None, True
_VN = 'ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹàáãèéìíĩòóõùúũý'
def la_tieng_viet(dong):
    """Xét TÊN BÀI, không xét tên tác giả: bài quốc tế có tác giả Nguyễn, Trần vẫn phải tra."""
    if re.search(r'tạp chí|luận (?:văn|án)|nhà xuất bản|\bnxb\b|bộ y tế|trường đại học|quyết định số|thông tư|kỷ yếu', dong, re.I): return True
    m = [z for z in _manh(dong) if len(re.findall(r'[^\W\d_]+', z)) >= 4]
    # bỏ mảnh toàn tên người: mọi từ viết hoa chữ đầu
    m = [z for z in m if sum(w[0].islower() for w in re.findall(r'[^\W\d_]+', z)) >= .4 * len(re.findall(r'[^\W\d_]+', z))] or m or [dong]
    w = re.findall(r'[^\W\d_]+', max(m, key=len).lower())
    return sum(any(c in _VN for c in x) for x in w) >= .3 * max(1, len(w))
def _rut_cr(z):
    for u in z.get('updated-by') or []:
        if u.get('type') in ('retraction', 'removal', 'withdrawal'): return f"đã bị rút ({'.'.join(map(str, (u.get('updated', {}).get('date-parts') or [['?']])[0][:1]))})"
    return 'đã bị rút' if re.match(r'\s*(?:RETRACTED|WITHDRAWN)\b', (z.get('title') or [''])[0], re.I) else ''
_rut_pm = lambda z: 'đã bị rút' if 'Retracted Publication' in (z.get('pubtype') or []) else ''
_tap_cr = lambda z: (z.get('volume'), z.get('issue'), z.get('page') or z.get('article-number'))
_tap_pm = lambda z: (z.get('volume'), z.get('issue'), z.get('pages'))
def tap_so_trang(dong):
    """(tập, số, trang đầu) đọc từ "2020;29(3):1-9"; None ở phần không đọc chắc được."""
    m = re.search(r'(?:19|20)\d\d[a-z]?\s*(?:[A-Z][a-z]{2}(?:\s*\d{1,2})?)?\s*[;,]\s*(?:vol\.?\s*)?(\d{1,4})\s*(?:\(\s*(?:no\.?\s*)?(\d{1,3})[^)]*\))?\s*[:,]\s*(?:pp?\.?\s*)?([eE]?\d{1,7})', dong)
    return m.groups() if m else (None, None, None)
def nam_tuong_lai(dong):
    """Năm xuất bản ở tương lai. Từ tháng 10 cho phép năm kế tiếp, vì tạp chí đăng trước số đầu năm sau."""
    t = time.localtime(); han = t.tm_year + (t.tm_mon >= 10); s = re.sub(r'https?://\S+|\b10\.\d{4,9}/\S+', ' ', dong)
    v = [int(m[1] or m[2]) for m in re.finditer(r'\(\s*(20\d\d)[a-z]?\s*\)|(?<![:\d–-])(?:^|[.,;]\s*|\s)(20\d\d)[a-z]?(?=\s*[;.:,]|\s*$)(?!\s*[–-]\s*\d)', s)]
    if any(1800 <= int(y) <= han for y in re.findall(r'(?<!\d)((?:1[89]|20)\d\d)(?!\d)', s)): return None  # đã có năm hợp lệ: số kia là số trang hoặc "tầm nhìn đến năm 2030"
    return next((x for x in v if x > han), None)
KHAC = 'Trùng tên bài, khác cả tác giả đầu lẫn năm'
_BINH = r'\s*(?:re|reply(?: to)?|response to|comment(?:ary)?(?: on)?|letter|erratum|corrigendum|correction(?: to)?|(?:book )?review(?: of)?)\b'
def _diem(ten, nam, ho, dong):
    """Độ lệch của một bài tìm được so với dòng: 0 là đúng tác giả đầu và năm; mỗi thứ lệch cộng 1; thư bình luận, đính chính, bài điểm lại (mà dòng không ghi vậy) cộng 2."""
    l = _lech(nam, ho, dong); m = re.match(_BINH, kg(ten))
    return sum(z.startswith(('năm', 'tác giả')) for z in l) + 2 * bool(m and not any(re.match(_BINH, kg(z)) for z in _manh(dong)))
def _lech(nam, ho, dong, tap=()):
    """Lệch chi tiết khi tên bài đã khớp: năm lệch quá 1, tác giả đầu không có trong dòng, tập, số, trang đầu khác."""
    o = []; h = kg(ho or '').split(); chu = set(re.sub(r'\b\d{1,3}(?=[a-z]{3})', '', kg(dong)).split())  # "7Finkelstein": số chú thích dính vào tên
    if str(nam).isdigit() and re.search(r'(?:19|20)\d\d', dong) and not any(str(int(nam) + k) in dong for k in (-1, 0, 1)): o.append(f'năm thật {nam}')
    if h and not any(x in chu for x in h if len(x) > 1): o.append(f'tác giả đầu thật: {ho}')
    c = lambda z: re.sub(r'\W', '', str(z or '')).lower().lstrip('0')
    for ten, that, ghi in zip(('tập', 'số', 'trang đầu'), tap or (), tap_so_trang(dong)):
        that = str(that or ''); that = re.split(r'[-–]', that)[0] if ten == 'trang đầu' else that
        if ten == 'trang đầu' and len(c(ghi)) >= 5 and len(c(that)) < 5: continue  # mã bài điện tử, còn cơ sở dữ liệu ghi trang 1
        if ghi and re.fullmatch(r'\s*[eE]?\d+\s*', that) and c(ghi) != c(that): o.append(f'{ten} thật: {that.strip()}, ghi {ghi}')
    return o
def _xong(r, ten, nam, ho, rut, dong, ma='', goc='', theo_ten=False, tap=()):
    l = _lech(nam, ho, dong, tap); r['ten_that'] = ten
    if ma: r['ma_that'] = ma
    if rut: r['rut'] = rut
    r['kq'] = KHAC if theo_ten and _diem(ten, nam, ho, dong) >= 2 else 'Có bài thật, sai chi tiết' if l or goc else 'Khớp (theo tên bài)' if theo_ten else 'Khớp'
    g = l + ([goc] if goc else []) + ([f'BÀI {rut.upper()}'] if rut else [])
    if g: r['ghi_chu'] = '; '.join(g)
    return r
_nam = lambda z: str((z.get('issued', {}).get('date-parts') or [[None]])[0][0])
def _ho(z): a = (z.get('author') or [{}])[0]; return (a.get('family') or a.get('name') or '') + (' ' + a['given'].split()[0] if a.get('given') and any(c in _VN for c in a.get('family', '').lower()) else '')
def _openalex(dong):
    """Dự phòng khi Crossref và PubMed không thấy. -> (bài, tra được không). Có khóa miễn phí thì đặt OPENALEX_API_KEY để có hạn mức cao hơn."""
    t = _tu(ten_bai(dong))
    if len(t) < 3: return None, True
    kh = os.environ.get('OPENALEX_API_KEY', '')
    j, c = _j('https://api.openalex.org/works?per-page=5&select=display_name,publication_year,authorships,biblio,doi,is_retracted&filter=title.search:' + urllib.parse.quote(' '.join(t[:14])) + (f'&api_key={urllib.parse.quote(kh)}' if kh else '') + (f'&mailto={urllib.parse.quote(THU)}' if THU else ''), 2)
    if not j: return None, False
    for z in j.get('results') or []:
        ten = z.get('display_name') or ''; tg = [(a.get('author') or {}).get('display_name') or '' for a in z.get('authorships') or []]
        if not _la_bai(ten, tg + [x.split()[0] for x in tg if x.split()], dong): continue
        dau = tg[0] if tg else ''; ho = dau.split()[-1] if dau.split() else ''; b = z.get('biblio') or {}
        if kg(ho).strip() not in kg(dong).split(): ho = dau  # tên Việt để họ ở đầu: so cả tên
        return dict(ten=ten, nam=z.get('publication_year'), ho=ho, ma='doi:' + z['doi'].split('doi.org/')[-1] if z.get('doi') else 'OpenAlex', rut='đã bị rút' if z.get('is_retracted') else '', tap=(b.get('volume'), b.get('issue'), b.get('first_page'))), True
    return None, True
def tra(n, dong, nhanh=False):
    r = dict(so=n, dong=dong[:300]); m = re.search(r'10\.\d{4,9}/\S*[^\s.,;)\]]', dong)
    if m:
        doi = m[0] + ')' * max(0, m[0].count('(') - m[0].count(')')); j, c = _j('https://api.crossref.org/works/' + urllib.parse.quote(doi, safe='/')); r['doi'] = doi
        if c == 404: r['kq'] = 'DOI không có trong Crossref'
        elif j:
            z = j['message']; t = (z.get('title') or [''])[0]; tg = [x.get('family', '') for x in z.get('author', [])]
            if _giong(t, dong) >= .7 or _la_bai(t, tg, dong):
                nam = _nam(z)
                if _lech(nam, '', dong) and not _lech('', _ho(z), dong) and (pm := _pubmed_tim([w for w in kg(t).split() if len(w) > 3 and w not in _BO][:9], dong)[0]) and not _lech(pm['nam'], pm['ho'], dong): nam = pm['nam']  # Crossref ghi ngày đưa lên mạng thay cho năm xuất bản
                return _xong(r, t, nam, _ho(z), _rut_cr(z), dong, tap=_tap_cr(z))
            r['ten_that'] = t; r['kq'] = 'DOI trỏ tới bài khác'; return r
        else: r['kq'] = 'Lỗi mạng, chưa tra'; return r
    m = re.search(r'PMID:?\s*(\d{6,9})', dong, re.I)
    if m:
        j, c = _j(f'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id={m[1]}'); time.sleep(.4)
        z = (j or {}).get('result', {}).get(m[1]) or {}; t = z.get('title', ''); tg = [x['name'].rsplit(' ', 1)[0] for x in z.get('authors', [])]
        if t:
            if _giong(t, dong) >= .7 or _la_bai(t, tg, dong): return _xong(r, t, z.get('pubdate', '')[:4], tg[0] if tg else '', _rut_pm(z), dong, goc=r.get('kq', ''), tap=_tap_pm(z))
            r['ten_that'] = t; r['kq'] = 'PMID trỏ tới bài khác'; return r
    if la_tieng_viet(dong) and not r.get('doi'): r['kq'] = VN; return r
    pm0 = None
    if nhanh:  # PubMed nhanh hơn Crossref nhiều lần: khớp hẳn tác giả đầu và năm thì khỏi hỏi thêm
        pm0, _ = _pubmed(dong); nk = re.search(r'["“”]([^"“”]{15,})["“”]', dong)
        if pm0 and _diem(pm0['ten'], pm0['nam'], pm0['ho'], dong) == 0 and not (nk and _giong(nk[1], pm0['ten']) < .8): return _xong(r, pm0['ten'], pm0['nam'], pm0['ho'], pm0.get('rut', ''), dong, pm0['ma'], r.get('kq', ''), True, pm0.get('tap') or ())
    j, c = _j('https://api.crossref.org/works?rows=5&select=title,DOI,author,issued,updated-by,volume,issue,page,article-number&query.bibliographic=' + urllib.parse.quote(re.sub(r'https?://\S+|doi:\S+', '', dong)[:350]))
    ung = []
    for z in (j or {}).get('message', {}).get('items', []):
        t = (z.get('title') or [''])[0]; tg = [a.get('family', '') for a in z.get('author', [])]
        if _la_bai(re.sub(r'^\s*(?:RETRACTED|WITHDRAWN)\W*(?:ARTICLE\W*)?', '', t, flags=re.I), tg, dong): ung.append(dict(ten=t, nam=_nam(z), ho=_ho(z), ma='doi:' + z['DOI'], rut=_rut_cr(z), tap=_tap_cr(z)))
    # nhiều bài có tên gần giống nhau: lấy bài hợp tác giả và năm nhất, chưa có bài hợp hẳn thì hỏi tiếp nguồn khác rồi mới kết luận
    nk = re.search(r'["“”]([^"“”]{15,})["“”]', dong)  # tên trong ngoặc kép mà bài tìm được chưa phủ tới 80% số từ: xếp sau
    diem = lambda z: _diem(z['ten'], z['nam'], z['ho'], dong) + bool(nk and _giong(nk[1], z['ten']) < .8); du = lambda: any(diem(z) == 0 for z in ung); pm_ok = oa_ok = True
    for i, nguon in enumerate((_pubmed, _openalex)):
        if du() or (i and any(diem(z) < 2 for z in ung)): break
        z, ok = nguon(dong)
        if z: ung.append(z)
        if i: oa_ok = ok
        else: pm_ok = ok
    tim = min(ung, key=diem, default=None)
    if tim: return _xong(r, tim['ten'], tim['nam'], tim['ho'], tim.get('rut', ''), dong, tim['ma'], r.get('kq', ''), True, tim.get('tap') or ())
    if not j or not pm_ok: r['kq'] = r.get('kq') or 'Lỗi mạng, chưa tra'; return r
    r['kq'] = 'Không tìm thấy, cần tra tay'
    if not oa_ok: r['ghi_chu'] = 'chưa tra được OpenAlex (hết hạn mức hoặc lỗi mạng)'
    return r
_RIENG = re.compile(r'\b(?:ngày sinh|sinh ngày|sinh năm|năm sinh|cccd|cmnd|căn cước|hộ chiếu|số (?:hồ sơ|bệnh án|nhập viện|lưu trữ|bhyt|thẻ|điện thoại)|sđt|mã (?:bệnh nhân|người bệnh|hồ sơ|bn|y tế|bệnh án)|bn\s*\d+|(?:bệnh nhân|người bệnh)\s*(?:nam|nữ|tên)?\s*[:,]?\s*(?:nguyễn|trần|lê|phạm|huỳnh|hoàng|phan|vũ|võ|đặng|bùi|đỗ|hồ|ngô|dương|lý)\s+(?:văn|thị|\w\.)|bệnh nhân (?:nam|nữ),|họ (?:và )?tên|(?:địa chỉ|nghề nghiệp|dân tộc|giới|tuổi)\s*:|\d+\s*tuổi,?\s*(?:nam|nữ|vào|nhập)|(?:nam|nữ),?\s*\d+\s*tuổi|ngày (?:vào|ra|nhập) viện|(?:vào|nhập) viện (?:ngày|lúc|vì)|lý do vào viện|tiền sử|bệnh sử|khám lúc|date of birth|patient name|patient id|dob)\b|\b0\d{2}[ .]?\d{3}[ .]?\d{4}\b|(?<![\d./-])\d{9,12}(?![\d/-])', re.I)
def khong_gui(dong):
    """'' nếu dòng được phép gửi tra; không thì lý do giữ lại. Chỉ dòng có dáng tài liệu tham khảo (năm, DOI, PMID) và không có dấu hiệu thông tin người bệnh mới rời máy."""
    s = re.sub(r'https?://\S+|\b10\.\d{4,9}/\S+|PMI?C?ID:?\s*\d+|ISBN[:\s]*[\dXx-]+|ISSN[:\s]*[\dXx-]+|(?:truy cập|accessed|cited|cập nhật|updated)[^.;\]\n]{0,40}\d{4}', ' ', dong, flags=re.I)
    if _RIENG.search(s): return 'có thể chứa thông tin cá nhân hoặc bệnh án'
    if not re.search(r'\b(?:19|20)\d\d[a-z]?\b|\b10\.\d{4,9}/\S+|PMID', dong) or len(re.findall(r'[^\W\d_]+', dong)) < 5: return 'không có dáng tài liệu tham khảo (thiếu năm, DOI hoặc PMID)'
    if len(dong) > 900: return 'dòng quá dài, có thể dính phần khác'
    return ''
VN = 'Tài liệu tiếng Việt: chưa xác minh được qua cơ sở dữ liệu quốc tế, bắt buộc đối chiếu VJOL / trang tạp chí / thư viện'
GIU_LAI = 'Không gửi lên mạng, tra tay'
def tra_het(d, toi_da=300, han=None, luong=1):
    """-> (kết quả, số tài liệu chưa tra vì vượt giới hạn). han: số giây tối đa; quá hạn thì các dòng còn lại ghi "chưa tra", không bỏ im."""
    ds = tach(d['tltk']); dau = time.monotonic()
    def mot(z):
        n, t = z; l = khong_gui(t)
        if l: return dict(so=n, dong=t[:300], kq=GIU_LAI, ghi_chu=l)
        if han is not None and not (la_tieng_viet(t) and not re.search(r'10\.\d{4,9}/|PMID', t)) and time.monotonic() - dau > han: return dict(so=n, dong=t[:300], kq='Lỗi mạng, chưa tra', ghi_chu=f'hết {han} giây dành cho việc tra')
        r = tra(n, t, True) if han is not None else tra(n, t); time.sleep(.15); return r
    if luong > 1:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(luong) as ex: o = list(ex.map(mot, ds[:toi_da]))
    else: o = [mot(z) for z in ds[:toi_da]]
    return o, max(0, len(ds) - toi_da)
