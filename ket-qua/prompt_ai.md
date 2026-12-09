# Quy tắc nhờ AI · Ô 2: kiểm tính hợp lệ của phiếu

Người thực hiện: Nguyễn Văn Hùng, 2A202603097. Quy tắc tích hợp trong `src/kiem_cabin.py::loi_phieu`, gọi từ `todo1_hoso_phieu`. Không gửi ảnh/video hoặc thông tin người thật; dữ liệu kiểm thử dưới đây dùng mã giả.

## Prompt đã dùng

1. **Dữ liệu vào:** một dictionary từ `hoso/phieu_dong_y.csv`; sáu cột `muc_dich,du_lieu,thoi_han,rut_lai,lien_he,don_vi` là chuỗi CSV `0`/`1`; thêm `nguoi_tick,trang_thai`. Bên gọi chỉ kiểm source=real, đã tìm được consent_id và đã đối chiếu đúng person_id.
2. **Quy tắc từ TODO-1/Ô 2 Day 23:** đủ sáu ô tick bằng `1`; người tick phải là `nguoi_tham_gia`; trạng thái không được `da_rut`. Thiếu cột tick cũng coi là không đủ tick. Không tự suy diễn thêm điều kiện phiên bản hoặc ngày rút.
3. **Kết quả ra:** viết hàm `loi_phieu(p)` trả danh sách trường sai; caller phát đúng một cờ `hoso`, đối tượng là tên file, vị trí `consent_id`, mã `phieu_khong_hop_le`, mức `cao`, bài `Ô 2`, chi tiết gồm mã phiếu và trường sai. Caller xuất theo bảy cột `phan,doi_tuong,vi_tri,quy_tac,muc,bai,chi_tiet` vào `ket-qua/report_CAB-B01.csv`.
4. **Ràng buộc:** hàm dưới 15 dòng, chỉ thư viện chuẩn, không đọc ảnh/video, không thay đổi dictionary đầu vào, không tự tick thay người tham gia. Không coi synthetic thiếu phiếu là lỗi; caller xử lý riêng thiếu mã, mã không tồn tại và sai người.

## Đoạn đã tích hợp

```python
def loi_phieu(p):
    sai = [k for k in ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi") if p.get(k) != "1"]
    if p.get("nguoi_tick") != "nguoi_tham_gia": sai.append("nguoi_tick")
    if p.get("trang_thai") == "da_rut": sai.append("trang_thai=da_rut")
    return sai
```

## Năm ca sai và năm ca đúng

Phiếu gốc có consent_id=C, person_id=P, cả sáu tick=`1`, nguoi_tick=`nguoi_tham_gia`, trang_thai=`hieu_luc`. Mỗi ca chạy độc lập; mọi trường không nêu giữ nguyên.

| Ca | Biến đổi | Kỳ vọng | Kết quả đã chạy |
| --- | --- | --- | --- |
| S1 | lien_he=`0` | 1 cờ | 1 cờ, lien_he |
| S2 | don_vi=`0` | 1 cờ | 1 cờ, don_vi |
| S3 | nguoi_tick=`nhan_vien` | 1 cờ | 1 cờ, nguoi_tick |
| S4 | trang_thai=`da_rut` | 1 cờ | 1 cờ, trang_thai=da_rut |
| S5 | Bỏ hẳn cột muc_dich | 1 cờ | 1 cờ, muc_dich |
| D1 | consent_id=C0, person_id=P0 | 0 cờ | 0 cờ |
| D2 | consent_id=C1, person_id=P1 | 0 cờ | 0 cờ |
| D3 | consent_id=C2, person_id=P2 | 0 cờ | 0 cờ |
| D4 | consent_id=C3, person_id=P3 | 0 cờ | 0 cờ |
| D5 | consent_id=C4, person_id=P4 | 0 cờ | 0 cờ |

Đã chạy cả helper và caller TODO-1 bằng assertion trong bộ nhớ: bộ sai tổng 5 cờ; bộ đúng tổng 0 cờ. Các ca đúng kiểm rằng thay mã phiếu/mã người hợp lệ không làm phát sinh cờ. Bổ sung 4 ca kiểm caller: source=synth không phiếu → 0 cờ; real không mã → thieu_phieu; real mã X không tồn tại → phieu_khong_ton_tai; real person Q dùng phiếu P → phieu_sai_nguoi. Tất cả đạt. Không tạo file test phụ trong repository.

Để tái hiện phần helper, chạy Python từ gốc repo (không cần ghi file):

```python
import sys
sys.path.insert(0, "src")
from kiem_cabin import loi_phieu
base = dict.fromkeys(("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi"), "1")
base.update(consent_id="C", person_id="P", nguoi_tick="nguoi_tham_gia", trang_thai="hieu_luc")
bad = [dict(base, lien_he="0"), dict(base, don_vi="0"), dict(base, nguoi_tick="nhan_vien"), dict(base, trang_thai="da_rut"), {k:v for k,v in base.items() if k != "muc_dich"}]
good = [dict(base, consent_id=f"C{i}", person_id=f"P{i}") for i in range(5)]
assert sum(bool(loi_phieu(p)) for p in bad) == 5
assert sum(bool(loi_phieu(p)) for p in good) == 0
```

## Chỗ sửa và giới hạn

Tách lỗi tham chiếu/sai người khỏi kiểm nội dung phiếu. Thay checker thiếu phiếu cơ bản trong main bằng TODO-1 để bỏ cờ nhầm trên synthetic. Dùng `get()` để cột tick bị thiếu trả lỗi thay vì crash. Giữ quy tắc đúng mô tả bài: không tự thêm điều kiện ngày, phiên bản hoặc suy luận một phiếu khác cho người đó. Dữ liệu chuẩn của bài có đầy đủ schema; kiểm chữ ký thật và hiệu lực pháp lý ngoài phạm vi script.

Kết quả tích hợp lô luyện: precision bắt buộc 26/30 = 86,7%, recall 26/26 = 100%; không dùng các con số này làm kết quả chấm CAB-B01. Report CAB-B01 hiện có 84 cờ; vẫn phải kiểm tay trước quyết định.
