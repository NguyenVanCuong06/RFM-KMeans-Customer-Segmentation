
import pandas as pd
import joblib
from sklearn.cluster import KMeans

# Đọc dữ liệu RFM đã chuẩn hóa
rfm_scaled = pd.read_csv(
    'data/rfm_scaled.csv',
    index_col=0
)

# Đọc dữ liệu RFM ban đầu
rfm = pd.read_csv(
    'data/rfm_data.csv',
    index_col=0
)

# Khởi tạo mô hình K-means với K = 4
kmeans = KMeans(
    n_clusters=4,
    random_state=42,
    n_init=10
)

# Huấn luyện và dự đoán cụm
labels = kmeans.fit_predict(rfm_scaled)

# Gắn nhãn cụm vào dữ liệu RFM
result = rfm.copy()
result['Cluster'] = labels

# Lưu kết quả phân khúc
result.to_csv('data/customer_segments.csv')

# Lưu mô hình
joblib.dump(kmeans, 'kmeans_model.pkl')

print("Đã huấn luyện mô hình K-means thành công!")
print("\nSố lượng khách hàng từng cụm:")
print(result['Cluster'].value_counts().sort_index())

print("\nĐã lưu customer_segments.csv")
print("Đã lưu kmeans_model.pkl")
