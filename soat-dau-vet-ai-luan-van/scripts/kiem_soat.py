"""Hai việc tách khỏi cách xếp mức AI: (1) kết luận B, dấu hiệu vi phạm liêm chính, độc lập với AI; (2) cổng điều kiện trước khi xuất báo cáo CHÍNH THỨC."""
import datetime, re
TLTK = 'Tài liệu tham khảo không xác minh được'; AP = 'Thao túng kỹ thuật cố ý (nhóm A+)'
B_TEN = ['Tài liệu tham khảo nghi không có thật', 'DOI hoặc PMID trỏ tới bài khác, không tồn tại', 'Nguồn không nói điều được gán', 'Trích bài đã bị rút (retracted)', 'Số trích không có trong danh mục', 'Số liệu, thống kê mâu thuẫn', 'Trùng lặp, đạo văn', 'Thao túng tệp để qua mặt việc kiểm tra']

def ngay(s):
    try: d = datetime.datetime.strptime(str(s).strip(), '%d/%m/%Y').date()
    except ValueError: return None
    return d if d <= datetime.date.today() else None

def muc_khong_tltk(k):
    """Từ bản 3.0 nhóm tài liệu tham khảo nằm hẳn ở kết luận B nên bằng đúng mức A; giữ hàm để báo cáo ghi rõ điều đó."""
    return k['tong_hop']['muc']

def vo_can(k):
    """Cách giải thích vô can hợp lý cho từng loại phát hiện, in ngay dưới mức để không ai đọc mức mà bỏ qua."""
    n = k['tong_hop']['nhom']; o = []; lo = {z['loai'] for z in k['truc_tiep']}
    if k['ky_thuat'].get('chu_an') and AP in n: o.append('chữ ẩn có sẵn trong mẫu Word của trường, ghi chú riêng quên xóa')
    if 'câu lệnh nhắm vào AI chấm bài' in lo: o.append('đề tài về AI in câu lệnh mẫu; người khác chèn vào tệp')
    if 'liên kết mang tham số chatbot' in lo: o.append('chỉ tìm nguồn qua chatbot rồi chép liên kết, không nhờ viết')
    if 'lời chatbot còn sót' in lo: o.append('lời phỏng vấn, phiếu hỏi, câu trích trong đề tài về chatbot')
    if 'mã trích dẫn của chatbot' in lo: o.append('chép một câu tra cứu có dẫn nguồn, không phải cả đoạn')
    if any(z['loai'] == 'AI' for z in k['ky_thuat'].get('anh_metadata', [])): o.append('hình minh họa được phép dùng AI và đã khai báo')
    if any('Văn phong' in z for z in n): o.append('đoạn dịch, định nghĩa, khuôn mẫu của trường, có người sửa câu chữ')
    if 'Trích dẫn AI làm nguồn' in n: o.append('chatbot là đối tượng nghiên cứu, không phải nguồn')
    if 'Dấu vết gián tiếp trong tệp' in n: o.append('lỗi gõ, bộ gõ, chép từ web hoặc PDF')
    if 'Lệch so với bài cũ của chính tác giả' in n: o.append('khác thể loại, có người sửa câu chữ')
    return 'Khả năng vô can: ' + '; '.join(o) + '. Chưa loại trừ được thì không dùng mức này để kết luận.' if o else 'Không áp dụng'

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
    ng = p['nguoi_doi_chieu'].strip(); nguoi = len(ng) > 2 and ng != 'Chưa ghi' and not re.search(_AI, ng, re.I)
    if a and b and nguoi: return True, f'đã đối chiếu bản Công báo ngày {a:%d/%m/%Y} và quy định nội bộ của cơ sở ngày {b:%d/%m/%Y}'
    return False, 'Chưa đủ điều kiện dẫn điều khoản'

_AI = r'(?:\bAI\b|ChatGPT|\bGPT\b|Gemini|Claude|Copilot|DeepSeek|Grok|chatbot|trí tuệ nhân tạo|mô hình ngôn ngữ|\bdo máy\b)'; _PT = r'(?:\d+(?:[.,]\d+)?\s*(?:%|phần trăm)|\b(?:mười|mươi|chục|trăm|hai|ba|bốn|năm|sáu|bảy|tám|chín)\s+phần trăm|\b(?:quá |hơn |gần |một )?nửa\b)'
_CAM = re.compile('|'.join([_PT + r'[^.;\n]{0,40}(?<!nghiên cứu dùng )(?<!nghiên cứu về )' + _AI, r'(?:(?:tỷ|tỉ) lệ|mức độ|xác suất|khả năng|phần trăm)[^.;\n]{0,30}' + _AI + r'[^.;\n]{0,25}' + _PT,
    _AI + r'[^.;\n]{0,15}\b(?:viết|soạn|sinh ra|tạo ra|tạo nên|làm hộ|làm thay)\b(?! (?:mã|lệnh|code)\b)', r'\b(?:viết|soạn|sinh ra|tạo ra|tạo nên|làm)\b[^.,;\n]{0,15}\b(?:bởi|bằng|từ|nhờ)\s+' + _AI,
    r'\b(?:là|đúng là) (?:một )?(?:văn|văn bản|bài|bài viết|sản phẩm|chữ|nội dung)(?: của| từ)? ' + _AI, r'\b(?:văn|chữ|bài|sản phẩm|nội dung)(?: viết)? (?:của|từ) máy\b|\bmáy (?:đã |tự |móc )?(?:viết|soạn) |không (?:phải )?(?:là )?tự (?:mình )?(?:viết|soạn|làm (?:bài|luận))', _AI + r'\s+(?:mới )?(?:là|chính là) (?:đồng )?tác giả', r'gian (?:lận|dối|trá)|dối trá|man trá|lừa dối|chắc chắn', _AI + r'[^.;\n]{0,12}\b(?:chiếm|đứng sau)\b', r'\b(?:do|để|nhờ|được)\s+' + _AI + r'[^.;\n]{0,12}\b(?:thực hiện|làm|tạo)\b(?! (?:hình|ảnh|sinh|mã|lệnh))', r'\b(?:là|thuộc) của\s+' + _AI, r'đạo văn[^.;\n]{0,15}' + _AI, r'\b(?:phần lớn|hầu hết|đa số|toàn bộ|hoàn toàn)\b[^.;,\n]{0,30}\b(?:được|do|là|của|bởi)\s+' + _AI]), re.I)
# phủ định chỉ có tác dụng khi đứng ngay trước mệnh đề bị cấm: "không đủ căn cứ kết luận bài do AI viết"; "không phải học viên viết mà do AI viết" vẫn bị chặn
_PHU = re.compile(r'\b(?:không|chưa)\s+(?:đủ|thể|chứng minh|khẳng định|kết luận|cho biết|nói|được|nêu|suy|xác định|đo|dùng|sử dụng|viết|loại trừ|tính|phải (?:do|là)|đồng nghĩa|có (?:nghĩa|căn cứ|bằng chứng|cơ sở|dấu hiệu|đủ)|(?=chắc chắn))\b[^,;:]*$|\b(?:không|chưa)\s+$', re.I)
def _bi_cam(c):
    """Cụm bị cấm đầu tiên trong câu c mà không có phủ định đúng chỗ."""
    for m in _CAM.finditer(c):
        if re.search(r'\b(?:hình|ảnh|metadata|nhãn)\b[^.;]{0,40}$', c[:m.start()], re.I) and 'tạo' in m[0].lower(): continue  # hình có metadata AI là dấu vết trực tiếp, được phép nêu
        p = _PHU.search(c[:m.start()])
        if not p or re.search(r'\b(?:nhưng|mà|song|không còn|nghi ngờ|nữa)\b', p[0], re.I): return m[0].strip()

_DK = re.compile(r'\b(?:khoản|điểm [a-zđ]\b|điều)\s*\d*[^.\n]{0,25}\b(?:Điều \d+|thông tư|nghị định|luật)|\bĐiều\s+\d+', re.I)
def loi_van(x, du_pl):
    """Soát chữ do người đọc viết (không soát phần trích nguyên văn): câu bị cấm và điều khoản dẫn khi chưa đối chiếu."""
    v = [('kết luận', x['ket_luan']), ('lý do đổi mức', x['ly_do_muc'])] + [(f'lý do của người đọc {i}', z['ly_do']) for i, z in enumerate(x['nguoi_doc'], 1)] + [(f'phát hiện {i}', z['dau_vet'] + '. ' + z['giai_thich_khac']) for i, z in enumerate(x['phat_hien'], 1)] + [(f'căn cứ liêm chính {z["ma"]}', z['can_cu']) for z in x['liem_chinh']] + [('việc tiếp theo', z['viec']) for z in x['viec_tiep']] + [(f'câu hỏi {i}', re.sub(r'[^.?!]*\bcó\b[^.?!]*\bkhông\s*\?', '', z)) for i, z in enumerate(x['cau_hoi'], 1)] + [('chưa xác minh', z) for z in x['chua_xac_minh']] + [('ghi chú báo oan', z['ghi_chu']) for z in x['giai_thich']] + [('ma trận AI', z['trang_thai']) for z in x['ma_tran_ai']]
    o = []
    for noi, t in v:
        for c in re.split(r'(?<=[.;!?])\s+|\n', t):
            m = _bi_cam(c)
            if m: o.append(f'{noi}: "{m}" là cách viết bị cấm (phần trăm AI, "do AI viết", "gian lận", "chắc chắn")')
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
    if dl['an_danh_hoan_toan'] and any(str(k['ky_thuat'].get(z) or '').strip() for z in ('creator', 'lastModifiedBy')): o.append('khai đã ẩn danh hoàn toàn nhưng metadata tệp gốc còn tên người tạo hoặc người sửa; xóa trong Word (Kiểm tra tài liệu) rồi chạy lại')
    if any('ví dụ' in z.lower() for z in [hc['co_quan'], hc['ma_ho_so']] + [y['ten'] for y in nd]): o.append('còn dữ liệu của tệp ví dụ, chưa thay bằng thông tin thật')
    if not da_doc: o.append('chưa có kết quả đọc bằng mắt (phat_hien)')
    if mc is None: o.append('chưa ghi mức cuối cùng (muc_cuoi)')
    cao = max([may, mc or 0] + [z['muc'] for z in nd]); xm = any(z['trang_thai'] == 'Đã xác minh có' for z in x['liem_chinh']); cau = any(z.startswith('Câu giống lời chatbot') for z in k['tong_hop']['nhom']); can = 2 if cao >= 2 or xm or cau else 1; tot = {}
    for i, z in enumerate(nd, 1):
        l = [t for t, d in (('thiếu họ tên', not z['ten'].strip()), ('phải là người, không phải công cụ AI', re.search(r'\b(?:AI|Claude|ChatGPT|GPT|Gemini|Copilot|chatbot)\b', z['ten'], re.I)), ('ngày đọc sai hoặc ở tương lai (dd/mm/yyyy)', not ngay(z['ngay'])), ('thiếu lý do giữ, nâng hoặc hạ mức', len(z['ly_do'].strip()) < 10), ('chưa cam kết đọc độc lập', not z['doc_lap'])) if d]
        if l: o.append(f'người đọc {i}: ' + '; '.join(l))
        else: tot[' '.join(z['ten'].lower().split())] = z['muc']
    if len(tot) < can: o.append(f'cần ít nhất {can} người đọc độc lập hợp lệ, mới có {len(tot)}' + (' (có mức từ 2 trở lên)' if cao >= 2 else ' (có vi phạm liêm chính đã xác minh)' if xm else ' (có câu giống lời chatbot hoặc câu lệnh nhắm vào AI)' if cau else ''))
    if mc is not None:
        if tot and mc not in tot.values(): o.append('mức cuối không trùng mức của người đọc nào')
        if (mc != may or len(set(tot.values())) > 1) and x['ly_do_muc'].startswith('Chưa ghi'): o.append('mức cuối khác mức sơ bộ hoặc hai người đọc lệch nhau mà chưa ghi lý do (ly_do_muc)')
        if mc == 3 and may < 3 and not x['phat_hien']: o.append('nâng lên mức 3 phải có phát hiện cụ thể về dấu vết trực tiếp hoặc thao túng')
    if cao >= 1:
        gt = {z['tinh_huong'].strip().lower(): z['trang_thai'] for z in x['giai_thich']}; con = [t for t in bao_oan if gt.get(t.lower(), 'Chưa xét') == 'Chưa xét']
        if con: o.append(f'còn {len(con)} tình huống báo oan chưa xét: ' + '; '.join(con))
    if x['phap_ly']['dieu_khoan_dan'] and not du: o.append('có dẫn điều khoản nhưng chưa đủ điều kiện (thiếu ngày đối chiếu Công báo, ngày quy định nội bộ, hoặc tên người đối chiếu)')
    return o + loi_van(x, du)
