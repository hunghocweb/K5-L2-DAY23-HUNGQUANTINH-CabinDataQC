"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    gps = re.compile(r"\bGPS\s*[-+]?\d{1,2}\.\d+\s*,\s*[-+]?\d{1,3}\.\d+", re.I)
    for r in L["manifest"]:
        for cot in ("file", "ghi_chu"):
            if bt.search(r[cot]):
                flag("hoso", r["file"], cot, "danh_tinh_ten", "cao", "Ô 2", "Tên người chưa giả danh hóa")
            if gps.search(r[cot]):
                flag("hoso", r["file"], cot, "danh_tinh_gps", "cao", "Ô 2", "Tọa độ GPS chưa loại bỏ")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k, values in THUOC_TINH_PERSON.items() if at.get(k) not in values]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def loi_phieu(p):
    """Ô 2: trả các trường sai của một phiếu đã tìm thấy, đúng người."""
    sai = [k for k in ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi") if p.get(k) != "1"]
    if p.get("nguoi_tick") != "nguoi_tham_gia": sai.append("nguoi_tick")
    if p.get("trang_thai") == "da_rut": sai.append("trang_thai=da_rut")
    return sai


def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        cid = r["consent_id"]
        p = L["phieu"].get(cid)
        if not cid:
            ma, ly_do = "thieu_phieu", "Chưa có consent_id cho dữ liệu real"
        elif p is None:
            ma, ly_do = "phieu_khong_ton_tai", f"Không có phiếu {cid}"
        elif p["person_id"] != r["person_id"]:
            ma, ly_do = "phieu_sai_nguoi", f"{cid}: person_id phiếu khác manifest"
        else:
            sai = loi_phieu(p)
            if not sai:
                continue
            ma, ly_do = "phieu_khong_hop_le", f"{cid}: " + ", ".join(sai)
        flag("hoso", r["file"], "consent_id", ma, "cao", "Ô 2", ly_do)

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    tap_nguoi, phu = defaultdict(set), Counter()
    for r in L["manifest"]:
        split = L["chia_tap"].get(r["file"])
        if split: tap_nguoi[r["person_id"]].add(split)
        if r["source"] != "real":
            if split == "test":
                flag("hoso", r["file"], "split", "synth_trong_test", "cao", "Ô 3", "Synthetic nằm trong test")
        else:
            pk = L["nguoi"].get(r["person_id"], {}).get("phu_kien")
            phu[pk, r["light"]] += 1
    for pid, taps in sorted(tap_nguoi.items()):
        if {"train", "test"} <= taps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3", "Cùng người có dữ liệu ở train và test")
    mt = L["muc_tieu"]
    for pk in mt["hang"]:
        for light in mt["cot"]:
            n = phu[pk, light]
            if n < mt["muc_tieu_moi_o"]:
                flag("hoso", "ma_tran", f"{pk}|{light}", "o_thieu", "tb", "Ô 1", f"{n}/{mt['muc_tieu_moi_o']} clip real")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    nhan = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for clip, frames in L["frames"].items():
        evs = L["events"].get(clip, [])
        for r in frames:
            sai = [f"{k}={r[k]}" for k, values in GIA_TRI.items() if r[k] not in values]
            if sai:
                flag("dms", clip, r["frame"], "gia_tri_khong_hop_le", "cao", "DMS", ", ".join(sai))
        for e in evs:
            s, t = int(e["start"]), int(e["end"])
            if e["event"] not in nhan:
                flag("dms", clip, f"{min(s,t)}-{max(s,t)}", "gia_tri_khong_hop_le", "cao", "DMS", f"event={e['event']}")
                continue
            if t < s:
                continue
            cot, value = nhan[e["event"]]
            trong = [r for r in frames if s <= int(r["frame"]) <= t]
            sai = (any(r["eye"] == "open" for r in trong) if e["event"] == "eyes_closed"
                   else 2 * sum(r[cot] == value for r in trong) < t - s + 1)
            if sai:
                flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS", f"dòng {e['row']}: {e['event']} lệch nhãn {cot}")
        for ten, (cot, value) in nhan.items():
            valid = [e for e in evs if e["event"] == ten and int(e["start"]) <= int(e["end"])]
            for s, t in gop_frame(int(r["frame"]) for r in frames if r[cot] == value):
                if t - s + 1 >= SO_FRAME_TOI_THIEU[ten] and not any(
                        2 * max(0, min(t, int(e["end"])) - max(s, int(e["start"])) + 1) >= t - s + 1 for e in valid):
                    flag("dms", clip, f"{s}-{t}", "frame_thieu_su_kien", "cao", "DMS", f"{cot}={value}, thiếu {ten} phủ ít nhất một nửa")
            for i, a in enumerate(valid):
                for b in valid[i + 1:]:
                    s, t = max(int(a["start"]), int(b["start"])), min(int(a["end"]), int(b["end"]))
                    if s <= t:
                        flag("dms", clip, f"{s}-{t}", "chong_lan", "cao", "DMS", f"{ten}: dòng {a['row']} và {b['row']}")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, frames in L["frames"].items():
        for mat in EAR_DIEM:
            ears = {int(r["frame"]): ear_mat(diem_dung_duoc(L, clip, int(r["frame"])), mat) for r in frames}
            opened = [ears[int(r["frame"])] for r in frames if r["eye"] == "open" and ears[int(r["frame"])] is not None]
            if not opened:
                continue
            baseline = statistics.median(opened)
            suspect = [int(r["frame"]) for r in frames if r["eye"] == "open" and ears[int(r["frame"])] is not None
                       and ears[int(r["frame"])] < .45 * baseline]
            for s, t in gop_frame(suspect):
                if t - s + 1 >= 5:
                    flag("dms", clip, f"{s}-{t}", "ear_vs_nhan", "cao", "Bài 3 × DMS", f"{mat}: eye=open, EAR < 45% trung vị mở {baseline:.3f}; xem nhãn và điểm")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    loi = defaultdict(lambda: defaultdict(set))
    for clip, frames in L["frames"].items():
        for r in frames:
            frame = int(r["frame"])
            groups = defaultdict(list)
            for p in L["diem"].get((clip, frame), []):
                groups[p["group"]].append(p)
            if not groups:
                loi[(clip, "thieu_skeleton")][frame].add("không có điểm Bài 3")
            for group, points in groups.items():
                ids = Counter(int(p["point_id"]) for p in points)
                if any(n > 1 for n in ids.values()):
                    loi[(clip, "trung_point_id")][frame].add(f"group={group}, ID lặp: {[p for p, n in ids.items() if n > 1]}")
                missing = [s for s, ps in SKELETON.items() if not set(ps).intersection(ids)]
                if missing:
                    loi[(clip, "thieu_skeleton")][frame].add(f"group={group}, thiếu {','.join(missing)}")
                if any(p["occluded"] == "1" and p["outside"] == "1" for p in points):
                    loi[(clip, "occ_va_out")][frame].add(f"group={group}, Occluded và Outside cùng bật")
                for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
                    xs = [[float(p["x"]) for p in points if int(p["point_id"]) in SKELETON[s] and p["x"] != "" and p["outside"] == "0"] for s in (trai, phai)]
                    if all(xs) and statistics.mean(xs[0]) >= statistics.mean(xs[1]):
                        loi[(clip, "dao_trai_phai")][frame].add(f"group={group}, {trai}/{phai} đảo theo ảnh")
    for (clip, rule), frames in loi.items():
        for s, t in gop_frame(frames):
            detail = sorted({d for f in frames if s <= f <= t for d in frames[f]})
            flag("dms", clip, f"{s}-{t}", rule, "cao", "Bài 3", "; ".join(detail))

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    from PIL import Image, ImageDraw
    import numpy as np

    sizes = {r["id"]: (r["width"], r["height"]) for r in L["coco"]["images"]}
    for img, anns in L["anh"].items():
        people = [a for a in anns if L["ten_lop"][a["category_id"]] == "person"]
        belts = [a for a in anns if L["ten_lop"][a["category_id"]] == "seatbelt"]
        masks = {}
        for a in belts:
            canvas = Image.new("1", sizes[img])
            draw = ImageDraw.Draw(canvas)
            for polygon in a.get("segmentation", []):
                if len(polygon) >= 6:
                    draw.polygon(list(zip(polygon[::2], polygon[1::2])), fill=1)
            masks[a["id"]] = np.asarray(canvas, dtype=bool)
        for a in people:
            at = a.get("attributes", {})
            diagonal = [b for b in belts if b.get("attributes", {}).get("seat") == at.get("seat")
                        and b.get("attributes", {}).get("part") == "diagonal"
                        and masks[b["id"]].any()]
            if at.get("belt") == "fastened" and at.get("seat") in GHE and not diagonal:
                flag("oms", img, f"ann={a['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"person belt=fastened ghế {at['seat']} thiếu mặt nạ diagonal")
            pose = L["pose"].get(a["id"], {})
            for b in diagonal:
                wrists = []
                for pid in (10, 11):
                    p = pose.get(pid, {})
                    if p.get("occluded") == "0" and p.get("outside") == "0" and p.get("x") and p.get("y"):
                        x, y = int(float(p["x"])), int(float(p["y"]))
                        mask = masks[b["id"]]
                        if 0 <= y < mask.shape[0] and 0 <= x < mask.shape[1] and mask[y, x]:
                            wrists.append(pid)
                if wrists:
                    flag("oms", img, f"ann={b['id']};{a['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"mặt nạ ann={b['id']} chứa cổ tay Visible {wrists} của person ann={a['id']}")
        for i, a in enumerate(belts):
            for b in belts[i + 1:]:
                first, second = masks[a["id"]], masks[b["id"]]
                smaller = min(int(first.sum()), int(second.sum()))
                ratio = float(np.logical_and(first, second).sum()) / smaller if smaller else 0
                if ratio > .30:
                    flag("oms", img, f"ann={a['id']};{b['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"giao / diện tích nhỏ hơn = {ratio:.1%} > 30%")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    for img, anns in L["anh"].items():
        for a in anns:
            if L["ten_lop"][a["category_id"]] != "person":
                continue
            where = f"ann={a['id']}"
            pose = L["pose"].get(a["id"], {})
            if not pose:
                flag("oms", img, where, "thieu_pose", "cao", "Bài 4", "person không có skeleton pose")
                continue
            both = [pid for pid, p in pose.items() if p["occluded"] == "1" and p["outside"] == "1"]
            if both:
                flag("oms", img, where, "pose_occ_out", "cao", "Bài 4", f"Occluded + Outside: {both}")
            visible = {pid: p for pid, p in pose.items() if p["occluded"] == "0" and p["outside"] == "0"
                       and p["x"] != "" and p["y"] != ""}
            if len(visible) < NGUONG_POSE_VISIBLE and any(pid in visible for pid in MOC_DAU):
                if not any(p.get("scope") == "UNCERTAIN_SCOPE" for p in pose.values()):
                    flag("oms", img, where, "pose_thieu_scope", "cao", "Bài 4",
                         f"còn mốc đầu, chỉ {len(visible)} điểm Visible; thiếu UNCERTAIN_SCOPE")
            reversed_pairs = []
            for right, left in ((6, 7), (12, 13)):
                if all(pid in pose and pose[pid]["outside"] == "0" and pose[pid]["x"] != "" for pid in (right, left)):
                    if float(pose[left]["x"]) >= float(pose[right]["x"]):
                        reversed_pairs.append((right, left))
            if reversed_pairs:
                flag("oms", img, where, "pose_dao_lr", "cao", "Bài 4",
                     f"vai/hông không theo trái ảnh: {reversed_pairs}; không kiểm cổ tay khoanh")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    ten = re.compile(r"\b(?:nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly)[._][a-z]+[._][a-z]+", re.I)
    gps = re.compile(r"(?<![\d.])([-+]?\d{1,2}\.\d{3,})\s*,\s*([-+]?\d{1,3}\.\d{3,})(?![\d.])")
    bien = re.compile(r"\b\d{2}[A-Z]-\d{3}\.\d{2}\b", re.I)
    for r in L["manifest"]:
        for cot in ("file", "ghi_chu"):
            text = r[cot]
            if ten.search(text) and not re.search(r"[A-Z][a-z]+_[A-Z][a-z]+", text):
                flag("hoso", r["file"], cot, "danh_tinh_ten_nang_cao", "cao", "Ô 2", "Tên dạng chấm/gạch dưới chưa giả danh")
            toa_do = gps.search(text)
            if toa_do and -90 <= float(toa_do[1]) <= 90 and -180 <= float(toa_do[2]) <= 180 and not re.search(r"\bGPS\s*" + re.escape(toa_do[0]), text, re.I):
                flag("hoso", r["file"], cot, "danh_tinh_gps_nang_cao", "cao", "Ô 2", "Cặp tọa độ chưa loại bỏ")
            if bien.search(text):
                flag("hoso", r["file"], cot, "danh_tinh_bien_so", "cao", "Ô 2", "Biển số chưa giả danh")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    for clip, frames in L["frames"].items():
        suspect = []
        for r in frames:
            value = mar(diem_dung_duoc(L, clip, int(r["frame"])))
            if value is not None and value >= .6 and r["mouth"] != "yawn":
                suspect.append(int(r["frame"]))
        for s, t in gop_frame(suspect):
            if t - s + 1 >= 10:
                flag("dms", clip, f"{s}-{t}", "mar_vs_nhan", "tb", "Bài 3 × DMS", "MAR >= 0.6 ít nhất 10 frame; ngưỡng gợi ý, phân biệt nói/ngáp bằng video")
        records = [r for r in L["manifest"] if os.path.splitext(os.path.basename(r["file"]))[0] == clip]
        for scenario in sorted({r["scenario"] for r in records}):
            expected = L["kich_ban"].get(scenario, {}).get("su_kien_ky_vong", "")
            if not expected:
                continue
            counts = {} if expected == "-" else {k: int(v) for k, v in (x.split("=") for x in expected.split(";"))}
            actual = Counter(e["event"] for e in L["events"].get(clip, []))
            if any(actual[k] != counts.get(k, 0) for k in set(SU_KIEN) | set(counts)):
                flag("dms", clip, "", "lech_kich_ban", "tb", "Ô 1 × DMS", f"{scenario}: kỳ vọng {expected}, đã gán {dict(actual)}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    for img, anns in L["anh"].items():
        people = [a for a in anns if L["ten_lop"][a["category_id"]] == "person"]
        seats = [a for a in anns if L["ten_lop"][a["category_id"]] == "child_seat"]
        for a in people:
            at, pose = a.get("attributes", {}), L["pose"].get(a["id"], {})
            def visible(pid):
                p = pose.get(pid, {})
                return p.get("occluded") == "0" and p.get("outside") == "0" and p.get("x", "") != "" and p.get("y", "") != ""
            if at.get("belt") == "fastened" and not all(visible(pid) for pid in (6, 7)):
                flag("oms", img, f"ann={a['id']}", "belt_khong_can_cu", "tb", "Bài 1",
                     "belt=fastened nhưng không đủ hai vai Visible; kiểm ảnh và cân nhắc unknown")
            if all(pid in pose and pose[pid]["outside"] == "0" and pose[pid]["x"] and pose[pid]["y"] for pid in (12, 13)):
                x, y = (sum(float(pose[pid][axis]) for pid in (12, 13)) / 2 for axis in ("x", "y"))
                regions = [seat for seat, (x1, y1, x2, y2) in L["vung_ghe"].items() if x1 <= x <= x2 and y1 <= y <= y2]
                if len(regions) == 1 and at.get("seat") in GHE and at["seat"] != regions[0]:
                    flag("oms", img, f"ann={a['id']}", "seat_theo_hong", "tb", "Bài 4",
                         f"hông ({x:.1f},{y:.1f}) thuộc {regions[0]}, nhãn {at['seat']}")
        for seat in seats:
            sx, sy, sw, sh = seat["bbox"]
            inside = []
            for a in people:
                x, y, w, h = a["bbox"]
                if sx <= x + w / 2 <= sx + sw and sy <= y + h / 2 <= sy + sh:
                    inside.append(a)
                    if a.get("attributes", {}).get("seat") != seat.get("attributes", {}).get("seat"):
                        flag("oms", img, f"ann={seat['id']};{a['id']}", "ghe_tre_lech", "tb", "Bài 1",
                             "person nằm trong box child_seat nhưng khác seat")
            if not any(a.get("attributes", {}).get("age") == "child" for a in inside):
                flag("oms", img, f"ann={seat['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     "không có nhãn trẻ trong child_seat; xem ảnh phân biệt ghế trống với thiếu nhãn")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    loi = defaultdict(lambda: defaultdict(set))
    for clip, frames in L["frames"].items():
        previous = None
        for r in frames:
            frame = int(r["frame"])
            points = diem_dung_duoc(L, clip, frame)
            x1, y1, x2, y2 = (float(r[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
            outside = [p for p, (x, y) in points.items() if not (x1 <= x <= x2 and y1 <= y <= y2)]
            if outside:
                loi[(clip, "diem_ngoai_hop")][frame].add(f"point_id={outside}")
            if previous and frame == previous[0] + 1:
                jumps = [p for p in points.keys() & previous[1].keys() if math.dist(points[p], previous[1][p]) > .1 * max(x2 - x1, 1)]
                if jumps:
                    loi[(clip, "nhay_diem")][frame].add("điểm dịch >10% bề rộng mặt so frame trước")
            centers = []
            for ids in (SKELETON["mattrai"] + SKELETON["matphai"], SKELETON["songmui"], SKELETON["moingoai"]):
                ys = [points[p][1] for p in ids if p in points]
                centers.append(statistics.mean(ys) if ys else None)
            if all(v is not None for v in centers) and not centers[0] < centers[1] < centers[2]:
                loi[(clip, "thu_tu_doc")][frame].add("không theo mắt < mũi < miệng; mặt ngửa có thể hợp lệ")
            previous = (frame, points)
    for (clip, rule), frames in loi.items():
        for s, t in gop_frame(frames):
            detail = sorted({d for f in frames if s <= f <= t for d in frames[f]})
            flag("dms", clip, f"{s}-{t}", rule, "thap" if rule == "thu_tu_doc" else "tb", "Bài 3", "; ".join(detail))

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    FLAGS.clear()
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
