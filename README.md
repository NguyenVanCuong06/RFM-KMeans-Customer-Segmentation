# RFM Studio · Phân khúc khách hàng bằng K-Means

RFM Studio dùng lịch sử mua hàng để trả lời hai câu hỏi: nhóm khách nào đóng góp nhiều nhất vào tổng chi tiêu và một khách hàng mới có hành vi gần với nhóm nào nhất? Ứng dụng Flask cho phép tra cứu giao dịch, so sánh các phân khúc và thử mô hình với ba chỉ số RFM.

**716 khách hàng chiếm 16,51% số khách nhưng đóng góp 64,87% tổng giá trị mua hàng** trong bộ dữ liệu Online Retail sau làm sạch.

[Chạy thử](#chạy-thử) · [Kết quả phân khúc](#kết-quả-phân-khúc) · [Lựa chọn số cụm](#lựa-chọn-số-cụm) · [Cấu trúc dự án](#cấu-trúc-dự-án)

![Trang tổng quan RFM Studio với giá trị mua hàng theo tháng và tỷ trọng khách hàng của bốn cụm](docs/dashboard.png)

## Chạy thử

Hướng dẫn dưới đây dùng **Python 3.13 và PowerShell trên Windows**. Nếu đã có mã nguồn, mở PowerShell tại thư mục chứa `app.py` và bỏ qua hai lệnh đầu.

### 1. Cài đặt môi trường

```powershell
git clone https://github.com/NguyenVanCuong06/RFM-KMeans-Customer-Segmentation.git
cd RFM-KMeans-Customer-Segmentation
py -3.13 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
New-Item -ItemType Directory -Force data
```

### 2. Chuẩn bị dữ liệu và huấn luyện

Tải [Online Retail từ UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/352/online+retail), giải nén và đặt tệp Excel tại **`data/Online Retail.xlsx`**. Git bỏ qua thư mục `data/`, vì vậy cần huấn luyện trong lần cài đặt đầu tiên.

```powershell
.\venv\Scripts\python.exe train_final_model.py
.\venv\Scripts\python.exe -m unittest test_rfm_web
```

Lệnh đầu tạo lại các tệp CSV, mô hình, chỉ số đánh giá và biểu đồ. Lệnh sau kiểm tra cách tính RFM, đối chiếu nhãn của mô hình đã lưu với CSV và thử các trang Flask.

> Khi thay dữ liệu, dừng Flask trước khi huấn luyện lại. Lệnh huấn luyện ghi đè các kết quả cũ. Chạy riêng từng script khám phá có thể khiến dữ liệu và mô hình thuộc hai lần xử lý khác nhau.

### 3. Mở ứng dụng

```powershell
.\venv\Scripts\python.exe app.py
```

Mở [RFM Studio](http://127.0.0.1:5000/). Những lần sau chỉ cần chạy bước này nếu dữ liệu và mô hình vẫn còn.

**Thử phân cụm** tại [Khách hàng mới](http://127.0.0.1:5000/predict) với 10 ngày kể từ lần mua cuối, 15 hóa đơn và 8.500 GBP. Với mô hình hiện tại, kết quả là **cụm 1 · Khách hàng giá trị cao**. Trang hiển thị khoảng cách tới từng tâm cụm. Thao tác này không thêm khách vào dữ liệu huấn luyện.

## Kết quả phân khúc

Dữ liệu từ 01/12/2010 đến 09/12/2011 gồm **541.909 dòng giao dịch gốc**. Sau làm sạch còn **397.884 dòng**, tương ứng **18.532 hóa đơn** của **4.338 khách hàng**. Một hóa đơn có thể chứa nhiều dòng sản phẩm.

| Cụm | Phân khúc | Khách hàng | R trung bình (ngày) | F trung bình (đơn) | M trung bình (GBP) | Tỷ trọng chi tiêu |
|---:|---|---:|---:|---:|---:|---:|
| 0 | Mua gần đây, chi tiêu thấp | 837 | 18,12 | 2,15 | 551,82 | 5,18% |
| 1 | Giá trị cao | 716 | 12,13 | 13,71 | 8.074,27 | 64,87% |
| 2 | Trung bình | 1.173 | 71,08 | 4,08 | 1.802,83 | 23,73% |
| 3 | Lâu chưa quay lại | 1.612 | 182,50 | 1,32 | 343,45 | 6,21% |

Cụm 3 đông nhất nhưng chỉ đóng góp 6,21% tổng chi tiêu. Có thể thử một chiến dịch mời khách quay lại trên một phần của cụm này, rồi so sánh tỷ lệ mua lại với nhóm đối chứng trước khi mở rộng.

**Giới hạn dữ liệu.** Tổng giá trị mua hàng là 8.911.407,90 GBP, chưa trừ hoàn trả. Quy trình giữ lại 5.192 dòng trùng sau lần xuất hiện đầu tiên, trị giá 24.199,01 GBP, vì chưa xác định được chúng có phải lỗi ghi nhận hay không. Trang `/data` hiển thị số dòng bị loại theo từng bước và số ngoại lệ theo IQR.

## Từ giao dịch đến phân khúc

```mermaid
flowchart LR
    A[Online Retail.xlsx] --> B[Làm sạch giao dịch]
    B --> C[Tính RFM theo khách hàng]
    C --> D[log1p]
    D --> E[StandardScaler]
    E --> F[K-Means]
    F --> G[Hồ sơ từng cụm]
    E --> H[Đánh giá K từ 2 đến 10]
```

| Chỉ số | Cách tính cho mỗi khách hàng |
|---|---|
| **R · Recency** | Số ngày tròn từ lần mua cuối đến mốc phân tích. Mốc này bằng thời điểm giao dịch cuối của toàn bộ dữ liệu cộng 24 giờ. |
| **F · Frequency** | Số mã hóa đơn `InvoiceNo` khác nhau. |
| **M · Monetary** | Tổng `Quantity × UnitPrice` trên các dòng mua hợp lệ, tính bằng GBP. |

Phép biến đổi `log1p` thu hẹp chênh lệch giữa các giá trị lớn. `StandardScaler` đưa ba đặc trưng về cùng thang đo trước khi K-Means tính khoảng cách. Cả ba bước được lưu trong một pipeline để xử lý khách hàng mới nhất quán với lúc huấn luyện.

<details>
<summary>Xem phân phối RFM trước và sau biến đổi log</summary>

![Phân phối Recency, Frequency và Monetary trên dữ liệu gốc và sau log1p](static/plots/rfm.svg)

</details>

## Lựa chọn số cụm

**K = 2 có điểm Silhouette cao nhất** trong các phương án từ 2 đến 10. Dự án chọn **K = 4** để tách riêng những nhóm có thể cần cách chăm sóc khác nhau, như khách mới mua với chi tiêu thấp và khách đã lâu chưa quay lại. Đổi lại, ranh giới giữa các cụm kém rõ hơn so với K = 2.

| K | Inertia ↓ | Silhouette ↑ | Davies–Bouldin ↓ | Calinski–Harabasz ↑ | ARI trung bình ↑ |
|---:|---:|---:|---:|---:|---:|
| 2 | 6.481,23 | 0,4329 | 0,8921 | 4.370,49 | 0,9991 |
| 3 | 4.867,85 | 0,3365 | 1,0480 | 3.627,28 | 0,9853 |
| **4** | **3.938,51** | **0,3371** | **1,0101** | **3.328,99** | **0,9710** |

| Elbow | Silhouette |
|---|---|
| ![Inertia theo số cụm](static/plots/inertia.svg) | ![Silhouette theo số cụm](static/plots/silhouette.svg) |

ARI so sánh nhãn khi thay `random_state=42` lần lượt bằng 7, 21 và 99 trên cùng dữ liệu, với `n_init=10`. Điểm 0,9710 cho thấy kết quả ít thay đổi khi khởi tạo lại. Độ ổn định trên các kỳ mua hàng khác vẫn cần được kiểm chứng.

## Các trang trong ứng dụng

| Đường dẫn | Chức năng |
|---|---|
| `/` | Xem xu hướng theo tháng và lọc khách hàng theo cụm |
| `/data` | Kiểm tra chất lượng dữ liệu và tra cứu giao dịch |
| `/rfm` | So sánh trung bình, trung vị và phân phối của từng chỉ số |
| `/kmeans` | So sánh quy mô, chi tiêu và hành vi của các cụm |
| `/evaluation` | Xem năm chỉ số đánh giá cho từng K từ 2 đến 10 |
| `/predict` | Gán khách hàng vào cụm có tâm gần nhất |
| `/report` | Tổng hợp và in báo cáo |

## Cấu trúc dự án

| Tệp hoặc thư mục | Vai trò |
|---|---|
| [app.py](app.py) | Các trang Flask và xử lý yêu cầu phân cụm |
| [train_final_model.py](train_final_model.py) | Làm sạch, tính RFM, huấn luyện, đánh giá và xuất kết quả |
| [test_rfm_web.py](test_rfm_web.py) | Kiểm thử dữ liệu, mô hình và ứng dụng |
| [templates/](templates/) và [static/](static/) | Giao diện Jinja, CSS và biểu đồ SVG |
| [requirements.txt](requirements.txt) | Phiên bản thư viện Python |
| `data/metrics.json` | Thống kê làm sạch, tên cụm và điểm đánh giá |
| `data/rfm_pipeline.pkl` | Pipeline mà Flask dùng để phân cụm khách hàng mới |

Tệp `kmeans_model.pkl` ở thư mục gốc là mô hình cũ. Nếu gặp lỗi thiếu `metrics.json` hoặc `rfm_pipeline.pkl`, kiểm tra đường dẫn Excel rồi chạy lại bước 2. Sau mỗi lần đổi bộ dữ liệu, hãy đối chiếu tên cụm với các giá trị RFM trung bình vì thứ tự cụm có thể thay đổi.
