from flask import Blueprint, jsonify
from models.category_model import Category

categories_bp = Blueprint('categories', __name__)

@categories_bp.route('/api/categories', methods=['GET'])
def get_categories():
    categories = Category.query.all()
    return jsonify({'success': True, 'data': [c.to_dict() for c in categories]}), 200
