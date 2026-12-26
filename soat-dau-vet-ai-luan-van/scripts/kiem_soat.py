"""Hai việc tách khỏi cách xếp mức AI: (1) kết luận B, dấu hiệu vi phạm liêm chính, độc lập với AI; (2) cổng điều kiện trước khi xuất báo cáo CHÍNH THỨC."""
import datetime, re
TLTK = 'Tài liệu tham khảo không xác minh được'; AP = 'Thao túng kỹ thuật cố ý (nhóm A+)'
B_TEN = ['Tài liệu tham khảo nghi không có thật', 'DOI hoặc PMID trỏ tới bài khác, không tồn tại', 'Nguồn không nói điều được gán', 'Trích bài đã bị rút (retracted)', 'Số trích không có trong danh mục', 'Số liệu, thống kê mâu thuẫn', 'Trùng lặp, đạo văn', 'Thao túng tệp để qua mặt việc kiểm tra']

def ngay(s):
    try: d = datetime.datetime.strptime(str(s).strip(), '%d/%m/%Y').date()
    except ValueError: return None
    return d if d <= datetime.date.today() else None

def muc_khong_tltk(k):
    """Mức AI khi bỏ nhóm tài liệu tham khảo. Nhóm này vừa là gợi ý dùng AI vừa là vấn đề liêm chính, nên phải cho hội đồng thấy phần đóng góp của nó."""
    t = k['tong_hop']; n = [z for z in t['nhom'] if z != TLTK]
    return t['muc'] if t['muc'] == 3 or TLTK not in t['nhom'] else 2 if len(n) >= 2 else 1 if n else 0

def liem_chinh(k, x):
    """8 dòng cố định: (tên, trạng thái, căn cứ, người xác minh). Máy chỉ nêu dấu hiệu; 'Đã xác minh có' phải do người ghi."""
    co = k.get('tra_mang'); t = k.get('tltk', []); c = lambda *a: [z['so'] for z in t if z['kq'] in a]; ds = lambda v: 'tài liệu số ' + ', '.join(map(str, v[:12])) + (f' (tổng {len(v)})' if len(v) > 12 else '')
    mang = lambda v, ghi='': ('Có dấu hiệu, cần xác minh', ds(v) + ghi) if v else ('Chưa ghi nhận', '—') if co else ('Chưa kiểm', 'chưa tra trên mạng'); r = k['trich_dan']; tl = k.get('trung_lap')
    sl = k['tong_hop']['canh_bao_so_lieu']; s = k['so_lieu']; lech = len(s['phan_tram']['sai']) + len(s['ktc_p']['lech']) + len(s['tong_phan_tram']['lech']) + len(s['bang']['lech']); kiem = s['phan_tram']['da_kiem'] + s['ktc_p']['da_kiem'] + s['tong_phan_tram']['da_kiem'] + s['bang']['da_kiem']
    may = [mang(c('Không tìm thấy, cần tra tay'), '; phải tra tay lần hai'), mang(c('DOI trỏ tới bài khác', 'PMID trỏ tới bài khác', 'DOI không có trong Crossref')), ('Chưa kiểm', 'máy không kiểm được; người đọc mở bài gốc đối chiếu'), mang([z['so'] for z in t if z.get('rut')], '; so ngày rút với ngày viết'),
           ('Có dấu hiệu, cần xác minh', 'số ' + ', '.join(map(str, r['khong_co_trong_danh_muc'][:12]))) if r['khong_co_trong_danh_muc'] else ('Chưa kiểm', r['canh_bao']) if r.get('canh_bao') else ('Chưa kiểm', 'không thấy danh mục') if not r['so_tai_lieu'] else ('Chưa ghi nhận', '—'),
           ('Có dấu hiệu, cần xác minh', '; '.join(sl) + '; xin dữ liệu gốc') if sl else ('Lệch lẻ, cần sửa', f'{lech} chỗ') if lech else ('Chưa ghi nhận', '—') if kiem else ('Chưa kiểm', 'không có chỗ đúng dạng để kiểm tự động'),
           ('Chưa kiểm', 'chưa có báo cáo trùng lặp') if not tl or tl.get('ty_le_trung_lap') is None else ('Người đọc xem báo cáo', f"trùng lặp {tl['ty_le_trung_lap']:g}%; so với ngưỡng của cơ sở, xem từng nguồn trùng".replace('.', ',')),
           ('Có dấu hiệu, cần xác minh', k['tong_hop']['nhom'][AP]) if AP in k['tong_hop']['nhom'] else ('Chưa ghi nhận', '—')]
    gd = {z['ma']: z for z in x['liem_chinh']}
    return [(n, gd[i]['trang_thai'], gd[i]['can_cu'], gd[i]['nguoi_xac_minh']) if i in gd else (n, a, b, '—') for i, (n, (a, b)) in enumerate(zip(B_TEN, may), 1)]

def phap_ly(x):
    """-> (đủ điều kiện dẫn điều khoản, câu phải ghi)."""
    p = x['phap_ly']; a, b = ngay(p['doi_chieu_cong_bao']), ngay(p['quy_dinh_noi_bo'])
    if a and b: return True, f'đã đối chiếu bản Công báo ngày {a:%d/%m/%Y} và quy định nội bộ của cơ sở ngày {b:%d/%m/%Y}'
    return False, 'Chưa đủ điều kiện dẫn điều khoản'

_CAM = re.compile(r'\d+(?:[.,]\d+)?\s*%[^.;\n]{0,25}\b(?:AI|ChatGPT)\b|\b(?:AI|ChatGPT|Gemini|Claude|do máy)\b[^.;\n]{0,12}\b(?:viết|tạo ra|soạn)\b|gian lận|chắc chắn', re.I); _DK = re.compile(r'\b(?:khoản|điểm [a-zđ]\b|điều)\s*\d*[^.\n]{0,25}\b(?:Điều \d+|thông tư|nghị định|luật)|\bĐiều\s+\d+', re.I)
def loi_van(x, du_pl):
    """Soát chữ do người đọc viết (không soát phần trích nguyên văn): câu bị cấm và điều khoản dẫn khi chưa đối chiếu."""
    v = [('kết luận', x['ket_luan']), ('lý do đổi mức', x['ly_do_muc'])] + [(f'lý do của người đọc {i}', z['ly_do']) for i, z in enumerate(x['nguoi_doc'], 1)] + [(f'phát hiện {i}', z['dau_vet'] + '. ' + z['giai_thich_khac']) for i, z in enumerate(x['phat_hien'], 1)] + [(f'căn cứ liêm chính {z["ma"]}', z['can_cu']) for z in x['liem_chinh']] + [('việc tiếp theo', z['viec']) for z in x['viec_tiep']]
    o = []
    for noi, t in v:
        for c in re.split(r'(?<=[.;!?])\s+|\n', t):
            m = _CAM.search(c)
            if m and not re.search(r'\b(?:không|chưa)\b', c, re.I): o.append(f'{noi}: "{m[0].strip()}" là cách viết bị cấm (phần trăm AI, "do AI viết", "gian lận", "chắc chắn")')
            if not du_pl and _DK.search(c): o.append(f'{noi}: dẫn điều khoản khi chưa đối chiếu Công báo và quy định nội bộ')
    return o

def thieu_chinh_thuc(k, x, da_doc, bao_oan, loi_nhat_ky):
    """Danh sách điều kiện còn thiếu để xuất báo cáo chính thức; rỗng là đủ."""
    o = []; hc = x['hanh_chinh']; nd = x['nguoi_doc']; may = k['tong_hop']['muc']; mc = x['muc_cuoi']; du, _ = phap_ly(x)
    if k['giam_sat']['nguoi_chay'] == 'Chưa ghi': o.append('chưa ghi người chạy (phan_tich.py --nguoi-chay)')
    o += [f'chuỗi giám sát: {z}' for z in loi_nhat_ky]
    if hc['co_quan'].startswith('['): o.append('chưa ghi tên cơ quan, hội đồng')
    if hc['ma_ho_so'] == 'Chưa cấp': o.append('chưa có mã hồ sơ')
    if hc['nganh'] == 'Chưa ghi': o.append('chưa ghi ngành của luận văn (quyết định có dùng được hiệu chuẩn hay không)')
    dl = x['du_lieu']
    if dl['ai_dam_may'] == 'Chưa ghi': o.append('chưa khai có đưa nội dung luận văn lên AI đám mây hay không')
    if dl['ai_dam_may'] == 'Có' and not (dl['an_danh_hoan_toan'] and dl['van_ban_cho_phep'].strip()): o.append('đã đưa nội dung lên AI đám mây nhưng thiếu ẩn danh hoàn toàn hoặc văn bản cho phép')
    if not da_doc: o.append('chưa có kết quả đọc bằng mắt (phat_hien)')
    if mc is None: o.append('chưa ghi mức cuối cùng (muc_cuoi)')
    cao = max([may, mc or 0] + [z['muc'] for z in nd]); xm = any(z['trang_thai'] == 'Đã xác minh có' for z in x['liem_chinh']); can = 2 if cao >= 2 or xm else 1; tot = {}
    for i, z in enumerate(nd, 1):
        l = [t for t, d in (('thiếu họ tên', not z['ten'].strip()), ('phải là người, không phải công cụ AI', re.search(r'\b(?:AI|Claude|ChatGPT|GPT|Gemini|Copilot|chatbot)\b', z['ten'], re.I)), ('ngày đọc sai hoặc ở tương lai (dd/mm/yyyy)', not ngay(z['ngay'])), ('thiếu lý do giữ, nâng hoặc hạ mức', len(z['ly_do'].strip()) < 10), ('chưa cam kết đọc độc lập', not z['doc_lap'])) if d]
        if l: o.append(f'người đọc {i}: ' + '; '.join(l))
        else: tot[' '.join(z['ten'].lower().split())] = z['muc']
    if len(tot) < can: o.append(f'cần ít nhất {can} người đọc độc lập hợp lệ, mới có {len(tot)}' + (' (có mức từ 2 trở lên)' if cao >= 2 else ' (có vi phạm liêm chính đã xác minh)' if xm else ''))
    if mc is not None:
        if tot and mc not in tot.values(): o.append('mức cuối không trùng mức của người đọc nào')
        if (mc != may or len(set(tot.values())) > 1) and x['ly_do_muc'].startswith('Chưa ghi'): o.append('mức cuối khác mức sơ bộ hoặc hai người đọc lệch nhau mà chưa ghi lý do (ly_do_muc)')
        if mc == 3 and may < 3 and not x['phat_hien']: o.append('nâng lên mức 3 phải có phát hiện cụ thể về dấu vết trực tiếp hoặc thao túng')
    if cao >= 1:
        gt = {z['tinh_huong'].strip().lower(): z['trang_thai'] for z in x['giai_thich']}; con = [t for t in bao_oan if gt.get(t.lower(), 'Chưa xét') == 'Chưa xét']
        if con: o.append(f'còn {len(con)} tình huống báo oan chưa xét: ' + '; '.join(con))
    if x['phap_ly']['dieu_khoan_dan'] and not du: o.append('có dẫn điều khoản nhưng chưa đủ điều kiện (thiếu ngày đối chiếu Công báo hoặc quy định nội bộ)')
    return o + loi_van(x, du)
