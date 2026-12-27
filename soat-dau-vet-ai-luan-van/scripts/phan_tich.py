#!/usr/bin/env python3
"""Soát dấu vết AI trong luận văn tiếng Việt.
  python3 phan_tich.py luan_van.docx [--ra thu_muc] [--doi-chung bai_cu1.docx bai_cu2.docx] [--tra-mang] [--email dia_chi] [--toi-da-tltk 300] [--bao-cao-trung-lap turnitin.json]
      [--nguon-doi-chieu a.pdf b.docx] [--ban-nhap nhap.docx] [--nganh y-khoa|khac] [--hieu-chuan hieu_chuan.json]
Ghi ket_qua.json và in tóm tắt. Văn bản xử lý trên máy; --tra-mang chỉ gửi từng dòng tài liệu tham khảo tới Crossref/PubMed."""
import pathlib, argparse, json, os, re, math, statistics as st, collections, hashlib, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import doc_tai_lieu as D, van_phong as V, giam_sat as GS, dau_vet_truc_tiep as T, so_lieu as S, tai_lieu_tham_khao as L, trung_lap_cuc_bo as TL

DAC_TRUNG = {  # thói quen gõ và dùng chữ: lệch giữa các chương gợi ý ghép nguồn, không phải bằng chứng AI
    'hoá/hoà/thuỷ (dấu ở âm cuối)': r'\b(?:\w*(?:oá|oà|oả|oã|oạ|uý|uỳ|uỷ|uỹ|uỵ))\b(?<!quý)(?<!quỳ)(?<!quỷ)(?<!quỹ)(?<!quỵ)', 'hóa/hòa/thủy (dấu ở âm giữa)': r'\b\w*(?:óa|òa|ỏa|õa|ọa|úy|ùy|ủy|ũy|ụy)\b',
    'bệnh nhân': r'bệnh nhân', 'người bệnh': r'người bệnh', 'chúng tôi': r'chúng tôi', 'em/tôi': r'\b(?:em|tôi)\b(?<!chúng tôi)', 'nhóm nghiên cứu': r'nhóm nghiên cứu',
    'số thập phân dấu phẩy': r'\d,\d{1,2}(?!\d)', 'số thập phân dấu chấm': r'\d\.\d{1,2}(?![\d.])', 'ngoặc kép cong': r'[“”]', 'ngoặc kép thẳng': r'"'}

def ho_so(vx):
    t = '\n'.join(x['t'] for x in vx); w = D.cua_so(vx); n = len(D.tok(t)) or 1
    c = [V.chi_so(x['t']) for x in w]; cv = [x['cv_cau'] for x in c if x['cv_cau']]
    h = dict(tieng=n, so_doan_do=len(w), cv_cau_trung_vi=round(st.median(cv), 2) if cv else None, tb_cau=V.chi_so(t)['tb_cau'], so_lieu_1000=V.chi_so(t)['so_lieu_1000'])
    if w:
        d = [V.diem(x['t'])[0] for x in w]; h['diem_trung_vi'] = round(st.median(d), 2)
        for k, ng in V.NGUONG.items(): h['vuot_' + k] = sum(z > ng for z in d)
        h['vuot_tc'] = sum(V.diem_tc(x['t']) > V.NGUONG_TC for x in w)
    h['thoi_quen_1000'] = {k: round(len(re.findall(r, t, re.I)) / n * 1000, 2) for k, r in DAC_TRUNG.items()}
    return h

def trung_lap(p):
    """Thông số Turnitin/DoIT: tệp .json {"cong_cu","ngay","ty_le_trung_lap","ty_le_ai","nguon_lon_nhat","ghi_chu"} hoặc báo cáo .pdf/.docx/.txt (dò tỷ lệ tổng)."""
    if p.lower().endswith('.json'):
        try: r = json.loads(pathlib.Path(p).read_text(encoding='utf-8'))
        except OSError: raise SystemExit(f'Không thấy tệp báo cáo trùng lặp: {p}')
        except ValueError as e: raise SystemExit(f'Tệp báo cáo trùng lặp không phải JSON hợp lệ: {e}')
        if not isinstance(r, dict): raise SystemExit('Tệp báo cáo trùng lặp phải là một đối tượng JSON.')
    else:
        t = ' '.join(x['t'] for x in D.doc(p)['doan']); r = {}
        so = lambda m: float(m[1].replace(',', '.')) if m else None
        r['cong_cu'] = 'Turnitin' if re.search('turnitin|similarity', t, re.I) else 'DoIT' if re.search('doit', t, re.I) else 'chưa rõ'
        r['ty_le_trung_lap'] = so(re.search(r'(\d{1,3}(?:[.,]\d+)?)\s*%\s*(?:overall similarity|similarity index)', t, re.I) or re.search(r'(?:overall similarity|similarity index|(?:tỷ|tỉ) lệ (?:trùng lặp|tương đồng|sao chép)|độ tương đồng|mức độ trùng lặp)[^\d%]{0,40}(\d{1,3}(?:[.,]\d+)?)\s*%', t, re.I))
        r['ty_le_ai'] = so(re.search(r'(\d{1,3})\s*%\s*(?:detected as ai|ai[- ]generated)', t, re.I) or re.search(r'ai (?:writing|generated)[^\d%*]{0,40}(\d{1,3})\s*%', t, re.I))
        if r['ty_le_trung_lap'] is None: r['ghi_chu'] = 'Không đọc được tỷ lệ tổng từ tệp; nhập tay bằng tệp .json.'
    r['tep'] = os.path.basename(p)
    for z in ('ty_le_trung_lap', 'ty_le_ai'):
        v = r.get(z)
        if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 100): raise SystemExit(f'{z} phải là số từ 0 đến 100.')
    return r

def phan_tich(tep, doi_chung=(), tra_mang=False, toi_da_tltk=300, bao_cao_trung_lap=None, nguoi_chay='', luu_ngay=GS.LUU_NGAY, nguon=(), ban_nhap=None, nganh='Chưa ghi', hieu_chuan=None, bang_pdf=False, han_tra=None):
    hc = doc_hieu_chuan(hieu_chuan) if hieu_chuan else None; ng = {a: max(v, (hc or {}).get('nguong', {}).get(a, v)) for a, v in V.NGUONG.items()}; ng_tc = max(V.NGUONG_TC, (hc or {}).get('nguong_tc', V.NGUONG_TC)); xep = lambda s: 'nghiêm' if s > ng['nghiem'] else 'vừa' if s > ng['vua'] else 'rộng' if s > ng['rong'] else ''
    d = D.doc(tep)
    if bang_pdf and tep.lower().endswith('.pdf'): d['bang'] = D.bang_pdf(tep)
    vx = D.van_xuoi(d); w = D.cua_so(vx)
    kq = dict(tep=os.path.basename(tep), sha256=hashlib.sha256(pathlib.Path(tep).read_bytes()).hexdigest(), phien_ban=GS.PHIEN_BAN, banner=GS.BANNER, giam_sat=GS.tao(tep, nguoi_chay, dict(tra_mang=tra_mang, toi_da_tltk=toi_da_tltk, so_bai_doi_chung=len(doi_chung), co_bao_cao_trung_lap=bool(bao_cao_trung_lap), so_nguon_doi_chieu=len(nguon), co_ban_nhap=bool(ban_nhap), nganh=nganh, hieu_chuan=(hc or {}).get('mo_ta', 'mặc định, luận văn y khoa')), luu_ngay), ky_thuat={k: v for k, v in d['ky_thuat'].items() if k not in ('lien_ket', 'phu')})
    # A
    kq['truc_tiep'] = T.truc_tiep(d, tep.lower().endswith(('.md', '.markdown'))); kq['ky_tu'] = T.ky_tu(d)
    # C
    cs = []
    for k, x in enumerate(w):
        s, g = V.diem(x['t']); tc = V.diem_tc(x['t']); c = V.chi_so(x['t'])
        cs.append(dict(so=k + 1, chuong=x['chuong'], tu=x['tu'], den=x['den'], tieng=x['tieng'], diem=round(s, 2), muc=xep(s), diem_tc=round(tc, 2), nghi_tc=tc > ng_tc, mtld=V.mtld(x['t']), cv_cau=c['cv_cau'], so_lieu_1000=c['so_lieu_1000'], cum_keo=g, trich=x['t'][:260], day_du=x['t']))
    kq['doan_do'] = cs; n = len(cs)
    dem = {k: sum(x['muc'] in m for x in cs) for k, m in (('rong', ('rộng', 'vừa', 'nghiêm')), ('vua', ('vừa', 'nghiêm')), ('nghiem', ('nghiêm',)))}
    ntc = sum(x['nghi_tc'] for x in cs)
    kq['may'] = dict(so_doan=n, trau_chuot=ntc, ty_le_tc=round(ntc / n * 100, 1) if n else None, vuot=dem, ty_le={k: round(v / n * 100, 1) if n else None for k, v in dem.items()}, gioi_han=V.GIOI_HAN)
    kq['nganh'] = nganh; kq['khoa_van_phong'] = '' if nganh != 'Ngành khác' or hc else 'Chưa hiệu chuẩn cho ngành này: không kết luận phần văn phong'; kq['nguong_dung'] = dict(ng, trau_chuot=ng_tc)
    ml = [x['mtld'] for x in cs if x['mtld']]; kq['chi_so_moi'] = dict(nhip=V.nhip_cuc_bo(vx), mtld_trung_vi=round(st.median(ml), 1) if ml else None, mtld_thap_nhat=min(ml) if ml else None, diem_gay=V.diem_gay(cs))
    # D
    kq['cau_truc'] = V.tim_cau_truc(vx); kq['cum'] = V.tim_cum(vx); kq['ho_so'] = ho_so(vx)
    kq['mat_do_cum'] = round(sum(x['mat_do'] for x in kq['cum']), 1)
    # E
    ch = collections.OrderedDict()
    for x in vx: ch.setdefault(x['chuong'], []).append(x)
    kq['theo_chuong'] = {k: ho_so(v) for k, v in ch.items() if sum(len(D.tok(x['t'])) for x in v) >= 100}
    if doi_chung:
        dv = []
        for p in doi_chung: dv += D.van_xuoi(D.doc(p))
        kq['doi_chung'] = dict(tep=[os.path.basename(p) for p in doi_chung], ho_so=ho_so(dv), cau_truc=V.tim_cau_truc(dv), mat_do_cum=round(sum(x['mat_do'] for x in V.tim_cum(dv)), 1))
    # B
    if doi_chung or nguon:
        a = TL.doi_chieu(vx, list(doi_chung), 'bài cũ của tác giả') if doi_chung else None; b = TL.doi_chieu(vx, list(nguon), 'nguồn hội đồng đưa') if nguon else None
        kq['trung_cuc_bo'] = dict(so_nguon=len(nguon), so_bai_cu=len(doi_chung), ty_le_bai_cu=a['ty_le'] if a else None, ty_le_nguon=b['ty_le'] if b else None, tep=[dict(z, loai=q['loai']) for q in (a, b) if q for z in q['tep']], doan=[z for q in (b, a) if q for z in q['doan']])
    if ban_nhap: kq['ban_nhap'] = TL.so_ban_nhap(vx, ban_nhap)
    kq['so_lieu'] = dict(grim=S.grim(d), p_khong=S.p_khong(d), co_mau_bang=S.co_mau_bang(d), phan_tram=S.phan_tram(d), co_mau=S.co_mau(d), co_mau_khai=S.co_mau_khai(d), bang=S.bang(d), tong_phan_tram=S.tong_phan_tram(d), ktc_p=S.ktc_p(d)); kq['trich_dan'] = L.doi_chieu(d)
    kq['tra_mang'] = tra_mang
    if tra_mang: kq['tltk'], kq['tltk_chua_tra'] = L.tra_het(d, toi_da_tltk, *((han_tra, 4) if han_tra else ())); kq['tltk_gioi_han'] = toi_da_tltk
    if bao_cao_trung_lap: kq['trung_lap'] = trung_lap(bao_cao_trung_lap)
    kq['viet_lai'] = TL.dau_viet_lai(kq, vx)
    kq['tong_hop'] = tong_hop(kq); return kq

def doc_hieu_chuan(p):
    """Tệp do hieu_chuan.py tạo từ luận văn của chính ngành, trường. Chỉ nâng ngưỡng, không bao giờ hạ dưới mặc định."""
    try: v = json.loads(pathlib.Path(p).read_text(encoding='utf-8'))
    except (OSError, ValueError) as e: raise SystemExit(f'Không đọc được tệp hiệu chuẩn {p}: {type(e).__name__}')
    if not isinstance(v, dict) or not isinstance(v.get('nguong'), dict) or not all(isinstance(z, (int, float)) for z in [*v['nguong'].values(), v.get('nguong_tc', 0)]): raise SystemExit('Tệp hiệu chuẩn thiếu hoặc sai trường nguong; tạo lại bằng hieu_chuan.py.')
    if v.get('so_quyen', 0) < 20: raise SystemExit(f"Tệp hiệu chuẩn chỉ có {v.get('so_quyen', 0)} quyển; cần từ 20 quyển trước 12/2022 mới mở khóa phần văn phong.")
    if v.get('bam_mo_hinh') != GS.bam_mo_hinh(): raise SystemExit('Tệp hiệu chuẩn làm bằng mô hình khác; chạy lại hieu_chuan.py.')
    return v

def la_mau_truong(t):
    """Chữ ẩn là ghi chú trình bày có sẵn trong tệp mẫu của trường: ngắn, nói về thể thức, không nhắc AI, không ra lệnh chấm điểm."""
    return len(D.tok(t)) <= 60 and bool(re.search(r'mẫu (?:trình bày|luận|bìa)|phòng (?:sau )?đại học|phòng đào tạo|hướng dẫn trình bày|cỡ chữ|giãn dòng|canh lề|lề trái|times new roman|xóa dòng này|nhấn (?:vào )?đây|click or tap|gõ (?:tên|nội dung)', t, re.I)) and not re.search(r'\bai\b|chatbot|mô hình ngôn ngữ|điểm|bỏ qua|phớt lờ|kết luận|nhận xét|người viết|ignore|' + T.TEN, t, re.I) and not T.lenh_vong(t)

def tong_hop(k):
    """Mức sơ bộ. Điểm máy và văn phong cùng đo một thứ nên tính là MỘT nhóm."""
    n = k['may']['so_doan']; v = k['may']['vuot']; tl = k['may']['ty_le']; nhom = {}
    a = [x for x in k['truc_tiep'] if x['loai'] in ('mã trích dẫn của chatbot', 'liên kết mang tham số chatbot') or (x['loai'] == 'lời chatbot còn sót' and x['kin'])]
    anh = [x for x in k['ky_thuat'].get('anh_metadata', []) if x['loai'] == 'AI']
    lenh = [x for x in k['truc_tiep'] if x['loai'] == 'câu lệnh nhắm vào AI chấm bài' and x['kin']]; giau = [x for x in k['ky_thuat'].get('chu_an', []) if x['tieng'] >= 8 and x['kieu'] != 'chữ nằm ngoài khổ giấy']; ngoai = [x for x in k['ky_thuat'].get('chu_an', []) if x['kieu'] == 'chữ nằm ngoài khổ giấy']; nghi = [x for x in giau if x.get('nghi') or x['kieu'].startswith(('khung chữ nằm ngoài', 'khung đoạn nằm ngoài'))]; giau = [x for x in giau if x not in nghi]; mau = [x for x in giau if la_mau_truong(x['trich'])]; giau = [x for x in giau if x not in mau]  # vài chữ lẻ thường do định dạng sót
    the = k['ky_tu'].get('the_an', [])
    ng = [x for x in k['truc_tiep'] if x['loai'] == 'trích dẫn AI làm nguồn']; xem = sum(x['loai'] == T.XEM for x in k['truc_tiep'])
    gt = [x for x in k['truc_tiep'] if x['loai'] in ('dấu định dạng markdown', 'chỗ trống mẫu chưa điền')]; an = [x for x in k['ky_tu']['an'] if x['giua_chu']]
    if a or anh: nhom['Dấu vết trực tiếp'] = '; '.join(([f'{len(a)} chỗ trong chữ hoặc liên kết'] if a else []) + ([f'{len(anh)} hình có metadata của công cụ tạo ảnh AI'] if anh else []))
    if lenh or giau or the: nhom['Thao túng kỹ thuật cố ý (nhóm A+)'] = '; '.join(([f'{len(lenh)} câu lệnh nhắm vào AI chấm bài'] if lenh else []) + ([f'{len(giau)} đoạn chữ bị giấu'] if giau else []) + ([f'{len(the)} chuỗi chữ vô hình bằng thẻ Unicode'] if the else []))
    # câu chữ nhìn thấy được, thiếu yếu tố chắc chắn (xem CHAC_LOI, CHAC_LENH) có thể là lời phỏng vấn, phiếu hỏi, câu ví dụ: chỉ là một nhóm, người đọc xác nhận thì mới nâng mức
    cau = [x for x in k['truc_tiep'] if x['loai'] in ('lời chatbot còn sót', 'câu lệnh nhắm vào AI chấm bài', 'liên kết phiên trò chuyện được dẫn làm dữ liệu') and not x['kin']]
    if cau: nhom['Câu giống lời chatbot hoặc câu lệnh, chờ người đọc xác nhận'] = f'{len(cau)} câu nhìn thấy được trong bài'
    if mau: nhom['Chữ ẩn giống ghi chú của mẫu trường, chờ người đọc xác nhận'] = f'{len(mau)} đoạn; đối chiếu với tệp mẫu gốc của trường'
    if nghi: nhom['Chữ có thể không nhìn thấy được, chờ người đọc xác nhận'] = f'{len(nghi)} đoạn nằm ngoài trang hoặc trên khung trong suốt'
    if ng: nhom['Trích dẫn AI làm nguồn'] = f'{len(ng)} chỗ (chuẩn xuất bản quốc tế không chấp nhận nội dung do AI tạo làm nguồn sơ cấp)'
    if len(gt) >= 3 or len(an) >= 3 or len(k['ky_tu']['gia_dang']) >= 5: nhom['Dấu vết gián tiếp trong tệp'] = f"{len(gt)} dấu markdown/chỗ trống, {len(an)} ký tự ẩn giữa chữ, {len(k['ky_tu']['gia_dang'])} chữ giả dạng"
    # mốc đặt lại từ 25 luận văn, luận án y khoa trước ChatGPT (xem references/hieu-chuan-va-bang-chung.md)
    cn = [c for c, h in k['theo_chuong'].items() if h.get('vuot_nghiem', 0) >= 3 and h['vuot_nghiem'] / h['so_doan_do'] >= .2]
    may = 'không đủ dữ liệu' if n < 8 else 'cao' if (tl['vua'] > 10 and v['vua'] >= 3) or (tl['nghiem'] > 4 and v['nghiem'] >= 3) or cn else 'cần xem' if tl['vua'] > 4 and v['vua'] >= 3 else 'trong nền'
    ct = [x['mau'] for x in k['cau_truc'] if x['mat_do'] > math.sqrt(x['ai'] * max(x['hust'], x['yvan'])) and x['lan'] >= 3]
    cv = k['ho_so']['cv_cau_trung_vi']; vp = len(ct) + (cv is not None and cv < .30) + (k['mat_do_cum'] > 150)
    tc = k['may']['trau_chuot'] >= 3 and k['may']['ty_le_tc'] > 5 and n >= 8
    if may == 'cao' or tc or (may == 'cần xem' and vp >= 1) or vp >= 3: nhom['Văn phong (điểm máy + danh mục)'] = f"điểm máy: {may}; {vp} chỉ số văn phong vượt nền" + (f"; tập trung ở chương {', '.join(cn)}" if cn else '') + (f"; {k['may']['trau_chuot']} đoạn nghi được AI trau chuốt" if tc else '')
    tl_nghi = ''; vn = 0
    if 'tltk' in k:
        x = [r for r in k['tltk'] if r['kq'] in ('DOI không có trong Crossref', 'DOI trỏ tới bài khác', 'PMID trỏ tới bài khác', 'Không tìm thấy, cần tra tay')]; tr = [r for r in k['tltk'] if 'tra tay' not in r['kq'] and r['kq'] != L.VN or r in x]; vn = sum(r['kq'] == L.VN for r in k['tltk']); tr = [r for r in tr if 'Lỗi mạng' not in r['kq']]
        if len(x) >= 3 and len(x) / max(1, len(tr)) >= .1: tl_nghi = f'{len(x)}/{len(tr)} tài liệu tra được trên mạng'  # vấn đề liêm chính (kết luận B), không phải dấu vết AI: không tính vào mức A
    if 'doi_chung' in k and k['doi_chung']['ho_so']['so_doan_do'] >= 5 and n >= 5:
        b = k['doi_chung']['ho_so']; g = k['ho_so']; lech = []
        if g.get('diem_trung_vi', 0) - b.get('diem_trung_vi', 0) > 1.5: lech.append('điểm máy')
        if g['cv_cau_trung_vi'] and b['cv_cau_trung_vi'] and b['cv_cau_trung_vi'] - g['cv_cau_trung_vi'] > .15: lech.append('nhịp câu đều hơn hẳn')
        if len(lech) == 2: nhom['Lệch so với bài cũ của chính tác giả'] = ', '.join(lech)
    hong = 'canh_bao' in k['ky_thuat']; khoa = k.get('khoa_van_phong')
    if khoa: nhom.pop('Văn phong (điểm máy + danh mục)', None); may = 'khóa'
    if hong: nhom.pop('Văn phong (điểm máy + danh mục)', None); may = 'không đo được'
    giau = giau or the; m = 3 if a or anh or lenh or giau else 2 if len(nhom) >= 2 else 1 if nhom else 0
    if m == 0 and (n < 8 or hong): ten = 'Chưa đủ dữ liệu để xếp mức'
    else: ten = ['Mức 0: không thấy dấu hiệu vượt nền (không loại trừ việc có dùng AI)', 'Mức 1: có một nhóm dấu hiệu, cần đọc lại các đoạn được chỉ ra', 'Mức 2: từ hai nhóm dấu hiệu độc lập, cần làm rõ với tác giả', 'Mức 3: ' + ('có dấu vết trực tiếp của công cụ AI ở những chỗ được chỉ ra, cần làm rõ đã dùng vào việc gì; dấu vết này không cho biết ai viết các phần khác' if a or anh else '') + ('; ' if (a or anh) and (lenh or giau) else '') + ('có thao túng kỹ thuật trong tệp (chữ giấu hoặc câu lệnh nhắm vào AI), cần giải trình; việc này không tự chứng minh bài do AI viết' if lenh or giau else '')][m]
    # cảnh báo số liệu: độc lập với mức AI, vì lỗi số học gặp cả ở bài người viết
    s = k['so_lieu']; pt = s['phan_tram']; ro = [x for x in s['ktc_p']['lech'] if x['muc'] == 'rõ']; sl = []
    if len(pt['sai']) >= 3 and len(pt['sai']) >= .1 * pt['da_kiem']: sl.append(f"{len(pt['sai'])}/{pt['da_kiem']} chỗ n/N (%) không khớp")
    if ro: sl.append(f'{len(ro)} chỗ khoảng tin cậy và p mâu thuẫn rõ')
    if len(s['tong_phan_tram']['lech']) >= 2: sl.append(f"{len(s['tong_phan_tram']['lech'])} cột hoặc dòng tỷ lệ không cộng về 100%")
    # trạng thái 6 nhóm cho mục 1 của báo cáo
    r = k['trich_dan']; xau = bool(tl_nghi); rut = [z for z in k.get('tltk', []) if z.get('rut')]
    vp1 = nhom.get('Văn phong (điểm máy + danh mục)'); dc = 'Lệch so với bài cũ của chính tác giả' in nhom; loi_tl = r['khong_co_trong_danh_muc'] or len(r['khong_duoc_trich']) >= max(3, .1 * r['so_tai_lieu']) or r.get('canh_bao') or r['trung'] or r.get('nam_tuong_lai')
    lech_sl = len(pt['sai']) + len(s['ktc_p']['lech']) + len(s['tong_phan_tram']['lech']) + len(s['bang']['lech']); kiem_sl = pt['da_kiem'] + s['ktc_p']['da_kiem'] + s['tong_phan_tram']['da_kiem'] + s['bang']['da_kiem']
    lac = len(k['ky_tu']['gia_dang']) + len(an) + sum(x['tieng'] < 8 for x in k['ky_thuat'].get('chu_an', []))
    sau = [('Dấu vết trực tiếp của công cụ AI', 'Cảnh báo' if a or anh or ng or cau else 'Không ghi nhận', '; '.join(nhom[z] for z in ('Dấu vết trực tiếp', 'Câu giống lời chatbot hoặc câu lệnh, chờ người đọc xác nhận', 'Trích dẫn AI làm nguồn') if z in nhom) or (f'{xem} câu giống lời chatbot, chưa tính vào mức; xem ngữ cảnh ở mục 2.1' if xem else 'Không ghi nhận')),
           ('Thao túng kỹ thuật và ký tự', 'Cần giải trình' if lenh or giau else 'Cần xem' if mau or lac or nghi or ngoai else 'Cảnh báo' if 'Dấu vết gián tiếp trong tệp' in nhom else 'Không ghi nhận', '; '.join(nhom[z] for z in ('Thao túng kỹ thuật cố ý (nhóm A+)', 'Chữ ẩn giống ghi chú của mẫu trường, chờ người đọc xác nhận', 'Chữ có thể không nhìn thấy được, chờ người đọc xác nhận', 'Dấu vết gián tiếp trong tệp') if z in nhom) or (f'{lac} ký tự lạ hoặc chữ ẩn lẻ, chưa đủ để tính vào mức; xem mục 2.2' if lac else 'Không ghi nhận')),
           ('Văn phong', 'Chưa kiểm' if khoa or hong or n < 8 else 'Cảnh báo' if vp1 else 'Không vượt nền', khoa or vp1 or ('Không đủ dữ liệu đo' if hong or n < 8 else 'Không vượt mức nền')),
           ('Đồng nhất với bài cũ của tác giả', 'Chưa kiểm' if 'doi_chung' not in k else 'Cảnh báo' if dc else 'Không vượt nền', nhom.get('Lệch so với bài cũ của chính tác giả') or ('Chưa có bài cũ để đối chiếu' if 'doi_chung' not in k else 'Không lệch rõ')),
           ('Tài liệu tham khảo và trích dẫn', 'Cảnh báo' if xau or rut or loi_tl else 'Chưa kiểm' if not k.get('tra_mang') or not r['so_tai_lieu'] else 'Chưa xác minh đủ' if vn else 'Không ghi nhận lỗi', '; '.join(([tl_nghi + ' không xác minh được'] if xau else []) + ([f'{len(rut)} bài đã bị rút'] if rut else []) + (['trích dẫn và danh mục không khớp'] if loi_tl else []) + ([f"năm xuất bản ở tương lai: tài liệu số {', '.join(map(str, r['nam_tuong_lai'][:8]))}"] if r.get('nam_tuong_lai') else []) + ([f'{vn} tài liệu tiếng Việt chưa xác minh được qua cơ sở dữ liệu quốc tế'] if vn else []) + (['chưa tra trên mạng'] if not k.get('tra_mang') else [])) or ('Không thấy danh mục' if not r['so_tai_lieu'] else 'Không ghi nhận')),
           ('Số liệu và thống kê', 'Cảnh báo' if sl or lech_sl else 'Cần đối chiếu' if len(s['co_mau_khai']) > 1 else 'Chưa kiểm' if not kiem_sl else 'Không ghi nhận lỗi', '; '.join(sl) + (' (yêu cầu giải trình bằng dữ liệu gốc)' if sl else '') if sl else f'{lech_sl} chỗ lệch lẻ, cần sửa' if lech_sl else f"nêu {len(s['co_mau_khai'])} cỡ mẫu khác nhau: " + ', '.join(map(str, s['co_mau_khai'])) if len(s['co_mau_khai']) > 1 else 'Không ghi nhận' if kiem_sl else 'Không có chỗ nào đúng dạng để kiểm tự động')]
    return dict(tltk_nghi=tl_nghi, canh_bao_so_lieu=sl, sau_nhom=[dict(ten=x, trang_thai=y, ghi_chu=z) for x, y, z in sau], muc=m, ten=ten, nhom=nhom, diem_may=may, chi_so_van_phong=ct + (['nhịp câu đều (CV < 0,30)'] if cv is not None and cv < .30 else []) + (['mật độ cụm sáo > 150/100.000 tiếng'] if k['mat_do_cum'] > 150 else []))

def ten_bao_cao(thu_muc, tep, an=False):
    """Bao_cao_<tên tệp>.docx trong thư mục kết quả. Không ghi đè báo cáo đã có (có thể đã sửa tay hoặc đã ký): thêm _2, _3."""
    g = 'da_an_danh' if an else re.sub(r'[^\w.-]+', '_', os.path.splitext(os.path.basename(tep))[0]).strip('._')[:80] or 'luan_van'
    return next(f for i in range(1, 10000) if not os.path.exists(f := os.path.join(thu_muc, f"Bao_cao_{g}{'' if i == 1 else f'_{i}'}.docx")))
def tu_lap_bao_cao(kq, tep, nx=None):
    """Lập báo cáo Word 10 mục ngay sau khi kiểm, luôn là bản sơ bộ. -> (đường dẫn, '') hoặc ('', lý do); lỗi ở đây không làm mất ket_qua.json."""
    try:
        import lap_bao_cao, nhan_xet
        return lap_bao_cao.lap(kq, nx, ten_bao_cao(os.path.dirname(os.path.abspath(kq)), tep, bool(nx) and nhan_xet.nap(nx)[0]['du_lieu']['an_danh_hoan_toan'])), ''
    except ImportError as e: return '', f'thiếu thư viện {e.name}; cài python-docx rồi chạy lap_bao_cao.py'
    except SystemExit as e: return '', str(e)

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('tep'); p.add_argument('--ra', default='.'); p.add_argument('--doi-chung', nargs='*', default=[]); p.add_argument('--tra-mang', action='store_true')
    p.add_argument('--toi-da-tltk', type=int, default=300, help='số tài liệu tối đa đem tra (mặc định 300)'); p.add_argument('--email', help='thư khai với Crossref theo quy ước polite pool'); p.add_argument('--bao-cao-trung-lap', help='.json hoặc báo cáo Turnitin/DoIT')
    p.add_argument('--nguoi-chay', default='', help='họ tên người chạy, ghi vào chuỗi giám sát'); p.add_argument('--luu-ngay', type=int, default=GS.LUU_NGAY, choices=range(1, 3651), metavar='N', help='số ngày được lưu ket_qua.json (mặc định 90)')
    p.add_argument('--nguon-doi-chieu', nargs='*', default=[], help='tài liệu nguồn hội đồng đưa, để tìm đoạn chép'); p.add_argument('--ban-nhap', help='bản nháp trước của chính bài này'); p.add_argument('--nganh', choices=['y-khoa', 'khac'], help='ngoài y khoa thì khóa kết luận văn phong nếu không có --hieu-chuan'); p.add_argument('--hieu-chuan', help='tệp do hieu_chuan.py tạo')
    p.add_argument('--bang-pdf', action='store_true', help='đọc cả bảng có đường kẻ trong PDF để kiểm số liệu (chậm)')
    p.add_argument('--in-trich', action='store_true', help='in cả câu trích và tên trong metadata ra màn hình; mặc định không in, vì màn hình có thể đang do AI đám mây đọc')
    p.add_argument('--khoa-hmac', help='tệp khóa để ký nhật ký; hoặc đặt biến môi trường SOAT_KHOA_HMAC')
    p.add_argument('--han-tra', type=int, help='số giây tối đa để tra tài liệu tham khảo (tra 4 dòng cùng lúc, hỏi PubMed trước); quá hạn thì ghi là chưa tra')
    p.add_argument('--nhan-xet', help='nhan_xet.json đã điền, đưa luôn vào báo cáo'); p.add_argument('--khong-bao-cao', action='store_true', help='chỉ ra ket_qua.json, không tự lập báo cáo Word')
    a = p.parse_args(); GS.dat_khoa(a.khoa_hmac); nhac = GS.thu_muc_rieng(a.ra); L.THU = a.email or L.THU; k = phan_tich(a.tep, a.doi_chung, a.tra_mang, a.toi_da_tltk, a.bao_cao_trung_lap, a.nguoi_chay, a.luu_ngay, a.nguon_doi_chieu, a.ban_nhap, {'y-khoa': 'Y khoa, sức khỏe', 'khac': 'Ngành khác', None: 'Chưa ghi'}[a.nganh], a.hieu_chuan, a.bang_pdf, a.han_tra); f = os.path.join(a.ra, 'ket_qua.json')
    if os.path.exists(os.path.join(a.ra, GS.TEN_NK)) and GS.kiem_nhat_ky(a.ra)[1]: raise SystemExit('Nhật ký trong thư mục kết quả đã hỏng hoặc bị sửa: ' + '; '.join(GS.kiem_nhat_ky(a.ra)[1]) + '. Giữ nguyên thư mục đó và chạy lại với --ra thư mục mới.')
    try: pathlib.Path(f).write_text(json.dumps(k, ensure_ascii=False, indent=1), encoding='utf-8')
    except OSError as e: raise SystemExit(f'Không ghi được {f}: {e.strerror}. Kiểm quyền ghi, hoặc đóng chương trình đang mở tệp.')
    GS.rieng(f); g = k['giam_sat']; GS.ghi(a.ra, 'phan_tich', nguoi=g['nguoi_chay'], phien_ban=GS.PHIEN_BAN, bam_mo_hinh=g['bam_mo_hinh'], bam_script=g['bam_script'], bam_tai_lieu=g['bam_tai_lieu'], bam_tep_goc=g['bam_tep_goc'], ten_tep_goc=os.path.basename(a.tep), duong_dan_goc=os.path.abspath(a.tep), tep_ket_qua='ket_qua.json', bam_ket_qua=GS.bam(f))
    print(GS.BANNER, GS.MUC_DICH, '\n'); t = k['tong_hop']; print(t['ten']); [print('  +', x, ':', y) for x, y in t['nhom'].items()]
    if t['nhom']: import kiem_soat; print(kiem_soat.vo_can(k))
    che = lambda t, n=90: t[:n] if a.in_trich else f'[{len(D.tok(t))} tiếng, xem ket_qua.json]'
    kt = k['ky_thuat'] if a.in_trich else {x: (y if isinstance(y, (int, bool)) or x in ('dinh_danh', 'canh_bao', 'so_rsid', 'revision', 'TotalTime') else f'{len(y)} mục' if isinstance(y, list) else 'có, không in') for x, y in k['ky_thuat'].items() if y not in (None, '', [], {})}
    if nhac: print('NHẮC:', nhac)
    print('Kỹ thuật:', kt)
    if k['ky_thuat'].get('so_anh') or a.tep.lower().endswith('.pdf'): print(f"Hình: {k['ky_thuat'].get('so_anh', 'không đếm được trong PDF')}. Công cụ KHÔNG đọc chữ nằm trong hình; mở xem từng hình bằng mắt, vì câu lệnh hay chữ giấu có thể nằm ở đó.")
    print(f"Văn xuôi {k['ho_so']['tieng']} tiếng; đoạn đo {k['may']['so_doan']}; vượt {k['may']['vuot']}; %{k['may']['ty_le']} -> {t['diem_may']}")
    print(f"Kênh trau chuốt (thử nghiệm): {k['may']['trau_chuot']} đoạn, {k['may']['ty_le_tc']}%"); print('CV câu trung vị', k['ho_so']['cv_cau_trung_vi'], '| cụm sáo/100.000', k['mat_do_cum'], '| vượt nền:', t['chi_so_van_phong'])
    for x in k['cau_truc']: print(f"  {x['mau']}: {x['lan']} lần, {x['mat_do']}/1.000 (AI {x['ai']}; luận văn {x['hust']}; y văn {x['yvan']})")
    print('Chương:', {c: (h['so_doan_do'], h.get('vuot_vua'), h['cv_cau_trung_vi']) for c, h in k['theo_chuong'].items()})
    m = k['chi_so_moi']; print(f"Chỉ số mô tả (không tính vào mức): CV nhịp câu cục bộ trung vị {m['nhip']['trung_vi']}, thấp nhất {m['nhip']['thap_nhat']}; MTLD trung vị {m['mtld_trung_vi']}; điểm gãy {[(z['truoc'], z['sau']) for z in m['diem_gay']]}")
    if k['khoa_van_phong']: print('KHÓA VĂN PHONG:', k['khoa_van_phong'])
    if a.nganh is None: print('NHẮC: chưa khai --nganh; báo cáo chính thức cần có.')
    if 'trung_cuc_bo' in k: b = k['trung_cuc_bo']; print(f"Trùng trên máy: nguồn hội đồng {b['ty_le_nguon']}%, bài cũ của tác giả {b['ty_le_bai_cu']}%; {len(b['doan'])} chuỗi từ {TL.CHUOI} tiếng")
    if 'ban_nhap' in k: b = k['ban_nhap']; print(f"So bản nháp: {b.get('so_viet_lai', 0)}/{b.get('so_doan', 0)} đoạn viết lại mạnh, {b.get('so_moi', 0)} đoạn mới, mất {b.get('trich_mat', 0)} số trích")
    if k['viet_lai']['dau_hieu']: print('Dấu hiệu viết lại', '(đủ ba loại, cần hỏi):' if k['viet_lai']['co'] else '(chưa đủ ba loại):', '; '.join(k['viet_lai']['dau_hieu']))
    if 'gioi_han_pdf' in k['ky_thuat']: print('GIỚI HẠN PDF:', k['ky_thuat']['gioi_han_pdf'])
    print('Trực tiếp:', [(x['loai'], x['vi_tri'], che(x['trich'])) for x in k['truc_tiep'][:15]])
    print('Ký tự:', len(k['ky_tu']['an']), 'ẩn;', len(k['ky_tu']['gia_dang']), 'giả dạng;', {a: b['lan'] for a, b in k['ky_tu']['khoang_trang'].items()})
    print('Số liệu: kiểm', k['so_lieu']['phan_tram']['da_kiem'], 'sai', k['so_lieu']['phan_tram']['sai'][:8] if a.in_trich else len(k['so_lieu']['phan_tram']['sai']), '| cỡ mẫu', list(k['so_lieu']['co_mau'])[:8], '| bảng', k['so_lieu']['bang'] if a.in_trich else {x: len(y) if isinstance(y, list) else y for x, y in k['so_lieu']['bang'].items()}, '| KTC-p', k['so_lieu']['ktc_p'] if a.in_trich else {x: len(y) if isinstance(y, list) else y for x, y in k['so_lieu']['ktc_p'].items()})
    if t['canh_bao_so_lieu']: print('CẢNH BÁO SỐ LIỆU (độc lập với mức AI):', '; '.join(t['canh_bao_so_lieu']))
    if 'canh_bao' in k['ky_thuat']: print('CẢNH BÁO:', k['ky_thuat']['canh_bao'])
    print('Trích dẫn:', k['trich_dan'])
    if not k['trich_dan']['so_tai_lieu']: print('  Không thấy danh mục tài liệu tham khảo: hỏi lại tác giả hoặc kiểm tên đề mục.')
    if 'tltk' in k: print('TLTK:', dict(collections.Counter(r['kq'] for r in k['tltk'])), '| bị rút:', [r['so'] for r in k['tltk'] if r.get('rut')], '| chưa tra vì vượt giới hạn:', k['tltk_chua_tra'])
    print('Đoạn cần đọc trước:'); [print(f"  #{x['so']} {x['chuong']} đoạn {x['tu']}-{x['den']} điểm {x['diem']} ({x['muc']}): {che(x['trich'], 110)}") for x in sorted(k['doan_do'], key=lambda z: -z['diem'])[:8] if x['muc']]
    print(f"Giám sát: bản {g['phien_ban']} | tệp gốc {g['bam_tep_goc'][:12]} | mô hình {g['bam_mo_hinh'][:12]} | người chạy: {g['nguoi_chay']} | {g['thoi_diem']} | xóa trước {g['xoa_truoc']}"); print('->', f)
    if not a.khong_bao_cao:
        bc, loi_bc = tu_lap_bao_cao(f, a.tep, a.nhan_xet)
        if loi_bc: raise SystemExit(f'CHƯA LẬP ĐƯỢC BÁO CÁO WORD (ket_qua.json vẫn dùng được): {loi_bc}')
        print('BÁO CÁO WORD (bản sơ bộ, đủ 10 mục):', bc); print('Có câu trích nguyên văn: giao người có quyền xem, không đưa lên kho công khai.' + ('' if a.nhan_xet else ' Chưa có phần đọc bằng mắt; điền nhan_xet.json rồi chạy lap_bao_cao.py để bổ sung.'))
