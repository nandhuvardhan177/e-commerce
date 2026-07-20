from app import create_app
from models.product_model import Product

app = create_app()
with app.app_context():
    products_with_sizes = Product.query.filter(Product.sizes.isnot(None)).all()
    print(f"Number of products with sizes: {len(products_with_sizes)}")
    print("="*50)
    for product in products_with_sizes[:5]:  # Show first 5
        print(f"Product Name: {product.name}")
        print(f"Sizes: {product.sizes}")
        print()
