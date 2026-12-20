
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler

# Đọc dữ liệu RFM
rfm = pd.read_csv('data/rfm_data.csv', index_col=0)

# Bước 1: Log Transformation
rfm_log = np.log1p(rfm)

print("Độ lệch sau Log Transformation:")
print(rfm_log.skew())

# Bước 2: Chuẩn hóa bằng StandardScaler
scaler = StandardScaler()

rfm_scaled = scaler.fit_transform(rfm_log)

# Chuyển kết quả về DataFrame
rfm_scaled = pd.DataFrame(
    rfm_scaled,
    columns=['Recency', 'Frequency', 'Monetary'],
    index=rfm.index
)

# Kiểm tra dữ liệu sau chuẩn hóa
print("\nDữ liệu sau chuẩn hóa:")
print(rfm_scaled.head())

print("\nGiá trị trung bình:")
print(rfm_scaled.mean())

print("\nĐộ lệch chuẩn:")
print(rfm_scaled.std())

# Lưu dữ liệu
rfm_scaled.to_csv('data/rfm_scaled.csv')

print("\nĐã lưu dữ liệu chuẩn hóa thành công!")
