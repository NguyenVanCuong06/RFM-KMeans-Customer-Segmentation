
import pandas as pd
from sklearn.cluster import KMeans

# Đọc dữ liệu RFM đã chuẩn hóa
rfm_scaled = pd.read_csv(
    'data/rfm_scaled.csv',
    index_col=0
)

# Những giá trị K cần thử nghiệm
K_values = [2, 3, 4]

# Thử huấn luyện K-means với từng giá trị K
for k in K_values:

    print(f"\n========== K = {k} ==========")

    # Khởi tạo mô hình
    kmeans = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    # Huấn luyện và dự đoán cụm
    labels = kmeans.fit_predict(rfm_scaled)

    # Đếm số khách hàng trong từng cụm
    cluster_counts = pd.Series(labels).value_counts().sort_index()

    print("Số lượng khách hàng trong từng cụm:")
    print(cluster_counts)

    print("Inertia:", round(kmeans.inertia_, 2))
