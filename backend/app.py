from flask import Flask, jsonify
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

    return app

def seed_data(app):
    print("Starting seeding...")
    with app.app_context():
        print("Seeding categories...")
        # Seed 3 Categories based on CSV files
        if Category.query.count() == 0:
            categories = [
                Category(name='Apparel', description='Clothing and fashion items'),
                Category(name='Home & Garden', description='Home goods and garden supplies'),
                Category(name='Jewelry', description='Jewelry and accessories')
            ]
            db.session.add_all(categories)
            db.session.commit()
            print(f"Seeded {len(categories)} categories")
        
        # Get category IDs
        categories = Category.query.all()
        category_map = {
            'Apparel': categories[0].id,
            'Home & Garden': categories[1].id,
            'Jewelry': categories[2].id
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

        if Product.query.count() == 0:
            products = []
            
            # Process Apparel CSV
            print("Processing Apparel CSV...")
            csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'apparel.csv')
            product_data_map = {}  # key: handle
            
            with open(csv_path, newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    handle = row['Handle']
                    
                    # Initialize product entry if not exists
                    if handle not in product_data_map:
                        product_data_map[handle] = {
                            'images': [],
                            'sizes': set(),
                            'title': row['Title'],
                            'body': row['Body (HTML)'],
                            'vendor': row['Vendor'],
                            'variant_price': row['Variant Price']
                        }
                    # Update fields if they are not set yet (only the first row has them)
                    if row['Title']:
                        product_data_map[handle]['title'] = row['Title']
                    if row['Body (HTML)']:
                        product_data_map[handle]['body'] = row['Body (HTML)']
                    if row['Vendor']:
                        product_data_map[handle]['vendor'] = row['Vendor']
                    if row['Variant Price']:
                        product_data_map[handle]['variant_price'] = row['Variant Price']
                    
                    # Add image if exists
                    if row['Image Src']:
                        product_data_map[handle]['images'].append(row['Image Src'])
                    
                    # Add size if option1 is size and not default
                    if row['Option1 Name'].lower() == 'size' and row['Option1 Value'] and row['Option1 Value'] != 'Default Title':
                        product_data_map[handle]['sizes'].add(row['Option1 Value'])
            
            # Now add apparel products to list
            for handle, data in product_data_map.items():
                product_images = data['images']
                primary_image = product_images[0] if product_images else None
                is_featured = len(products) < 20
                # If CSV has some sizes in words, but let's normalize to S/M/L/XL for consistency
                if len(data['sizes']) > 0:
                    sizes_list = ['S', 'M', 'L', 'XL']
                else:
                    sizes_list = ['S', 'M', 'L', 'XL']
                
                product = Product(
                    name=data['title'],
                    description=data['body'] if data['body'] else data['title'],
                    price=float(data['variant_price']) if data['variant_price'] else random.uniform(20, 200),
                    category_id=category_map['Apparel'],
                    stock_quantity=random.randint(5, 200),
                    image_url=primary_image,
                    brand=data['vendor'],
                    discount_percent=random.randint(0, 30),
                    sizes=sizes_list,
                    images=product_images if len(product_images) > 0 else None,
                    is_featured=is_featured,
                    rating=round(random.uniform(3.5, 5.0), 1),
                    reviews_count=random.randint(2, 50)
                )
                products.append(product)
            print(f"Processed Apparel CSV, now {len(products)} products")
            
            # Process Home & Garden CSV
            print("Processing Home & Garden CSV...")
            csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'home-and-garden.csv')
            product_data_map = {}
            
            with open(csv_path, newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    handle = row['Handle']
                    if handle not in product_data_map:
                        product_data_map[handle] = {
                            'images': [],
                            'title': row['Title'],
                            'body': row['Body (HTML)'],
                            'vendor': row['Vendor'],
                            'variant_price': row['Variant Price']
                        }
                    if row['Title']:
                        product_data_map[handle]['title'] = row['Title']
                    if row['Body (HTML)']:
                        product_data_map[handle]['body'] = row['Body (HTML)']
                    if row['Vendor']:
                        product_data_map[handle]['vendor'] = row['Vendor']
                    if row['Variant Price']:
                        product_data_map[handle]['variant_price'] = row['Variant Price']
                    if row['Image Src']:
                        product_data_map[handle]['images'].append(row['Image Src'])
            
            for handle, data in product_data_map.items():
                product_images = data['images']
                primary_image = product_images[0] if product_images else None
                is_featured = len(products) < 40 and len(products) >=20
                
                product = Product(
                    name=data['title'],
                    description=data['body'] if data['body'] else data['title'],
                    price=float(data['variant_price']) if data['variant_price'] else random.uniform(20, 200),
                    category_id=category_map['Home & Garden'],
                    stock_quantity=random.randint(5, 200),
                    image_url=primary_image,
                    brand=data['vendor'],
                    discount_percent=random.randint(0, 30),
                    images=product_images if len(product_images) > 0 else None,
                    is_featured=is_featured,
                    rating=round(random.uniform(3.5, 5.0), 1),
                    reviews_count=random.randint(2, 50)
                )
                products.append(product)
            print(f"Processed Home & Garden CSV, now {len(products)} products")
            
            # Process Jewelry CSV
            print("Processing Jewelry CSV...")
            csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'jewelery.csv')
            product_data_map = {}
            
            with open(csv_path, newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    handle = row['Handle']
                    if handle not in product_data_map:
                        product_data_map[handle] = {
                            'images': [],
                            'sizes': set(),
                            'title': row['Title'],
                            'body': row['Body (HTML)'],
                            'vendor': row['Vendor'],
                            'variant_price': row['Variant Price']
                        }
                    if row['Title']:
                        product_data_map[handle]['title'] = row['Title']
                    if row['Body (HTML)']:
                        product_data_map[handle]['body'] = row['Body (HTML)']
                    if row['Vendor']:
                        product_data_map[handle]['vendor'] = row['Vendor']
                    if row['Variant Price']:
                        product_data_map[handle]['variant_price'] = row['Variant Price']
                    if row['Image Src']:
                        product_data_map[handle]['images'].append(row['Image Src'])
                    # Check for size in jewelry too!
                    if row['Option1 Name'].lower() in ['size', 'ring size'] and row['Option1 Value'] and row['Option1 Value'] != 'Default Title':
                        product_data_map[handle]['sizes'].add(row['Option1 Value'])
            
            for handle, data in product_data_map.items():
                product_images = data['images']
                primary_image = product_images[0] if product_images else None
                is_featured = len(products) < 60 and len(products) >=40
                # Add standard jewelry sizes
                sizes_list = sorted(list(data['sizes'])) if len(data['sizes']) > 0 else ['5', '6', '7', '8', '9']
                
                product = Product(
                    name=data['title'],
                    description=data['body'] if data['body'] else data['title'],
                    price=float(data['variant_price']) if data['variant_price'] else random.uniform(20, 200),
                    category_id=category_map['Jewelry'],
                    stock_quantity=random.randint(5, 200),
                    image_url=primary_image,
                    brand=data['vendor'],
                    discount_percent=random.randint(0, 30),
                    sizes=sizes_list,
                    images=product_images if len(product_images) > 0 else None,
                    is_featured=is_featured,
                    rating=round(random.uniform(3.5, 5.0), 1),
                    reviews_count=random.randint(2, 50)
                )
                products.append(product)
            print(f"Processed Jewelry CSV, now {len(products)} products")
            
            print(f"Adding {len(products)} products to DB...")
            db.session.add_all(products)
            db.session.commit()
            print("Products added!")

            # Add reviews for products
            print("Adding reviews...")
            all_products = Product.query.all()
            for product in all_products:
                num_reviews = random.randint(1, 3)
                for _ in range(num_reviews):
                    review = Review(
                        product_id=product.id,
                        username=random.choice(reviews_usernames),
                        rating=random.randint(3, 5),
                        comment=random.choice(reviews_comments)
                    )
                    db.session.add(review)
            db.session.commit()
            print("Reviews added!")

        # Seed User
        print("Seeding user...")
        if User.query.count() == 0:
            hashed_pw = bcrypt.hashpw(b'password123', bcrypt.gensalt())
            user = User(
                username='testuser',
                email='test@example.com',
                password_hash=hashed_pw.decode('utf-8')
            )
            db.session.add(user)
            db.session.commit()
            print("User added!")
    print("Seeding complete!")

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()
        seed_data(app)
    app.run(debug=True, port=5000)
