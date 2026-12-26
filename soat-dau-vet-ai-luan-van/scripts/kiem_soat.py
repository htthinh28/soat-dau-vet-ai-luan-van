"""Hai việc tách khỏi cách xếp mức AI: (1) kết luận B, dấu hiệu vi phạm liêm chính, độc lập với AI; (2) cổng điều kiện trước khi xuất báo cáo CHÍNH THỨC."""
import datetime, re
from nguoi_ten import loi_nguoi, cung_nguoi, ten_goc, sach, khong_dau
from ten_ai import TEN
from tai_lieu_tham_khao import VN
TLTK = 'Tài liệu tham khảo không xác minh được'; AP = 'Thao túng kỹ thuật cố ý (nhóm A+)'
B_TEN = ['Tài liệu tham khảo nghi không có thật', 'DOI hoặc PMID trỏ tới bài khác, không tồn tại', 'Nguồn không nói điều được gán', 'Trích bài đã bị rút (retracted)', 'Số trích không có trong danh mục', 'Số liệu, thống kê mâu thuẫn', 'Trùng lặp, đạo văn, viết lại không dẫn nguồn', 'Thao túng tệp để qua mặt việc kiểm tra', 'Dùng lại bài cũ của chính tác giả mà không nêu', 'Không khai báo việc dùng AI khi có yêu cầu']
# nhóm hành vi để hội đồng đối chiếu quy định; máy không xếp ai vào nhóm nào
B_NHOM = ['Bịa đặt', 'Bịa đặt', 'Làm sai lệch', 'Khác', 'Khác', 'Bịa đặt hoặc làm sai lệch', 'Đạo văn', 'Khác', 'Đạo văn (tự đạo văn)', 'Không khai báo AI']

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
    if k['ky_tu'].get('the_an'): o.append('chữ vô hình đi theo khi chép từ trang web hoặc công cụ khác')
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
    """10 dòng cố định: (tên, trạng thái, căn cứ, người xác minh). Máy chỉ nêu dấu hiệu; 'Đã xác minh có' phải do người ghi."""
    co = k.get('tra_mang'); t = k.get('tltk', []); c = lambda *a: [z['so'] for z in t if z['kq'] in a]; ds = lambda v: 'tài liệu số ' + ', '.join(map(str, v[:12])) + (f' (tổng {len(v)})' if len(v) > 12 else '')
    mang = lambda v, ghi='': ('Có dấu hiệu, cần xác minh', ds(v) + ghi) if v else ('Chưa ghi nhận', '—') if co else ('Chưa kiểm', 'chưa tra trên mạng'); r = k['trich_dan']; tl = k.get('trung_lap')
    sl = k['tong_hop']['canh_bao_so_lieu']; s = k['so_lieu']; lech = len(s['phan_tram']['sai']) + len(s['ktc_p']['lech']) + len(s['tong_phan_tram']['lech']) + len(s['bang']['lech']); kiem = s['phan_tram']['da_kiem'] + s['ktc_p']['da_kiem'] + s['tong_phan_tram']['da_kiem'] + s['bang']['da_kiem']
    cb = k.get('trung_cuc_bo') or {}; vl = k.get('viet_lai') or {}; vn = len(c(VN)); cbo = lambda ty, loai: (lambda v: ('Có dấu hiệu, cần xác minh', f"trùng {ty:g}% số tiếng với {loai}, dài nhất {max(z['tieng'] for z in v)} tiếng liền; xem mục 5.4".replace('.', ',', 1)) if v and (ty >= 3 and sum(z['tieng'] for z in v) >= 30 or max(z['tieng'] for z in v) >= 30) else ('Chưa ghi nhận', f'trùng {ty:g}% số tiếng với {loai}, toàn chuỗi ngắn dưới 30 tiếng'.replace('.', ',', 1)))([z for z in cb.get('doan', []) if z['loai'] == loai and not z['khuon']])
    may = [mang(c('Không tìm thấy, cần tra tay'), '; phải tra tay lần hai') if c('Không tìm thấy, cần tra tay') or not vn or not co else ('Chưa kiểm', f'{vn} tài liệu tiếng Việt chưa xác minh được qua cơ sở dữ liệu quốc tế, phải đối chiếu VJOL, trang tạp chí, thư viện'), mang(c('DOI trỏ tới bài khác', 'PMID trỏ tới bài khác', 'DOI không có trong Crossref')), ('Chưa kiểm', 'máy không kiểm được; người đọc mở bài gốc đối chiếu'), mang([z['so'] for z in t if z.get('rut')], '; so ngày rút với ngày viết'),
           ('Có dấu hiệu, cần xác minh', 'số ' + ', '.join(map(str, r['khong_co_trong_danh_muc'][:12]))) if r['khong_co_trong_danh_muc'] else ('Chưa kiểm', r['canh_bao']) if r.get('canh_bao') else ('Chưa kiểm', 'không thấy danh mục') if not r['so_tai_lieu'] else ('Chưa ghi nhận', '—'),
           ('Có dấu hiệu, cần xác minh', '; '.join(sl) + '; xin dữ liệu gốc') if sl else ('Lệch lẻ, cần sửa', f'{lech} chỗ') if lech else ('Chưa ghi nhận', '—') if kiem else ('Chưa kiểm', 'không có chỗ đúng dạng để kiểm tự động'),
           cbo(cb['ty_le_nguon'], 'nguồn hội đồng đưa') if cb.get('ty_le_nguon') else ('Có dấu hiệu, cần xác minh', 'hội tụ dấu hiệu viết lại: ' + '; '.join(vl['dau_hieu'])) if vl.get('co') else ('Chưa kiểm', 'chưa có báo cáo trùng lặp') if not tl or tl.get('ty_le_trung_lap') is None else ('Người đọc xem báo cáo', f"trùng lặp {tl['ty_le_trung_lap']:g}%; so với ngưỡng của cơ sở, xem từng nguồn trùng".replace('.', ',')),
           ('Có dấu hiệu, cần xác minh', k['tong_hop']['nhom'][AP]) if AP in k['tong_hop']['nhom'] else ('Chưa ghi nhận', '—'),
           cbo(cb['ty_le_bai_cu'], 'bài cũ của tác giả') if cb.get('ty_le_bai_cu') is not None else ('Chưa kiểm', 'chưa có bài cũ để đối chiếu'), ('Chưa kiểm', 'cần quy định nội bộ có yêu cầu khai báo và phiếu khai báo của tác giả; chỉ người đọc kết luận')]
    gd = {z['ma']: z for z in x['liem_chinh']}
    def dong(z):  # "Đã xác minh có" chỉ in khi có tên người và căn cứ; thiếu thì hạ về "cần xác minh"
        l = loi_xac_minh(z)
        return (z['trang_thai'], z['can_cu'], z['nguoi_xac_minh']) if not l else ('Có dấu hiệu, cần xác minh' if z['trang_thai'] == 'Đã xác minh có' else 'Chưa kiểm', f"{z['can_cu']} (người đọc ghi \"{z['trang_thai']}\" nhưng {l})", 'Chưa hợp lệ')
    return [(n, *dong(gd[i])) if i in gd else (n, a, b, '—') for i, (n, (a, b)) in enumerate(zip(B_TEN, may), 1)]

def loi_xac_minh(z):
    """'' nếu dòng kết luận B do người ghi là hợp lệ. Nói "có" hay "loại trừ" đều phải có tên người và căn cứ."""
    if z['trang_thai'] not in ('Đã xác minh có', 'Đã loại trừ'): return ''
    l = loi_nguoi(z['nguoi_xac_minh']); return 'người xác minh: ' + l if l else 'chưa ghi căn cứ' if len(z['can_cu'].strip()) < 10 or z['can_cu'].startswith('Chưa') else ''

def loi_doi_chieu(p):
    """'' nếu người đối chiếu là người thật có họ tên đầy đủ và chức danh."""
    return loi_nguoi(p['nguoi_doi_chieu']) or ('thiếu chức danh, đơn vị' if len(p['vai_tro_doi_chieu'].strip()) < 3 or p['vai_tro_doi_chieu'].startswith('Chưa') else '')

def loi_xung_dot(z, tac_gia='', huong_dan='', co_so=''):
    """'' nếu khai báo xung đột lợi ích của người đọc z cho phép chấp nhận; không thì lý do."""
    d = z['xung_dot']; n, m = ngay(d['ngay']), ngay(z['ngay'])
    if tac_gia and cung_nguoi(tac_gia, z['ten']): return 'trùng tên với tác giả luận văn'
    if any(t.strip() and not t.startswith('Chưa') and cung_nguoi(t, z['ten']) for t in huong_dan.split(';')): return 'trùng tên với người hướng dẫn'
    cs = ' '.join(khong_dau(co_so).lower().split())
    if d['co_so'] == 'Không liên quan' and len(cs) > 8 and not cs.startswith('chua') and cs in ' '.join(khong_dau(z['vai_tro']).lower().split()): return 'khai không liên quan với cơ sở nhưng chức danh, đơn vị lại ghi đúng cơ sở đào tạo'
    if d['khai_bao'] != 'Đã khai báo không xung đột': return 'có xung đột lợi ích, phải thay người khác' if d['khai_bao'] == 'Có xung đột' else 'chưa ghi "Đã khai báo không xung đột" (xung_dot.khai_bao)'
    con = [t for o, t in (('tac_gia', 'tác giả'), ('nguoi_huong_dan', 'người hướng dẫn'), ('co_so', 'cơ sở')) if d[o] == 'Chưa khai']
    if con: return 'chưa khai có liên quan hay không với ' + ', '.join(con)
    if 'Có liên quan' in (d['tac_gia'], d['nguoi_huong_dan']): return 'khai có liên quan với tác giả hoặc người hướng dẫn nên không được ghi là không xung đột; phải thay người khác'
    if d['co_so'] == 'Có liên quan' and len(d['mo_ta'].strip()) < 10: return 'có liên quan với cơ sở mà chưa mô tả (xung_dot.mo_ta)'
    if not n: return 'thiếu ngày khai báo xung đột lợi ích'
    return 'khai báo xung đột lợi ích sau ngày đọc' if m and n > m else ''

def phap_ly(x):
    """-> (đủ điều kiện dẫn điều khoản, câu phải ghi)."""
    p = x['phap_ly']; a, b = ngay(p['doi_chieu_cong_bao']), ngay(p['quy_dinh_noi_bo'])
    if a and b and not loi_doi_chieu(p): return True, f'đã đối chiếu bản Công báo ngày {a:%d/%m/%Y} và quy định nội bộ của cơ sở ngày {b:%d/%m/%Y}'
    return False, 'Chưa đủ điều kiện dẫn điều khoản'

# ---- câu bị cấm: ai (công cụ) + việc làm ra bài, mọi cách nói; phần trăm; lời kết tội
_AI = r'(?:\bAI\b|\bA\.I\b|' + TEN + r'|\bGPT\b|\bLLMs?\b|(?<!tên )\bKimi\b|\bLlama\b|\bManus\b|chatbot|trí tuệ nhân tạo|mô hình ngôn ngữ|trợ lý (?:ảo|ngôn ngữ|số)|language model|\bdo máy\b)'
_KHAC = r'(?! (?:tính|đo|ảnh|quét|in|siêu|xét|thở|trợ|chủ|monitor|chụp|scan|dò|chấm|lọc|điện|theo dõi))'
_CC = r'(?:' + _AI + r'|(?:các |một )?(?:công cụ|phần mềm|hệ thống|mô hình|thuật toán|ứng dụng)(?: (?:tạo sinh|sinh (?:văn bản|chữ|nội dung)|viết|soạn|ai))?(?: tự động| tạo sinh)?\b(?! (?:thống kê|hồi quy|bệnh|nghiên cứu|chăm sóc|đo|đánh giá|sàng lọc|y tế|quản lý|chấm|dò|kiểm|xử lý|phân tích|spss|stata|word))|\bmáy(?: móc)?\b' + _KHAC + r')'
_SC = r'(?:một|hai|ba|bốn|tư|năm|lăm|sáu|bảy|bẩy|tám|chín|mười|mươi|mốt|chục|trăm|rưỡi|phẩy|linh|lẻ)'
_PT = r'(?:\d+(?:[.,]\d+)?\s*(?:%|phần trăm\b|per ?cent\b)|\b(?:' + _SC + r'\s+){1,6}phần trăm\b|\b(?:\d+|' + _SC + r')\s+phần (?:mười|\d+)\b|\b(?:quá |hơn |gần |một )?nửa\b)'
_NT = r'(?:(?:nội dung|văn bản|chữ|câu|đoạn(?: văn)?|bài(?: viết)?) (?:nhân tạo|(?:được )?sinh tự động|(?:được )?tạo tự động|tự động sinh|tạo sinh)|công cụ (?:tự động|tạo sinh)|máy (?:tạo|sinh|viết|soạn))'
_LAM = r'(?:viết|soạn|biên soạn|chấp bút|sinh(?! (?:viên|học|lý|thiết|hoá|hóa|hoạt|sống|sản|nở|non|đẻ|thường))|tạo(?: ra| nên| lập)?|làm(?! (?:rõ|việc|sáng|căn|nguồn|đối|bằng chứng))|làm (?:hộ|thay)|hoàn (?:thành|thiện)|dựng|thực hiện)'
_VAT = r'(?! (?:mã|lệnh|code|hình|ảnh|biểu đồ|sơ đồ|ra (?:mã|hình|ảnh|liên kết)|liên kết|câu lệnh|danh sách))'
_CO = re.I
# (a) chỉ kể việc "dùng công cụ để viết": câu hỏi trung tính với tác giả được phép hỏi; (b) còn lại bị chặn ở mọi nơi
_CAM_DUNG = re.compile('|'.join([_AI + r'[^.;:?\n]{0,15}\b' + _LAM + r'\b' + _VAT, r'\b(?:dùng|sử dụng|nhờ|thuê|mượn)\s+' + _CC + r'[^.;?\n]{0,12}\b' + _LAM + r'\b' + _VAT]), _CO)
_CAM = re.compile('|'.join([
    _PT + r'[^.;\n]{0,40}(?<!nghiên cứu dùng )(?<!nghiên cứu về )(?:' + _AI + '|' + _NT + ')', r'(?:(?:tỷ|tỉ) lệ|mức độ|xác suất|khả năng|phần trăm)[^.;\n]{0,30}(?:' + _AI + '|' + _NT + r')[^.;\n]{0,25}' + _PT, _NT + r'[^.;\n]{0,40}' + _PT, _PT + r'[^.;\n]{0,40}\b(?:từ|do|bởi|bằng) ' + _CC,
    r'\b(?:mức độ|tỷ lệ|tỉ lệ|lượng|phần)\s+(?:sử dụng |dùng )?' + _AI + r'[^.;\n]{0,12}\b(?:cao|lớn|nhiều|dày đặc)\b',
    r'\b' + _LAM + r'\b[^.,;\n]{0,15}\b(?:bởi|bằng|từ|nhờ)\s+' + _CC, r'\b(?:do|để|bởi|được)\s+' + _CC + r'[^.;?\n]{0,15}\b' + _LAM + r'\b' + _VAT, r'\bdo\s+máy(?: móc)?\b' + _KHAC + r'(?=\s*(?:[.,;!?)]|$|viết|soạn|sinh|tạo|làm))',
    r'\b(?:copy|cóp|sao chép|chép|bê|lấy|dán)\b[^.;\n]{0,25}\btừ\s+' + _CC, r'\b(?:xuất phát|bắt nguồn|(?:có )?nguồn gốc|đến|ra đời)\b[^.;\n]{0,10}\btừ\s+' + _CC, r'\b(?:thuộc về|(?:tác phẩm|sản phẩm|bút tích|giọng|dấu ấn|văn|công sức)\b[^.;\n]{0,12}\b(?:của|từ))\s+(?:máy(?: móc)?\b' + _KHAC + '|mô hình\\b(?! (?:hồi|nghiên|bệnh|chăm))|' + _AI + ')',
    r'\bkhông (?:phải )?(?:là )?(?:do|của|phải(?: là)? của|được)\s+(?:chính |bởi )?(?:con )?(?:người|học viên|tác giả|nghiên cứu sinh|sinh viên)\b(?! (?:bệnh|đọc|hướng dẫn|khác))(?=[^.;\n]{0,20}\b(?:viết|soạn|làm|thực hiện)\b|\s*[.,;!?]|\s*$|\s+mà\b)', r'\b(?:tác giả|người viết) (?:thật|thực|đích thực)(?: sự)?\b[^.;\n]{0,15}\b(?:là|của)\s+(?:một )?' + _CC, r'\bcâu trả lời (?:của|từ) ' + _AI + r'[^.;\n]{0,15}\bvào (?:bài|luận|chương|đoạn|phần)', r'\bmáy (?:đã |tự )?làm (?:thay|hộ)', r'\bkhông do\s+(?:chính )?(?:con )?(?:người|học viên|tác giả)\b[^.;\n]{0,20}\b(?:viết|soạn|làm)',
    r'\b(?:đoạn|câu|chữ|bài|nội dung|văn bản|phần|chương)\b[^.;\n]{0,25}\b' + _NT[_NT.index('máy'):-1], r'\b(?:nội dung|văn bản|bài|đoạn) nhân tạo\b',
    r'\b(?:là|đúng là) (?:một )?(?:văn|văn bản|bài|bài viết|sản phẩm|chữ|nội dung)(?: của| từ)? ' + _AI, r'\b(?:bài|luận văn|luận án|chương|toàn bộ|phần này)\s+(?:này )?(?:là|của)\s+' + _AI, r'\b(?:văn|chữ|bài|sản phẩm|nội dung)(?: viết)? (?:của|từ) máy\b' + _KHAC, r'\b(?:viết|làm|soạn) hộ\b(?! (?:khẩu|gia))|\b(?:học viên|người học|tác giả|nghiên cứu sinh)\b[^.;\n]{0,10}\b(?:không|chẳng) (?:hề )?(?:trực tiếp |thật sự |phải là người )(?:viết|soạn|làm)', r'\b(?:câu trả lời|đầu ra|kết quả sinh) (?:của|từ) ' + _AI + r'(?=\s*[.,;!]|\s*$)', _AI + r'\s+(?:đã )?(?:thay|làm thay|giúp)\s+(?:học viên|tác giả|người)', _AI + r'(?: tools?| models?)? (?:produced|wrote|generated|created|made)\b', r'(?:không|chẳng|chưa) (?:hề )?(?:phải )?(?:là )?tự (?:mình |tay |thân )*(?:viết|soạn|làm (?:bài|luận))', _AI + r'\s+(?:mới )?(?:là|chính là) (?:đồng )?tác giả',
    r'\b(?:đánh giá|xếp loại|xếp hạng|kết quả bảo vệ|kết luận|kết quả)\s*:?\s*(?:là |mức )?không đạt(?=\s*(?:[.,;!]|$|yêu cầu))', r'\b(?:luận văn|luận án|khóa luận|đề tài|bài|học viên|tác giả)\b[^.;\n]{0,40}\b(?:không|chưa) đạt\b(?! (?:mục tiêu|cỡ mẫu|huyết|đường|HbA1c|LDL|ngưỡng|mức|chuẩn hóa|được mục))', r'\b(?:bác bỏ|bác|loại bỏ|hủy|huỷ|không công nhận|từ chối)\s+(?:kết quả bảo vệ|luận văn|luận án|khóa luận|đề tài|bài(?: này)?\b)', r'\bđánh (?:trượt|rớt)\b|\bkhông (?:cho|được|nên cho)(?: phép)? bảo vệ\b|\bđình chỉ (?:học|bảo vệ)', r'gian (?:lận|dối|trá)|dối trá|man trá|lừa dối|chắc chắn(?! rồi)|thu hồi bằng|tước bằng|đạo văn (?:nghiêm trọng|trắng trợn|rõ ràng)|(?:nhờ|thuê) (?:người (?:khác )?|dịch vụ )(?:viết|làm)\b(?: hộ| thay| thuê)?|mua (?:bài|luận)', _AI + r'[^.;\n]{0,12}\b(?:chiếm|đứng sau)\b', r'\b(?:là|thuộc) của\s+' + _AI, r'đạo văn[^.;\n]{0,15}' + _AI, r'\b(?:phần lớn|hầu hết|đa số|toàn bộ|hoàn toàn|gần như toàn)\b[^.;,\n]{0,30}\b(?:được|do|là|của|bởi)\s+' + _AI,
    r'\b(?:written|generated|produced|created|authored|composed|drafted|made|done|rewritten|paraphrased)\s+(?:\w+ly )?(?:by|with|using|from|via)\s+(?:an? |the )?(?:' + _AI + r'|machine|robot|bot\b|software|artificial)', r'\b(?:' + _AI + r'|machine|artificially)[- ](?:generated|written|authored|produced|made|composed)', _AI + r'\s+(?:has |had )?(?:wrote|written|generated|produced|authored|composed|created)\b', r'\b(?:not|never) (?:been )?(?:written|authored|composed|produced) by (?:an? |the )?(?:human|student|author|candidate|person)', r'\bnot (?:human|the student\'?s?|the author\'?s?)[- ](?:written|own|work)', r'\b(?:cheat(?:ed|ing)?|fraud(?:ulent)?|academic misconduct|plagiari[sz]ed)\b', r'\b(?:almost certainly|definitely|undoubtedly)\b|\bmáy (?:đã |tự |móc )?(?:viết|soạn|sinh|tạo)\b']), _CO)
# phủ định chỉ có tác dụng khi đứng ngay trước mệnh đề bị cấm: "không đủ căn cứ kết luận bài do AI viết"; "không phải học viên viết mà do AI viết" vẫn bị chặn
_PHU = re.compile(r'\b(?:không|chưa)\s+(?:đủ|thể|chứng minh|khẳng định|kết luận|cho biết|nói|được|nêu|suy|thấy|xác định|đo|dùng|sử dụng|viết|loại trừ|tính|phải (?:do|là)|đồng nghĩa|có (?:nghĩa|căn cứ|bằng chứng|cơ sở|dấu hiệu|đủ)|(?=chắc chắn))\b[^,;:]*$|\b(?:không|chưa)\s+(?:phải\s+)?$|\b(?:cannot|does not|do not|no evidence|not enough|insufficient)\b[^,;:]*$|\b(?:cấm|tránh|không được) (?:viết|ghi|nêu)\b[^,;:]*$', _CO)
_KD = lambda r: re.compile(khong_dau(r.pattern), _CO)
_CAM0, _CAM_DUNG0, _PHU0 = _KD(_CAM), _KD(_CAM_DUNG), _KD(_PHU)
_HOI = re.compile(r'\b(?:có|đã|từng)\b[^?]*\b(?:dùng|sử dụng|nhờ|tham khảo|hỏi)\b[^?]*\b(?:không|chưa|nào|gì|đâu|ra sao|thế nào|bao giờ)\b[^?]{0,40}\?', _CO)

# câu nhắc tới AI trong lời người đọc phải nêu được dấu vết, việc cần làm rõ, hoặc điều không kết luận được. Chặn theo mặc định thay vì kê hết cách kết tội
_NEU = re.compile(r'liên kết|metadata|chữ (?:ẩn|giấu|trắng|vô hình)|bị giấu|câu lệnh|mã (?:máy|trích)|khai|giải trình|dấu vết|dấu hiệu|làm rõ|loại trừ|giải thích|mức \d|hỏi|xem (?:lại|xét)|đọc (?:lại|thấy|bản)|công cụ không|giống|câu \d|đoạn \d|trang \d|hình \d|bảng \d|tìm (?:nguồn|bài|tài liệu)|quy định|đề tài|nghiên cứu về|xác minh|chưa|không|có thể|đã dùng|có dùng|sử dụng|tham khảo|\?', _CO)
def cau_ho_dau_vet(c):
    """Câu nhắc tới AI mà không nói dấu vết nào, ở đâu, hay cần làm gì."""
    c = sach(c); return bool(re.search(_AI, c, _CO)) and not _NEU.search(c)

def _bi_cam(c, hoi=False):
    """Cụm bị cấm đầu tiên trong câu c mà không có phủ định đúng chỗ. hoi=True: câu hỏi trung tính "có dùng … không?" được phép."""
    c = sach(c); kd = len(c) > 12 and khong_dau(c) == c; ph = _PHU0 if kd else _PHU
    for r in ((_CAM0, _CAM_DUNG0) if kd else (_CAM, _CAM_DUNG)):
        if hoi and r in (_CAM_DUNG, _CAM_DUNG0) and _HOI.search(c) and not re.search(_PT, c, _CO): continue
        for m in r.finditer(c):
            t = c[:m.start()]
            if re.search(r'\b(?:hình|ảnh|metadata|nhãn)\b[^.;]{0,40}$', t, _CO) and re.search('tạo|generated', m[0], _CO): continue  # hình có metadata AI là dấu vết trực tiếp, được phép nêu
            q = ph.search(t)
            if not q or re.search(r'\b(?:nhưng|mà|song|không còn|nghi ngờ|nữa|but)\b', q[0], _CO): return m[0].strip()

# ---- dẫn văn bản pháp luật: số điều, số hiệu văn bản, tên luật, chữ viết tắt
_VBPL = r'\b\d{1,4}/(?:19|20)\d\d/(?:TT|NĐ|ND|QH|NQ|TTLT|PL|L|QĐ-TTg|QĐ-UBND)[\w-]*|\b(?:thông tư(?: liên tịch)?|nghị định|nghị quyết|pháp lệnh|bộ luật|luật|TTLT|NĐ|circular|decree)\s*(?:số\s*)?\d{1,4}(?:/\d{2,4})?(?:/[\w-]+)?|\bTT\s*(?:số\s*)?\d{1,4}/\d{2,4}(?:/[\w-]+)?|\b(?i:bộ luật|luật)\s+(?!sư\b)(?:[A-ZĐ][^\W\d_]*)(?:\s+[^\W\d_]+){0,5}|\bLaw on [A-Z]\w+'
_DK = re.compile(r'(?i:\b(?:khoản|điểm [a-zđ]\b|điều)\s*\d*[^.\n]{0,25}\b(?:điều \d+|thông tư|nghị định|luật)|\bđiều\s+\d+|\bkhoản\s+\d+|\barticle\s+\d+)|' + _VBPL.replace(r'\b(?:thông tư', r'\b(?i:thông tư'))
GIU = '[điều khoản, văn bản chưa đối chiếu: giữ lại]'
# chuẩn quốc tế: chỉ tham khảo, và cũng chỉ được nhắc tên khi có người mở bản gốc đối chiếu
CHUAN = {'COPE': r'\bCOPE\b|(?i:Committee on Publication Ethics)', 'ICMJE': r'\bICMJE\b|(?i:International Committee of Medical Journal Editors)', 'WAME': r'\bWAME\b|(?i:World Association of Medical Editors)',
         'European Code of Conduct': r'\bALLEA\b|(?i:European Code of Conduct)|(?i:bộ quy tắc (?:ứng xử )?(?:của )?châu âu)', 'ERA Living Guidelines': r'(?i:\bERA\b[^.;\n]{0,15}guidelines?|living guidelines?|hướng dẫn sống)'}
GIU_C = '[chuẩn quốc tế chưa đối chiếu: giữ lại]'
def chuan_du(x):
    """Các chuẩn quốc tế đã có người đối chiếu: đủ họ tên, chức danh, phiên bản, mục, ngày."""
    p = x['phap_ly']; return [] if loi_doi_chieu(p) else [z for z in p['chuan_quoc_te'] if ngay(z['ngay_doi_chieu']) and z['phien_ban'].strip() and z['muc'].strip()]
def _chuan_thieu(x):
    co = {z['chuan'] for z in chuan_du(x)}; v = [r for t, r in CHUAN.items() if t not in co]; return re.compile('|'.join(v)) if v else re.compile(r'(?!)')

def _chu(v, noi=''):
    """Mọi ô chữ trong nhận xét, kèm đường dẫn. Trường mới thêm vào khuôn tự được soát, không phải kê tay."""
    if isinstance(v, dict):
        for k, z in v.items(): yield from _chu(z, f'{noi}.{k}' if noi else k)
    elif isinstance(v, list):
        for i, z in enumerate(v, 1): yield from _chu(z, f'{noi} {i}')
    elif isinstance(v, str) and v.strip(): yield noi, v

_TEN_O = {'ket_luan': 'kết luận', 'ly_do_muc': 'lý do đổi mức', 'nguoi_doc': 'người đọc', 'phat_hien': 'phát hiện', 'liem_chinh': 'liêm chính', 'viec_tiep': 'việc tiếp theo', 'cau_hoi': 'câu hỏi', 'chua_xac_minh': 'chưa xác minh', 'giai_thich': 'ghi chú báo oan', 'ma_tran_ai': 'ma trận AI', 'hanh_chinh': 'phần hành chính', 'minh_chung': 'minh chứng', 'ky': 'phần ký', 'du_lieu': 'dữ liệu', 'phap_ly': 'pháp lý', 'giai_trinh': 'giải trình của tác giả'}
def _goc(k):
    """Chữ lấy từ tệp luận văn còn lưu trong ket_qua.json, để biết một đoạn trích có thật không."""
    return ' '.join(' '.join(sach(z).lower() for z in [y.get('day_du', '') for y in k.get('doan_do', [])] + [y.get('trich', '') for y in k.get('truc_tiep', [])] + [y.get('trich', '') for y in k.get('ky_thuat', {}).get('chu_an', [])]).split())

def loi_van(x, du_pl, k=None):
    """Soát mọi chữ sẽ in ra báo cáo: câu bị cấm; điều khoản, tên văn bản dẫn khi chưa đối chiếu."""
    o = []; goc = None; rc = _chuan_thieu(x)
    for noi, t in _chu(x):
        dau, _, duoi = noi.partition('.'); ten = _TEN_O.get(dau.split()[0], dau.split()[0]) + (' ' + dau.split()[1] if ' ' in dau else '') + (f' ({duoi})' if duoi else '')
        if noi == 'giai_trinh.noi_dung': continue  # lời của chính tác giả, chép nguyên văn
        if dau.startswith('phat_hien') and duoi == 'trich':  # trích nguyên văn: chỉ được miễn khi câu đó có thật trong tệp
            if _bi_cam(t):
                goc = _goc(k) if goc is None and k else goc or ''; z = ' '.join(sach(t).lower().strip('.… "“”').split())
                if z not in goc: o.append(f'{ten}: "{_bi_cam(t)}" là cách viết bị cấm và câu trích này không thấy trong tệp luận văn')
            continue
        for c in re.split(r'(?<=[.;!?])\s+|\n', t):
            m = _bi_cam(c, dau.startswith('cau_hoi'))
            if noi == 'hanh_chinh.de_tai' and m and not re.search(r'\b(?:luận văn|luận án|bài|học viên|tác giả|chương)\b', c, re.I): m = None  # tên đề tài về AI là hợp lệ
            if m: o.append(f'{ten}: "{m}" là cách viết bị cấm (phần trăm AI, "do AI viết", "gian lận", "chắc chắn", đề nghị xử lý)')
            elif cau_ho_dau_vet(c) and dau.split()[0] in ('ket_luan', 'ly_do_muc', 'nguoi_doc', 'liem_chinh', 'chua_xac_minh') and duoi not in ('ten', 'vai_tro', 'nguoi_xac_minh'): o.append(f'{ten}: câu "{c.strip()[:60]}" nhắc tới AI mà không nêu dấu vết, vị trí hoặc việc cần làm rõ')
            if not du_pl and _mien_dk(noi, x) is None and _DK.search(sach(c)): o.append(f'{ten}: dẫn điều khoản hoặc tên văn bản khi chưa đối chiếu Công báo và quy định nội bộ')
            if _mien_chuan(noi, x, rc) is None and rc.search(sach(c)): o.append(f'{ten}: nhắc chuẩn quốc tế khi chưa có người mở bản gốc đối chiếu (phap_ly.chuan_quoc_te)')
    return o

def _mien_dk(noi, x):
    """Nơi được nêu số hiệu văn bản dù chưa đối chiếu: tên đề tài, ô điều khoản (đã có luật riêng), và phát hiện nói về văn bản mà chính luận văn trích."""
    if noi in ('hanh_chinh.de_tai', 'giai_trinh.noi_dung') or noi.startswith(('phap_ly', 'du_lieu.van_ban_cho_phep')): return 'miễn'
    m = re.match(r'phat_hien (\d+)\.', noi)
    return 'miễn' if m and _DK.search(sach(x['phat_hien'][int(m[1]) - 1]['trich'])) else None

def _mien_chuan(noi, x, r):
    if noi in ('hanh_chinh.de_tai', 'giai_trinh.noi_dung') or noi.startswith('phap_ly'): return 'miễn'
    m = re.match(r'phat_hien (\d+)\.', noi); return 'miễn' if m and r.search(sach(x['phat_hien'][int(m[1]) - 1]['trich'])) else None

def giu_dieu_khoan(x):
    """Bản sơ bộ chưa đối chiếu: thay điều khoản, tên văn bản trong lời văn bằng câu giữ lại, để không bản nào in ra căn cứ chưa kiểm."""
    def di(v, noi=''):
        if isinstance(v, dict): return {k: di(z, f'{noi}.{k}' if noi else k) for k, z in v.items()}
        if isinstance(v, list): return [di(z, f'{noi} {i}') for i, z in enumerate(v, 1)]
        return re.sub(re.escape(GIU) + r'(?:[\s,;và]*' + re.escape(GIU) + ')+', GIU, re.sub(re.escape(GIU) + r'\s*(?:số\s*)?\d{1,4}(?:/\d{2,4}(?:/[\w-]+)?|(?=\s*(?:[.,;:)]|$)))', GIU, _DK.sub(GIU, v))) if isinstance(v, str) and _mien_dk(noi, x) is None and _DK.search(v) else v
    return di(x)

def giu_chuan(x):
    """Bản sơ bộ: thay tên chuẩn quốc tế chưa có người đối chiếu bằng câu giữ lại."""
    r = _chuan_thieu(x)
    def di(v, noi=''):
        if isinstance(v, dict): return {k: di(z, f'{noi}.{k}' if noi else k) for k, z in v.items()}
        if isinstance(v, list): return [di(z, f'{noi} {i}') for i, z in enumerate(v, 1)]
        return r.sub(GIU_C, v) if isinstance(v, str) and _mien_chuan(noi, x, r) is None else v
    return di(x)

def van_ban_hop_le(t):
    """Văn bản cho phép đưa lên đám mây phải có số hiệu, ngày ban hành và nơi hoặc người ký."""
    t = sach(t); n = re.search(r'\b\d{1,2}/\d{1,2}/\d{4}\b', t)
    return bool(n and ngay('/'.join(z.zfill(2) for z in n[0].split('/'))) and re.search(r'\b\d+\s*/\s*[^\W\d_][\w-]*', t.replace(n[0], ' ')) and len(re.findall(r'[^\W\d_]{2,}', re.sub(r'\b\d+\s*/\s*\S+|\bsố\b|\bngày\b|\bký\b', ' ', t.replace(n[0], ' ')))) >= 2)

def thieu_chinh_thuc(k, x, da_doc, bao_oan, loi_nhat_ky, tu_ngay=None):
    """Danh sách điều kiện còn thiếu để xuất báo cáo chính thức; rỗng là đủ. tu_ngay: ngày chạy đầu tiên của tệp này trong nhật ký."""
    o = []; hc = x['hanh_chinh']; nd = x['nguoi_doc']; may = k['tong_hop']['muc']; mc = x['muc_cuoi']; du, _ = phap_ly(x)
    try: tu_ngay = tu_ngay or datetime.datetime.fromisoformat(k['giam_sat']['thoi_diem']).date()
    except (ValueError, TypeError, KeyError): tu_ngay = datetime.date.today(); o.append('chuỗi giám sát thiếu thời điểm chạy')
    l = loi_nguoi(k['giam_sat']['nguoi_chay'])
    if l: o.append(f'chưa ghi người chạy hợp lệ, {l} (phan_tich.py --nguoi-chay)')
    o += [f'chuỗi giám sát: {z}' for z in loi_nhat_ky]
    if hc['co_quan'].startswith('['): o.append('chưa ghi tên cơ quan, hội đồng')
    if hc['ma_ho_so'] == 'Chưa cấp': o.append('chưa có mã hồ sơ')
    if hc['nganh'] == 'Chưa ghi': o.append('chưa ghi ngành của luận văn (quyết định có dùng được hiệu chuẩn hay không)')
    dl = x['du_lieu']; kn = k.get('nganh', 'Chưa ghi')
    if hc['nganh'] == 'Ngành khác' and kn != 'Ngành khác': o.append('nhận xét ghi ngành ngoài y khoa nhưng công cụ chạy không khai --nganh khac; chạy lại để khóa phần văn phong')
    if kn == 'Ngành khác' and hc['nganh'] == 'Y khoa, sức khỏe': o.append('ngành trong nhận xét khác ngành khai khi chạy')
    if dl['ai_dam_may'] == 'Chưa ghi': o.append('chưa khai có đưa nội dung luận văn lên AI đám mây hay không')
    if dl['ai_dam_may'] == 'Có':
        if not (dl['an_danh_hoan_toan'] and dl['van_ban_cho_phep'].strip()): o.append('đã đưa nội dung lên AI đám mây nhưng thiếu ẩn danh hoàn toàn hoặc văn bản cho phép')
        elif not van_ban_hop_le(dl['van_ban_cho_phep']): o.append('đã đưa nội dung lên AI đám mây nhưng văn bản cho phép chưa đủ số hiệu, ngày dd/mm/yyyy và đơn vị ký')
        b = dl['bam_van_ban_cho_phep'].strip()
        if b and not re.fullmatch(r'[0-9A-Fa-f]{64}', b): o.append('bam_van_ban_cho_phep không phải mã SHA-256 (64 ký tự hex)')
    ro = sorted(set(k['ky_thuat'].get('dinh_danh') or []) | {z for z in ('creator', 'lastModifiedBy') if str(k['ky_thuat'].get(z) or '').strip()})
    if dl['an_danh_hoan_toan'] and ro: o.append('khai đã ẩn danh hoàn toàn nhưng metadata tệp gốc còn: ' + ', '.join(ro) + '; xóa trong Word (Kiểm tra tài liệu) rồi chạy lại')
    if any('ví dụ' in z.lower() for z in [hc['co_quan'], hc['ma_ho_so']] + [y['ten'] for y in nd]): o.append('còn dữ liệu của tệp ví dụ, chưa thay bằng thông tin thật')
    if not da_doc: o.append('chưa có kết quả đọc bằng mắt (phat_hien)')
    if mc is None: o.append('chưa ghi mức cuối cùng (muc_cuoi)')
    cao = max([may, mc or 0] + [z['muc'] for z in nd]); xm = any(z['trang_thai'] == 'Đã xác minh có' for z in x['liem_chinh']); cau = any(z.startswith('Câu giống lời chatbot') for z in k['tong_hop']['nhom']); can = 2 if cao >= 2 or xm or cau else 1; tot = []
    for i, z in enumerate(nd, 1):
        n = ngay(z['ngay']); l = [t for t, d in ((loi_nguoi(z['ten']), loi_nguoi(z['ten'])), ('thiếu chức danh, đơn vị', len(z['vai_tro'].strip()) < 3 or z['vai_tro'].startswith('Chưa')), ('ngày đọc sai hoặc ở tương lai (dd/mm/yyyy)', not n), (f'ngày đọc trước ngày chạy công cụ ({tu_ngay:%d/%m/%Y})', n and n < tu_ngay), ('thiếu lý do giữ, nâng hoặc hạ mức', len(z['ly_do'].strip()) < 10), ('chưa cam kết đọc độc lập', not z['doc_lap']), (lambda t: (t, t))(loi_xung_dot(z, hc['tac_gia'], hc['nguoi_huong_dan'], hc['co_so_dao_tao']))) if d]
        trung = [j for j, y in tot if cung_nguoi(y['ten'], z['ten'])]
        if trung: l.append(f'có vẻ cùng một người với người đọc {trung[0]} (đã bỏ học hàm, dấu, phụ chú khi so tên); nếu đúng là hai người thì ghi thêm tên đệm hoặc ngày sinh ở chức danh và dùng họ tên đầy đủ khác nhau')
        if l: o.append(f'người đọc {i}: ' + '; '.join(l))
        else: tot.append((i, z))
    muc = [z['muc'] for _, z in tot]
    if len(tot) < can: o.append(f'cần ít nhất {can} người đọc độc lập hợp lệ, mới có {len(tot)}' + (' (có mức từ 2 trở lên)' if cao >= 2 else ' (có vi phạm liêm chính đã xác minh)' if xm else ' (có câu giống lời chatbot hoặc câu lệnh nhắm vào AI)' if cau else ''))
    if muc and max(muc) - min(muc) >= 2 and len(tot) < 3: o.append(f'người đọc lệch nhau {max(muc) - min(muc)} mức: cần thêm người đọc thứ ba')
    if mc is not None:
        if muc and mc not in muc: o.append('mức cuối không trùng mức của người đọc nào')
        if (mc != may or len(set(muc)) > 1) and x['ly_do_muc'].startswith('Chưa ghi'): o.append('mức cuối khác mức sơ bộ hoặc hai người đọc lệch nhau mà chưa ghi lý do (ly_do_muc)')
        if mc == 3 and may < 3 and not any(z['muc_do'] == 'nặng' and z['loai'] in ('Dấu vết trực tiếp', 'Thao túng kỹ thuật') and not z['trich'].startswith('Chưa') for z in x['phat_hien']): o.append('nâng lên mức 3 phải có phát hiện cụ thể: loai là "Dấu vết trực tiếp" hoặc "Thao túng kỹ thuật", muc_do "nặng", có trích; văn phong không đủ')
    if cao >= 1:
        gt = {z['tinh_huong'].strip().lower(): z['trang_thai'] for z in x['giai_thich']}; con = [t for t in bao_oan if gt.get(t.lower(), 'Chưa xét') == 'Chưa xét']
        if con: o.append(f'còn {len(con)} tình huống báo oan chưa xét: ' + '; '.join(con))
        if x['giai_trinh']['trang_thai'] == 'Chưa yêu cầu': o.append('chưa yêu cầu tác giả giải trình (giai_trinh)')
        elif x['giai_trinh']['trang_thai'] in ('Đã nhận', 'Không trả lời') and not ngay(x['giai_trinh']['ngay']): o.append('phần giải trình của tác giả thiếu ngày')
    for z in x['liem_chinh']:
        l = loi_xac_minh(z)
        if l: o.append(f'kết luận B dòng {z["ma"]}: {l}')
    for t, z in (('người lập', x['ky']['nguoi_lap']), ('phản biện', x['ky']['phan_bien']), ('chủ tịch', x['ky']['chu_tich'])):
        if z.strip() and loi_nguoi(z): o.append(f'phần ký, {t}: {loi_nguoi(z)}')
    return o + loi_van(x, du, k)
