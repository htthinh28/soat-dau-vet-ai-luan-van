#!/usr/bin/env python3
"""Chuỗi giám sát: ghi ai chạy, lúc nào, bản nào, mã băm nào; nhật ký nối mã băm; nhắc tệp quá hạn lưu.
  python3 giam_sat.py --kiem thu_muc_ket_qua      kiểm nhật ký và ket_qua.json có bị sửa không
  python3 giam_sat.py --het-han thu_muc           liệt kê ket_qua.json quá hạn lưu (chỉ liệt kê, không xóa)"""
import datetime, hashlib, json, os, pathlib, platform, sys
for _s in (sys.stdout, sys.stderr):  # cửa sổ lệnh Windows mặc định không in được tiếng Việt
    if hasattr(_s, 'reconfigure'): _s.reconfigure(encoding='utf-8', errors='replace')
PHIEN_BAN = '3.0'; LUU_NGAY = 90
BANNER = 'Đây là kết quả sàng lọc kỹ thuật, không phải kết luận cuối cùng về việc sử dụng AI hay vi phạm liêm chính. Quyết định thuộc về hội đồng sau khi xem xét giải trình của tác giả và bằng chứng gốc.'
GOC = pathlib.Path(__file__).resolve().parent.parent; TEN_NK = 'nhat_ky.jsonl'
bam = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
luc = lambda: datetime.datetime.now().astimezone().isoformat(timespec='seconds')

def bam_script():
    h = hashlib.sha256()
    for p in sorted((GOC / 'scripts').glob('*.py')) + [GOC / 'assets' / 'nhan_xet.schema.json']: h.update(p.name.encode()); h.update(p.read_bytes().replace(b'\r\n', b'\n'))
    return h.hexdigest()

def tao(tep, nguoi_chay='', tuy_chon=None, luu_ngay=LUU_NGAY):
    n = datetime.datetime.now().astimezone()
    return dict(phien_ban=PHIEN_BAN, bam_mo_hinh=bam(GOC / 'assets' / 'mo_hinh.json.gz'), bam_script=bam_script(), bam_tep_goc=bam(tep), dung_luong=os.path.getsize(tep), nguoi_chay=nguoi_chay.strip() or 'Chưa ghi',
                thoi_diem=n.isoformat(timespec='seconds'), tuy_chon=tuy_chon or {}, python=platform.python_version(), luu_ngay=luu_ngay, xoa_truoc=(n + datetime.timedelta(days=luu_ngay)).strftime('%d/%m/%Y'))

def _doc(p):
    v = [json.loads(z) for z in pathlib.Path(p).read_text(encoding='utf-8').splitlines() if z.strip()]
    if not all(isinstance(z, dict) for z in v): raise ValueError('dòng nhật ký không phải đối tượng JSON')
    return v

_ma = lambda d: hashlib.sha256(json.dumps({k: v for k, v in d.items() if k != 'ma'}, ensure_ascii=False, sort_keys=True).encode()).hexdigest()

def ghi(thu_muc, viec, **k):
    """Thêm một dòng vào nhat_ky.jsonl; mỗi dòng mang mã băm của dòng trước nên sửa, xóa giữa chừng sẽ lộ."""
    p = pathlib.Path(thu_muc) / TEN_NK; cu = _doc(p) if p.exists() else []
    d = dict(stt=len(cu) + 1, luc=luc(), viec=viec, **k, truoc=cu[-1]['ma'] if cu else ''); d['ma'] = _ma(d)
    with open(p, 'a', encoding='utf-8') as f: f.write(json.dumps(d, ensure_ascii=False) + '\n')
    rieng(p); return d

def rieng(p):
    """Chỉ chủ tệp đọc được (Linux, macOS). Trên Windows phải đặt quyền thư mục bằng tay."""
    try: os.chmod(p, 0o600)
    except OSError: pass

def kiem(kq):
    """-> danh sách lỗi của nhật ký và ket_qua.json; rỗng là nguyên vẹn."""
    kq = pathlib.Path(kq); p = kq.parent / TEN_NK
    if not p.exists(): return ['không có nhật ký nhat_ky.jsonl cạnh ket_qua.json']
    try: v = _doc(p)
    except ValueError: return ['nhật ký hỏng, không đọc được']
    truoc = ''
    for i, d in enumerate(v, 1):
        if d.get('stt') != i or d.get('truoc') != truoc or d.get('ma') != _ma(d): return [f'nhật ký bị sửa hoặc thiếu ở dòng {i}']
        truoc = d['ma']
    chay = [d for d in v if d.get('viec') == 'phan_tich' and d.get('tep_ket_qua') == kq.name]
    if not chay: return ['nhật ký không có lần chạy nào cho tệp này']
    return [] if chay[-1].get('bam_ket_qua') == bam(kq) else ['ket_qua.json đã bị sửa sau khi chạy']

def het_han(thu_muc):
    o = []; nay = datetime.date.today()
    for p in pathlib.Path(thu_muc).rglob('ket_qua*.json'):
        try: h = datetime.datetime.strptime(json.loads(p.read_text(encoding='utf-8'))['giam_sat']['xoa_truoc'], '%d/%m/%Y').date()
        except (ValueError, KeyError, TypeError): o.append((str(p), 'không ghi hạn lưu')); continue
        if h < nay: o.append((str(p), f'quá hạn từ {h:%d/%m/%Y}'))
    return o

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == '--kiem':
        l = kiem(pathlib.Path(a[1]) / 'ket_qua.json'); print('Nguyên vẹn.' if not l else 'CẢNH BÁO: ' + '; '.join(l)); sys.exit(bool(l))
    elif len(a) == 2 and a[0] == '--het-han':
        v = het_han(a[1]); [print(x, '|', y) for x, y in v]; print(f'{len(v)} tệp cần xem lại. Công cụ không tự xóa.')
    else: raise SystemExit(__doc__)
