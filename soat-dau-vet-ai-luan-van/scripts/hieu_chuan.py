#!/usr/bin/env python3
"""Hiệu chuẩn lại ngưỡng văn phong cho một ngành, một trường.
  python3 hieu_chuan.py thu_muc_luan_van_truoc_12_2022/ --nganh "Luật" -o hieu_chuan_luat.json
Cần từ 20 quyển người viết, bảo vệ trước 12/2022. Mỗi ngưỡng được nâng tới khi quyển cao nhất không quá mốc nền; không bao giờ hạ dưới mặc định.
Kết quả chỉ giữ báo oan ở mức đã thấy trên chính các quyển này: 0 trên 20 quyển vẫn có cận trên khoảng tin cậy 95% là 16,8%."""
import argparse, json, os, pathlib, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import doc_tai_lieu as D, van_phong as V, giam_sat as GS
MOC = dict(rong=.08, vua=.02, nghiem=.01, tc=.02)  # tỷ lệ đoạn vượt tối đa cho phép ở quyển cao nhất; mốc xếp mức là 4% đoạn vừa
def nguong_moi(quyen, md, moc):
    """Ngưỡng nhỏ nhất, không dưới md, sao cho mọi quyển có tỷ lệ đoạn vượt không quá moc."""
    n = md
    for v in quyen:
        s = sorted(v, reverse=True); k = int(moc * len(s))
        if k < len(s): n = max(n, s[k])
    return round(n + 1e-6, 6)
def lam(tep, nganh):
    d = []; t = []; bo = []
    for p in tep:
        try: q = D.doc(str(p)); w = D.cua_so(D.van_xuoi(q))
        except SystemExit as e: bo.append((os.path.basename(p), str(e)[:80])); continue
        if 'canh_bao' in q['ky_thuat'] or len(w) < 8: bo.append((os.path.basename(p), 'lớp chữ hỏng hoặc dưới 8 đoạn')); continue
        d.append([V.diem(x['t'])[0] for x in w]); t.append([V.diem_tc(x['t']) for x in w])
    if len(d) < 20: raise SystemExit(f'Chỉ có {len(d)} quyển dùng được, cần từ 20.' + (' Bỏ: ' + '; '.join(f'{a} ({b})' for a, b in bo[:5]) if bo else ''))
    return dict(mo_ta=f'{nganh}, {len(d)} quyển', nganh=nganh, so_quyen=len(d), so_doan=sum(map(len, d)), bo=len(bo), nguong={k: nguong_moi(d, V.NGUONG[k], MOC[k]) for k in V.NGUONG}, nguong_tc=nguong_moi(t, V.NGUONG_TC, MOC['tc']), nguong_mac_dinh=dict(V.NGUONG, tc=V.NGUONG_TC), bam_mo_hinh=GS.bam_mo_hinh(), luc=GS.luc())
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('thu_muc'); p.add_argument('--nganh', required=True); p.add_argument('-o', default='hieu_chuan.json'); a = p.parse_args()
    v = lam(sorted(x for x in pathlib.Path(a.thu_muc).rglob('*') if x.suffix.lower() in ('.docx', '.pdf', '.txt', '.md')), a.nganh)
    pathlib.Path(a.o).write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding='utf-8'); print(json.dumps(v, ensure_ascii=False, indent=1))
