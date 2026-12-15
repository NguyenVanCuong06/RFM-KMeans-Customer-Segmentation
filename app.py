
from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def home():

    # Dữ liệu mẫu
    total_customers = 1200
    total_revenue = 500000000
    total_orders = 3500
    total_segments = 4

    return render_template(
        'index.html',
        customers=total_customers,
        revenue=total_revenue,
        orders=total_orders,
        segments=total_segments
    )

if __name__ == '__main__':
    app.run(debug=True)
