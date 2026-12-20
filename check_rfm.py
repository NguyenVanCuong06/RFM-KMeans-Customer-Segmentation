
import pandas as pd

# Đọc dữ liệu RFM
rfm = pd.read_csv('data/rfm_data.csv', index_col=0)

# Thống kê cơ bản
print("THỐNG KÊ RFM:")
print(rfm.describe())

# Kiểm tra độ lệch của dữ liệu
print("\nĐỘ LỆCH SKEWNESS:")
print(rfm.skew())

# Kiểm tra giá trị nhỏ nhất và lớn nhất
print("\nGIÁ TRỊ MIN - MAX:")
print(rfm.agg(['min', 'max']))
