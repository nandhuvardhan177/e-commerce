from flask import Blueprint, request
from models.product_model import Product, Review
from config import db
from utils.helpers import success_response, error_response

products_bp = Blueprint('products', __name__)

@products_bp.route('/api/products', methods=['GET'])
def get_products():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 100, type=int)
        search = request.args.get('search', '')
        category_id = request.args.get('category', type=int)
        gender = request.args.get('gender', '')
        min_price = request.args.get('min_price', type=float)
        max_price = request.args.get('max_price', type=float)
        sort_by = request.args.get('sort', 'created_at')
        sort_order = request.args.get('order', 'desc')

        query = Product.query
        if search:
            query = query.filter(Product.name.ilike(f'%{search}%'))
        if category_id:
            query = query.filter(Product.category_id == category_id)
        if gender:
            query = query.filter(Product.gender == gender)
        if min_price is not None:
            query = query.filter(Product.price >= min_price)
        if max_price is not None:
            query = query.filter(Product.price <= max_price)

        sort_column = getattr(Product, sort_by, Product.created_at)
        if sort_order == 'asc':
            query = query.order_by(sort_column.asc())
        else:
            query = query.order_by(sort_column.desc())

        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return success_response({
            'products': [p.to_dict() for p in pagination.items],
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        })
    except Exception as e:
        return error_response('Failed to fetch products', 500, str(e))

@products_bp.route('/api/products/<int:id>', methods=['GET'])
def get_product(id):
    product = Product.query.get(id)
    if not product:
        return error_response('Product not found', 404)
    return success_response(product.to_dict())

@products_bp.route('/api/products/featured', methods=['GET'])
def get_featured_products():
    products = Product.query.filter(Product.is_featured == True, Product.stock_quantity > 0).limit(20).all()
    return success_response([p.to_dict() for p in products])

@products_bp.route('/api/products/<int:id>/reviews', methods=['POST'])
def add_product_review(id):
    try:
        data = request.get_json()
        username = data.get('username')
        rating = data.get('rating')
        comment = data.get('comment')
        
        if not username or not rating or not comment:
            return error_response('Missing required fields', 400)
            
        product = Product.query.get(id)
        if not product:
            return error_response('Product not found', 404)
            
        new_review = Review(product_id=id, username=username, rating=int(rating), comment=comment)
        db.session.add(new_review)
        
        # Calculate new average rating and review count
        reviews = Review.query.filter_by(product_id=id).all()
        ratings = [r.rating for r in reviews] + [int(rating)]
        product.reviews_count = len(ratings)
        product.rating = round(sum(ratings) / len(ratings), 1)
        
        db.session.commit()
        return success_response(new_review.to_dict(), 'Review added successfully', 201)
    except Exception as e:
        db.session.rollback()
        return error_response('Failed to add review', 500, str(e))
