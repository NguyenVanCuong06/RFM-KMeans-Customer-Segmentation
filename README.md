# Phân khúc RFM

Chạy từ thư mục dự án với Python 3.13 trong môi trường ảo.

1. Cài thư viện bằng `python -m pip install -r requirements.txt`.
2. Đặt Excel gốc tại `data/Online Retail.xlsx`. Git bỏ qua thư mục data.
3. Dừng Flask và chạy `python train_final_model.py` để tạo lại toàn bộ CSV, data/metrics.json, data/rfm_pipeline.pkl và static/plots. Lệnh ghi đè các kết quả cũ. Các script riêng lẻ còn lại phục vụ khám phá, không chạy xen kẽ vì có thể làm lệch phiên bản dữ liệu. File kmeans_model.pkl cũ không được ứng dụng sử dụng.
4. Chạy `python -m unittest test_rfm_web` rồi `python app.py`. Mở http://127.0.0.1:5000.

Recency tính theo số ngày tròn từ lần mua cuối đến thời điểm giao dịch cuối toàn bộ dữ liệu cộng 24 giờ. Frequency đếm hóa đơn duy nhất. Monetary tính bằng GBP, chỉ gồm các dòng bán hợp lệ, chưa trừ hoàn trả. Giữ các dòng trùng để kiểm tra ở /data.

Trang /evaluation so sánh K từ 2 đến 10. Quy tắc đặt tên cho bốn cụm dựa trên chi tiêu trung bình cao nhất, sau đó Recency lớn nhất và nhỏ nhất trong các nhóm còn lại. Kiểm tra lại ý nghĩa tên sau khi đổi dữ liệu. /predict chỉ gán nhãn, không thêm khách vào dữ liệu huấn luyện.
