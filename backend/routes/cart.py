from flask import Blueprint, request
from models.cart_model import Cart
from models.product_model import Product
from config import db
from utils.helpers import success_response, error_response

cart_bp = Blueprint('cart', __name__)

@cart_bp.route('/api/cart/<int:user_id>', methods=['GET'])
def get_cart(user_id):
    try:
        cart_items = Cart.query.filter_by(user_id=user_id).all()
        total = sum((float(item.product.price) * (1 - (item.product.discount_percent or 0) / 100.0)) * item.quantity for item in cart_items if item.product)
        return success_response({
            'items': [item.to_dict() for item in cart_items],
            'total': round(total, 2),
            'count': len(cart_items)
        })
    except Exception as e:
        return error_response('Failed to fetch cart', 500, str(e))

@cart_bp.route('/api/cart', methods=['POST'])
def add_to_cart():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        product_id = data.get('product_id')
        quantity = data.get('quantity', 1)
        selected_size = data.get('selected_size')

        product = Product.query.get(product_id)
        if not product or product.stock_quantity < quantity:
            return error_response('Insufficient stock or product not found', 400)

        existing = Cart.query.filter_by(user_id=user_id, product_id=product_id, selected_size=selected_size).first()
        if existing:
            existing.quantity += quantity
        else:
            new_item = Cart(user_id=user_id, product_id=product_id, quantity=quantity, selected_size=selected_size)
            db.session.add(new_item)
        
        db.session.commit()
        return success_response(None, 'Item added to cart', 201)
    except Exception as e:
        db.session.rollback()
        return error_response('Failed to add item', 500, str(e))

@cart_bp.route('/api/cart/<int:id>', methods=['PUT'])
def update_cart(id):
    data = request.get_json()
    quantity = data.get('quantity')
    item = Cart.query.get_or_404(id)
    
    if quantity <= 0:
        db.session.delete(item)
    else:
        item.quantity = quantity
    
    db.session.commit()
    return success_response(None, 'Cart updated')

@cart_bp.route('/api/cart/<int:id>', methods=['DELETE'])
def remove_from_cart(id):
    item = Cart.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    return success_response(None, 'Item removed')
