# Báo cáo cá nhân · Day 23

- MSSV: 2A202603081
- Họ và tên: Phí Minh Quân
- Nhóm: HUNGQUANTINH · K5-L2
- Ngày thực hiện: 09/12/2026

## Phần việc và bằng chứng

Tôi thực hiện TODO-6, TODO-7 và nhóm quy tắc OMS nâng cao trong `src/kiem_cabin.py`. Mặt nạ dây được raster hóa bằng Pillow theo kích thước ảnh COCO; kiểm cổ tay Visible nằm trong dây chéo cùng ghế và giao hai mặt nạ lớn hơn 30% diện tích nhỏ hơn. Pose kiểm thiếu skeleton, Occluded đồng thời Outside, dưới sáu điểm Visible còn mốc đầu nhưng thiếu UNCERTAIN_SCOPE, và đảo vai/hông theo trái ảnh. Không dùng vị trí cổ tay để kết luận đảo L/R khi khoanh tay.

Tôi bổ sung kiểm miền giá trị seat/age/belt vào checker Bài 1; giữ ngoại lệ người lớn bế trẻ và child_seat cùng person child. OMS nâng cao đối chiếu ghế với trung điểm hông lấy từ sơ đồ từng lô, căn cứ hai vai cho belt, và sự hiện diện của trẻ trong ghế trẻ em.

Kiểm chứng trực tiếp bằng 12 ca trong bộ nhớ: mặt nạ và pose hợp lệ; thiếu diagonal; cổ tay Visible bị phủ; cổ tay Occluded không bị cờ; mặt nạ trùng; thiếu pose; Occluded + Outside; năm điểm Visible thiếu scope; năm điểm có scope; vai đảo; cổ tay khoanh hợp lệ; vai Occluded có thứ tự tọa độ hợp lệ. Cả 12 ca đạt kỳ vọng. Chạy `python -m unittest discover -s tests -v`: 8/8 kiểm thử có sẵn đạt. Không thêm tệp kiểm thử vào repository.

Trên CAB-L01, phần OMS bắt buộc tạo chín cờ: bảy cờ ghép đúng với đáp án luyện, hai cờ không ghép (precision riêng phần này 7/9 = 77,78%). Hai ca đó là người bị gán sai ghế làm thiếu mặt nạ tại ghế sai và nhãn belt thiếu căn cứ khi ngực bị che. Phần nâng cao tạo sáu cờ, ba cờ ghép đúng; ghế trẻ em trống là một đối chứng hợp lệ phải xem ảnh. Đây là số liệu phần OMS, không phải kết quả toàn bộ script nhóm.

Tôi đã mở ba ảnh gốc mô phỏng CAB-B01: `oms_0019.jpg`, `oms_0033.jpg`, `oms_0038.jpg`, và đối chiếu annotation/toạ độ:

| Ảnh và annotation | Bằng chứng | Nhận xét và việc cần làm |
| --- | --- | --- |
| 19 · ann=131;132 | Hai polygon dây ngang S1 gần trùng; contour thứ hai dịch khoảng (3,1) pixel; giao raster 91,6%. Vùng dây x ≈ 914–1039, y ≈ 685–704. | Ảnh chỉ thể hiện một dây ngang; kiểm contour phù hợp và bỏ nhãn trùng. |
| 33 · ann=219 | Person S5 bbox [242.7, 130.2, 154.4, 171.4], belt=fastened; ngực bị mảng đen che, không thấy dây. | Không tự thêm mặt nạ dây theo cờ; kiểm và sửa belt thành unknown nếu không có căn cứ nhìn thấy. |
| 38 · ann=246 | Person nhãn S4, đầu nghiêng trái nhưng hông (958.8, 319.4) ở S3; dây nhìn thấy ở S3. | Sửa seat theo hông về S3 sau đối chiếu; không vẽ thêm mặt nạ S4. |

## Điều rút ra

Cờ `thieu_mat_na` chỉ hỏi về sự không nhất quán giữa belt, seat và mặt nạ. Ca 33 và 38 cho thấy chỗ cần sửa có thể là thuộc tính belt hoặc seat. Chỉ dựa vào cờ để thêm mặt nạ sẽ tạo thêm nhãn sai. Tôi giữ nguyên dữ liệu đầu vào và chuyển đề xuất xử lý cho danh sách issue của nhóm.

Giới hạn: vị trí cổ tay là một điểm đại diện, không chứng minh toàn bộ bàn tay bị phủ; giao polygon phụ thuộc cách raster hóa pixel; phát hiện ghế trẻ em không có trẻ chỉ là ứng viên mức thấp. Trẻ bị che hoàn toàn, box thiếu hoặc dây bị vẽ sai nhưng không phủ cổ tay vẫn có thể lọt. Cần mở ảnh trước khi sửa và quét lại toàn lô sau chỉnh sửa.

Ô 5 cá nhân nằm ở `local/tu_cham_2A202603081.csv`, được Git bỏ qua.
