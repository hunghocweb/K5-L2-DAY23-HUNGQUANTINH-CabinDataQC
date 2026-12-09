# Báo cáo cá nhân · Day 23

- MSSV: 2A202603145
- Họ và tên: Lê Văn Trung Tính
- Nhóm: HUNGQUANTINH · K5-L2
- Ngày thực hiện: 09/12/2026

## Phần việc và bằng chứng

Thực hiện TODO-3, TODO-4, TODO-5 và hai nhóm nâng cao MAR/kịch bản, vị trí Bài 3 trong `src/kiem_cabin.py`. Quy tắc sử dụng giá trị nhãn, 30 fps, số frame tối thiểu và Point ID từ `src/cabin_chuan.py`; không sửa dữ liệu đầu vào.

- TODO-3 đối chiếu hai chiều sự kiện với nhãn frame, kiểm giá trị nhãn và sự kiện cùng loại chồng nhau. Kiểm thử trong bộ nhớ có 10 assertion đạt: biên 15/16 frame nhắm mắt; 29/30 frame ngáp và điện thoại; độ phủ đúng một nửa và dưới một nửa; nhãn sai tập giá trị; hai sự kiện phone chồng tại 20–29.
- TODO-4 tính trung vị EAR theo từng clip và từng mắt. Năm bộ sai tổng hợp có đoạn 5, 6, 7, 8, 9 frame EAR thấp đều được phát hiện; mỗi đoạn có hai cờ tương ứng hai mắt. Năm bộ đúng gồm đoạn thấp chỉ 4 frame, mắt bình thường, mắt có mức mở thấp như kính, thiếu tọa độ và EAR trên 45% mức mở đều ra 0 cờ.
- TODO-5 kiểm theo `group` của mỗi frame, gồm ID trùng, thiếu hẳn skeleton, Occluded/Outside và trái/phải theo ảnh. Gộp frame liên tiếp để tránh báo riêng từng dòng điểm.

Chạy riêng các hàm trong bộ nhớ trên CAB-L01: TODO-3 có 6 cờ; TODO-4 có 2; TODO-5 có 3. Các vị trí gồm `cab_9002:160–190` đảo trái/phải; `cab_9003:40–49` lặp ID 20; `cab_9003:300–310` Occluded/Outside; `cab_9004:142–159` EAR lệch nhãn. Clip kính `cab_9002` không bị cờ EAR do dùng mức mở của chính clip. Đây là kết quả chạy mã, không phải tuyên bố đã xem video.

Chạy riêng các hàm trên CAB-B01: TODO-3 có 13 cờ; TODO-4 có 3; TODO-5 có 4; MAR/kịch bản có 4; vị trí Bài 3 có 6. Ví dụ cần kiểm ảnh/video là `cab_1003:154–171` EAR, `cab_1004:92–109` EAR và `cab_1006:122–188` thứ tự dọc. Báo cáo tổng và issue đã xác nhận của nhóm được ghi riêng trong `ket-qua/` và Ô 4.

## Điều rút ra

EAR thấp chỉ cho biết nhãn mắt và hình học điểm không thống nhất. Người kiểm phải mở frame để phân biệt mắt nhắm thật với điểm sai do kính; không tự sửa tất cả thành `eye=closed`. Hai mắt cùng cờ một đoạn vẫn có thể là cùng một lỗi, nên không cộng chúng thành hai lỗi đã xác nhận.

Quy tắc MAR dùng ngưỡng gợi ý 0,6 và ít nhất 10 frame, chỉ tạo ứng viên để xem; nói chuyện có thể giống ngáp. Quy tắc thứ tự dọc ở mức thấp vì mặt ngửa có thể hợp lệ. Nhảy điểm có thể xuất hiện ở ranh giới một đoạn đảo ID hoặc quanh một điểm ngoài hộp; phải tìm nguyên nhân gốc thay vì coi mọi cờ là lỗi độc lập. Code không kiểm được mọi chất lượng box, ngữ nghĩa hành vi hoặc sai sót bị che khuất.

Trước Day 24: đối chiếu các cờ EAR/MAR với frame, kiểm lại vùng lỗi sau chỉnh điểm, chạy lại report bằng đúng phiên bản nộp và bổ sung bằng chứng thực hành cho các nội dung Day 16–20 còn thiếu. Ô 5 được lưu riêng tại `local/tu_cham_2A202603145.csv`.
