#!/usr/bin/env python3
"""Một lệnh cho cả việc soát xét dấu vết AI:
  python3 soat.py luan_van.docx [bai_khac.pdf ...]
Tự cài thư viện còn thiếu, tự dò mạng, tự nhận ngành, tự lập báo cáo Word 10 mục. Không phải khai gì.
Màn hình chỉ in số liệu và vị trí, không in câu nào của bài. Cần thêm tùy chọn thì dùng phan_tich.py."""
import sys
if sys.version_info < (3, 8): sys.exit('May nay dang dung Python %d.%d, can ban 3.8 tro len. Cach nhanh: dua tep .skill va bai can soat cho tro ly AI chay duoc ma, khong phai cai gi.' % sys.version_info[:2])
import collections, importlib.util, json, os, pathlib, re, subprocess
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D0)
THU_VIEN = (('docx', 'python-docx'), ('pypdf', 'pypdf'), ('pymupdf', 'pymupdf'))
DUOI = ('.docx', '.pdf', '.txt', '.md')
_TU_NGANH = re.compile(r'bệnh nhân|người bệnh|bệnh viện|lâm sàng|chẩn đoán|điều trị|triệu chứng|\bthuốc\b|dược|y tế|sức kh[ỏo][eẻ]|xét nghiệm|điều dưỡng|bệnh lý|phẫu thuật|\bbệnh\b', re.I)
NGUONG_NGANH = 10  # từ khối sức khỏe trên 1.000 tiếng: 49 luận văn, tài liệu y dược thấp nhất 23,9; một khóa luận tin học 0,6

def cai_thu_vien(can=THU_VIEN, chay=subprocess.run):
    """Cài thư viện còn thiếu. -> danh sách vẫn thiếu. Không cài được thì chạy tiếp với những gì đang có."""
    co = lambda m: importlib.util.find_spec(m) is not None
    thieu = [g for m, g in can if not co(m)]
    if not thieu: return []
    print('Đang tự cài thư viện còn thiếu:', ', '.join(thieu), flush=True)
    for g in thieu:
        for them in ([], ['--user'], ['--user', '--break-system-packages']):
            try: r = chay([sys.executable, '-m', 'pip', 'install', '-q', '--disable-pip-version-check', *them, g], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
            except (OSError, subprocess.SubprocessError): break
            if r.returncode == 0: break
    importlib.invalidate_caches()
    try:
        import site; p = site.getusersitepackages()
        if os.path.isdir(p) and p not in sys.path: sys.path.append(p)
    except (ImportError, AttributeError): pass
    return [g for m, g in can if not co(m)]

def co_mang():
    import urllib.error, urllib.request
    try: urllib.request.urlopen('https://api.crossref.org/works?rows=0', timeout=8).close(); return True
    except urllib.error.HTTPError as e: return e.code in (429, 500, 502, 503)
    except Exception: return False

def nhan_nganh(tep):
    """-> 'y-khoa', 'khac', hoặc None khi bài quá ngắn để đoán. Đoán nhầm sang 'khac' chỉ làm khóa phần văn phong, không gây báo oan."""
    import doc_tai_lieu as D
    t = ' '.join(x['t'] for x in D.van_xuoi(D.doc(tep))); n = len(D.tok(t))
    return None if n < 1500 else 'y-khoa' if len(_TU_NGANH.findall(t)) / n * 1000 >= NGUONG_NGANH else 'khac'

def tom_tat(k):
    """Vài dòng số liệu đủ để viết câu trả lời, không có câu trích nào của bài."""
    t = k['tong_hop']; o = ['KẾT LUẬN A (dấu vết công cụ AI): ' + t['ten']]; o += [f'  - {a}: {b}' for a, b in t['nhom'].items()]
    v = [x for x in sorted(k['doan_do'], key=lambda z: -z['diem']) if x['muc'] in ('vừa', 'nghiêm')][:8]
    if v and not k['khoa_van_phong']: o.append('  - Đoạn nên đọc lại: ' + '; '.join(f"{x['chuong']} đoạn {x['tu']}-{x['den']}" for x in v))
    if k['khoa_van_phong']: o.append('  - ' + k['khoa_van_phong'])
    o.append('KẾT LUẬN B (liêm chính, độc lập với AI), chỗ cần xem lại:'); r = k['trich_dan']; b = []
    if not r['so_tai_lieu']: b.append('Không thấy danh mục tài liệu tham khảo trong tệp')
    elif k.get('tra_mang'):
        n = collections.OrderedDict()
        het = [z['so'] for z in k['tltk'] if 'giây dành cho việc tra' in z.get('ghi_chu', '')]
        if het: b.append(f'Chưa kịp tra {len(het)} mục; chạy phan_tich.py với --tra-mang để tra hết')
        for z in k['tltk']:
            if z['so'] not in het and not z['kq'].startswith('Khớp'): n.setdefault(z['kq'], []).append(z['so'])
        b += [f"{a}: {len(c)} mục" + ('' if len(c) > 15 else ' (số ' + ', '.join(map(str, c)) + ')') for a, c in n.items()] + [f"Đã bị rút: số {', '.join(str(z['so']) for z in k['tltk'] if z.get('rut'))}"] * any(z.get('rut') for z in k['tltk'])
    else: b.append('Tài liệu tham khảo chưa tra vì không có mạng')
    so = lambda c: ', '.join(map(str, c[:15])) + ('…' if len(c) > 15 else '')
    if r.get('khong_duoc_trich'): b.append('Có trong danh mục nhưng không thấy trích: số ' + so(r['khong_duoc_trich']))
    if r.get('khong_co_trong_danh_muc'): b.append('Trích nhưng không có trong danh mục: ' + so(r['khong_co_trong_danh_muc']))
    b += list(t['canh_bao_so_lieu'])
    return o + [f'  - {z}' for z in b or ['Không ghi nhận ở những phép đã kiểm']] + [f"Hình trong tệp: {k['ky_thuat'].get('so_anh', 'không đếm được')} (máy không đọc chữ trong hình)."]

def soat(tep, mang, ra=None):
    """-> đường dẫn báo cáo, hoặc '' nếu chưa lập được."""
    ra = ra or os.path.join(os.getcwd(), 'ket_qua_' + (re.sub(r'[^\w-]+', '_', pathlib.Path(tep).stem).strip('_')[:60] or 'bai')); ng = nhan_nganh(tep)
    r = subprocess.run([sys.executable, os.path.join(D0, 'phan_tich.py'), tep, '--ra', ra, *(['--nganh', ng] if ng else []), *(['--tra-mang', '--han-tra', '120'] if mang else [])], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8'))
    ra_ = r.stdout.decode('utf-8', 'replace'); loi = r.stderr.decode('utf-8', 'replace').strip(); m = re.search(r'^BÁO CÁO WORD[^:]*: (.+)$', ra_, re.M); kq = os.path.join(ra, 'ket_qua.json')
    if '-> ' not in ra_ or not os.path.exists(kq): print('CHƯA SOÁT ĐƯỢC:', loi.splitlines()[-1] if loi else 'không rõ lý do'); return ''
    print('Ngành (máy tự nhận):', {'y-khoa': 'khối sức khỏe', 'khac': 'ngoài khối sức khỏe', None: 'bài ngắn, chưa nhận được'}[ng]); print('\n'.join(tom_tat(json.loads(pathlib.Path(kq).read_text(encoding='utf-8')))))
    if not m: print(loi.splitlines()[-1] if loi else 'CHƯA LẬP ĐƯỢC BÁO CÁO WORD'); return ''
    print('BÁO CÁO WORD:', m[1].strip()); return m[1].strip()

def main(v):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, 'reconfigure'): s.reconfigure(encoding='utf-8', errors='replace')
    if not v or v[0] in ('-h', '--help'): print(__doc__); return 0 if v else 2
    tep = [z for z in v if os.path.isfile(z)]; sai = [z for z in v if z not in tep]
    if sai: print('Không thấy tệp:', ', '.join(sai))
    la = [z for z in tep if not z.lower().endswith(DUOI)]
    if la: print('Chưa đọc được loại tệp này, hãy lưu lại thành .docx hoặc .pdf:', ', '.join(map(os.path.basename, la)))
    tep = [z for z in tep if z not in la]
    if not tep: return 2
    con = cai_thu_vien()
    if con: print('Không tự cài được:', ', '.join(con), '; vẫn chạy phần làm được.')
    import giam_sat as GS
    mang = co_mang(); print(GS.BANNER); print(GS.MUC_DICH); bc = []; da = set()
    for z in tep:
        print('\n==', os.path.basename(z)); ra = None; g = re.sub(r'[^\w-]+', '_', pathlib.Path(z).stem)
        if g in da: ra = os.path.join(os.getcwd(), f'ket_qua_{g[:60]}_{len(da) + 1}')
        da.add(g)
        try: bc.append(soat(z, mang, ra))
        except SystemExit as e: print('CHƯA SOÁT ĐƯỢC:', e); bc.append('')
    print('\nXong', sum(map(bool, bc)), '/', len(bc), 'bài. Đây là bản sơ bộ, chưa có người đọc bằng mắt. Báo cáo có trích nguyên văn bài, không đưa lên nơi công khai.'); return 0 if all(bc) else 1

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
