from flask import Flask, render_template
from config import Config
from model import db

app = Flask(__name__)

app.config.from_object(Config)

db.init_app(app)

# Serve HTML pages
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/customers-page')
def customers_page():
    return render_template('customers.html')

@app.route('/menu-page')
def menu_page():
    return render_template('menu.html')

@app.route('/orders-page')
def orders_page():
    return render_template('orders.html')

@app.route('/create-order-page')
def create_order_page():
    return render_template('create_order.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")
        from routes import *
    
    app.run(debug=True)