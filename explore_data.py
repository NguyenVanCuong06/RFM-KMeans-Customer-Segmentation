
import pandas as pd

# Đọc dữ liệu Excel
df = pd.read_excel('data/Online Retail.xlsx')

# Hiển thị 5 dòng đầu tiên
print(df.head())

# Kiểm tra kích thước dữ liệu
print("Kích thước dữ liệu:", df.shape)

# Kiểm tra thông tin các cột
print(df.info())

# Thống kê dữ liệu
print(df.describe())
