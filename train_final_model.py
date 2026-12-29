"""Rebuild all data, diagnostics and the fitted RFM pipeline from Excel."""
from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from sklearn.cluster import KMeans
from sklearn.metrics import (adjusted_rand_score, calinski_harabasz_score,
                             davies_bouldin_score, silhouette_score)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
FEATURES = ['Recency', 'Frequency', 'Monetary']
K = 4


def prepare(raw):
    df = raw.copy()
    audit = {'Dòng gốc': len(df)}
    df['InvoiceDate'] = pd.to_datetime(df.InvoiceDate, errors='coerce')
    for col in ['CustomerID', 'Quantity', 'UnitPrice']:
        df[col] = pd.to_numeric(df[col], errors='coerce').replace([np.inf, -np.inf], np.nan)
    valid = {
        'Thiếu hoặc sai mã khách': df.CustomerID.gt(0) & df.CustomerID.mod(1).eq(0),
        'Thiếu ngày hoặc mã hóa đơn': df.InvoiceDate.notna() & df.InvoiceNo.notna(),
        'Hóa đơn hủy': ~df.InvoiceNo.astype(str).str.startswith('C'),
        'Số lượng không hợp lệ': df.Quantity.gt(0),
        'Đơn giá không hợp lệ': df.UnitPrice.gt(0),
    }
    for reason, mask in valid.items():
        keep = mask.loc[df.index].fillna(False)
        audit[reason] = int((~keep).sum())
        df = df.loc[keep].copy()
    df['CustomerID'] = df.CustomerID.astype('int64')
    duplicates = df.duplicated()
    sales = df.Quantity * df.UnitPrice
    audit['Dòng giữ lại'] = len(df)
    audit['Dòng trùng sau lần đầu'] = int(duplicates.sum())
    audit['Giá trị các dòng trùng (£)'] = round(float(sales[duplicates].sum()), 2)
    grouped = df.groupby('CustomerID')
    cutoff = df.InvoiceDate.max() + pd.Timedelta(days=1)
    rfm = pd.DataFrame({
        'Recency': (cutoff - grouped.InvoiceDate.max()).dt.days,
        'Frequency': grouped.InvoiceNo.nunique(),
        'Monetary': sales.groupby(df.CustomerID).sum(),
    })
    if (not np.isfinite(rfm).all().all() or (rfm <= 0).any().any()
            or rfm.Frequency.sum() != df.InvoiceNo.nunique()
            or not np.isclose(rfm.Monetary.sum(), sales.sum())):
        raise ValueError('Kiểm tra lại RFM, mã hóa đơn và tổng giá trị mua hàng')
    for col in FEATURES:
        q1, q3 = rfm[col].quantile([.25, .75])
        margin = 1.5 * (q3 - q1)
        audit[f'{col} ngoài ngưỡng IQR'] = int((~rfm[col].between(q1-margin, q3+margin)).sum())
    return df, rfm, audit


def evaluate(x):
    rows = []
    for k in range(2, 11):
        model = KMeans(n_clusters=k, random_state=42, n_init=10).fit(x)
        labels = model.labels_
        stability = [adjusted_rand_score(labels, KMeans(
            n_clusters=k, random_state=seed, n_init=10).fit_predict(x))
            for seed in (7, 21, 99)]
        rows.append(dict(k=k, inertia=model.inertia_,
                         silhouette=silhouette_score(x, labels),
                         db=davies_bouldin_score(x, labels),
                         ch=calinski_harabasz_score(x, labels),
                         ari=float(np.mean(stability))))
    return rows


def charts(rfm, rows):
    folder = ROOT / 'static' / 'plots'
    folder.mkdir(exist_ok=True)
    fig = Figure(figsize=(9, 9), layout='constrained')
    for name, axes in zip(FEATURES, fig.subplots(3, 2)):
        for ax, values, label, color in zip(axes, [rfm[name], np.log1p(rfm[name])],
                                          [name, f'log(1 + {name})'], ['#2563eb', '#0d9488']):
            ax.hist(values, bins=30, color=color, rwidth=.94)
            ax.set_title(label)
            ax.set_ylabel('Số khách')
    fig.savefig(folder / 'rfm.svg')
    for key, title in [('inertia', 'Elbow · Inertia'), ('silhouette', 'Silhouette')]:
        fig = Figure(figsize=(6, 3.6), layout='constrained')
        ax = fig.subplots()
        ax.plot([r['k'] for r in rows], [r[key] for r in rows], 'o-', color='#2563eb')
        ax.scatter(K, rows[K-2][key], color='#ea580c', s=95, zorder=3)
        ax.set(title=title, xlabel='Số cụm K', xticks=range(2, 11))
        ax.grid(alpha=.2)
        fig.savefig(folder / f'{key}.svg')


def main():
    df, rfm, audit = prepare(pd.read_excel(DATA / 'Online Retail.xlsx'))
    pipeline = make_pipeline(FunctionTransformer(np.log1p), StandardScaler(),
                             KMeans(n_clusters=K, random_state=42, n_init=10))
    with threadpool_limits(limits=1):
        labels = pipeline.fit_predict(rfm)
        x = pipeline[:-1].transform(rfm)
        rows = evaluate(x)
    segments = rfm.assign(Cluster=labels)
    means = segments.groupby('Cluster')[FEATURES].mean()
    vip = means.Monetary.idxmax()
    inactive = means.drop(vip).Recency.idxmax()
    recent = means.drop([vip, inactive]).Recency.idxmin()
    names = {int(i): 'Khách hàng trung bình' for i in means.index}
    names.update({int(vip): 'Khách hàng giá trị cao', int(inactive): 'Lâu chưa quay lại',
                  int(recent): 'Mua gần đây, chi tiêu thấp'})
    charts(rfm, rows)
    df.to_csv(DATA / 'online_retail_clean.csv', index=False)
    rfm.to_csv(DATA / 'rfm_data.csv')
    pd.DataFrame(x, index=rfm.index, columns=FEATURES).to_csv(DATA / 'rfm_scaled.csv')
    segments.to_csv(DATA / 'customer_segments.csv')
    stats = dict(audit=audit, rows=rows, names=names, selected=K,
                 best=max(rows, key=lambda row: row['silhouette']))
    (DATA / 'metrics.json').write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding='utf8')
    joblib.dump(pipeline, DATA / 'rfm_pipeline.pkl')
    print('Training complete:', len(rfm), 'customers', rows[K-2])


if __name__ == '__main__':
    main()
