
import pandas as pd

# Đọc dữ liệu gốc
df = pd.read_excel('data/Online Retail.xlsx')

print("Dữ liệu ban đầu:", df.shape)

# Loại bỏ dòng thiếu mã khách hàng
df = df.dropna(subset=['CustomerID'])

# Loại bỏ giao dịch có số lượng không hợp lệ
df = df[df['Quantity'] > 0]

# Loại bỏ giao dịch có đơn giá không hợp lệ
df = df[df['UnitPrice'] > 0]

# Loại bỏ hóa đơn bị hủy
df = df[~df['InvoiceNo'].astype(str).str.startswith('C')]

# Tạo bản sao dữ liệu sau khi làm sạch
df = df.copy()

# Lưu dữ liệu đã làm sạch
df.to_csv('data/online_retail_clean.csv', index=False)

print("Dữ liệu sau khi làm sạch:", df.shape)
print("Số dòng còn lại:", len(df))
print("Số CustomerID còn thiếu:", df['CustomerID'].isnull().sum())
print("Số Quantity <= 0:", (df['Quantity'] <= 0).sum())
print("Số UnitPrice <= 0:", (df['UnitPrice'] <= 0).sum())

print("Đã lưu dữ liệu sạch thành công!")
