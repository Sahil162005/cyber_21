from flask import request, jsonify
from app import app
from model import db, Customer, Menu ,Order, OrderItems, Payment

@app.route('/customer/add',methods=['POST'])
def add_customer():
    data=request.get_json()

    if not data or "customer_name" not in data or "phone" not in data:
        return jsonify(({"error": "Name and phone are required "})),400
    
    if not data["phone"].isdigit() or len(data["phone"]) < 10:
        return jsonify({"error": "Invalid phone number"}), 400
    
    
    
    customer= Customer(
        customer_name=data["customer_name"],
        phone=data["phone"]
    )
    try:
        db.session.add(customer)
        db.session.commit()
    except:
        db.session.rollback()
        return jsonify({"error" : "Phone number already exist"}),400

    return jsonify({"message" : "Customer added successfully"})

@app.route('/menu/add',methods=['POST'])
def add_menu():
    data=request.get_json()

    #validation

    if not data or "item_name" not in data or "item_price" not in data or "is_available" not in data:
        return jsonify(({"error" : "Item_name , price and availability is required"})),400
    
    try:
        price=float(data["item_price"])
        if price <=0:
            return jsonify({"error": "Item price must be positive"}), 400
    except ValueError:
         return jsonify({"error": "Item price must be a valid number"}), 400

    menu=Menu(
        item_name=data["item_name"],
        item_price=price,
        is_available=data["is_available"],
        item_category=data.get("item_category"),
        Info=data.get("Info")
    )
    try:
        db.session.add(menu)
        db.session.commit()
        return jsonify({"message": "Item added successfully"}),201 
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "failed to add item"}),500

@app.route('/customer',methods=['GET'])
def get_customers():
    customers=Customer.query.all()
    output= []
    for customer in customers:
        output.append({
            "customer_id" : customer.customer_id,
            "customer_name" : customer.customer_name,
            "phone":customer.phone,
            "created_at" : str(customer.created_at)
        })
    return jsonify(output),200
@app.route('/customer/<int:customer_id>',methods=['GET'])
def get_customer(customer_id):
    customer= Customer.query.get(customer_id)
    if not customer:
        return jsonify({"error":"Customer not found"}),404
    
    return jsonify({
        "customer_id" : customer.customer_id,
            "customer_name" : customer.customer_name,
            "phone":customer.phone,
            "created_at" : str(customer.created_at)
    }),200

@app.route('/menu',methods=['GET'])
def get_menu():
    menus=Menu.query.all()
    output=[]
    for item in menus :
        output.append({
            "item_id":item.item_id,
            "item_name":item.item_name,
            "item_price":item.item_price,
            "item_category":item.item_category,
            "is_available":item.is_available,
            "Info":item.Info
        })
    return jsonify(output),200

@app.route('/menu/<int:item_id>',methods=['GET'])
def get_menu_item(item_id):
    item=Menu.query.get(item_id)
    if not item:
        return jsonify({"error":"Item not found"}),404
    
    return jsonify({
         "item_id":item.item_id,
            "item_name":item.item_name,
            "item_price":item.item_price,
            "item_category":item.item_category,
            "is_available":item.is_available,
            "Info":item.Info
    }),200

@app.route('/menu/<int:item_id>',methods=['PUT'])
def update_menu_item(item_id):
    item=Menu.query.get(item_id)
    if not item:
        return jsonify({"error": "Item not found"}), 404
    data=request.get_json()
    if "item_name" in data:
        item.item_name=data["item_name"]

    if "item_price" in data:
        try:
            price=float(data["item_price"])
            if price <=0:
             return jsonify({"error": "Item price must be positive"}), 400
        except ValueError:
         return jsonify({"error": "Item price must be a valid number"}), 400
        item.item_price=price
    if "item_category" in data:
        item.item_category=data["item_category"]
    
    if "is_available" in data:
        item.is_available= data["is_available"]
    
    if "Info" in data:
        item.Info = data["Info"]
    
    try:
        db.session.commit()
        return jsonify({"message": "Item updated successfully"}),200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "failed to update item"}),500

@app.route('/menu/<int:item_id>',methods=['DELETE'])
def delete_menu_item(item_id):
    item=Menu.query.get(item_id)
    if not item:
        return jsonify({"error":"Item not found"}),404
    db.session.delete(item)
    try:
        db.session.commit()
        return jsonify({"message": "Item deleted successfully"}),200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "failed to delete item"}),500

@app.route('/customer/<int:customer_id>',methods=['PUT'])
def update_customer(customer_id):
    person = Customer.query.get(customer_id)
    if not person :
        return jsonify({"error":" Customer not found"}),404
    data=request.get_json()

    if "customer_name" in data :
        person.customer_name=data["customer_name"]
    if "phone" in data :
        if not data["phone"].isdigit() or len(data["phone"])<10:
            return jsonify({"error":"Invalid format of phone number"}),200
        person.phone=data["phone"]
    
    if "created_at" in data:
        person.created_at = data["created_at"]
    
    try:
        db.session.commit()
        return jsonify({"message": "customer updated successfully"}),200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "failed to update customer"}),500
    
@app.route('/customer/<int:customer_id>',methods= ['DELETE'])
def delete_customer(customer_id):
    person = Customer.query.get(customer_id)
    if not person :
        return jsonify({"error" : "Customer not found"}),404
    db.session.delete(person)

    try:
        db.session.commit()
        return jsonify({"Message" : "Customer record deleted"}),200
    except Exception as e:
        return jsonify({"error": "failed to delete customer record"}),500

@app.route('/orders/add',methods=['POST'])
def add_order():
    data=request.get_json()
    if not data:
        return jsonify({"error" : "no data provided"}),400
    
    required_fields=["customer_id","order_type","items"]
    
    for field in required_fields:
        if field not in data:
            return jsonify({"error":f"{field} is required"}),400
    
    if data["order_type"] not in ["Dine-in", "Takeaway"]:
        return jsonify({"error":"Invalid Order Type"}),400
    
    if data["order_type"]=="Dine-in" and not data.get("table_no"):
        return jsonify({"error": "table_no required for Dine-in"}), 400
    
    if not isinstance(data["items"], list):
        return jsonify({"error": "items must be a list"}), 400
    
    if len(data["items"]) == 0:
        return jsonify({"error": "items list cannot be empty"}), 400
    
    customer = Customer.query.get(data["customer_id"])
    if not customer:
        return jsonify({"error":"Customer not found"}),404
    
    total_amount=0
    order_items_data= []

    for idx,item in enumerate(data["items"]):
        if "item_id" not in item:
            return jsonify({"error": f"item_id missing at index {idx}"}), 400
        
        if "quantity" not in item:
            return jsonify({"error": f"quantity missing at index {idx}"}), 400
        
        try:
            quantity = int(item["quantity"])
            if quantity <= 0:
                return jsonify({"error": f"quantity must be positive at index {idx}"}), 400
        except (ValueError, TypeError):
            return jsonify({"error": f"Invalid quantity at index {idx}"}), 400
        
        menu_item = Menu.query.get(item["item_id"])

        if not menu_item:
            return jsonify({"error": f"Menu item with id {item['item_id']} not found"}), 404
        
        if not menu_item.is_available:
            return jsonify({"error": f"{menu_item.item_name} is currently unavailable"}), 400
        
        price = float(menu_item.item_price)
        subtotal = price*quantity
        total_amount+=subtotal

        order_items_data.append({
            "item_id": item["item_id"],
            "quantity": quantity,
            "price": price,
            "subtotal": subtotal
        })
    
    new_order=Order(
        customer_id=data["customer_id"],
        order_type= data["order_type"],
        table_no=data.get("table_no"),
        total=total_amount,
        status="Pending"
    )
    db.session.add(new_order)
    db.session.flush()

    for item_data in order_items_data:
        order_items=OrderItems(
            order_id=new_order.order_id,
            item_id=item_data["item_id"],
            item_quantity=item_data["quantity"],
            price=item_data["price"],
            subtotal=item_data["subtotal"]
        )
        db.session.add(order_items)

    try :
        db.session.commit()
        return jsonify({
            "message": "Order created successfully",
            "order_id": new_order.order_id,
            "total": float(total_amount),
            "status": new_order.status
        }),201
    except Exception as e :
        db.session.rollback()
        return jsonify({"error": "Failed to create order", "details": str(e)}), 500
    
@app.route('/orders',methods=['GET'])
def get_orders():
    orders=Order.query.all()

    output=[]

    for order in orders :
        output.append({
            "order_id":order.order_id,
            "customer_name":order.customer.customer_name,
            "customer_phone":order.customer.phone,
            "order_type":order.order_type,
            "table_no":order.table_no,
            "total":float(order.total),
            "status":order.status,
            "created_at": str(order.created_at)
        })
    
    return jsonify(output),200

@app.route('/orders/<int:order_id>',methods=['GET'])
def get_order(order_id):
    order=Order.query.get(order_id)
    if not order :
        return jsonify({"error": "Order not found"}), 404
    
    items=[]
    for order_item in order.order_items:
        items.append({
            "item_name" : order_item.menu_item.item_name,
            "quantity": order_item.item_quantity,
            "price": float(order_item.price),
            "subtotal": float(order_item.subtotal)
        })

    return jsonify({
        "order_id": order.order_id,
        "customer_name": order.customer.customer_name,
        "customer_phone": order.customer.phone,
        "order_type": order.order_type,
        "table_no": order.table_no,
        "status": order.status,
        "total": float(order.total),
        "created_at": str(order.created_at),
        "items": items
    }), 200

@app.route('/orders/<int:order_id>/status',methods=['PUT'])
def update_order_status(order_id):
    order=Order.query.get(order_id)
    data=request.get_json()
    if not order:
        return jsonify({"error":"order not found"}),404
    if data["status"] not in ["Pending", "Completed", "Cancelled"]:
         return jsonify({"error":"Invalid Order status"}),400
    
    order.status=data["status"]
    try:
        db.session.commit()
        return jsonify({"message": "order updated successfully"}),200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "failed to update order"}),500

@app.route('/orders/<int:order_id>',methods=['DELETE'])
def delete_order(order_id):
    order=Order.query.get(order_id)
    if not order:
        return jsonify({"error":"order not found"}),404
    
    db.session.delete(order)

    try:
        db.session.commit()
        return jsonify({"Message" : "order deleted"}),200
    except Exception as e:
        return jsonify({"error": "failed to delete order"}),500
    

@app.route('/payment/add',methods=['POST'])
def add_payment():
    data=request.get_json()

    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    required_fields=["order_id","payment_method","amount"]

    for field in required_fields:
        if field not in data:
            return jsonify({"error":f"{field} is required"}),400
    
    order=Order.query.get(data["order_id"])
    if not order :
        return jsonify({"error":"order does not exist"}),400
    
    # Check if payment already exists for this order
    existing_payment = Payment.query.filter_by(order_id=data["order_id"]).first()
    if existing_payment:
        return jsonify({"error": "Payment already exists for this order"}), 400
    # Validate payment method
    valid_methods = ["Cash", "Card", "UPI"]
    if data["payment_method"] not in valid_methods:
        return jsonify({"error": "Invalid payment method. Must be Cash, Card, or UPI"}), 400
    
    # Validate amount
    try:
        amount = float(data["amount"])
        if amount <= 0:
            return jsonify({"error": "Amount must be positive"}), 400
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid amount"}), 400
    
    # Check if amount matches order total
    if amount != float(order.total):
        return jsonify({"error": f"Payment amount must match order total of ₹{order.total}"}), 400
    
    # Create payment
    payment = Payment(
        order_id=data["order_id"],
        payment_method=data["payment_method"],
        amount=amount,
        payment_status=data.get("payment_status", "Completed")  # Default to Completed
    )
    
    # Update order status to Completed
    order.status = "Completed"
    
    try:
        db.session.add(payment)
        db.session.commit()
        return jsonify({
            "message": "Payment recorded successfully",
            "payment_id": payment.payment_id,
            "order_id": payment.order_id,
            "amount": float(payment.amount),
            "payment_method": payment.payment_method
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to record payment", "details": str(e)}), 500


@app.route('/payments', methods=['GET'])
def get_payments():
    payments = Payment.query.all()
    output = []
    
    for payment in payments:
        output.append({
            "payment_id": payment.payment_id,
            "order_id": payment.order_id,
            "customer_name": payment.order.customer.customer_name,
            "customer_phone": payment.order.customer.phone,
            "amount": float(payment.amount),
            "payment_method": payment.payment_method,
            "payment_status": payment.payment_status,
            "payment_date": str(payment.payment_date)
        })
    
    return jsonify(output), 200


@app.route('/payment/order/<int:order_id>', methods=['GET'])
def get_payment_by_order(order_id):
    # Find payment for this order
    payment = Payment.query.filter_by(order_id=order_id).first()
    
    if not payment:
        return jsonify({"error": "Payment not found for this order"}), 404
    
    return jsonify({
        "payment_id": payment.payment_id,
        "order_id": payment.order_id,
        "customer_name": payment.order.customer.customer_name,
        "order_total": float(payment.order.total),
        "amount": float(payment.amount),
        "payment_method": payment.payment_method,
        "payment_status": payment.payment_status,
        "payment_date": str(payment.payment_date)
    }), 200


@app.route('/payment/<int:payment_id>', methods=['GET'])
def get_payment(payment_id):
    payment = Payment.query.get(payment_id)
    
    if not payment:
        return jsonify({"error": "Payment not found"}), 404
    
    return jsonify({
        "payment_id": payment.payment_id,
        "order_id": payment.order_id,
        "customer_name": payment.order.customer.customer_name,
        "order_total": float(payment.order.total),
        "amount": float(payment.amount),
        "payment_method": payment.payment_method,
        "payment_status": payment.payment_status,
        "payment_date": str(payment.payment_date)
    }), 200


        
    
