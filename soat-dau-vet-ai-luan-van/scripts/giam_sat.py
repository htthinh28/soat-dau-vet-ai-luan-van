#!/usr/bin/env python3
"""Chuỗi giám sát: ghi ai chạy, lúc nào, bản nào, mã băm nào; nhật ký nối mã băm; nhắc tệp quá hạn lưu.
  python3 giam_sat.py --kiem thu_muc_ket_qua [--tep-goc luan_van.docx]   băm lại nhật ký, ket_qua.json, tệp gốc, mô hình, bộ script, báo cáo, nhan_xet.json
  python3 giam_sat.py --het-han thu_muc                                  liệt kê mọi tệp quá hạn lưu (chỉ liệt kê, không xóa)
Giới hạn: chuỗi băm không có khóa bí mật. Người có quyền ghi vào thư mục vẫn dựng lại được cả nhật ký; muốn chặn thì chép mã dòng cuối (in ở mục 10.3) vào biên bản ký tay hoặc ký số có dấu thời gian."""
import datetime, hashlib, json, os, pathlib, platform, sys
for _s in (sys.stdout, sys.stderr):  # cửa sổ lệnh Windows mặc định không in được tiếng Việt
    if hasattr(_s, 'reconfigure'): _s.reconfigure(encoding='utf-8', errors='replace')
PHIEN_BAN = '3.2'; LUU_NGAY = 90
BANNER = 'Đây là kết quả sàng lọc kỹ thuật, không phải kết luận cuối cùng về việc sử dụng AI hay vi phạm liêm chính. Quyết định thuộc về hội đồng sau khi xem xét giải trình của tác giả và bằng chứng gốc.'
GOC = pathlib.Path(__file__).resolve().parent.parent; TEN_NK = 'nhat_ky.jsonl'; TEN_CHOT = 'nhat_ky.chot'
bam = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
luc = lambda: datetime.datetime.now().astimezone().isoformat(timespec='seconds')

def _bam_nhieu(v):
    h = hashlib.sha256()
    for p in v: h.update(p.name.encode()); h.update(p.read_bytes().replace(b'\r\n', b'\n'))
    return h.hexdigest()
def bam_script(): return _bam_nhieu(sorted((GOC / 'scripts').glob('*.py')) + [GOC / 'assets' / 'nhan_xet.schema.json'])
def bam_tai_lieu():
    """Mã băm phần hướng dẫn người và AI làm theo: SKILL.md, references, bộ câu kiểm thử."""
    return _bam_nhieu([p for p in [GOC / 'SKILL.md'] + sorted((GOC / 'references').glob('*.md')) + sorted((GOC / 'assets').glob('*.json')) if p.exists()])
bam_mo_hinh = lambda: bam(GOC / 'assets' / 'mo_hinh.json.gz')

def tao(tep, nguoi_chay='', tuy_chon=None, luu_ngay=LUU_NGAY):
    n = datetime.datetime.now().astimezone()
    return dict(phien_ban=PHIEN_BAN, bam_mo_hinh=bam_mo_hinh(), bam_script=bam_script(), bam_tai_lieu=bam_tai_lieu(), bam_tep_goc=bam(tep), dung_luong=os.path.getsize(tep), nguoi_chay=nguoi_chay.strip() or 'Chưa ghi',
                thoi_diem=n.isoformat(timespec='seconds'), tuy_chon=tuy_chon or {}, python=platform.python_version(), luu_ngay=luu_ngay, xoa_truoc=(n + datetime.timedelta(days=luu_ngay)).strftime('%d/%m/%Y'))

def _doc(p):
    v = [json.loads(z) for z in pathlib.Path(p).read_text(encoding='utf-8').splitlines() if z.strip()]
    if not all(isinstance(z, dict) for z in v): raise ValueError('dòng nhật ký không phải đối tượng JSON')
    return v

_ma = lambda d: hashlib.sha256(json.dumps({k: v for k, v in d.items() if k != 'ma'}, ensure_ascii=False, sort_keys=True).encode()).hexdigest()

def kiem_nhat_ky(thu_muc):
    """-> (các dòng, lỗi). Soát từng dòng, thứ tự, và tệp chốt (số dòng, mã dòng cuối) để thấy đoạn đuôi bị cắt."""
    d = pathlib.Path(thu_muc); p, c = d / TEN_NK, d / TEN_CHOT
    if not p.exists(): return [], (['nhật ký đã bị xóa nhưng tệp chốt còn'] if c.exists() else ['không có nhật ký nhat_ky.jsonl cạnh ket_qua.json'])
    try: v = _doc(p)
    except (ValueError, OSError): return [], ['nhật ký hỏng, không đọc được']
    truoc = ''
    for i, z in enumerate(v, 1):
        if z.get('stt') != i or z.get('truoc') != truoc or z.get('ma') != _ma(z): return v, [f'nhật ký bị sửa hoặc thiếu ở dòng {i}']
        truoc = z['ma']
    try: q = json.loads(c.read_text(encoding='utf-8'))
    except (OSError, ValueError): return v, ['thiếu hoặc hỏng tệp chốt nhat_ky.chot, không biết nhật ký có bị cắt đuôi không']
    if not isinstance(q, dict) or q.get('so_dong') != len(v) or q.get('ma_cuoi') != truoc: return v, [f"nhật ký bị cắt hoặc thêm dòng ngoài công cụ (tệp chốt ghi {q.get('so_dong') if isinstance(q, dict) else '?'} dòng, còn {len(v)})"]
    return v, []

def ghi(thu_muc, viec, **k):
    """Thêm một dòng vào nhat_ky.jsonl; mỗi dòng mang mã băm của dòng trước nên sửa, xóa giữa chừng sẽ lộ. Nhật ký đã hỏng thì dừng, không nối tiếp để khỏi che lỗi."""
    t = pathlib.Path(thu_muc); p = t / TEN_NK; cu = []
    if p.exists() or (t / TEN_CHOT).exists():
        cu, l = kiem_nhat_ky(t)
        if l: raise SystemExit(f'Không ghi tiếp vào nhật ký: {"; ".join(l)}. Giữ nguyên thư mục này làm bằng chứng và chạy lại vào thư mục mới (--ra).')
    d = dict(stt=len(cu) + 1, luc=luc(), viec=viec, **k, truoc=cu[-1]['ma'] if cu else ''); d['ma'] = _ma(d)
    try:
        with open(p, 'a', encoding='utf-8') as f: f.write(json.dumps(d, ensure_ascii=False) + '\n')
        (t / TEN_CHOT).write_text(json.dumps(dict(so_dong=d['stt'], ma_cuoi=d['ma'])), encoding='utf-8')
    except OSError as e: raise SystemExit(f'Không ghi được nhật ký vào {t}: {e.strerror}. Kiểm quyền ghi của thư mục.')
    rieng(p); rieng(t / TEN_CHOT); return d

def rieng(p):
    """Chỉ chủ tệp đọc được (Linux, macOS). Trên Windows phải đặt quyền thư mục bằng tay."""
    try: os.chmod(p, 0o700 if os.path.isdir(p) else 0o600)
    except OSError: pass

def thu_muc_rieng(t):
    """Tạo thư mục kết quả chỉ chủ mở được. Thư mục có sẵn thì không đổi quyền, chỉ nhắc nếu người khác đọc được."""
    t = pathlib.Path(t)
    if not t.exists():
        try: t.mkdir(parents=True)
        except OSError as e: raise SystemExit(f'Không tạo được thư mục {t}: {e.strerror}')
        rieng(t); return ''
    if not t.is_dir(): raise SystemExit(f'{t} không phải thư mục.')
    return f'Thư mục {t} đang cho người khác trên máy đọc; nên dùng thư mục mới (--ra) hoặc đặt quyền riêng.' if os.name == 'posix' and t.stat().st_mode & 0o077 else ''

def ngay_dau(kq):
    """Ngày đầu tiên chạy phân tích đúng tệp gốc này, theo nhật ký; None nếu không có."""
    try: h = json.loads(pathlib.Path(kq).read_text(encoding='utf-8'))['giam_sat']['bam_tep_goc']; return min(datetime.datetime.fromisoformat(z['luc']).date() for z in kiem_nhat_ky(pathlib.Path(kq).parent)[0] if z.get('viec') == 'phan_tich' and z.get('bam_tep_goc') == h)
    except (OSError, ValueError, KeyError, TypeError): return None

def kiem(kq, tep_goc=None, ca_bao_cao=True):
    """-> danh sách lỗi; rỗng là nguyên vẹn. Băm lại mọi thứ có mã trong nhật ký, không chỉ ket_qua.json."""
    kq = pathlib.Path(kq); v, l = kiem_nhat_ky(kq.parent)
    if l: return l
    chay = [d for d in v if d.get('viec') == 'phan_tich' and d.get('tep_ket_qua') == kq.name]
    if not chay: return ['nhật ký không có lần chạy nào cho tệp này']
    if not kq.is_file(): return [f'không thấy {kq.name}']
    c = chay[-1]; o = []
    if c.get('bam_ket_qua') != bam(kq): o.append('ket_qua.json đã bị sửa sau khi chạy')
    ung = [pathlib.Path(tep_goc)] if tep_goc else [pathlib.Path(z) for z in (c.get('duong_dan_goc'),) if z] + [kq.parent / str(c.get('ten_tep_goc') or '\0')]
    co = next((z for z in ung if '\0' not in str(z) and z.is_file()), None)
    if not co: o.append('không thấy tệp luận văn gốc để băm lại (đặt cạnh ket_qua.json hoặc dùng --tep-goc)')
    elif bam(co) != c.get('bam_tep_goc'): o.append('tệp luận văn gốc đã khác lúc chạy')
    if c.get('bam_mo_hinh') != bam_mo_hinh(): o.append('mô hình điểm máy đã khác lúc chạy; chạy lại phan_tich.py')
    if c.get('bam_script') != bam_script(): o.append('bộ script đã khác lúc chạy; chạy lại phan_tich.py')
    if ca_bao_cao:
        cuoi = {}
        for d in v:
            if str(d.get('viec', '')).startswith('bao_cao'):
                for a, b in (('duong_dan_bao_cao', 'bam_bao_cao'), ('duong_dan_nhan_xet', 'bam_nhan_xet')):
                    if d.get(a) and d.get(b): cuoi[d[a]] = d[b]
        for t, h in cuoi.items():
            t = pathlib.Path(t); t = t if t.is_file() else kq.parent / t.name
            if not t.is_file(): o.append(f'không thấy {t.name} để băm lại')
            elif bam(t) != h: o.append(f'{t.name} đã khác lúc xuất báo cáo')
    return o

def het_han(thu_muc):
    """Mọi tệp có nội dung luận văn hoặc thông tin cá nhân: ket_qua, nhan_xet, báo cáo, nhật ký. Hết hạn tính từ chính ngày "xóa trước"."""
    o = []; nay = datetime.date.today(); g = pathlib.Path(thu_muc)
    if not g.is_dir(): raise SystemExit(f'Không thấy thư mục {g}')
    da = set()
    for p in sorted(g.rglob('ket_qua*.json')):
        try: h = datetime.datetime.strptime(json.loads(p.read_text(encoding='utf-8'))['giam_sat']['xoa_truoc'], '%d/%m/%Y').date()
        except (OSError, ValueError, KeyError, TypeError): o.append((str(p), 'không ghi hạn lưu')); da.add(p); continue
        v, _ = kiem_nhat_ky(p.parent); kem = {pathlib.Path(d[a]) for d in v for a in ('duong_dan_bao_cao', 'duong_dan_nhan_xet') if d.get(a)}
        kem = {q if q.is_file() else p.parent / q.name for q in kem} | set(p.parent.glob('nhan_xet*.json')) | {p.parent / TEN_NK, p.parent / TEN_CHOT} | set(p.parent.glob('*ao_cao*.docx'))
        nhom = [p] + sorted(q for q in kem if q.is_file()); da |= set(nhom)
        if h <= nay: o += [(str(q), f'quá hạn lưu, phải xóa từ {h:%d/%m/%Y}') for q in nhom]
    o += [(str(p), 'không ghi hạn lưu') for m in ('nhan_xet*.json', '*ao_cao*.docx', TEN_NK) for p in sorted(g.rglob(m)) if p not in da]
    return o

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--kiem'] and (len(a) == 2 or (len(a) == 4 and a[2] == '--tep-goc')):
        l = kiem(pathlib.Path(a[1]) / 'ket_qua.json', a[3] if len(a) == 4 else None); print('Nguyên vẹn (nhật ký, ket_qua.json, tệp gốc, mô hình, bộ script, báo cáo và nhan_xet.json khớp mã đã ghi).' if not l else 'CẢNH BÁO: ' + '; '.join(l)); sys.exit(bool(l))
    elif len(a) == 2 and a[0] == '--het-han':
        v = het_han(a[1]); [print(x, '|', y) for x, y in v]; print(f'{len(v)} tệp cần xem lại. Công cụ không tự xóa.')
    else: raise SystemExit(__doc__)
