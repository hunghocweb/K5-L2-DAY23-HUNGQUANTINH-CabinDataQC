# Báo cáo cá nhân · Day 23

- MSSV: 2A202603097
- Họ và tên: Nguyễn Văn Hùng
- Nhóm: HUNGQUANTINH · K5-L2
- Ngày thực hiện: 09/12/2026

## Phần việc và bằng chứng

Tôi triển khai TODO-1 kiểm phiếu và TODO-2 chia tập/ma trận trong `src/kiem_cabin.py`, thêm nhận diện danh tính metadata. Tôi bỏ checker thiếu phiếu cơ bản khỏi main để synthetic không bị cờ nhầm, tách lỗi thiếu mã/không tồn tại/sai người/nội dung phiếu và kiểm mức phủ chỉ trên 300 dòng real. Người tham gia phải được chia theo person_id; dùng sơ đồ phụ kiện từ bảng người và mục tiêu từng lô.

Quy tắc phiếu do AI hỗ trợ có prompt bốn phần tại `ket-qua/prompt_ai.md`. Tôi chạy năm phiếu sai và năm đúng qua helper/caller: 5 cờ và 0 cờ đúng kỳ vọng; thêm bốn ca source và tham chiếu. Tôi đối chiếu trực tiếp 12 cờ hồ sơ I-023–I-034, gồm C021 đã rút, C026 thiếu mục rut_lai, C045 do nhân viên tick, và C001 của P001 bị dùng cho P002.

Tôi tích hợp phần DMS/Bài 3 của Trung Tính và OMS của Minh Quân; chạy baseline bằng mã starter từ commit 5a1bdee trong bộ nhớ. Trên CAB-L01, precision bắt buộc tăng 26,67% lên 86,67%, recall 30,77% lên 100%; cả 8 kiểm thử có sẵn đạt. Kết quả CAB-B01 gồm 84 cờ: 29 hồ sơ, 32 DMS, 23 OMS. Đây chưa phải điểm chấm CAB-B01 vì không có đáp án.

Tôi dùng viewer có sẵn để xuất và mở 24 ảnh minh chứng, bao gồm toàn bộ 12 cờ OMS cao, 11 cờ DMS và một cờ ghế trẻ rỗng; thêm đối chứng ngoài cờ OMS 4/8 và hai dòng metadata. Tôi tạo 36 dòng `ket-qua/issue_list.csv` và tổng hợp Ô 4 tại `report/team/group_report.md`, quyết định Hold. Issue ghi người xử lý là người được giao sửa tiếp; dữ liệu đầu vào vẫn nguyên bản.

## Điều rút ra

I-011/ảnh 33 có cờ thiếu mặt nạ dây, nhưng ngực bị che và belt=fastened thiếu căn cứ; cần cân nhắc unknown, không vẽ dây tưởng tượng. I-012/ảnh 38 đầu nghiêng về S4 nhưng hông và dây ở S3; sửa seat trước. I-015/clip kính 1003 mắt vẫn mở nhưng điểm mí bị ép thấp; không đổi nhãn theo EAR một cách máy móc.

Mẫu 36 cờ có 34 trường hợp cần sửa và 2 hợp lệ; đây là mẫu chủ đích nên không suy ra precision toàn lô. Chưa mở toàn 84 cờ hay xem liên tục tất cả video. Chất lượng box/contour, đối tượng thiếu và đồng ý ngoài schema vẫn cần người phụ trách xác nhận. Dữ liệu đầu vào được giữ nguyên để tái tạo kết quả QC.

Trước Day 24: hoàn tất đối chiếu 29 cờ hồ sơ, lập danh sách file chịu ảnh hưởng của phiếu rút/không hợp lệ, đề xuất chia lại tập theo người và kế hoạch bù ba ô phủ; phối hợp kiểm lại dữ liệu sau sửa rồi quyết định lại.

Ô 5 riêng: `local/tu_cham_2A202603097.csv`, không đưa lên Git.
