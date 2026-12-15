
import pandas as pd

# Đọc dữ liệu đã làm sạch
df = pd.read_csv('data/online_retail_clean.csv')

# Chuyển InvoiceDate về kiểu ngày tháng
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])

# Ngày phân tích: sau ngày giao dịch cuối cùng 1 ngày
analysis_date = df['InvoiceDate'].max() + pd.Timedelta(days=1)

# Tính RFM theo từng khách hàng
rfm = df.groupby('CustomerID').agg({
    'InvoiceDate': lambda x: (analysis_date - x.max()).days,
    'InvoiceNo': 'nunique',
    'Quantity': 'sum'
})

# Đổi tên cột
rfm = rfm.rename(columns={
    'InvoiceDate': 'Recency',
    'InvoiceNo': 'Frequency',
    'Quantity': 'TotalQuantity'
})

# Tính Monetary = Quantity * UnitPrice
df['Revenue'] = df['Quantity'] * df['UnitPrice']

monetary = df.groupby('CustomerID')['Revenue'].sum()

rfm['Monetary'] = monetary

# Bỏ cột số lượng, chỉ giữ 3 chỉ số RFM
rfm = rfm[['Recency', 'Frequency', 'Monetary']]

print("5 khách hàng đầu tiên:")
print(rfm.head())

print("\nKích thước bảng RFM:", rfm.shape)

# Lưu kết quả
rfm.to_csv('data/rfm_data.csv')
