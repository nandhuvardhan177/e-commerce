from config import db
from datetime import datetime

class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    stock_quantity = db.Column(db.Integer, nullable=False, default=0)
    image_url = db.Column(db.String(500))
    brand = db.Column(db.String(100), nullable=True)
    specifications = db.Column(db.JSON, nullable=True)
    gender = db.Column(db.String(50), nullable=True)
    sizes = db.Column(db.JSON, nullable=True)
    discount_percent = db.Column(db.Integer, default=0)
    images = db.Column(db.JSON, nullable=True)
    rating = db.Column(db.Float, default=0.0)
    reviews_count = db.Column(db.Integer, default=0)
    is_featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'price': float(self.price),
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else None,
            'stock_quantity': self.stock_quantity,
            'image_url': self.image_url,
            'brand': self.brand,
            'specifications': self.specifications,
            'gender': self.gender,
            'sizes': self.sizes,
            'discount_percent': self.discount_percent,
            'images': self.images,
            'rating': self.rating,
            'reviews_count': self.reviews_count,
            'is_featured': self.is_featured,
            'reviews': [r.to_dict() for r in self.reviews]
        }

class Review(db.Model):
    __tablename__ = 'reviews'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    username = db.Column(db.String(100), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    product = db.relationship('Product', backref=db.backref('reviews', lazy=True, cascade="all, delete-orphan"))

    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'username': self.username,
            'rating': self.rating,
            'comment': self.comment,
            'created_at': self.created_at.strftime('%Y-%m-%d')
        }

class Wishlist(db.Model):
    __tablename__ = 'wishlists'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    product = db.relationship('Product', backref=db.backref('wishlist_items', lazy=True, cascade="all, delete-orphan"))
    
    def to_dict(self):
        return {'id': self.id, 'user_id': self.user_id, 'product_id': self.product_id, 'product': self.product.to_dict() if self.product else None}
