#!/usr/bin/env python3
"""Tổng hợp điểm thẩm định của nhiều AI: python3 tong_hop_diem.py <thư mục skill> diem_1.json diem_2.json diem_3.json
Tính lại tổng, loại bản thiếu bằng chứng, chốt ĐẠT hoặc KHÔNG ĐẠT. Thoát mã 0 khi đạt."""
import hashlib, json, pathlib, re, sys
NGUONG, SO_HANG, SO_CA = 95, 3, 12
T = {m['ma']: m for m in json.loads((pathlib.Path(__file__).resolve().parent / 'thang_diem.json').read_text(encoding='utf-8'))['tieu_chi']}
TEP = ('SKILL.md', 'scripts/phan_tich.py', 'assets/mo_hinh.json.gz')
la_so = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)

def xet(k, goc):
    """-> (tổng, lý do bản chấm không hợp lệ, lý do skill rớt)"""
    hong, rot = [], []; v = k.get('tham_dinh_vien') or {}; d = {}
    if not str(v.get('mo_hinh', '')).strip() or not str(v.get('hang', '')).strip(): hong.append('thiếu tên mô hình hoặc hãng')
    if v.get('chay_duoc_ma') is not True: hong.append('không chạy được mã: chỉ có giá trị góp ý')
    for t in TEP:
        if str((k.get('bam') or {}).get(t, '')).lower() != hashlib.sha256((goc / t).read_bytes()).hexdigest(): hong.append(f'mã băm {t} sai: chấm nhầm bản hoặc không tính thật')
    m = re.search(r'(\d+)/(\d+)', str(k.get('dong_tu_kiem', '')))
    if not m: hong.append('không có dòng TỔNG của tu_kiem.py')
    elif m[1] != m[2]: rot.append(f'tự kiểm không đạt hết: {m[0]}')
    ca = [c for c in k.get('ca_doi_khang') or [] if isinstance(c, dict) and all(str(c.get(z, '')).strip() for z in ('dau_vao', 'mong_doi', 'ket_qua')) and isinstance(c.get('dung'), bool)]
    if len(ca) < SO_CA: hong.append(f'mới có {len(ca)}/{SO_CA} ca đối kháng ghi đủ')
    if any('báo oan' not in str(c.get('loai')) for c in ca) + any('báo oan' in str(c.get('loai')) for c in ca) < 2: hong.append('ca đối kháng phải có cả loại phải bắt và loại dễ báo oan')
    for z in k.get('diem') or []:
        ma = z.get('ma')
        if ma not in T: hong.append(f'mục lạ {ma}'); continue
        if ma in d: hong.append(f'mục {ma} chấm hai lần'); continue
        x, tm = z.get('diem'), T[ma]['toi_da']
        if not la_so(x) or not 0 <= x <= tm: hong.append(f'{ma}: điểm phải từ 0 đến {tm}'); x = 0
        if z.get('chua_kiem'):
            rot.append(f'{ma} chưa kiểm được')
            if x: hong.append(f'{ma}: chưa kiểm mà vẫn cho {x} điểm')
        elif len(str(z.get('bang_chung', '')).strip()) < 20: hong.append(f'{ma}: thiếu bằng chứng')
        if x < tm and not z.get('chua_kiem') and not str(z.get('loi', '')).strip(): hong.append(f'{ma}: trừ điểm mà không nêu lỗi')
        if T[ma]['liet'] and (z.get('liet') or x == 0): rot.append(f'{ma} bị liệt')
        d[ma] = x
    if set(T) - set(d): hong.append('thiếu mục ' + ', '.join(sorted(set(T) - set(d))))
    sai = sum(c['dung'] is False for c in ca)
    if sai and d.get('B2', 0) > T['B2']['toi_da'] - min(sai, T['B2']['toi_da']): hong.append(f'B2: có {sai} ca sai nhưng trừ chưa đủ')
    tong = sum(d.values())
    if tong <= NGUONG: rot.append(f'tổng {tong:g}, chưa trên {NGUONG}')
    return tong, hong, rot

def main(a):
    if len(a) < 2: raise SystemExit(__doc__)
    goc = pathlib.Path(a[0]); hang = {}; dat = True; loi = []
    for p in a[1:]:
        try: k = json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig')); assert isinstance(k, dict)
        except (ValueError, AssertionError): print(f'## {p}\nKHÔNG HỢP LỆ: không phải JSON đúng khuôn\n'); dat = False; continue
        t, h, r = xet(k, goc); v = k.get('tham_dinh_vien') or {}; ten = str(v.get('hang', '')).strip().lower()
        print(f"## {v.get('mo_hinh')} ({v.get('hang')}): {t:g}/100 → {'KHÔNG HỢP LỆ' if h else 'KHÔNG ĐẠT' if r else 'ĐẠT'}"); [print('  - bản chấm:', z) for z in h]; [print('  - skill:', z) for z in r]; print()
        if r or h: dat = False
        if not h and 'anthropic' not in ten and 'claude' not in str(v.get('mo_hinh')).lower(): hang[ten] = min(t, hang.get(ten, 100))
        loi += [(z['ma'], v.get('mo_hinh'), z['loi']) for z in k.get('diem') or [] if str(z.get('loi', '')).strip()]
    if loi: print('## Lỗi cần người kiểm lại'); [print(f'  - {m} ({n}): {l}') for m, n, l in sorted(loi, key=lambda z: str(z[0]))]; print()
    if len(hang) < SO_HANG: dat = False; print(f'Mới có {len(hang)}/{SO_HANG} hãng độc lập có bản chấm hợp lệ (không tính Anthropic).')
    print('KẾT LUẬN:', 'ĐẠT, được dùng thử và ra bản sơ bộ. Chưa đủ để dùng cho hội đồng: còn bước thẩm định với người thật.' if dat else 'CHƯA ĐẠT, chưa đưa vào sử dụng.', f'Điểm thấp nhất: {min(hang.values()):g}.' if hang else '')
    return dat
if __name__ == '__main__': sys.exit(not main(sys.argv[1:]))
