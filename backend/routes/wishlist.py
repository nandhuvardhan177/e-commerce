from flask import Blueprint, request
from models.product_model import Product, Wishlist
from models.user_model import User
from config import db
from utils.helpers import success_response, error_response

wishlist_bp = Blueprint('wishlist', __name__)

@wishlist_bp.route('/api/wishlist/<int:user_id>', methods=['GET'])
def get_wishlist(user_id):
    try:
        wishlist_items = Wishlist.query.filter_by(user_id=user_id).all()
        return success_response([item.to_dict() for item in wishlist_items])
    except Exception as e:
        return error_response('Failed to fetch wishlist', 500, str(e))

@wishlist_bp.route('/api/wishlist/<int:user_id>/<int:product_id>', methods=['POST'])
def add_to_wishlist(user_id, product_id):
    try:
        # Check if already in wishlist
        existing = Wishlist.query.filter_by(user_id=user_id, product_id=product_id).first()
        if existing:
            return error_response('Product already in wishlist', 400)
        
        product = Product.query.get(product_id)
        if not product:
            return error_response('Product not found', 404)
        
        new_item = Wishlist(user_id=user_id, product_id=product_id)
        db.session.add(new_item)
        db.session.commit()
        return success_response(new_item.to_dict(), 'Added to wishlist', 201)
    except Exception as e:
        db.session.rollback()
        return error_response('Failed to add to wishlist', 500, str(e))

@wishlist_bp.route('/api/wishlist/<int:user_id>/<int:product_id>', methods=['DELETE'])
def remove_from_wishlist(user_id, product_id):
    try:
        item = Wishlist.query.filter_by(user_id=user_id, product_id=product_id).first()
        if not item:
            return error_response('Item not in wishlist', 404)
        
        db.session.delete(item)
        db.session.commit()
        return success_response(None, 'Removed from wishlist')
    except Exception as e:
        db.session.rollback()
        return error_response('Failed to remove from wishlist', 500, str(e))
