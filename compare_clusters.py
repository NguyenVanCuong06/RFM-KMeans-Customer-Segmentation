
import pandas as pd
from sklearn.cluster import KMeans

# Đọc dữ liệu RFM gốc
rfm = pd.read_csv('data/rfm_data.csv', index_col=0)

# Đọc dữ liệu RFM đã chuẩn hóa
rfm_scaled = pd.read_csv('data/rfm_scaled.csv', index_col=0)

# Các giá trị K cần so sánh
K_values = [2, 3, 4]

for k in K_values:

    print(f"\n========== PHÂN TÍCH K = {k} ==========")

    # Khởi tạo mô hình
    kmeans = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    # Huấn luyện và lấy nhãn cụm
    labels = kmeans.fit_predict(rfm_scaled)

    # Gắn nhãn cụm vào dữ liệu RFM gốc
    result = rfm.copy()
    result['Cluster'] = labels

    # Thống kê đặc điểm từng cụm
    summary = result.groupby('Cluster').agg(
    Customer_Count=('Recency', 'count'),

    Recency_Mean=('Recency', 'mean'),
    Recency_Median=('Recency', 'median'),

    Frequency_Mean=('Frequency', 'mean'),
    Frequency_Median=('Frequency', 'median'),

    Monetary_Mean=('Monetary', 'mean'),
    Monetary_Median=('Monetary', 'median')
    )

    # Tính tỷ lệ khách hàng của từng cụm
    summary['Percentage'] = (
        summary['Customer_Count'] / len(result) * 100
    )

    print(summary.round(2))
