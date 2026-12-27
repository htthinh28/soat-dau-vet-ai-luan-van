#!/usr/bin/env python3
"""Lập báo cáo Word theo MỘT mẫu duy nhất (references/mau-bao-cao-chuan.md): 10 mục và 1 phụ lục, không ẩn mục nào.
  python3 lap_bao_cao.py ket_qua.json [nhan_xet.json] -o Bao_cao.docx [--chinh-thuc]
Mặc định ra BẢN SƠ BỘ. --chinh-thuc chỉ xuất khi đủ điều kiện (kiem_soat.py): người đọc độc lập, chuỗi giám sát, dữ liệu, căn cứ pháp lý.
nhan_xet.json theo assets/nhan_xet.schema.json; thiếu trường thì điền mặc định."""
import pathlib, json, os, sys, argparse, datetime, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nhan_xet as N, giam_sat as GS, kiem_soat as KS, tai_lieu_tham_khao as TV
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as CAN
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY, NEN = '1B365D', 'E8EEF5'; KHONG = 'Không ghi nhận'; KAD = 'Không áp dụng'
TIEU_DE = 'BÁO CÁO THẨM ĐỊNH DẤU VẾT AI VÀ LIÊM CHÍNH HỌC THUẬT LUẬN VĂN'
MUC = ['1. Kết luận sàng lọc và ma trận đối chiếu quy định', '2. Dấu vết trực tiếp, thao túng kỹ thuật và ký tự trong tệp', '3. Phân tích văn phong và đối chiếu bài cũ', '4. So sánh tính đồng nhất giữa các chương',
       '5. Kiểm định tài liệu tham khảo, trích dẫn và đối chiếu trùng lặp', '6. Kiểm định tính nhất quán số liệu và thống kê', '7. Kết quả đọc thẩm định bằng mắt (chuyên gia)', '8. Các cách giải thích khác và yếu tố gây báo oan đã xét',
       '9. Câu hỏi vấn đáp làm rõ với tác giả và yêu cầu minh chứng', '10. Hạng mục chưa xác minh, giới hạn báo cáo và kiến nghị tiếp theo', 'Phụ lục. Danh sách đầy đủ các phát hiện bị rút gọn']
TEN_MUC = ['không thấy dấu hiệu vượt nền (không loại trừ việc có dùng AI)', 'có một nhóm dấu hiệu, cần đọc lại các đoạn được chỉ ra', 'từ hai nhóm dấu hiệu độc lập, cần làm rõ với tác giả', 'có dấu vết trực tiếp hoặc thao túng kỹ thuật ở những chỗ được chỉ ra, cần giải trình; không cho biết ai viết các phần khác']
BAO_OAN = ['Đoạn dịch từ hướng dẫn, sách', 'Định nghĩa, cơ chế bệnh sinh viết theo câu chuẩn', 'Khuôn mẫu của trường (mở đầu, kết luận)', 'Người hướng dẫn hoặc biên tập viên sửa câu chữ', 'Tác giả quen viết khuôn mẫu, nhịp đều ở mọi chương', 'Công cụ sửa chính tả hoặc dịch máy',
           'Lỗi PDF, OCR, phông chữ', 'Từ chuyên ngành trùng giọng AI (y tế công cộng, điều dưỡng)', 'Luận văn nghiên cứu về AI, trích chuỗi máy hợp lệ', 'Chữ ẩn hoặc chữ trắng do mẫu Word, kiểu bảng', 'Tài liệu tiếng Việt, sách không có trong Crossref, PubMed']
MINH_CHUNG = ['Các bản nháp có ngày, lịch sử phiên bản', 'Tệp số liệu gốc và cú pháp phân tích (SPSS, R, Stata)', 'Thư viện EndNote hoặc Zotero, toàn văn các bài đã trích', 'Phiếu thu thập, sổ thu thập số liệu', 'Nhật ký câu lệnh (prompt) và lịch sử trao đổi với công cụ AI', 'Phiếu khai báo sử dụng AI']
CAN_CU_CI = [['Dữ liệu hiệu chuẩn', 'Chủ yếu luận văn, luận án y khoa trước 2023: 25 quyển để chỉnh (dùng được 22, 3 quyển hỏng lớp chữ), 16 quyển để thử, từ 6 cơ sở; thêm Tạp chí Y học Việt Nam 2017 đến 10/2022 (hai tập, xem hieu-chuan-va-bang-chung.md). Chưa có luận văn của cơ sở đang dùng, trừ khi đã tự hiệu chuẩn lại'],
             ['Kiểm trên nguồn mới, chưa từng dùng để chỉnh (26/12/2026)', '34 luận văn, khóa luận dược trước ChatGPT của một trường không có trong mẫu: 0/34 bị xếp từ mức 1 (khoảng tin cậy 95%: 0 đến 10,3%); 5/2.860 đoạn vượt ngưỡng vừa (0,17%). 262 bài Tạp chí Y Dược học Cần Thơ 2020 đến 2022: 0/262; 7/3.502 đoạn (0,20%)'],
             ['Giới hạn của mẫu', '20/41 quyển của mẫu gốc từ một cơ sở. Miền Nam mới có bài tạp chí, chưa có luận văn đủ quyển trước ChatGPT. Tất cả là PDF: chưa có số báo oan trên tệp Word thật. Chưa có luận văn nào mà tác giả xác nhận đã dùng AI, nên chưa biết tỷ lệ bỏ lọt thật. 16 quyển thử đã được chạy lại nhiều lần, không còn là phép thử độc lập'],
             ['Khi nào phải hiệu chuẩn lại', 'Bắt buộc trước khi dùng phần văn phong cho ngành ngoài khối sức khỏe. Nên làm khi cơ sở chưa có trong mẫu, bậc học hoặc thể loại khác, hoặc khi đổi mô hình. Chưa làm thì phần văn phong chỉ để chọn đoạn cần đọc'],
             ['Báo oan theo quyển', '0/16 quyển thử bị xếp từ mức 1. Khoảng tin cậy 95%: 0 đến 20,6% (cận trên một phía 17,1%). Mẫu nhỏ, chưa đủ để nói "không báo oan"'],
             ['Báo oan theo đoạn', '3/1.977 đoạn vượt ngưỡng vừa (0,15%). Khoảng tin cậy 95%: 0,03 đến 0,44%; các đoạn cùng quyển không độc lập nên khoảng thật rộng hơn'],
             ['Bỏ lọt', 'Văn do mô hình mới viết trọn: bắt 1/8 đoạn (khoảng tin cậy 95%: 0,3 đến 52,7%). Văn người viết được mô hình mới trau chuốt: bắt 0/6 đoạn (0 đến 45,9%). Phần lớn việc trau chuốt có thể lọt'],
             ['Ngành áp dụng', '{nganh}']]
CHI_SO_NEN = ['0,47 đến 0,65', '0,2% đến 9,6%', '56 đến 92']  # nhỏ nhất, lớn nhất của 38 quyển, đo 26/12/2026
GIOI_HAN = ['Điểm máy không phải phần trăm nội dung do AI viết và không đủ để kết luận về một người.', 'Mức 0 không có nghĩa là không dùng AI. Đoạn người viết rồi nhờ AI trau chuốt phần lớn không bị phát hiện: kênh thử nghiệm bắt được 52% trên bộ dữ liệu chuẩn nhưng 0/6 đoạn y văn do mô hình mới trau chuốt; văn do mô hình mới viết trọn chỉ bắt 1/8 đoạn.',
            'Bộ dò câu lệnh nhắm vào AI chỉ nhận những kiểu câu đã biết: thử 8 câu lệnh viết vòng mới thì không bắt được câu nào khi chúng nằm lộ trong bài (bị giấu thì vẫn bắt được). "Không ghi nhận" ở mục 2.2 không thay việc đọc bằng mắt.',
            'Người viết theo khuôn mẫu, bản dịch, đoạn định nghĩa và phần mở đầu dễ bị báo oan hơn. Bài ngoài ngành y chưa được hiệu chuẩn đủ.', 'Thao túng kỹ thuật (chữ giấu, câu lệnh nhắm vào AI) là việc phải giải trình, không tự chứng minh bài do AI viết.', 'Lỗi số liệu, thống kê gặp cả ở bài người viết: phải sửa và giải trình bằng dữ liệu gốc, không tính vào mức dấu vết AI.',
            'Ma trận ba tầng ở mục 1 là khung tham khảo của công cụ, không phải quy định pháp luật. Việc có vi phạm hay không do hội đồng và cơ sở đào tạo xác định theo pháp luật và quy định nội bộ, sau khi tác giả được giải trình.',
            'Cảnh báo bảo mật: báo cáo chứa thông tin cá nhân của tác giả và có thể có thông tin người bệnh. Chỉ chia sẻ cho người có trách nhiệm; không đưa luận văn lên dịch vụ bên ngoài khi chưa được phép.']

vn = lambda v: f'{v:g}'.replace('.', ',') if isinstance(v, float) else '—' if v is None or v == '' else str(v)
sach = lambda v: ''.join(c for c in str(v) if c in '\n\t' or ord(c) >= 32 and not 0xd800 <= ord(c) <= 0xdfff and ord(c) not in (0xfffe, 0xffff))
def rut(t, n):
    t = ' '.join(str(t).split()); return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'

def xung_dot(z, hc):
    d = z['xung_dot']; l = KS.loi_xung_dot(z, hc['tac_gia'], hc['nguoi_huong_dan'], hc['co_so_dao_tao'])
    return f"{d['khai_bao']}. Tác giả: {d['tac_gia'].lower()}; người hướng dẫn: {d['nguoi_huong_dan'].lower()}; cơ sở: {d['co_so'].lower()}" + (f" ({d['mo_ta'].strip()})" if d['mo_ta'].strip() else '') + (f'. CHƯA CHẤP NHẬN: {l}' if l else '')

class BaoCao:
    def __init__(self, k, x, da_doc, chinh_thuc=False, thieu=(), bam_kq='', ma_nk='', loi_gs=()):
        self.loi_gs = list(loi_gs)
        self.ma_nk = ma_nk
        self.k, self.x, self.da_doc, self.ct, self.thieu, self.bam_kq = k, x, da_doc, chinh_thuc, list(thieu), bam_kq; self.g = Document(); self.pl = []; self._khung()
    # ---- thể thức
    def _khung(self):
        g = self.g; s = g.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = Cm(3); s.right_margin = s.top_margin = s.bottom_margin = Cm(2); s.header_distance = s.footer_distance = Cm(1)
        for ten, co in (('Normal', 12), ('Heading 1', 13), ('Heading 2', 12), ('List Bullet', 12), ('List Number', 12), ('Header', 11), ('Footer', 9)):
            t = g.styles[ten]; t.font.name = 'Times New Roman'; t.font.size = Pt(co); f = t.element.get_or_add_rPr().find(qn('w:rFonts'))
            for z in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'): f.set(qn(z), 'Times New Roman')
            for z in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):
                if f.get(qn(z)): del f.attrib[qn(z)]
            t.paragraph_format.space_after = Pt(0 if ten in ('Header', 'Footer') else 4); t.paragraph_format.space_before = Pt({'Heading 1': 12, 'Heading 2': 6}.get(ten, 0)); t.paragraph_format.line_spacing = 1.15
            if ten.startswith('Heading'): t.font.bold = True; t.font.italic = False; t.font.color.rgb = RGBColor.from_string(NAVY); t.paragraph_format.keep_with_next = True
        for e in g.part.numbering_part.element.iter(qn('w:lvl')):  # dấu đầu dòng mặc định dùng phông Symbol
            f = e.find(f"{qn('w:rPr')}/{qn('w:rFonts')}")
            if f is not None: [f.set(qn(z), 'Times New Roman') for z in ('w:ascii', 'w:hAnsi', 'w:cs')]; e.find(qn('w:lvlText')).set(qn('w:val'), '–')
        z = g.settings.element.find(qn('w:zoom'))
        if z is not None: z.set(qn('w:percent'), '100')
        g.core_properties.author = ''; g.core_properties.title = TIEU_DE; g.core_properties.comments = ''
        s.different_first_page_header_footer = True; q = s.header.paragraphs[0]; q.alignment = CAN.CENTER; r = q.add_run()
        for loai, chu in (('begin', None), (None, 'PAGE'), ('end', None)):
            e = OxmlElement('w:fldChar' if loai else 'w:instrText')
            if loai: e.set(qn('w:fldCharType'), loai)
            else: e.text = chu
            r._r.append(e)
        self.ten = 'đã ẩn tên tệp' if self.x['du_lieu']['an_danh_hoan_toan'] else self.k['tep']
        chan = f"Mã hồ sơ: {rut(self.x['hanh_chinh']['ma_ho_so'], 30)} | Tệp: {rut(self.ten, 45)} | SHA-256: {self.k['sha256'][:12]} | Phiên bản công cụ v{self.k['phien_ban']} | {'CHÍNH THỨC' if self.ct else 'BẢN SƠ BỘ'}"
        for f in (s.footer, s.first_page_footer): f.paragraphs[0].alignment = CAN.CENTER; f.paragraphs[0].style = g.styles['Footer']; f.paragraphs[0].add_run(sach(chan))
    def doan(self, t, dam=False, nghieng=False, giua=False, co=None, st=None, khung=False):
        q = self.g.add_paragraph(style=st); r = q.add_run(sach(t)); r.bold = dam; r.italic = nghieng
        if giua: q.alignment = CAN.CENTER
        if co: r.font.size = Pt(co)
        if dam and not giua: q.paragraph_format.keep_with_next = True
        if khung:
            b = OxmlElement('w:pBdr')
            for z in ('top', 'left', 'bottom', 'right'):
                e = OxmlElement('w:' + z); [e.set(qn('w:' + u), v) for u, v in (('val', 'single'), ('sz', '6'), ('space', '4'), ('color', NAVY))]; b.append(e)
            pp = q._p.get_or_add_pPr()
            sau = next((c for c in pp if c.tag in (qn('w:shd'), qn('w:tabs'), qn('w:spacing'), qn('w:ind'), qn('w:jc'), qn('w:rPr'))), None)
            pp.insert(list(pp).index(sau), b) if sau is not None else pp.append(b)
        return q
    def bang(self, dau, dong, rong, toi_da=None, muc='', trong=None, day_du=None):
        """Bảng cố định cột. Rỗng thì vẫn có một dòng trạng thái. Quá toi_da thì phần đầy đủ sang phụ lục (day_du: danh sách (vị trí, nội dung))."""
        M = len(dong); hien = dong[:toi_da] if toi_da else dong
        if not hien: hien = [[trong or KHONG] + ['—'] * (len(dau) - 1)]
        t = self.g.add_table(rows=1, cols=len(dau)); t.style = 'Table Grid'; t.autofit = False
        bd = OxmlElement('w:tblBorders')
        for z in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
            e = OxmlElement('w:' + z); [e.set(qn('w:' + u), v) for u, v in (('val', 'single'), ('sz', '8' if z == 'top' else '4'), ('space', '0'), ('color', NAVY if z in ('top', 'bottom') else '8A97A8'))]; bd.append(e)
        pr = t._tbl.tblPr; sau = pr.find(qn('w:tblLayout')); pr.insert(list(pr).index(sau), bd) if sau is not None else pr.append(bd)
        def o(c, v, dam=False, nen=None):
            q = c.paragraphs[0]; q.paragraph_format.space_before = q.paragraph_format.space_after = Pt(1.5); q.paragraph_format.line_spacing = 1.0; r = q.add_run(sach(v)); r.font.size = Pt(10.5); r.bold = dam
            if nen: r.font.color.rgb = RGBColor.from_string(NAVY); e = OxmlElement('w:shd'); e.set(qn('w:val'), 'clear'); e.set(qn('w:color'), 'auto'); e.set(qn('w:fill'), nen); c._tc.get_or_add_tcPr().append(e)
        for c, v in zip(t.rows[0].cells, dau): o(c, v, True, NEN)
        e = OxmlElement('w:tblHeader'); t.rows[0]._tr.get_or_add_trPr().append(e)
        for d in hien:
            h = t.add_row(); h._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            for c, v in zip(h.cells, d): o(c, v)
        for cot, w in zip(t.columns, rong): cot.width = Cm(w)
        for h in t.rows:
            for c, w in zip(h.cells, rong): c.width = Cm(w)
        if toi_da:
            q = self.doan(f'Hiển thị {min(M, toi_da)} / Tổng số {M} phát hiện' + ('; xem đầy đủ tại Phụ lục.' if M > toi_da else '.'), nghieng=True, co=10.5)
            if M > toi_da: self.pl += [(muc, a, b) for a, b in (day_du or [(d[0], ' | '.join(map(str, d[1:]))) for d in dong])]
        else: self.g.add_paragraph().paragraph_format.space_after = Pt(0)
    h1 = lambda self, i: self.g.add_heading(MUC[i - 1], 1)
    h2 = lambda self, t: self.g.add_heading(t, 2)
    # ---- nội dung
    def lap(self):
        k, x = self.k, self.x; th = k['tong_hop']; hc = x['hanh_chinh']; dl = x['du_lieu']; gs = k['giam_sat']; an = dl['an_danh_hoan_toan']; du_pl, cau_pl = KS.phap_ly(x); docx = k['tep'].lower().endswith('.docx'); may = k['may']; self.mc = x['muc_cuoi'] if x['muc_cuoi'] is not None else th['muc']
        thieu = th['ten'].startswith('Chưa đủ')
        self.doan(GS.BANNER, True, giua=True, khung=True); self.doan('', co=4); self.doan(GS.MUC_DICH, nghieng=True, giua=True); self.doan('', co=4)  # đoạn trống để hai khung không nhập làm một
        self.doan(hc['co_quan'].upper() if not hc['co_quan'].startswith('[') else hc['co_quan'], True, giua=True, khung=True)
        q = self.doan(TIEU_DE, True, giua=True, co=14); q.runs[0].font.color.rgb = RGBColor.from_string(NAVY); q.paragraph_format.space_before = Pt(8)
        self.doan('BÁO CÁO CHÍNH THỨC' if self.ct else f'BẢN SƠ BỘ, chưa dùng làm hồ sơ chính thức. Còn thiếu {len(self.thieu)} điều kiện (mục 10.1).', True, giua=True)
        self.bang(['Thông tin', 'Nội dung'], [['Mã hồ sơ', hc['ma_ho_so']], ['Tên đề tài / Tệp', (hc['de_tai'] + ' / ' if hc['de_tai'] != 'Chưa cung cấp' else '') + self.ten], ['Học viên / Tác giả', hc['tac_gia']], ['Cơ sở đào tạo và quy định áp dụng', f"{hc['co_so_dao_tao']}; {hc['quy_dinh_ap_dung']}"], ['Bậc đào tạo, ngành', f"{hc['bac_dao_tao']}; ngành: {hc['nganh']}"], ['Căn cứ pháp lý', cau_pl],
            ['Mã băm SHA-256', k['sha256']], ['Ngày lập', hc['ngay_lap'] or datetime.date.today().strftime('%d/%m/%Y')], ['Phạm vi đo', f"{k['ho_so']['tieng']} tiếng văn xuôi, {may['so_doan']} đoạn đo; không tính mục lục, danh mục, tài liệu tham khảo, phụ lục, bảng"],
            ['Chế độ xử lý bảo mật', 'Script chạy cục bộ' + ('; gửi từng dòng tài liệu tham khảo tới Crossref, PubMed' if k.get('tra_mang') else '') + '. AI đám mây đọc nội dung: ' + dl['ai_dam_may'].lower() + ('; đã ẩn danh hoàn toàn' if an else '; chưa ẩn danh hoàn toàn') + ('; văn bản cho phép: ' + (dl['van_ban_cho_phep'] or 'KHÔNG CÓ, trái chính sách dữ liệu') if dl['ai_dam_may'] == 'Có' else '')]], [5, 11])
        # 1
        self.h1(1); so_bo = th['ten']; self.h2('1.1. Kết luận A: dấu vết công cụ AI (mức 0 đến 3)'); mk = KS.muc_khong_tltk(k)
        self.bang(['Kết luận', 'Nội dung'], [['Mức sơ bộ (công cụ)', so_bo], ['Mức cuối cùng', ('Chưa đủ dữ liệu để xếp mức' if thieu and x['muc_cuoi'] is None else f'Mức {self.mc}: {TEN_MUC[self.mc]}') + (' (giữ mức sơ bộ, người đọc chưa ghi mức cuối)' if x['muc_cuoi'] is None else '')],
            ['Lý do điều chỉnh', 'Không điều chỉnh' if x['muc_cuoi'] is None or (x['muc_cuoi'] == th['muc'] and not thieu) else x['ly_do_muc']], ['Mức nếu không tính nhóm tài liệu tham khảo', 'Chưa đủ dữ liệu để xếp mức' if thieu and mk == 0 else f'Mức {mk} (từ bản 3.0 nhóm này không còn tính vào mức AI; xem kết luận B ở 1.2)'], ['Khả năng vô can cần loại trừ trước', KS.vo_can(k)], ['Nhận định của người đọc', x['ket_luan']]], [4.5, 11.5])
        self.bang(['Nhóm kiểm định', 'Trạng thái', 'Ghi chú'], [[f'{i}. {z["ten"]}', z['trang_thai'], z['ghi_chu']] for i, z in enumerate(th['sau_nhom'], 1)], [5.5, 3, 7.5])
        self.doan('"Không ghi nhận", "Không vượt nền" nghĩa là phép đo này không thấy gì, không phải xác nhận không dùng AI. "Cần giải trình" ở nhóm 2 chỉ việc có chữ giấu hoặc câu lệnh trong tệp, không phải kết luận vi phạm liêm chính.', nghieng=True, co=10.5)
        self.h2('1.2. Kết luận B: dấu hiệu vi phạm liêm chính học thuật (độc lập với AI)')
        self.doan('Bảng này không suy ra từ mức AI và không làm tăng mức AI. Máy chỉ nêu dấu hiệu; "Đã xác minh có" do người ghi, sau khi xem bằng chứng gốc. Chữ trong ngoặc vuông là nhóm hành vi để hội đồng đối chiếu quy định, không phải kết luận.', nghieng=True, co=10.5)
        self.bang(['Dấu hiệu', 'Trạng thái', 'Căn cứ', 'Người xác minh'], [[f'{i}. {a} [{KS.B_NHOM[i - 1]}]', b, c, d] for i, (a, b, c, d) in enumerate(KS.liem_chinh(k, x), 1)], [5, 3.6, 4.9, 2.5])
        self.h2('1.3. Ma trận ba tầng và căn cứ pháp lý'); self.doan('Khung tham khảo; quy định nội bộ của cơ sở đào tạo được ưu tiên.', nghieng=True)
        gd = {z['ma']: z['trang_thai'] for z in x['ma_tran_ai']}
        self.bang(['Số', 'Tầng', 'Việc dùng AI', 'Trạng thái ở luận văn này'], [[i, a, b, gd.get(i) or c] for i, (a, b, c) in enumerate(self.ma_tran(), 1)], [1, 3.3, 6, 5.7])
        self.bang(['Căn cứ pháp lý', 'Nội dung'], [['Tình trạng đối chiếu', cau_pl], ['Người đối chiếu', x['phap_ly']['nguoi_doi_chieu'] + (', ' + x['phap_ly']['vai_tro_doi_chieu'] if not x['phap_ly']['vai_tro_doi_chieu'].startswith('Chưa') else ' (chưa ghi chức danh)')], ['Điều khoản được dẫn', '; '.join(x['phap_ly']['dieu_khoan_dan']) or 'Không dẫn điều khoản nào' if du_pl else 'Không in điều khoản' + (f" ({len(x['phap_ly']['dieu_khoan_dan'])} điều khoản bị giữ lại)" if x['phap_ly']['dieu_khoan_dan'] else '')], ['Chuẩn quốc tế (chỉ tham khảo, không thay pháp luật Việt Nam và quy định nội bộ)', '; '.join(f"{z['chuan']}, {z['phien_ban']}, {z['muc']} (đối chiếu ngày {z['ngay_doi_chieu']})" for z in KS.chuan_du(x)) or ('Không in: chưa có người đối chiếu' if x['phap_ly']['chuan_quoc_te'] else 'Không dẫn')]], [4.5, 11.5])
        # 2
        self.h1(2); tt = k['truc_tiep']; kt = k['ky_thuat']; ky = k['ky_tu']
        self.h2('2.1. Dấu vết chatbot và trích dẫn AI làm nguồn sơ cấp')
        ds = [z for z in tt if z['loai'] != 'câu lệnh nhắm vào AI chấm bài']; self.bang(['Loại', 'Vị trí', 'Trích'], [[z['loai'], z['vi_tri'], rut(z['trich'], 220)] for z in ds], [4, 3.7, 8.3], 15, '2.1', day_du=[(z['vi_tri'], f"{z['loai']}: {z['trich']}") for z in ds])
        self.h2('2.2. Dấu vết thao túng cố ý')
        ds = [['Câu lệnh nhắm vào AI chấm bài', z['vi_tri'], z['trich']] for z in tt if z['loai'] == 'câu lệnh nhắm vào AI chấm bài'] + [[z['kieu'] + ('' if z['tieng'] >= 8 else ' (vài chữ lẻ, có thể do định dạng)'), z['noi'], z['trich']] for z in kt.get('chu_an', [])] + \
             [['Chữ vô hình bằng thẻ Unicode (đã giải mã)', 'xem vị trí ở ký tự U+E00xx', z] for z in ky.get('the_an', [])] + [['Ký tự ẩn ' + z['ma'] + ' ' + z['ten'], f"đoạn {z['doan']}", z['ngu_canh']] for z in ky['an'] if not (ky.get('the_an') and z['ma'].startswith('U+E00'))] + [['Chữ giả dạng ' + ', '.join(z['ma']), f"đoạn {z['doan']}", z['tu']] for z in ky['gia_dang']]
        self.bang(['Loại', 'Vị trí', 'Trích'], [[a, b, rut(c, 220)] for a, b, c in ds], [4.6, 3.4, 8], 15, '2.2', day_du=[(b, f'{a}: {c}') for a, b, c in ds])
        self.doan('Khoảng trắng lạ: ' + ('; '.join(f"{u} {v['lan']} lần" for u, v in ky['khoang_trang'].items()) + ' (thường do Word hoặc PDF, không tính là dấu vết).' if ky['khoang_trang'] else KHONG + '.'))
        self.h2('2.3. Metadata của tệp và hình ảnh nhúng'); v = lambda *t: next((str(kt[z]) for z in t if kt.get(z) not in (None, '')), KHONG if docx else 'Không áp dụng (không phải .docx)')
        ten = lambda *t: 'Đã ẩn danh' if an else v(*t); hinh = kt.get('anh_metadata', [])
        self.bang(['Thuộc tính', 'Giá trị', 'Cách đọc'], [['Phần mềm tạo tệp', v('Application', 'Producer', 'Creator') if docx else str(kt.get('Producer') or kt.get('Creator') or KHONG), 'Google Docs, WPS ghi thiếu thông tin là bình thường'], ['Người tạo / người sửa cuối', f"{ten('creator')} / {ten('lastModifiedBy')}", 'Máy dùng chung làm tên khác tác giả'], ['Ngày tạo / ngày sửa', f"{v('created')} / {v('modified')}" if docx else str(kt.get('CreationDate') or KHONG), 'Chép sang tệp mới thì ngày tạo mới'],
            ['Số lần lưu / phút soạn thảo', f"{v('revision')} / {v('TotalTime')}", 'Thấp bất thường chỉ là gợi ý để hỏi'], ['Số phiên sửa (rsid) / Track Changes', f"{v('so_rsid')} / {v('doi_track')}", 'Chỉ là gợi ý để hỏi'], ['Số hình nhúng đã quét', v('so_anh'), 'Đọc metadata PNG, JPEG, WebP; không đọc dấu chìm trong điểm ảnh như SynthID'],
            ['Hình có metadata công cụ AI', '; '.join(f"{z['tep']}: {z['dau_hieu']}" for z in hinh if z['loai'] == 'AI') or (KHONG if docx else 'Không áp dụng (không phải .docx)'), 'Không có metadata không có nghĩa là hình không do AI tạo'], ['Hình có chứng thực C2PA khác', '; '.join(z['tep'] for z in hinh if z['loai'] == 'C2PA') or (KHONG if docx else 'Không áp dụng (không phải .docx)'), 'Máy ảnh, Photoshop cũng gắn C2PA'], ['Giới hạn khi soát PDF', kt.get('gioi_han_pdf') or (KAD if docx else 'Đã soát chữ vô hình, lớp ẩn, chữ trùng nền, ảnh nhúng' + (f"; {kt['lop_ocr']} tiếng thuộc lớp OCR dưới ảnh quét, bình thường" if kt.get('lop_ocr') else '')), 'PDF mất phần lớn dấu vết của tệp Word gốc']], [4.5, 5.7, 5.8])
        # 3
        self.h1(3); y = may; hong = kt.get('canh_bao')
        self.doan(f"Tình trạng đo: {hong}" if hong else 'Tình trạng đo: dưới 8 đoạn đo, không diễn giải tỷ lệ.' if y['so_doan'] < 8 else 'Tình trạng đo: đủ dữ liệu.', bool(hong or y['so_doan'] < 8))
        pt = lambda z: vn(z) + ('%' if z is not None else '')
        self.bang(['Ngưỡng điểm máy', 'Số đoạn vượt', 'Tỷ lệ', 'Báo oan ở 16 luận văn y khoa thử, 1.977 đoạn (khoảng tin cậy 95%)', 'Quyển cao nhất trong 16'], [['Rộng', y['vuot']['rong'], pt(y['ty_le']['rong']), '16 đoạn = 0,81% (0,46-1,31)', '4,1%'], ['Vừa', y['vuot']['vua'], pt(y['ty_le']['vua']), '3 đoạn = 0,15% (0,03-0,44)', '1,2%'], ['Nghiêm', y['vuot']['nghiem'], pt(y['ty_le']['nghiem']), '1 đoạn = 0,05% (0,00-0,28)', '0,6%'], ['Nghi trau chuốt (thử nghiệm)', y['trau_chuot'], pt(y['ty_le_tc']), '2 đoạn = 0,10% (0,01-0,36); luận văn ngoài ngành y 12/508 = 2,36% (1,2-4,1)', '0,7%']], [3.6, 2.6, 2, 4.2, 3.6])
        if k.get('khoa_van_phong'): self.doan(k['khoa_van_phong'] + '. Số ở bảng trên chỉ để lưu, không dùng để nhận định.', True)
        elif 'mặc định' not in k['giam_sat']['tuy_chon'].get('hieu_chuan', 'mặc định'): self.doan('Ngưỡng đã hiệu chuẩn lại: ' + k['giam_sat']['tuy_chon']['hieu_chuan'] + '. Hai cột báo oan ở bảng trên là của ngưỡng mặc định.', nghieng=True)
        dc = k.get('doi_chung'); cu = dc['cau_truc'] if dc else [None] * len(k['cau_truc'])
        self.bang(['Chỉ số (mỗi 1.000 tiếng)', 'Bài này', 'Bài cũ của tác giả', 'Văn AI', 'Luận văn HUST', 'Tạp chí YHVN'], [[z['mau'], vn(z['mat_do']), vn(w['mat_do']) if w else KAD, vn(z['ai']), vn(z['hust']), vn(z['yvan'])] for z, w in zip(k['cau_truc'], cu)] +
            [['Độ biến thiên độ dài câu (CV trung vị)', vn(k['ho_so']['cv_cau_trung_vi']), vn(dc['ho_so']['cv_cau_trung_vi']) if dc else KAD, '0,22', '0,42', '0,59']], [5.2, 2, 2.6, 2, 2.1, 2.1])
        m = k['chi_so_moi']; nh = m['nhip']
        self.bang(['Chỉ số mô tả, không tính vào mức', 'Bài này', '38 luận văn y khoa trước 12/2022'], [['CV nhịp câu trên cửa sổ trượt 10 câu, trung vị', vn(nh['trung_vi']), CHI_SO_NEN[0]], ['Phần cửa sổ có nhịp rất đều (CV < 0,30)', vn(nh['ty_le_deu']) + ('%' if nh['ty_le_deu'] is not None else ''), CHI_SO_NEN[1]], ['Đa dạng từ vựng MTLD theo tiếng, trung vị các đoạn', vn(m['mtld_trung_vi']), CHI_SO_NEN[2]]], [7.5, 3, 5.5])
        ds = sorted([z for z in k['doan_do'] if z['muc'] or z['nghi_tc']], key=lambda z: -z['diem']); vt = lambda z: f"{z['chuong']}, đoạn {z['tu']}-{z['den']}"
        self.doan('Đoạn cần đọc lại, xếp theo điểm máy:', True)
        self.bang(['Vị trí', 'Mức', 'Trích đầu đoạn', 'Cụm kéo điểm lên'], [[vt(z), (z['muc'] or '—') + (', nghi trau chuốt' if z['nghi_tc'] else ''), rut(z['trich'], 200), '; '.join(z['cum_keo'][:4])] for z in ds], [3, 2, 7, 4], 12, '3', day_du=[(vt(z), f"mức {z['muc'] or '—'}, điểm {vn(z['diem'])}: {rut(z['trich'], 160)}") for z in ds])
        # 4
        self.h1(4); tq = lambda h, *t: ' / '.join(vn(h['thoi_quen_1000'][z]) for z in t); hai = list(next(iter(k['theo_chuong'].values()))['thoi_quen_1000'])[:2] if k['theo_chuong'] else []
        self.bang(['Chương', 'Đoạn đo', 'Vượt mức vừa', 'CV câu', 'Số liệu / 1.000', 'hoá / hóa', 'bệnh nhân / người bệnh'], [[u, h['so_doan_do'], vn(h.get('vuot_vua')), vn(h['cv_cau_trung_vi']), vn(h['so_lieu_1000']), tq(h, *hai), tq(h, 'bệnh nhân', 'người bệnh')] for u, h in k['theo_chuong'].items()], [3.2, 1.6, 2, 1.6, 2.2, 2.6, 2.8], trong='Không đủ dữ liệu')
        self.doan('Lệch thói quen gõ giữa các chương gợi ý ghép từ nhiều nguồn (nhiều người viết, chép, hoặc máy), không chỉ ra nguồn nào.', nghieng=True)
        dg = k['chi_so_moi']['diem_gay']; self.bang(['Điểm gãy của dãy điểm máy', 'Mặt bằng trước', 'Mặt bằng sau', 'Cách đọc'], [[f"giữa đoạn đo {z['truoc']} ({z['chuong'][0]}) và {z['sau']} ({z['chuong'][1]})", vn(z['tb_truoc']), vn(z['tb_sau']), 'Đáng xem: một bên cao hơn mọi quyển người viết đã đo' if z['dang_xem'] else 'Thường gặp ở luận văn người viết'] for z in dg], [6, 2.6, 2.6, 4.8])
        self.muc5(); self.muc6()
        # 7
        self.h1(7); self.h2('7.1. Người đọc độc lập')
        self.bang(['Người đọc', 'Chức danh, đơn vị', 'Ngày đọc', 'Mức', 'Lý do giữ, nâng hoặc hạ mức', 'Độc lập', 'Xung đột lợi ích (tự khai)'], [[z['ten'] or 'Chưa ghi', z['vai_tro'], z['ngay'] or 'Chưa ghi', str(z['muc']), z['ly_do'] or 'Chưa ghi', 'Có cam kết' if z['doc_lap'] else 'Chưa cam kết', xung_dot(z, hc)] for z in x['nguoi_doc']], [2.3, 2.2, 2.1, 1.4, 3.1, 1.5, 3.4], trong='Chưa thực hiện')
        self.doan('Báo cáo chính thức cần ít nhất hai người đọc độc lập khi có mức từ 2 trở lên, có câu giống lời chatbot hoặc câu lệnh, hoặc có vi phạm liêm chính đã xác minh. Hai người lệch nhau từ 2 mức thì cần người thứ ba. Người đọc nào chưa ghi "Đã khai báo không xung đột" thì không được tính. Cột cuối là lời người đọc tự khai; công cụ chỉ đối chiếu được tên tác giả, tên người hướng dẫn và nơi công tác, không xác minh được phần còn lại.', nghieng=True, co=10.5)
        self.h2('7.2. Phát hiện khi đọc bằng mắt'); self.doan('Trạng thái: ' + ('đã đọc thẩm định bằng mắt.' if self.da_doc else 'Chưa thực hiện bước đọc thẩm định chuyên gia.'), True)
        self.bang(['Vị trí', 'Trích dẫn', 'Dấu vết', 'Mức độ', 'Cách giải thích khác'], [[z['vi_tri'], z['trich'], z['dau_vet'], z['muc_do'], z['giai_thich_khac']] for z in x['phat_hien']], [2.5, 4.8, 3.5, 1.7, 3.5], trong=KHONG if self.da_doc else 'Chưa thực hiện')
        # 8
        self.h1(8); gt = {z['tinh_huong'].strip().lower(): z for z in x['giai_thich']}; co = lambda t: gt.pop(t.lower(), None)
        ds = [[t, z['trang_thai'] if z else 'Chưa xét', (z['ghi_chu'] if z else '') or '—'] for t in BAO_OAN for z in [co(t)]] + [[z['tinh_huong'], z['trang_thai'], z['ghi_chu'] or '—'] for z in gt.values()]
        self.bang(['Tình huống', 'Trạng thái', 'Căn cứ / ghi chú'], ds, [8, 2.8, 5.2])
        # 9
        self.h1(9); self.doan('Câu hỏi do người đọc soạn:' if x['cau_hoi'] else 'Câu hỏi gợi ý do công cụ lập từ các phát hiện; người đọc cần chọn lại trước khi hỏi:', True)
        for z in x['cau_hoi'] or self.cau_hoi(): self.doan(z, st='List Number')
        mc = {z['loai'].strip().lower(): z['trang_thai'] for z in x['minh_chung']}; ds = [[t, mc.pop(t.lower(), 'Chưa yêu cầu')] for t in MINH_CHUNG] + [[z['loai'], z['trang_thai']] for z in x['minh_chung'] if z['loai'].strip().lower() in mc]
        self.bang(['Minh chứng cần đối chiếu', 'Trạng thái'], ds, [11, 5])
        gt = x['giai_trinh']; self.h2('9.1. Giải trình của tác giả, giao báo cáo và quyền khiếu nại')
        self.bang(['Nội dung', 'Ghi nhận'], [['Tình trạng giải trình', gt['trang_thai'] + (f" (ngày {gt['ngay']})" if gt['ngay'] else '')], ['Lời giải trình của tác giả', gt['noi_dung']], ['Người đọc xét giải trình', gt['y_kien_nguoi_doc']], ['Ngày giao báo cáo cho tác giả', gt['ngay_giao']], ['Hạn và nơi nhận khiếu nại', gt['han_khieu_nai']], ['Trình tự bảo đảm quyền của tác giả', '1) báo trước phạm vi soát; 2) giao báo cáo sơ bộ; 3) cho thời gian trả lời từng phát hiện và nộp minh chứng; 4) người đọc xét giải trình, ghi lý do; 5) người quyết định không phải người chạy công cụ; 6) thông báo kết quả bằng văn bản kèm hạn khiếu nại'], ['Tác giả ký nhận (không có nghĩa là đồng ý với nội dung)', '']], [5.5, 10.5])
        self.doan('Tác giả được đọc báo cáo này, được trả lời từng phát hiện và nộp minh chứng trước khi hội đồng quyết định; được khiếu nại theo quy định của cơ sở đào tạo.', nghieng=True, co=10.5)
        # 10
        self.h1(10); r = k['trich_dan']; self.h2('10.1. Hạng mục chưa xác minh và việc tiếp theo')
        ds = ([['Tra tài liệu tham khảo trên mạng', 'Chưa thực hiện — chạy ngoại tuyến']] if not k.get('tra_mang') else []) + ([[f"{k['tltk_chua_tra']} tài liệu chưa tra", f"Vượt giới hạn {k['tltk_gioi_han']} tài liệu mỗi lần"]] if k.get('tltk_chua_tra') else []) + ([['Đối chiếu bài cũ của tác giả', 'Chưa thực hiện — chưa có bài cũ']] if not dc else []) + \
             ([['Đối chiếu báo cáo trùng lặp', 'Chưa cung cấp báo cáo trùng lặp']] if 'trung_lap' not in k else []) + ([['Đọc thẩm định bằng mắt', 'Chưa thực hiện']] if not self.da_doc else []) + ([['Quy định nội bộ về dùng AI', 'Chưa cung cấp']] if hc['quy_dinh_ap_dung'].startswith('Chưa') else []) + ([['Dấu vết trong tệp', 'Tệp không phải .docx: không quét được chữ ẩn, metadata, hình ảnh']] if not docx else []) + [['Chữ nằm trong hình', f"Công cụ không đọc chữ trong hình ({kt['so_anh']} hình); người đọc mở xem từng hình" if kt.get('so_anh') else 'Không có hình nhúng' if kt.get('so_anh') == 0 else 'Công cụ không đọc chữ trong hình; người đọc mở xem từng hình']] + [[z, 'Người đọc ghi'] for z in x['chua_xac_minh']] + [[z[0].upper() + z[1:], 'Điều kiện của báo cáo chính thức'] for z in (z.split(' chưa xét: ')[0] + ' chưa xét (xem mục 8)' if ' chưa xét: ' in z else z for z in self.thieu)]
        self.bang(['Hạng mục chưa xác minh', 'Lý do'], ds, [7, 9])
        self.bang(['Việc cần làm', 'Người phụ trách', 'Thời hạn'], [[z['viec'], z['ai'], z['han']] for z in x['viec_tiep']], [9, 4, 3], trong='Chưa thực hiện — người đọc chưa lập kiến nghị')
        self.h2('10.2. Giới hạn và độ tin cậy')
        ng = {'Y khoa, sức khỏe': 'Y khoa, sức khỏe: trong phạm vi hiệu chuẩn', 'Ngành khác': 'Ngành khác. ' + ('KHÔNG KHUYẾN NGHỊ dùng phần văn phong: chưa hiệu chuẩn lại' if hc['hieu_chuan_lai'].startswith('Chưa') else 'Đã khai hiệu chuẩn lại: ' + hc['hieu_chuan_lai']) + '. Luận văn ngoài ngành y từng đo: báo oan 2,95% số đoạn', 'Chưa ghi': 'Chưa ghi ngành. Ngoài y khoa thì không khuyến nghị dùng khi chưa hiệu chuẩn lại'}[hc['nganh']]
        self.bang(['Nội dung', 'Số đo và cách hiểu'], [[a, b.replace('{nganh}', ng)] for a, b in CAN_CU_CI], [4, 12])
        for z in GIOI_HAN: self.doan(z, st='List Bullet')
        self.h2('10.3. Chuỗi giám sát và lưu giữ dữ liệu')
        self.bang(['Thông tin', 'Giá trị'], [['Phiên bản skill', f"v{gs['phien_ban']}"], ['SHA-256 bộ script', gs['bam_script']], ['SHA-256 tài liệu hướng dẫn của skill', gs.get('bam_tai_lieu') or 'Chưa ghi'], ['SHA-256 mô hình điểm máy', gs['bam_mo_hinh']], ['SHA-256 tệp gốc', gs['bam_tep_goc']], ['Người chạy', gs['nguoi_chay']], ['Thời điểm chạy', gs['thoi_diem']], ['Thời điểm lập báo cáo', GS.luc()], ['Tùy chọn khi chạy', '; '.join(f'{a} = {b}' for a, b in gs['tuy_chon'].items())], ['SHA-256 ket_qua.json', self.bam_kq], ['Mã dòng cuối của nhật ký trước khi lập báo cáo', self.ma_nk or 'Chưa ghi'], ['Khóa bí mật (HMAC)', 'Có; khóa do người khác giữ mới có giá trị' if GS.KHOA else 'KHÔNG CÓ: chuỗi băm này tự nó không chứng minh được nhật ký chưa bị dựng lại'], ['Máy kiểm lại lúc lập báo cáo', 'Nhật ký, ket_qua.json, tệp gốc, mô hình, bộ script: khớp mã đã ghi' if not self.loi_gs else 'KHÔNG KHỚP: ' + '; '.join(self.loi_gs)], ['SHA-256 văn bản cho phép dùng AI đám mây', dl['bam_van_ban_cho_phep'] or (KAD if dl['ai_dam_may'] != 'Có' else 'Chưa ghi')],
            ['Hạn lưu ket_qua.json', f"Xóa trước {gs['xoa_truoc']} ({gs['luu_ngay']} ngày), trừ khi đang có khiếu nại; tệp chứa nguyên văn nhiều đoạn luận văn"], ['Quyền truy cập', dl['quyen_truy_cap']]], [4.5, 11.5])
        self.doan('Giới hạn của chuỗi giám sát: mã băm phát hiện việc sửa, xóa, cắt bớt sau khi chạy, nhưng nếu không có khóa bí mật thì người có quyền ghi vào thư mục vẫn có thể dựng lại toàn bộ nhật ký; có khóa HMAC thì người giữ khóa vẫn làm được. Nên giao phiếu biên nhận mã băm cho người thứ ba giữ. Báo cáo chỉ ghi những điều máy đã kiểm lại được. Việc lập báo cáo này ghi thêm một dòng vào nhật ký, nên mã ở bảng trên là mã ngay trước đó.', nghieng=True, co=10.5)
        t = self.g.add_table(rows=1, cols=3); t.autofit = False
        for c, (a, b) in zip(t.rows[0].cells, (('NGƯỜI LẬP BÁO CÁO', x['ky']['nguoi_lap']), ('PHẢN BIỆN / THẨM ĐỊNH VIÊN', x['ky']['phan_bien']), ('CHỦ TỊCH HỘI ĐỒNG HOẶC TRƯỞNG ĐƠN VỊ', x['ky']['chu_tich']))):
            c.width = Cm(5.33); q = c.paragraphs[0]; q.alignment = CAN.CENTER; s = q.add_run(a); s.bold = True; s.font.size = Pt(10.5)
            q = c.add_paragraph(); q.alignment = CAN.CENTER; s = q.add_run('(Ký, ghi rõ họ tên)'); s.italic = True; s.font.size = Pt(10.5)
            q = c.add_paragraph('\n\n'); q = c.add_paragraph(); q.alignment = CAN.CENTER; s = q.add_run(sach(b)); s.bold = True; s.font.size = Pt(12)
        t.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        # phụ lục
        self.h1(11).paragraph_format.page_break_before = True; self.doan(f'Tổng số {len(self.pl)} phát hiện thuộc các bảng bị rút gọn ở trên.' if self.pl else 'Không có bảng nào bị rút gọn.')
        self.bang(['STT', 'Mục', 'Vị trí', 'Nội dung'], [[i, a, b, c] for i, (a, b, c) in enumerate(self.pl, 1)], [1.2, 1.5, 4, 9.3], trong='—')
        return self.g

    def ma_tran(self):
        k = self.k; n = k['tong_hop']['nhom']; kt = k['ky_thuat']; hinh = any(z['loai'] == 'AI' for z in kt.get('anh_metadata', [])); xau = k['tong_hop']['tltk_nghi']; vp = 'Văn phong (điểm máy + danh mục)' in n; tc = k['may']['trau_chuot']
        ng = [z for z in k['truc_tiep'] if z['loai'] == 'trích dẫn AI làm nguồn']; tim = [z for z in k['truc_tiep'] if z['loai'] == 'liên kết công cụ tìm tài liệu có AI' or 'utm_source' in z['trich']]
        lt = sum(z['kq'].startswith(('Không tìm', 'DOI', 'PMID')) for z in k.get('tltk', []))
        hoi = 'Công cụ không đo được; hỏi tác giả'; D, V, X = 'ĐỎ: không được dùng', 'VÀNG: phải được phép và khai báo', 'XANH: thường chấp nhận'
        return [(D, 'Tạo hoặc sửa số liệu, hình ảnh kết quả nghiên cứu', 'Có hình mang metadata AI, cần làm rõ' if hinh else hoi), (D, 'Tạo tài liệu tham khảo không có thật', xau + ', cần tra tay' if xau else f'{lt} tài liệu chưa tìm thấy, cần tra tay' if lt else KHONG if k.get('tra_mang') else 'Chưa thực hiện — chưa tra trên mạng'),
                (D, 'Viết thay phần nội dung rồi nộp như của mình', 'Có đoạn vượt ngưỡng, cần làm rõ' if vp else KHONG + ' (độ nhạy thấp với mô hình mới)'), (D, 'Dùng nội dung AI làm nguồn sơ cấp, ghi AI là tác giả', f'{len(ng)} chỗ, cần sửa' if ng else KHONG), (D, 'Giấu chữ, chèn câu lệnh để qua mặt việc kiểm tra', n.get('Thao túng kỹ thuật cố ý (nhóm A+)', KHONG)),
                (V, 'Viết lại, trau chuốt, dịch đoạn văn', f'{tc} đoạn nghi được trau chuốt' if tc else KHONG + ' (kênh đo còn thử nghiệm)'), (V, 'Viết mã phân tích thống kê, tóm tắt tài liệu', hoi), (V, 'Tạo hình minh họa, sơ đồ', 'Có hình mang metadata AI, cần làm rõ' if hinh else KHONG if kt.get('so_anh') is not None else KAD),
                (X, 'Sửa chính tả, ngữ pháp', hoi), (X, 'Tìm tài liệu, gợi ý từ khóa', f'{len(tim)} liên kết từ công cụ tìm kiếm AI' if tim else KHONG)]

    def muc5(self):
        k = self.k; r = k['trich_dan']; self.h1(5); so = lambda v: ', '.join(map(str, v[:30])) + (f' … (tổng {len(v)}, xem Phụ lục)' if len(v) > 30 else '') if v else KHONG
        for ten, v in (('Số trích không có trong danh mục', r['khong_co_trong_danh_muc']), ('Tài liệu không được trích', r['khong_duoc_trich'])):
            if len(v) > 30: self.pl.append(('5.1', ten, ', '.join(map(str, v))))
        self.h2('5.1. Đối chiếu trích dẫn với danh mục')
        self.bang(['Nội dung kiểm', 'Kết quả'], [['Kiểu trích dẫn', r['kieu']], ['Số tài liệu trong danh mục', r['so_tai_lieu'] or 'Không thấy danh mục'], ['Số lượt trích trong bài', r['so_lan_trich']], ['Trích nhưng không có trong danh mục', so(r['khong_co_trong_danh_muc'])], ['Có trong danh mục nhưng không được trích', so(r['khong_duoc_trich'])], ['Tài liệu ghi trùng', '; '.join(' = '.join(map(str, z)) for z in r['trung']) or KHONG],
            ['Đánh số theo thứ tự xuất hiện', KAD if r['theo_thu_tu_xuat_hien'] is None else 'Có' if r['theo_thu_tu_xuat_hien'] else 'Không (hợp lệ nếu trường quy định xếp theo tên tác giả)'], ['Năm xuất bản ở tương lai', 'tài liệu số ' + so(r['nam_tuong_lai']) if r.get('nam_tuong_lai') else KHONG], ['Cảnh báo khi đọc danh mục', r.get('canh_bao') or KHONG]], [6.5, 9.5])
        self.h2('5.2. Tra cứu Crossref, PubMed'); co = k.get('tra_mang'); t = k.get('tltk', []); c = collections.Counter(z['kq'] for z in t); g = lambda *a: sum(c[z] for z in a) if co else 'Chưa thực hiện'
        self.bang(['Kết quả tra', 'Số tài liệu'], [['Tìm thấy, khớp', g('Khớp', 'Khớp (theo tên bài)')], ['Bài thật nhưng lệch tác giả, năm hoặc DOI', g('Có bài thật, sai chi tiết')], ['Trùng tên bài, khác cả tác giả đầu lẫn năm: có thể là bài khác, phải tra tay', g('Trùng tên bài, khác cả tác giả đầu lẫn năm')], ['DOI hoặc PMID trỏ tới bài khác, không tồn tại', g('DOI trỏ tới bài khác', 'PMID trỏ tới bài khác', 'DOI không có trong Crossref')], ['Không tìm thấy, cần tra tay', g('Không tìm thấy, cần tra tay')], ['Bài đã bị rút (retracted)', sum(bool(z.get('rut')) for z in t) if co else 'Chưa thực hiện'],
            ['Tài liệu tiếng Việt, CHƯA xác minh được qua cơ sở dữ liệu quốc tế: bắt buộc đối chiếu VJOL, trang tạp chí, thư viện', g(TV.VN)], ['Giữ lại trên máy vì có thể chứa thông tin cá nhân hoặc không có dáng tài liệu, tra tay', g('Không gửi lên mạng, tra tay')], ['Lỗi mạng, chưa tra được', g('Lỗi mạng, chưa tra')], ['Chưa tra vì vượt giới hạn', k.get('tltk_chua_tra', 0) if co else 'Chưa thực hiện']], [11, 5])
        lo = sorted([z for z in t if (not z['kq'].startswith('Khớp') and 'tiếng Việt' not in z['kq']) or z.get('rut')], key=lambda z: (not z.get('rut'), z['so'])); nd = lambda z, n: z['kq'] + (': ' + rut(z['ten_that'], n) if z.get('ten_that') else '') + ('. ' + z['ghi_chu'] if z.get('ghi_chu') else '')
        self.bang(['Số', 'Tài liệu ghi trong luận văn', 'Kết quả tra'], [[z['so'], rut(z['dong'], 200), nd(z, 130)] for z in lo], [1.2, 8.3, 6.5], 20, '5.2', trong=KHONG if co else '—' , day_du=[(f"tài liệu {z['so']}", f"{z['dong']} → {nd(z, 250)}") for z in lo])
        self.h2('5.3. Đối chiếu chéo với báo cáo trùng lặp (Turnitin, DoIT)'); tl = k.get('trung_lap'); ch = 'Chưa cung cấp báo cáo trùng lặp'; p = lambda z: (vn(float(tl[z])) + '%' if tl.get(z) is not None else 'Không có trong báo cáo') if tl else ch
        vp = 'Văn phong (điểm máy + danh mục)' in k['tong_hop']['nhom']; s = (tl or {}).get('ty_le_trung_lap')
        nx = ch if not tl else 'Chưa có tỷ lệ trùng lặp để đối chiếu' if s is None else 'Trùng lặp thấp đi kèm cảnh báo văn phong: có thể là viết lại bằng AI, cũng có thể là tự viết. Đọc lại các đoạn ở mục 3.' if s < 15 and vp else 'Trùng lặp thấp, văn phong không vượt nền: không có dấu hiệu viết lại bằng AI ở mức đo được.' if s < 15 else 'Trùng lặp từ 15%: xem từng nguồn trùng trước; ngưỡng cho phép theo quy định của cơ sở.'
        self.bang(['Thông số', 'Giá trị'], [['Công cụ, ngày kiểm', f"{tl.get('cong_cu') or 'chưa rõ'}, {tl.get('ngay') or 'chưa ghi ngày'}" if tl else ch], ['Tỷ lệ trùng lặp', p('ty_le_trung_lap')], ['Nguồn trùng lớn nhất', str(tl.get('nguon_lon_nhat') or 'Chưa ghi') if tl else ch], ['Tỷ lệ AI do công cụ đó báo', p('ty_le_ai') + (' (chỉ tham khảo: tiếng Việt không có trong các ngôn ngữ Turnitin công bố cho phần dò AI, tra 26/12/2026)' if tl and tl.get('ty_le_ai') is not None else '')], ['Nhận định chéo', nx], ['Ghi chú', str(tl.get('ghi_chu') or KHONG) if tl else ch]], [5, 11])

        # trùng trên máy, bản nháp
        self.h2('5.4. Trùng lặp chạy trên máy: nguồn hội đồng đưa và bài cũ của tác giả'); cb = k.get('trung_cuc_bo'); pc = lambda v, t: t if v is None else vn(v) + '% số tiếng văn xuôi'
        self.bang(['Nội dung', 'Kết quả'], [['Trùng với nguồn hội đồng đưa', pc(cb['ty_le_nguon'], 'Không có nguồn') if cb else 'Chưa thực hiện'], ['Trùng với bài cũ của tác giả', pc(cb['ty_le_bai_cu'], 'Không có bài cũ') if cb else 'Chưa thực hiện'], ['Phạm vi', f"{cb['so_nguon']} nguồn, {cb['so_bai_cu']} bài cũ; chỉ thấy trùng với đúng các tệp này, không thay Turnitin, DoIT" if cb else KAD]], [5, 11])
        ds = cb['doan'] if cb else []; self.bang(['Vị trí', 'Số tiếng liền', 'Nguồn', 'Chuỗi trùng'], [[z['vi_tri'], z['tieng'], f"{'đã ẩn tên tệp' if self.x['du_lieu']['an_danh_hoan_toan'] else rut(z['nguon'], 40)}, đoạn {z['doan_nguon']} ({z['loai']})" + ('; câu khuôn thường gặp' if z['khuon'] else ''), rut(z['trich'], 200)] for z in ds], [3, 1.8, 4.2, 7], 15, '5.4', trong=KHONG if cb else 'Chưa thực hiện', day_du=[(z['vi_tri'], f"{z['tieng']} tiếng, {z['nguon']} đoạn {z['doan_nguon']}: {z['trich']}") for z in ds])
        self.h2('5.5. So với bản nháp và dấu hiệu viết lại'); b = k.get('ban_nhap'); vl = k['viet_lai']; g2 = lambda v: '—' if v is None else ('+' if v > 0 else '') + vn(v)
        self.bang(['Vị trí', 'Chữ còn giữ (Jaccard)', 'Đổi điểm máy / trau chuốt', 'Đổi CV nhịp câu', 'Số trích mất; thuật ngữ đổi'], [[f"{z['vi_tri']} ← nháp đoạn {z['doan_nhap']}", vn(z['jaccard']), f"{g2(z['d_diem'])} / {g2(z['d_tc'])}", g2(z['d_cv']), '; '.join([str(z['trich_mat'])] + z['thuat_ngu'])] for z in (b or {}).get('doan', []) if z['viet_lai']], [4.2, 2.6, 3.4, 2.4, 3.4], 15, '5.5', trong=KHONG if b else 'Chưa cung cấp bản nháp')
        self.doan('Dấu hiệu viết lại: ' + ('; '.join(vl['dau_hieu']) or KHONG.lower()) + ('. Đủ ba loại: hỏi tác giả đã sửa bằng cách nào, công cụ gì.' if vl['co'] else '. Chưa đủ ba loại, không nêu thành dấu hiệu.' if vl['dau_hieu'] else '.') + ' Phép đo không phân biệt được viết lại bằng AI, dịch vòng, người khác sửa hay tác giả tự viết lại; không tính vào mức AI.', nghieng=True)

    def muc6(self):
        s = self.k['so_lieu']; self.h1(6); f, b, t, c, ck = s['phan_tram'], s['bang'], s['tong_phan_tram'], s['ktc_p'], s['co_mau_khai']; tr = lambda d, l: 'Không có chỗ để kiểm' if not d else 'Cần sửa' if l else 'Đạt'
        self.bang(['Phép kiểm', 'Đã kiểm', 'Lệch', 'Trạng thái'], [['n/N và tỷ lệ % ghi trong lời', f['da_kiem'], len(f['sai']), tr(f['da_kiem'], f['sai'])], ['Dòng Tổng của bảng (số đếm)', b['da_kiem'], len(b['lech']), tr(b['da_kiem'], b['lech'])], ['Tổng tỷ lệ % theo cột, dòng', t['da_kiem'], len(t['lech']), tr(t['da_kiem'], t['lech'])],
            ['Nhất quán cỡ mẫu N được nêu bằng lời', len(ck), max(0, len(ck) - 1), 'Không có chỗ để kiểm' if not ck else 'Đạt' if len(ck) == 1 else 'Cần đối chiếu: nhiều cỡ mẫu khác nhau'], ['Khoảng tin cậy 95% và giá trị p', c['da_kiem'], len(c['lech']), 'Không có chỗ để kiểm' if not c['da_kiem'] else 'Yêu cầu giải trình' if any(z['muc'] == 'rõ' for z in c['lech']) else 'Sát biên, xem lại' if c['lech'] else 'Đạt'],
            ['N ghi ở đầu bảng so với cỡ mẫu chung', s['co_mau_bang']['da_kiem'], len(s['co_mau_bang']['lech']), 'Không có chỗ để kiểm' if not s['co_mau_bang']['da_kiem'] else 'Cần đối chiếu' if s['co_mau_bang']['lech'] else 'Đạt'], ['GRIM: trung bình của số nguyên có thể có với N đã ghi', s['grim']['da_kiem'], len(s['grim']['lech']), 'Không có chỗ để kiểm' if not s['grim']['da_kiem'] else 'Cần xem số liệu gốc' if s['grim']['lech'] else 'Đạt'], ['p = 0,000 (phải ghi p < 0,001)', '—', len(s['p_khong']), 'Sửa cách ghi' if s['p_khong'] else 'Đạt']], [6.6, 2, 1.8, 5.6])
        ds = [['Khoảng tin cậy và p', z['vi_tri'], z['trich'], f"{z['ly_do']}; p tính từ khoảng tin cậy ≈ {vn(z['p_tinh'])} ({z['muc']})"] for z in sorted(c['lech'], key=lambda z: z['muc'] != 'rõ')] + [['n/N (%)', z['vi_tri'], z['trich'], f"đúng là {vn(float(z['dung']))}%"] for z in f['sai']] + [['Dòng Tổng', f"bảng {z['bang']}, cột {z['cot']}", f"ghi {z['tong_ghi']}", f"cộng lại {z['tong_cong']}"] for z in b['lech']] + \
             [['Tổng tỷ lệ %', f"bảng {z['bang']}, {z['cho']}", 'ghi 100%', f"cộng lại {vn(z['tong'])}%"] for z in t['lech']] + [['N ở đầu bảng', f"bảng {z['bang']}", f"N = {z['N_bang']}", f"lớn hơn cỡ mẫu chung {z['N_chung']}; có thể đếm theo mắt, lượt khám"] for z in s['co_mau_bang']['lech']] + [['GRIM', z['vi_tri'], z['trich'], f"với N = {z['N']} chỉ có thể là {vn(z['gan_nhat'][0])} hoặc {vn(z['gan_nhat'][1])}, nếu đại lượng là số nguyên"] for z in s['grim']['lech']] + [['p = 0,000', z['vi_tri'], z['trich'], 'ghi p < 0,001; lỗi trình bày'] for z in s['p_khong']] + ([['Cỡ mẫu', '; '.join(v[0] for v in ck.values()), ', '.join(f'N = {u}' for u in ck), 'Có thể hợp lệ (mẫu dự kiến, mẫu thu được); cần đối chiếu'] ] if len(ck) > 1 else [])
        self.bang(['Loại', 'Vị trí', 'Ghi trong bài', 'Tính lại / nhận xét'], ds, [2.8, 3.4, 5, 4.8], 15, '6', day_du=[(z[1], f'{z[0]}: {z[2]} → {z[3]}') for z in ds])
        cb = self.k['tong_hop']['canh_bao_so_lieu']; self.doan('Cảnh báo số liệu (độc lập với mức dấu vết AI): ' + ('; '.join(cb) + '. Yêu cầu giải trình bằng dữ liệu gốc.' if cb else KHONG + '.'), bool(cb))

    def cau_hoi(self):
        k = self.k; o = []; s = k['so_lieu']
        for z in sorted([z for z in k['doan_do'] if z['muc'] in ('vừa', 'nghiêm') or z['nghi_tc']], key=lambda z: -z['diem'])[:3]: o.append(f"{z['chuong']}, đoạn {z['tu']}-{z['den']} (\"{rut(z['trich'], 90)}\"): đoạn này muốn nói điều gì, dựa vào kết quả hay nguồn nào? Mời nói lại bằng lời của mình.")
        if any(z.startswith(('Dấu vết', 'Thao túng', 'Câu giống', 'Chữ ẩn', 'Trích dẫn AI')) for z in k['tong_hop']['nhom']): o.append('Mục 2 ghi nhận dấu vết trong tệp. Các chỗ đó từ đâu ra, đã dùng công cụ nào, cho phần nào?')
        for z in [z for z in k.get('tltk', []) if z['kq'].startswith(('Không tìm', 'DOI', 'PMID'))][:2]: o.append(f"Tài liệu số {z['so']} (\"{rut(z['dong'], 90)}\"): đọc ở đâu, có toàn văn không?")
        for z in s['ktc_p']['lech'][:1]: o.append(f"{z['vi_tri']}: \"{z['trich']}\". Phép kiểm nào cho giá trị p này? Mở số liệu gốc chạy lại được không?")
        for z in s['phan_tram']['sai'][:1]: o.append(f"{z['vi_tri']}: \"{z['trich']}\" tính lại ra {vn(float(z['dung']))}%. Mẫu số đúng là bao nhiêu?")
        n = next(iter(s['co_mau_khai']), None) or next(iter(s['co_mau']), None)
        return o + [(f'Cỡ mẫu {n}: ' if n else 'Cỡ mẫu: ') + 'ai thu thập số liệu, ở đâu, bao nhiêu phiếu bị loại và vì sao?', 'Chọn một bảng ở chương Kết quả: mở tệp số liệu gốc và chạy lại bảng đó.', 'Anh/chị có dùng AI, dịch máy, công cụ sửa câu chữ không? Ở phần nào, dùng ra sao, đã khai báo chưa?']

_KHUON = {'chi_so_moi': dict, 'viet_lai': dict, 'tep': str, 'sha256': str, 'phien_ban': str, 'giam_sat': dict, 'ky_thuat': dict, 'truc_tiep': list, 'ky_tu': dict, 'doan_do': list, 'may': dict, 'cau_truc': list, 'cum': list, 'ho_so': dict, 'theo_chuong': dict, 'so_lieu': dict, 'trich_dan': dict, 'tong_hop': dict}
_CON = {'tong_hop': {'muc': int, 'ten': str, 'nhom': dict, 'sau_nhom': list, 'canh_bao_so_lieu': list}, 'giam_sat': {'nguoi_chay': str, 'thoi_diem': str, 'bam_script': str, 'bam_mo_hinh': str, 'bam_tep_goc': str, 'xoa_truoc': str}, 'may': {'so_doan': int, 'vuot': dict, 'ty_le': dict}, 'ky_tu': {'an': list, 'gia_dang': list, 'khoang_trang': dict}, 'so_lieu': {'phan_tram': dict, 'ktc_p': dict, 'bang': dict, 'tong_phan_tram': dict}}
def kiem_khuon(k):
    """Danh sách chỗ thiếu hoặc sai kiểu trong ket_qua.json; rỗng là đọc được."""
    if not isinstance(k, dict): return ['tệp không phải một đối tượng JSON']
    o = [f'{a}: ' + ('thiếu' if a not in k else f'phải là {t.__name__}, đang là {type(k[a]).__name__}') for a, t in _KHUON.items() if not isinstance(k.get(a), t)]
    return o + [f'{a}.{b}: thiếu hoặc sai kiểu' for a, v in _CON.items() if isinstance(k.get(a), dict) for b, t in v.items() if not isinstance(k[a].get(b), t)]

def lap(kq, nx=None, ra='Bao_cao.docx', chinh_thuc=False, tep_goc=None):
    try: k = json.loads(pathlib.Path(kq).read_text(encoding='utf-8'))
    except (OSError, ValueError) as e: raise SystemExit(f'Không đọc được {kq}: chạy phan_tich.py trước, hoặc kiểm lại đường dẫn. ({type(e).__name__})')
    if isinstance(k, dict) and 'giam_sat' not in k: raise SystemExit(f"ket_qua.json do bản {k.get('phien_ban', 'cũ')} tạo, chưa có chuỗi giám sát; chạy lại phan_tich.py bản {GS.PHIEN_BAN} rồi lập báo cáo.")
    loi = kiem_khuon(k)
    if loi: raise SystemExit('ket_qua.json hỏng hoặc bị sửa tay, chạy lại phan_tich.py:\n  - ' + '\n  - '.join(loi[:8]))
    thu_muc = os.path.dirname(os.path.abspath(kq)); nk, loi_nk = GS.kiem_nhat_ky(thu_muc)
    if loi_nk and any(os.path.exists(os.path.join(thu_muc, z)) for z in (GS.TEN_NK, GS.TEN_CHOT)): raise SystemExit('Nhật ký giám sát không dùng được: ' + '; '.join(loi_nk) + '. Chạy lại phan_tich.py vào một thư mục mới (--ra).')
    x, da_doc, nhac = N.nap(nx)
    if not nx and x['hanh_chinh']['nganh'] == 'Chưa ghi' and k.get('nganh'): x['hanh_chinh']['nganh'] = k['nganh']  # đã khai --nganh lúc chạy
    if x['hanh_chinh']['nganh'] == 'Ngành khác' and k.get('nganh') != 'Ngành khác' and 'mặc định' in k['giam_sat']['tuy_chon'].get('hieu_chuan', 'mặc định'):
        import phan_tich; k['khoa_van_phong'] = 'Chưa hiệu chuẩn cho ngành này: không kết luận phần văn phong'; k['tong_hop'] = phan_tich.tong_hop(k)
    [print('nhắc:', z, file=sys.stderr) for z in nhac]
    # người đối chiếu không bắt buộc: chưa có thì điều khoản, tên chuẩn bị giữ lại chứ không chặn báo cáo
    goc_x = json.dumps(x, ensure_ascii=False); so_giu = len(x['phap_ly']['dieu_khoan_dan']) if not KS.phap_ly(x)[0] else 0
    if not KS.phap_ly(x)[0]: x = KS.giu_dieu_khoan(x)
    x = KS.giu_chuan(x)
    if so_giu or json.dumps(x, ensure_ascii=False) != goc_x or len(KS.chuan_du(x)) < len(x['phap_ly']['chuan_quoc_te']): print('nhắc: điều khoản, tên văn bản hoặc chuẩn quốc tế chưa có người đối chiếu nên không in, đã thay bằng câu giữ lại', file=sys.stderr)
    loi_gs = GS.kiem(kq, tep_goc, ca_bao_cao=False); thieu = KS.thieu_chinh_thuc(k, x, da_doc, BAO_OAN, loi_gs, GS.ngay_dau(kq))
    cam = [z for z in thieu if 'cách viết bị cấm' in z]
    if cam: raise SystemExit('Không xuất báo cáo, kể cả bản sơ bộ, khi lời văn có câu kết tội hoặc phần trăm AI:\n  - ' + '\n  - '.join(cam))
    if chinh_thuc and thieu: raise SystemExit('CHƯA ĐỦ ĐIỀU KIỆN xuất báo cáo chính thức:\n  - ' + '\n  - '.join(thieu) + '\nBỏ --chinh-thuc để ra bản sơ bộ.')
    b = GS.bam(kq); ra = str(ra); cha = os.path.dirname(os.path.abspath(ra))
    if not ra.lower().endswith('.docx'): raise SystemExit(f'Tên báo cáo phải có đuôi .docx: {ra}')
    if not os.path.isdir(cha): GS.thu_muc_rieng(cha)
    try: v = BaoCao(k, x, da_doc, chinh_thuc, thieu, b, nk[-1]['ma'] if nk else '', loi_gs).lap()
    except (KeyError, TypeError, IndexError, AttributeError, ValueError) as e: raise SystemExit(f'ket_qua.json thiếu dữ liệu để lập báo cáo ({type(e).__name__}: {e}); chạy lại phan_tich.py.')
    try: v.save(ra)
    except OSError as e: raise SystemExit(f'Không ghi được {ra}: {e.strerror}. Đóng tệp nếu đang mở trong Word, kiểm quyền ghi.')
    GS.rieng(ra)
    if nx: GS.rieng(nx)
    GS.ghi(thu_muc, 'bao_cao_chinh_thuc' if chinh_thuc else 'bao_cao_so_bo', bam_ket_qua=b, bam_nhan_xet=GS.bam(nx) if nx else '', duong_dan_nhan_xet=os.path.abspath(nx) if nx else '', tep_bao_cao=os.path.basename(ra), duong_dan_bao_cao=os.path.abspath(ra), bam_bao_cao=GS.bam(ra)); return ra

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('kq'); p.add_argument('nx', nargs='?'); p.add_argument('-o', default='Bao_cao.docx'); p.add_argument('--chinh-thuc', action='store_true', help='chỉ xuất khi đủ điều kiện'); p.add_argument('--khoa-hmac', help='tệp khóa đã dùng khi chạy phan_tich.py'); p.add_argument('--tep-goc', help='đường dẫn tệp luận văn gốc, nếu đã chuyển chỗ sau khi chạy'); a = p.parse_args(); GS.dat_khoa(a.khoa_hmac); print(lap(a.kq, a.nx, a.o, a.chinh_thuc, a.tep_goc)); print('Mã dòng cuối của nhật ký:', GS.kiem_nhat_ky(os.path.dirname(os.path.abspath(a.kq)))[0][-1]['ma']); print('Muốn kiểm lại về sau: xuất phiếu bằng giam_sat.py --phieu và giao người khác giữ.' + ('' if GS.KHOA else ' Nhật ký không có khóa bí mật nên tự nó không chứng minh được là chưa bị dựng lại.'))
