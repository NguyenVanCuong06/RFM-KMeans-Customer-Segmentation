
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

# Đọc dữ liệu RFM đã chuẩn hóa
rfm_scaled = pd.read_csv(
    'data/rfm_scaled.csv',
    index_col=0
)

# Danh sách lưu kết quả
inertia_values = []
silhouette_values = []

# Thử số cụm K từ 2 đến 10
K_range = range(2, 11)

for k in K_range:

    # Khởi tạo mô hình K-means
    kmeans = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    # Huấn luyện mô hình
    labels = kmeans.fit_predict(rfm_scaled)

    # Lưu WCSS (Inertia)
    inertia_values.append(kmeans.inertia_)

    # Tính Silhouette Score
    score = silhouette_score(rfm_scaled, labels)
    silhouette_values.append(score)

    print(
        f"K = {k}, "
        f"Inertia = {kmeans.inertia_:.2f}, "
        f"Silhouette = {score:.4f}"
    )

# Vẽ biểu đồ Elbow
plt.figure(figsize=(8, 5))
plt.plot(K_range, inertia_values, marker='o')
plt.xlabel('Number of Clusters (K)')
plt.ylabel('Inertia (WCSS)')
plt.title('Elbow Method')
plt.grid()
plt.show()

# Vẽ biểu đồ Silhouette
plt.figure(figsize=(8, 5))
plt.plot(K_range, silhouette_values, marker='o')
plt.xlabel('Number of Clusters (K)')
plt.ylabel('Silhouette Score')
plt.title('Silhouette Method')
plt.grid()
plt.show()
