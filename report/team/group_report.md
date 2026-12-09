# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (CAB-B01)

Người lập: Nguyễn Văn Hùng · MSSV 2A202603097 · Nhóm HUNGQUANTINH, K5-L2. Ngày: 09/12/2026 (GMT+7). Guideline: Day 21-DMS, Day 22-OMS, quy ước `src/cabin_chuan.py`, TODO-1–7 và `docs/ma-quy-tac.md` của Day 23.

## 1. Máy quét gì

| Phần | Số mục quét | Số cờ | Cờ mức cao |
| --- | --- | --- | --- |
| Hồ sơ | 354 dòng manifest (300 real, 54 synth); 56 phiếu; 110 người; 354 dòng chia tập; 13 kịch bản; 15 ô phủ | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame; 11 sự kiện; 143.695 dòng điểm mặt | 32 | 22 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 annotation (97 person, 10 child_seat, 7 item, 150 seatbelt); 1.632 dòng pose / 96 skeleton | 23 | 12 |
| Tổng | Ba phần cùng lô CAB-B01 | 84 | 60 |

Các dòng manifest phần lớn chỉ có metadata; không coi 300 dòng real là 300 video đã mở. Script quét phiếu, danh tính, chia tập/ma trận; DMS hai chiều sự kiện–frame, enum/overlap, EAR theo clip/từng mắt; cấu trúc 50 điểm; box, dây, pose 17 điểm. Thực hiện thêm bốn nhóm nâng cao: danh tính, MAR/kịch bản, OMS theo hông/căn cứ belt/ghế trẻ, và vị trí điểm mặt.

Giữ ngoại lệ synthetic không cần phiếu; người lớn bế trẻ; child_seat và person cùng ghế; `can_review=true` của trẻ không tự tạo lỗi; không dùng cổ tay khoanh để cờ đảo pose. main bỏ lời gọi checker thiếu phiếu cơ bản và xóa FLAGS trước mỗi lần chạy.

## 2. Kiểm chứng script và kiểm ảnh/bảng

Trên CAB-L01, bản starter tại commit 5a1bdee tạo 30 cờ, precision bắt buộc 8/30 = 26,67%, recall 8/26 = 30,77%. Bản hoàn thiện tạo 54 cờ: 31 lỗi đáp án ghép riêng biệt, 11 cờ trùng, 12 cờ không ghép. Phần bắt buộc: precision 26/30 = 86,67%, recall 26/26 = 100%, tương ứng 40/40 theo rubric lô luyện. Phần nâng cao: precision 5/13 = 38,46%, recall 5/5 = 100%. Các số này là kết quả luyện; chưa có đáp án CAB-B01 nên không công bố điểm/recall CAB-B01.

Đã chạy 8/8 kiểm thử có sẵn. Có kiểm ca biên DMS 15/16 và 29/30 frame, phủ đúng/dưới nửa, enum/overlap; năm bộ EAR sai và năm đúng; 12 ca OMS âm/dương. Quy tắc AI về phiếu đạt 5 sai → 5 cờ, 5 đúng → 0 cờ, thêm 4 ca tham chiếu/source/person. Chi tiết nằm trong báo cáo cá nhân và `ket-qua/prompt_ai.md`; không thêm file test phụ. Ba lệnh demo README cũng đã tạo đủ PNG: xem_cab_9002_ear.png, xem_cab_9002_f85.png và xem_oms_9.png; các ảnh demo được Git bỏ qua.

`ket-qua/issue_list.csv` có 36 dòng xác nhận, mỗi dòng dẫn một cờ hiện có của report:

- I-001–I-012: mở đủ 12/12 cờ OMS mức cao bằng ảnh có box/mask/pose và đối chiếu JSON/CSV; I-011/I-012 sửa belt hoặc seat thay vì vẽ dây theo cờ.
- I-013–I-021: chín cờ DMS, lấy ít nhất một frame nằm trong mỗi đoạn (250, 45, 160, 100, 205, 225, 90, 150, 150 tương ứng). Các lỗi ID/trạng thái được xác nhận thêm bằng bảng điểm; một frame minh họa không chứng minh toàn bộ diễn biến video.
- I-035/I-036: bổ sung kiểm sự kiện đảo khoảng và thiếu sự kiện nhắm mắt; ảnh tại frame 180 và 250. Năm cờ DMS thuộc checker cơ bản/TODO-3/4 là I-013, I-015, I-016, I-035, I-036, đáp ứng checkpoint trong lớp.
- I-022: mở cờ OMS mức thấp về ghế trẻ em trống, kết luận hợp lệ.
- I-023–I-034: 12 cờ hồ sơ, đối chiếu trực tiếp tên bảng, khóa dòng và cột. Không yêu cầu ảnh cho metadata.

Đã lưu 24 ảnh minh chứng ở `ket-qua/issue/` (13 OMS, 11 DMS); tất cả có đường dẫn trong issue list. Hùng mở toàn bộ 24 ảnh; Quân kiểm thêm ảnh gốc 19/33/38; Tính cung cấp đối chiếu quy tắc và ca biên.

Trong 36 cờ được chọn: 34 có lỗi dữ liệu cần xử lý, 2 hợp lệ (I-021 mặt ngửa, I-022 ghế rỗng). Tỷ lệ ứng viên có việc phải sửa = 34/36 = 94,44%. Tuy nhiên ba ca I-011/I-012/I-015 cần sửa chỗ khác so với cách đọc trực tiếp tên cờ: belt thiếu căn cứ, seat sai, điểm mí chưa đúng. Nếu yêu cầu đúng ngay chẩn đoán của mã cờ thì 31/36 = 86,11%. Đây là mẫu chủ đích thiên về mức cao, không phải precision thống kê của toàn lô. Nhiều cờ còn lại chưa mở; hai cờ EAR cùng đoạn không được tính thành hai lỗi độc lập.

### Đối chứng ngoài cờ

Đã mở ảnh gốc OMS 4 và OMS 8 (hai ảnh không bị report cờ), đối chiếu annotation: ảnh 4 có child S3, can_review=true đúng ngoại lệ; ảnh 8 ba người ở ba ghế, dây hiện rõ. Chưa thấy lỗi theo các mục vừa kiểm trong 2 ảnh. Đối chứng hồ sơ: cab_2019.mp4 ghi “GPS tắt khi thu” không có tọa độ nên không cờ; syn_0004.png có consent_id trống là hợp lệ vì source=synth (không có cờ thiếu phiếu). Không dùng 2 ảnh và 2 dòng metadata này để ước lượng recall toàn lô hoặc tuyên bố không còn lỗi lọt.

## 3. Rủi ro đã biết và phần còn lọt

- Script có thể bỏ lọt box lỏng, đối tượng thiếu hẳn, contour sai nhưng không phủ cổ tay, tuổi sai hợp lệ trong enum, ngữ nghĩa hành vi, danh tính trong pixel và các dạng tên/biển số ngoài regex. Không OCR hay nhận dạng người.
- EAR dựa trên nhãn open làm baseline; nếu đa số frame open sai thì ngưỡng cũng sai. Điểm thiếu/Outside không cho EAR; lóa kính có thể làm điểm sai dù nhãn đúng (I-015). MAR 0,6 là ngưỡng gợi ý chưa hiệu chỉnh theo người; cần video để phân biệt nói/ngáp.
- Cờ nhảy điểm có thể trùng nguyên nhân với đảo ID/điểm ngoài hộp; thứ tự dọc có ngoại lệ đầu ngửa (I-021). Không sửa hàng loạt dựa vào số cờ.
- Thiếu mask có thể do belt/seat sai (I-011/I-012). Cổ tay là điểm đại diện, không bao phủ hình bàn tay. Raster mask có sai số biên pixel; ngưỡng 30% cần xem contour. Ghế trẻ em rỗng có thể hoàn toàn hợp lệ (I-022).
- Nâng cao trên lô luyện precision chỉ 38,46%; giữ mức tb/thap cho các heuristic tương ứng, xem nguồn trước sửa. Chưa xem toàn bộ video hoặc toàn 84 cờ; chưa có phép đo recall CAB-B01.
- Đầu vào vẫn nguyên bản. Các việc trong issue là đề xuất cần thực hiện trên bản dữ liệu làm lại rồi quét và xác nhận tiếp.

## 4. Quyết định lô: Hold

Báo cáo ghi nhận kết quả QC trên dữ liệu gốc CAB-B01. Các việc sửa trong issue list là đề xuất xử lý sau QC; chưa áp dụng lên dữ liệu đầu vào.

### Các ca cần đối chiếu nguyên nhân

- I-015: mắt vẫn mở nhưng điểm mắt trái chưa đúng. Đề xuất sửa điểm và giữ eye=open; chưa xác định chắc chắn nguyên nhân sai điểm.
- I-020: miệng mở tại frame minh chứng, không phù hợp với mouth=closed. Cần xem trọn chuỗi để phân biệt talk/yawn và xác định đủ thời lượng sự kiện.
- I-011: đề xuất belt=unknown do thiếu căn cứ nhìn thấy dây.
- I-012: hông thuộc S3. Đề xuất sửa seat=S3 và giữ mặt nạ S3, không thêm dây S4.

Các kết luận có vị trí và bằng chứng tương ứng trong issue list.

Giữ toàn bộ gói CAB-B01, chưa Release. Lỗi đồng ý đang có ảnh hưởng trực tiếp: thiếu phiếu I-023, phiếu rút I-024, thiếu tick I-025, nhân viên tick I-026, sai người I-027; không được giải quyết bằng tự sửa tick. Rò rỉ chia tập I-028/I-029 và thiếu ô phủ I-030 ảnh hưởng phép đánh giá. Danh tính metadata I-031–I-034 và lỗi nhãn OMS/DMS I-001–I-020 cần xử lý trước giao.

Trước khi xét Release:

1. Hùng đối chiếu toàn bộ 29 cờ hồ sơ; cách ly dữ liệu phiếu đã rút/không hợp lệ, xử lý theo quy trình đồng ý; giả danh hóa metadata; chia lại theo người và loại synth khỏi test. Lập kế hoạch bù các ô phủ 7/10, 0/10, 8/10.
2. Quân sửa/kiểm lại box, thuộc tính, mask và pose theo issue; ưu tiên mask thiếu thật I-004, mask trùng I-005, phủ tay I-006 và skeleton I-007–I-010. I-011/I-012 sửa thuộc tính gốc; giữ ghế rỗng I-022.
3. Tính kiểm toàn đoạn video của các ca DMS, sửa nhãn/điểm đúng nguyên nhân; soát ranh giới sự kiện và các cờ chưa được chọn. I-015 giữ nhãn mắt mở và sửa điểm; I-021 giữ ngoại lệ đầu ngửa.
4. Chạy lại đúng script trên bản sửa, mở lại toàn bộ OMS cao và mẫu ngoài cờ rộng hơn. Nhóm cùng xác nhận điều kiện đồng ý, chất lượng nhãn, chia tập và độ phủ đạt yêu cầu rồi mới lập quyết định mới.

## 5. Tái tạo và trạng thái nộp

Từ gốc repository với dependency trong requirements.txt, PowerShell dùng `$env:PYTHONIOENCODING='utf-8'` để terminal hiện tiếng Việt đúng, rồi chạy:

```text
python -B src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
python -B src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv
python -B src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv
python -B -m unittest discover -s tests -v
```

Report CAB-B01 đã được đối chiếu lại với FLAGS tái tạo trong bộ nhớ; đủ 36 issue và 12/12 cờ OMS cao, các đường dẫn ảnh tồn tại. Có ba báo cáo cá nhân và ba Ô 5 riêng ở local/ theo SUBMISSION. Repository public và là fork từ VinUni-AI20k/K5-L23-Day23-Cabin-Data-QC. Mỗi thành viên nộp URL fork public và tệp Ô 5 riêng qua LMS; cần xác minh quyền cộng tác trước khi đẩy bài bằng tài khoản thành viên.
