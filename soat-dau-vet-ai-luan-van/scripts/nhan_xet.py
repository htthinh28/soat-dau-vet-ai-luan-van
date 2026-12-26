#!/usr/bin/env python3
"""Kiểm nhan_xet.json theo assets/nhan_xet.schema.json và điền giá trị mặc định. Không cần thư viện ngoài.
  python3 nhan_xet.py nhan_xet.json            kiểm, in lỗi và cảnh báo
  python3 nhan_xet.py --mau nhan_xet.json      tạo tệp trống đủ trường để điền"""
import pathlib, json, os, sys, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import giam_sat as GS
for _s in (sys.stdout, sys.stderr):  # cửa sổ lệnh Windows mặc định không in được tiếng Việt
    if hasattr(_s, 'reconfigure'): _s.reconfigure(encoding='utf-8', errors='replace')
SCHEMA = json.loads(pathlib.Path(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'nhan_xet.schema.json')).read_text(encoding='utf-8'))
_LOAI = {'object': dict, 'array': list, 'string': str, 'integer': int, 'boolean': bool, 'null': type(None)}

def _dung_loai(v, t): return any(isinstance(v, _LOAI[z]) and not (z == 'integer' and isinstance(v, bool)) for z in ([t] if isinstance(t, str) else t))

def dien(v, s, cho='nhan_xet', loi=None, nhac=None):
    """Trả bản đã điền đủ; thiếu hoặc để trống thì lấy mặc định; sai kiểu, sai giá trị thì ghi lỗi."""
    if v is None and 'null' not in ([s['type']] if isinstance(s['type'], str) else s['type']): v = copy.deepcopy(s.get('default', ''))
    if not _dung_loai(v, s['type']): loi.append(f"{cho}: phải là {s['type']}, đang là {type(v).__name__}"); return copy.deepcopy(s.get('default', ''))
    if s['type'] == 'object':
        for k in v:
            if k not in s['properties']: nhac.append(f'{cho}.{k}: không có trong khuôn, bị bỏ qua (kiểm lại chính tả tên trường)')
        for k in s.get('required', []):
            if k not in v: nhac.append(f'{cho}.{k}: thiếu, đã điền mặc định')
        return {k: dien(v.get(k), t, f'{cho}.{k}', loi, nhac) for k, t in s['properties'].items()}
    if s['type'] == 'array': return [dien(z, s['items'], f'{cho}[{i + 1}]', loi, nhac) for i, z in enumerate(v)]
    if isinstance(v, str) and not v.strip(): v = s.get('default', '')
    if 'enum' in s and v not in s['enum']: loi.append(f"{cho}: giá trị {v!r} không hợp lệ, chỉ nhận {s['enum']}"); return s.get('default')
    return v

def cu(v):
    """Đọc được tệp nhận xét viết cho bản 1.x (suc_nang, loai_tru)."""
    v = copy.deepcopy(v)
    for z in v.get('phat_hien') or []:
        if isinstance(z, dict) and 'suc_nang' in z:
            t = str(z.pop('suc_nang')).strip().lower(); z.setdefault('muc_do', {'mạnh': 'nặng', 'trung bình': 'vừa', 'yếu': 'nhẹ'}.get(t, t))
    bm = v.get('hanh_chinh', {}).pop('bao_mat', None) if isinstance(v.get('hanh_chinh'), dict) else None  # bản 2.0
    if bm and 'du_lieu' not in v: v['du_lieu'] = dict(an_danh_hoan_toan='ẩn danh' in bm)
    if 'loai_tru' in v: v['giai_thich'] = (v.get('giai_thich') or []) + [dict(tinh_huong=str(z), trang_thai='Đã xét') for z in v.pop('loai_tru') or []]
    return v

def nap(tep=None):
    """-> (nhận xét đủ trường, có đọc bằng mắt không, danh sách nhắc). Sai kiểu dữ liệu thì dừng với lời báo rõ."""
    if tep:
        try: v = json.loads(pathlib.Path(tep).read_text(encoding='utf-8-sig'))
        except (OSError, ValueError) as e: raise SystemExit(f'Không đọc được {tep}: {e}')
        if not isinstance(v, dict): raise SystemExit(f'{tep}: phải là một đối tượng JSON.')
        v = cu(v)
    else: v = {}
    loi, nhac = [], []; r = dien(v, SCHEMA, 'nhan_xet', loi, nhac)
    if loi: raise SystemExit('nhan_xet.json chưa hợp lệ:\n  - ' + '\n  - '.join(loi))
    return r, 'phat_hien' in v, nhac

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'): print(__doc__); sys.exit(0 if a else 2)
    if len(a) == 2 and a[0] == '--mau':
        if os.path.exists(a[1]): raise SystemExit(f'{a[1]} đã có, không ghi đè.')
        r = nap()[0]; r.pop('phat_hien'); pathlib.Path(a[1]).write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8'); GS.rieng(a[1]); print('Đã tạo', a[1], '(chưa có phat_hien: thêm vào sau khi đã đọc bằng mắt)')
    elif len(a) == 1:
        r, doc, nhac = nap(a[0]); print('Hợp lệ.', 'Có' if doc else 'Chưa có', 'phần đọc bằng mắt.'); [print('  nhắc:', z) for z in nhac]
    else: raise SystemExit(__doc__)
