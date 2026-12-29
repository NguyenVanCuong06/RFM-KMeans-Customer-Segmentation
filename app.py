
from flask import Flask, render_template, request
import pandas as pd
import json
import math
from functools import lru_cache
import joblib
from train_final_model import DATA, FEATURES


def metrics():
    return json.loads((DATA / 'metrics.json').read_text(encoding='utf8'))


def names():
    return {int(i): label for i, label in metrics()['names'].items()}


app = Flask(__name__)


# ==============================
# DASHBOARD
# ==============================

@lru_cache(maxsize=1)
def monthly_sales(modified):
    sales = pd.read_csv(DATA / 'online_retail_clean.csv',
                        usecols=['InvoiceDate', 'Quantity', 'UnitPrice'])
    months = sales.InvoiceDate.str[:7]
    totals = (sales.Quantity * sales.UnitPrice).groupby(months).sum()
    return [(month[5:] + '/' + month[2:4], float(value)) for month, value in totals.items()]


@app.route('/')
def home():

    df = pd.read_csv(DATA / 'customer_segments.csv', index_col=0)

    cluster_names = names()

    total_customers = len(df)
    total_revenue = df['Monetary'].sum()
    total_orders = df['Frequency'].sum()
    total_segments = df['Cluster'].nunique()

    segment_summary = df.groupby('Cluster').agg(
        Customer_Count=('Recency', 'count'),
        Recency_Mean=('Recency', 'mean'),
        Frequency_Mean=('Frequency', 'mean'),
        Monetary_Mean=('Monetary', 'mean')
    ).reset_index()

    segment_summary['Segment_Name'] = (
        segment_summary['Cluster'].map(cluster_names)
    )

    segment_summary['Percentage'] = (
        segment_summary['Customer_Count'] / total_customers * 100
    )

    segments = segment_summary.to_dict('records')

    all_customers = df.reset_index()
    all_customers['Segment_Name'] = (
        all_customers['Cluster'].map(cluster_names)
    )

    selected_cluster = request.args.get('cluster', 'all')

    if selected_cluster != 'all':
        try:
            cluster_id = int(selected_cluster)

            if cluster_id not in cluster_names:
                selected_cluster = 'all'
            else:
                all_customers = all_customers[
                    all_customers['Cluster'] == cluster_id
                ]

        except ValueError:
            selected_cluster = 'all'

    filtered_count = len(all_customers)
    customer_list = all_customers.head(20).to_dict('records')

    return render_template(
        'index.html',
        monthly=monthly_sales((DATA / 'online_retail_clean.csv').stat().st_mtime_ns),
        customers=total_customers,
        revenue="{:,.0f}".format(total_revenue),
        orders=total_orders,
        total_segments=total_segments,
        segments=segments,
        customer_list=customer_list,
        selected_cluster=selected_cluster,
        filtered_count=filtered_count
    )


# ==============================
# QUẢN LÝ DỮ LIỆU
# ==============================

@app.route('/data')
def data_management():

    # Đọc dữ liệu đã làm sạch
    df = pd.read_csv(DATA / 'online_retail_clean.csv')

    # Thống kê dữ liệu
    total_transactions = len(df)
    total_customers = df['CustomerID'].nunique()
    total_countries = df['Country'].nunique()

    # Lấy từ khóa tìm kiếm
    keyword = request.args.get('customer_id', '').strip()

    # Tìm kiếm theo CustomerID
    if keyword:
        df = df[
            df['CustomerID'].astype(str).str.contains(
                keyword, case=False, na=False, regex=False
            )
        ]

    # Tổng số kết quả sau khi tìm kiếm
    filtered_count = len(df)

    # Hiển thị tối đa 20 dòng
    data_list = df.head(20).to_dict('records')

    return render_template(
        'data.html', audit=metrics()['audit'],
        total_transactions=total_transactions,
        total_customers=total_customers,
        total_countries=total_countries,
        filtered_count=filtered_count,
        data_list=data_list,
        keyword=keyword
    )

# ==============================
# PHÂN TÍCH RFM
# ==============================

@app.route('/rfm')
def rfm_analysis():

    # Đọc dữ liệu RFM đã phân tích
    original_df = df = pd.read_csv(DATA / 'rfm_data.csv', index_col=0)

    # Tìm kiếm khách hàng
    keyword = request.args.get('customer_id', '').strip()

    if keyword:
        df = df[
            df.index.astype(str).str.contains(
                keyword, case=False, na=False, regex=False
            )
        ]

    # Thống kê tổng quan từ toàn bộ dữ liệu


    total_customers = len(original_df)

    recency_mean = original_df['Recency'].mean()
    frequency_mean = original_df['Frequency'].mean()
    monetary_mean = original_df['Monetary'].mean()

    # Thống kê trung vị
    recency_median = original_df['Recency'].median()
    frequency_median = original_df['Frequency'].median()
    monetary_median = original_df['Monetary'].median()

    # Dữ liệu hiển thị
    filtered_count = len(df)
    rfm_list = df.head(20).reset_index().to_dict('records')

    return render_template(
        'rfm.html',
        total_customers=total_customers,
        recency_mean=recency_mean,
        frequency_mean=frequency_mean,
        monetary_mean=monetary_mean,
        recency_median=recency_median,
        frequency_median=frequency_median,
        monetary_median=monetary_median,
        filtered_count=filtered_count,
        rfm_list=rfm_list,
        keyword=keyword
    )


# ==============================
# PHÂN CỤM K-MEANS
# ==============================

@app.route('/kmeans')
def kmeans_analysis():

    df = pd.read_csv(DATA / 'customer_segments.csv', index_col=0)

    cluster_names = names()

    # Thống kê các cụm
    cluster_summary = df.groupby('Cluster').agg(
        Customer_Count=('Recency', 'count'),
        Recency_Mean=('Recency', 'mean'),
        Frequency_Mean=('Frequency', 'mean'),
        Monetary_Mean=('Monetary', 'mean')
    ).reset_index()

    cluster_summary['Segment_Name'] = (
        cluster_summary['Cluster'].map(cluster_names)
    )

    cluster_summary['Percentage'] = (
        cluster_summary['Customer_Count'] / len(df) * 100
    )

    cluster_list = cluster_summary.to_dict('records')

    return render_template(
        'kmeans.html',
        total_customers=len(df),
        total_clusters=df['Cluster'].nunique(),
        cluster_list=cluster_list
    )
# REPORT
@app.route('/report')
def report():
    df = pd.read_csv(DATA / 'customer_segments.csv', index_col=0)

    cluster_names = names()

    summary = df.groupby('Cluster').agg(
        Customer_Count=('Recency', 'count'),
        Recency_Mean=('Recency', 'mean'),
        Frequency_Mean=('Frequency', 'mean'),
        Monetary_Mean=('Monetary', 'mean')
    ).reset_index()

    summary['Segment_Name'] = summary['Cluster'].map(cluster_names)
    summary['Percentage'] = summary['Customer_Count'] / len(df) * 100

    cluster_list = summary.to_dict('records')

    return render_template(
        'report.html', stats=metrics(),
        total_customers=len(df),
        total_clusters=df['Cluster'].nunique(),
        cluster_list=cluster_list
    )

@app.get('/evaluation')
def evaluation():
    return render_template('evaluation.html', stats=metrics())


@app.route('/predict', methods=['GET', 'POST'])
def predict():
    result = error = None
    if request.method == 'POST':
        try:
            r = int(request.form.get('Recency', ''))
            f = int(request.form.get('Frequency', ''))
            m = float(request.form.get('Monetary', ''))
            if not (0 <= r <= 10**9 and 1 <= f <= 10**9 and math.isfinite(m) and m > 0):
                raise ValueError
        except ValueError:
            error = 'Nhập số ngày nguyên từ 0, số hóa đơn nguyên từ 1 và chi tiêu dương hữu hạn.'
        else:
            model = joblib.load(DATA / 'rfm_pipeline.pkl')
            customer = pd.DataFrame([[r, f, m]], columns=FEATURES)
            label = int(model.predict(customer)[0])
            result = dict(label=label, name=names()[label],
                          distances=model.transform(customer)[0])
    return render_template('predict.html', result=result, error=error), 400 if error else 200


if __name__ == '__main__':
    app.run()
