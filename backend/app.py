from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from config import db, Config
from routes.products import products_bp
from routes.categories import categories_bp
from routes.cart import cart_bp
from routes.wishlist import wishlist_bp
from models.category_model import Category
from models.product_model import Product, Review
from models.user_model import User
import bcrypt
import random
import csv
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app)
    db.init_app(app)

    app.register_blueprint(products_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(wishlist_bp)

    @app.route('/api/health')
    def health():
        return jsonify({'status': 'healthy'}), 200

    @app.route('/static/images/products/<path:filename>')
    def serve_product_image(filename):
        return send_from_directory(
            os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'images', 'products'),
            filename
        )

    return app

CATEGORY_MAP_DATA = {
    'Clothing': 'Clothing and fashion items',
    'Home & Kitchen': 'Home goods and kitchen essentials',
    'Garden': 'Garden and outdoor supplies',
    'Jewelry': 'Jewelry and accessories',
    'Mobiles': 'Mobile phones and smartphones',
    'Laptops': 'Laptop computers and notebooks',
    'Watches': 'Watches and smartwatches',
    'Books': 'Books and study materials',
    'Beauty': 'Beauty and personal care products',
    'Shoes': 'Footwear and shoes',
    'Bags': 'Bags, backpacks and luggage',
    'Toys': 'Toys and games',
}

reviews_usernames = ['happy_customer', 'verified_buyer', 'shopaholic', 'product_reviewer', 'satisfied_user', 'regular_shopper', 'tech_enthusiast', 'fashion_lover']
reviews_comments = [
    'Great product, highly recommend!',
    'Good quality for the price.',
    'Exactly what I was looking for.',
    'Fast shipping and well packaged.',
    'Very satisfied with this purchase.',
    'Would buy again.',
    'Exceeded my expectations!',
    'Love it! Perfect for my needs.',
    'Decent product, works as described.',
    'Excellent value for money.'
]

def seed_data(app):
    print("Starting seeding...")
    with app.app_context():
        if Category.query.count() == 0:
            for name, desc in CATEGORY_MAP_DATA.items():
                db.session.add(Category(name=name, description=desc))
            db.session.commit()
            print(f"Seeded {len(CATEGORY_MAP_DATA)} categories")

        categories = {c.name: c.id for c in Category.query.all()}

        if Product.query.count() == 0:
            products = []
            csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'complete_products.csv')

            prod_map = {}
            with open(csv_path, newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    handle = row['Handle']
                    if handle not in prod_map:
                        prod_map[handle] = {
                            'images': [],
                            'title': row['Title'],
                            'body': row['Body (HTML)'],
                            'vendor': row['Vendor'],
                            'category': row['Type'],
                            'variant_price': row['Variant Price']
                        }
                    r = row
                    if r['Title']:
                        prod_map[handle]['title'] = r['Title']
                    if r['Body (HTML)']:
                        prod_map[handle]['body'] = r['Body (HTML)']
                    if r['Vendor']:
                        prod_map[handle]['vendor'] = r['Vendor']
                    if r['Type']:
                        prod_map[handle]['category'] = r['Type']
                    if r['Variant Price']:
                        prod_map[handle]['variant_price'] = r['Variant Price']
                    if r['Image Src']:
                        prod_map[handle]['images'].append(r['Image Src'])

            for idx, (handle, data) in enumerate(prod_map.items()):
                imgs = data['images']
                primary = imgs[0] if imgs else None
                cat_name = data['category'] if data['category'] in categories else 'Clothing'
                product = Product(
                    name=data['title'],
                    description=data['body'] if data['body'] else data['title'],
                    price=float(data['variant_price']) if data['variant_price'] else random.uniform(20, 200),
                    category_id=categories[cat_name],
                    stock_quantity=random.randint(5, 200),
                    image_url=primary,
                    brand=data['vendor'] or 'GenericBrand',
                    discount_percent=random.randint(0, 30),
                    images=imgs if imgs else None,
                    is_featured=idx < 40,
                    rating=round(random.uniform(3.5, 5.0), 1),
                    reviews_count=random.randint(2, 50)
                )
                products.append(product)

            print(f"Adding {len(products)} products to DB...")
            db.session.add_all(products)
            db.session.commit()
            print("Products added!")

            all_products = Product.query.all()
            for product in all_products:
                for _ in range(random.randint(1, 3)):
                    db.session.add(Review(
                        product_id=product.id,
                        username=random.choice(reviews_usernames),
                        rating=random.randint(3, 5),
                        comment=random.choice(reviews_comments)
                    ))
            db.session.commit()
            print("Reviews added!")

        if User.query.count() == 0:
            hashed_pw = bcrypt.hashpw(b'password123', bcrypt.gensalt())
            db.session.add(User(username='testuser', email='test@example.com', password_hash=hashed_pw.decode('utf-8')))
            db.session.commit()
            print("User added!")
    print("Seeding complete!")

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()
        seed_data(app)
    app.run(debug=True, use_reloader=False, port=5000)
