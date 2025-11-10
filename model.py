from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()

class Customer(db.Model):
    __tablename__ = 'customers'

    customer_id=db.Column(db.Integer, primary_key=True)
    customer_name=db.Column(db.String(100),nullable=False)
    phone = db.Column(db.String(15),unique=True,nullable=False)
    created_at=db.Column(db.DateTime, default=datetime.utcnow)
    # Relation 

    orders=db.relationship('Order', backref='customer',lazy=True)

    def __repr__(self):
        return f'<Customer {self.customer_name}>'
    
class Menu(db.Model):
    __tablename__='menu'

    item_id=db.Column(db.Integer, primary_key=True)
    item_name=db.Column(db.String(100),nullable=False)
    item_price=db.Column(db.Numeric(10,2),nullable=False)
    item_category=db.Column(db.String(50))
    is_available=db.Column(db.Boolean, default=True, nullable=False)
    Info  = db.Column(db.Text, nullable=True)

    # Relation
    order_items = db.relationship('OrderItems', backref='menu_item',lazy=True)

    def __repr__(self):
        return f'<Menu{self.item_name}>'

class Order(db.Model):
    __tablename__='orders'

    order_id = db.Column(db.Integer, primary_key=True)
    table_no = db.Column(db.Integer,nullable=True)
    customer_id = db.Column(db.Integer,db.ForeignKey('customers.customer_id'),nullable=False)
    total = db.Column(db.Numeric(10,2),nullable=False)
    status = db.Column(db.Enum('Pending', 'Completed', 'Cancelled', name='order_status'),nullable=False,default='Pending' )
    order_type=db.Column(db.Enum('Dine-in', 'Takeaway',name='order_type_enum'),nullable=False)
    created_at=db.Column(db.DateTime, default=datetime.utcnow)

    #Relation
    order_items = db.relationship('OrderItems', backref='order', lazy=True, cascade='all, delete-orphan')
    payment = db.relationship('Payment', backref='order', uselist=False, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Order {self.order_id}>'

class OrderItems(db.Model):
    __tablename__='orderitems'

    order_item_id=db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer,db.ForeignKey('orders.order_id'), nullable=False)
    item_id=db.Column(db.Integer,db.ForeignKey('menu.item_id'),nullable=False)
    item_quantity=db.Column(db.Integer,nullable=False)
    subtotal=db.Column(db.Numeric(10,2),nullable=False,default=0.00)
    price=db.Column(db.Numeric(10,2),nullable=False,default=0.00)

class Payment(db.Model):
    __tablename__='payment'

    payment_id=db.Column(db.Integer,primary_key=True)
    order_id = db.Column( db.Integer,db.ForeignKey('orders.order_id'), nullable=False)
    payment_date=db.Column(db.DateTime, default=datetime.utcnow)
    payment_status=db.Column(db.Enum('Completed', 'Pending', 'Failed',name='payment_status_enum'),nullable=False,default='Completed')
    payment_method=db.Column(db.Enum('Cash', 'Card', 'UPI',name='payment_method_enum'),nullable=False)
    amount=db.Column(db.Numeric(10,2),nullable=False)







    

