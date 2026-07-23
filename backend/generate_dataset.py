import csv
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
OUTPUT_FILE = os.path.join(DATA_DIR, 'complete_products.csv')

FIELDS = [
    'Handle', 'Title', 'Body (HTML)', 'Vendor', 'Type', 'Tags', 'Published',
    'Option1 Name', 'Option1 Value', 'Option2 Name', 'Option2 Value',
    'Option3 Name', 'Option3 Value', 'Variant SKU', 'Variant Grams',
    'Variant Inventory Tracker', 'Variant Inventory Qty', 'Variant Inventory Policy',
    'Variant Fulfillment Service', 'Variant Price', 'Variant Compare At Price',
    'Variant Requires Shipping', 'Variant Taxable', 'Variant Barcode',
    'Image Src', 'Image Position', 'Image Alt Text', 'Gift Card',
    'SEO Title', 'SEO Description',
    'Google Shopping / Google Product Category', 'Google Shopping / Gender',
    'Google Shopping / Age Group', 'Google Shopping / MPN',
    'Google Shopping / AdWords Grouping', 'Google Shopping / AdWords Labels',
    'Google Shopping / Condition', 'Google Shopping / Custom Product',
    'Google Shopping / Custom Label 0', 'Google Shopping / Custom Label 1',
    'Google Shopping / Custom Label 2', 'Google Shopping / Custom Label 3',
    'Google Shopping / Custom Label 4', 'Variant Image', 'Variant Weight Unit',
    'Variant Tax Code'
]

def read_existing_csv(filename):
    path = os.path.join(DATA_DIR, filename)
    products = []
    if os.path.exists(path):
        with open(path, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                products.append(row)
    return products

def make_product(handle, title, body, vendor, category, tags, price, compare_at, image_url, gender=''):
    return {
        'Handle': handle,
        'Title': title,
        'Body (HTML)': body,
        'Vendor': vendor,
        'Type': category,
        'Tags': tags,
        'Published': 'true',
        'Option1 Name': '',
        'Option1 Value': '',
        'Option2 Name': '',
        'Option2 Value': '',
        'Option3 Name': '',
        'Option3 Value': '',
        'Variant SKU': f'SKU-{handle.upper()}',
        'Variant Grams': '0',
        'Variant Inventory Tracker': '',
        'Variant Inventory Qty': '1',
        'Variant Inventory Policy': 'deny',
        'Variant Fulfillment Service': 'manual',
        'Variant Price': str(price),
        'Variant Compare At Price': str(compare_at) if compare_at else '',
        'Variant Requires Shipping': 'true',
        'Variant Taxable': 'true',
        'Variant Barcode': '',
        'Image Src': image_url,
        'Image Position': '1',
        'Image Alt Text': title,
        'Gift Card': 'false',
        'SEO Title': title,
        'SEO Description': body[:160] if body else title,
        'Google Shopping / Google Product Category': category,
        'Google Shopping / Gender': gender,
        'Google Shopping / Age Group': 'Adult',
        'Google Shopping / MPN': '',
        'Google Shopping / AdWords Grouping': '',
        'Google Shopping / AdWords Labels': '',
        'Google Shopping / Condition': 'new',
        'Google Shopping / Custom Product': 'false',
        'Google Shopping / Custom Label 0': '',
        'Google Shopping / Custom Label 1': '',
        'Google Shopping / Custom Label 2': '',
        'Google Shopping / Custom Label 3': '',
        'Google Shopping / Custom Label 4': '',
        'Variant Image': '',
        'Variant Weight Unit': 'kg',
        'Variant Tax Code': ''
    }

def img(seed):
    return f'https://picsum.photos/seed/{seed}/400/400'

all_products = []

# ============================================================
# 1. EXISTING PRODUCTS mapped to new categories
# ============================================================

# --- Clothing (from apparel.csv) ---
apparel = read_existing_csv('apparel.csv')
apparel_handles = {}
for row in apparel:
    h = row['Handle']
    if h not in apparel_handles:
        apparel_handles[h] = {'row': row, 'images': []}
    if row['Image Src']:
        apparel_handles[h]['images'].append(row['Image Src'])

cloth_count = 0
for handle, data in apparel_handles.items():
    r = data['row']
    img_url = data['images'][0] if data['images'] else img(f'clothing-{handle}')
    p = make_product(
        handle=handle,
        title=r['Title'],
        body=r['Body (HTML)'] or r['Title'],
        vendor=r['Vendor'] or 'FashionBrand',
        category='Clothing',
        tags=r['Tags'] or 'Clothing,Fashion',
        price=float(r['Variant Price']) if r['Variant Price'] else 49.99,
        compare_at=float(r['Variant Compare At Price']) if r.get('Variant Compare At Price') else None,
        image_url=img_url,
        gender=r.get('Google Shopping / Gender', '')
    )
    all_products.append(p)
    for i, extra_img in enumerate(data['images'][1:], start=2):
        extra = dict(p)
        extra['Title'] = ''
        extra['Body (HTML)'] = ''
        extra['Vendor'] = ''
        extra['Tags'] = ''
        extra['Variant Price'] = ''
        extra['Variant Compare At Price'] = ''
        extra['Image Src'] = extra_img
        extra['Image Position'] = str(i)
        all_products.append(extra)
    cloth_count += 1

print(f"Clothing: {cloth_count} existing products loaded")

# --- Home & Garden split into Home & Kitchen + Garden ---
home_garden = read_existing_csv('home-and-garden.csv')
hg_handles = {}
for row in home_garden:
    h = row['Handle']
    if h not in hg_handles:
        hg_handles[h] = {'row': row, 'images': []}
    if row['Image Src']:
        hg_handles[h]['images'].append(row['Image Src'])

hk_count = 0
garden_count = 0
for handle, data in hg_handles.items():
    r = data['row']
    img_url = data['images'][0] if data['images'] else img(f'home-{handle}')
    cat = r['Type'] if r.get('Type') in ('Indoor',) else 'Home & Kitchen'
    typ = r.get('Type', '')
    if typ == 'Outdoor':
        cat = 'Garden'
    else:
        cat = 'Home & Kitchen'

    p = make_product(
        handle=handle,
        title=r['Title'],
        body=r['Body (HTML)'] or r['Title'],
        vendor=r['Vendor'] or 'HomeBrand',
        category=cat,
        tags=r['Tags'] or cat,
        price=float(r['Variant Price']) if r['Variant Price'] else 49.99,
        compare_at=float(r['Variant Compare At Price']) if r.get('Variant Compare At Price') else None,
        image_url=img_url
    )
    all_products.append(p)
    for i, extra_img in enumerate(data['images'][1:], start=2):
        extra = dict(p)
        extra['Title'] = ''
        extra['Body (HTML)'] = ''
        extra['Vendor'] = ''
        extra['Tags'] = ''
        extra['Variant Price'] = ''
        extra['Variant Compare At Price'] = ''
        extra['Image Src'] = extra_img
        extra['Image Position'] = str(i)
        all_products.append(extra)
    if cat == 'Garden':
        garden_count += 1
    else:
        hk_count += 1

print(f"Home & Kitchen: {hk_count} products")
print(f"Garden: {garden_count} products")

# --- Jewelry ---
jewelry = read_existing_csv('jewelery.csv')
jewelry_handles = {}
for row in jewelry:
    h = row['Handle']
    if h not in jewelry_handles:
        jewelry_handles[h] = {'row': row, 'images': []}
    if row['Image Src']:
        jewelry_handles[h]['images'].append(row['Image Src'])

jewel_count = 0
for handle, data in jewelry_handles.items():
    r = data['row']
    img_url = data['images'][0] if data['images'] else img(f'jewel-{handle}')
    p = make_product(
        handle=handle,
        title=r['Title'],
        body=r['Body (HTML)'] or r['Title'],
        vendor=r['Vendor'] or 'JewelryBrand',
        category='Jewelry',
        tags=r['Tags'] or 'Jewelry',
        price=float(r['Variant Price']) if r['Variant Price'] else 49.99,
        compare_at=float(r['Variant Compare At Price']) if r.get('Variant Compare At Price') else None,
        image_url=img_url
    )
    all_products.append(p)
    for i, extra_img in enumerate(data['images'][1:], start=2):
        extra = dict(p)
        extra['Title'] = ''
        extra['Body (HTML)'] = ''
        extra['Vendor'] = ''
        extra['Tags'] = ''
        extra['Variant Price'] = ''
        extra['Variant Compare At Price'] = ''
        extra['Image Src'] = extra_img
        extra['Image Position'] = str(i)
        all_products.append(extra)
    jewel_count += 1

print(f"Jewelry: {jewel_count} products")

# ============================================================
# 2. SYNTHETIC PRODUCTS for new categories
# ============================================================

def add_synthetic(category, products_list):
    count = 0
    for prod in products_list:
        handle = prod['handle']
        p = make_product(
            handle=handle,
            title=prod['title'],
            body=prod['body'],
            vendor=prod.get('vendor', 'GenericBrand'),
            category=category,
            tags=prod.get('tags', category),
            price=prod['price'],
            compare_at=prod.get('compare_at'),
            image_url=img(handle),
            gender=prod.get('gender', '')
        )
        all_products.append(p)
        count += 1
    return count

# --- Mobiles ---
mobiles = [
    {'handle': 'iphone-16-pro', 'title': 'iPhone 16 Pro Max', 'body': 'Apple iPhone 16 Pro Max with A18 Pro chip, 256GB storage, 48MP camera system, and titanium design.', 'vendor': 'Apple', 'tags': 'Smartphone,Apple,5G', 'price': 1199.99, 'compare_at': 1299.99},
    {'handle': 'samsung-galaxy-s25', 'title': 'Samsung Galaxy S25 Ultra', 'body': 'Samsung Galaxy S25 Ultra with Snapdragon 8 Gen 4, 512GB, 200MP camera, S-Pen included.', 'vendor': 'Samsung', 'tags': 'Smartphone,Samsung,Android', 'price': 1099.99, 'compare_at': 1199.99},
    {'handle': 'google-pixel-10', 'title': 'Google Pixel 10 Pro', 'body': 'Google Pixel 10 Pro with Tensor G5 chip, 50MP camera, 7 years of updates.', 'vendor': 'Google', 'tags': 'Smartphone,Google,Android', 'price': 899.99, 'compare_at': 999.99},
    {'handle': 'oneplus-13', 'title': 'OnePlus 13', 'body': 'OnePlus 13 with Snapdragon 8 Gen 4, 16GB RAM, 256GB storage, 100W fast charging.', 'vendor': 'OnePlus', 'tags': 'Smartphone,OnePlus,Android', 'price': 799.99, 'compare_at': 899.99},
    {'handle': 'xiaomi-15-pro', 'title': 'Xiaomi 15 Pro', 'body': 'Xiaomi 15 Pro with Leica optics, 5000mAh battery, 120W hypercharging.', 'vendor': 'Xiaomi', 'tags': 'Smartphone,Xiaomi,Android', 'price': 699.99, 'compare_at': 799.99},
    {'handle': 'nothing-phone-3', 'title': 'Nothing Phone 3', 'body': 'Nothing Phone 3 with Glyph Interface, 50MP dual camera, transparent design.', 'vendor': 'Nothing', 'tags': 'Smartphone,Nothing,Android', 'price': 599.99, 'compare_at': 699.99},
    {'handle': 'motorola-edge-50', 'title': 'Motorola Edge 50 Pro', 'body': 'Motorola Edge 50 Pro with 200MP camera, 125W TurboPower charging, pOLED display.', 'vendor': 'Motorola', 'tags': 'Smartphone,Motorola,Android', 'price': 549.99, 'compare_at': 649.99},
    {'handle': 'asus-rog-phone-9', 'title': 'ASUS ROG Phone 9', 'body': 'ASUS ROG Phone 9 with Snapdragon 8 Gen 4, 165Hz AMOLED, 6000mAh battery, gaming triggers.', 'vendor': 'ASUS', 'tags': 'Smartphone,Gaming,ASUS', 'price': 999.99, 'compare_at': 1099.99},
    {'handle': 'oppo-find-n5', 'title': 'Oppo Find N5 Fold', 'body': 'Oppo Find N5 foldable smartphone with 7.8-inch inner display, Hasselblad cameras.', 'vendor': 'Oppo', 'tags': 'Smartphone,Foldable,Oppo', 'price': 1399.99, 'compare_at': 1499.99},
    {'handle': 'sony-xperia-1-vii', 'title': 'Sony Xperia 1 VII', 'body': 'Sony Xperia 1 VII with 4K HDR OLED, true optical zoom, flagship camera sensors.', 'vendor': 'Sony', 'tags': 'Smartphone,Sony,Android', 'price': 1099.99, 'compare_at': 1199.99},
]
mob_count = add_synthetic('Mobiles', mobiles)
print(f"Mobiles: {mob_count} products")

# --- Laptops ---
laptops = [
    {'handle': 'macbook-pro-16', 'title': 'MacBook Pro 16 M4', 'body': 'Apple MacBook Pro 16-inch with M4 Max chip, 64GB RAM, 2TB SSD, 22-hour battery.', 'vendor': 'Apple', 'tags': 'Laptop,Apple,MacBook', 'price': 2499.99, 'compare_at': 2699.99},
    {'handle': 'dell-xps-15', 'title': 'Dell XPS 15', 'body': 'Dell XPS 15 with Intel Core Ultra 9, 32GB RAM, 1TB SSD, OLED 3.5K display.', 'vendor': 'Dell', 'tags': 'Laptop,Dell,Windows', 'price': 1899.99, 'compare_at': 2099.99},
    {'handle': 'thinkpad-x1-carbon', 'title': 'Lenovo ThinkPad X1 Carbon Gen 13', 'body': 'Lenovo ThinkPad X1 Carbon with Intel Core Ultra 7, 16GB RAM, 512GB SSD, 4G LTE.', 'vendor': 'Lenovo', 'tags': 'Laptop,Lenovo,Business', 'price': 1699.99, 'compare_at': 1899.99},
    {'handle': 'surface-laptop-7', 'title': 'Microsoft Surface Laptop 7', 'body': 'Microsoft Surface Laptop 7 with Snapdragon X Elite, 16GB RAM, 512GB SSD, touchscreen.', 'vendor': 'Microsoft', 'tags': 'Laptop,Microsoft,Windows', 'price': 1299.99, 'compare_at': 1499.99},
    {'handle': 'rog-zephyrus-g16', 'title': 'ASUS ROG Zephyrus G16', 'body': 'ASUS ROG Zephyrus G16 gaming laptop with RTX 5070, 32GB RAM, 165Hz OLED.', 'vendor': 'ASUS', 'tags': 'Laptop,Gaming,ASUS', 'price': 2199.99, 'compare_at': 2399.99},
    {'handle': 'hp-spectre-x360', 'title': 'HP Spectre x360 16', 'body': 'HP Spectre x360 2-in-1 with Intel Core Ultra 7, 16GB RAM, 1TB SSD, OLED touch display.', 'vendor': 'HP', 'tags': 'Laptop,HP,Convertible', 'price': 1599.99, 'compare_at': 1799.99},
    {'handle': 'acer-predator-helios', 'title': 'Acer Predator Helios 18', 'body': 'Acer Predator Helios 18 with Intel Core i9, RTX 5080, 32GB RAM, mechanical keyboard.', 'vendor': 'Acer', 'tags': 'Laptop,Gaming,Acer', 'price': 2599.99, 'compare_at': 2799.99},
    {'handle': 'lg-gram-17', 'title': 'LG Gram 17', 'body': 'LG Gram 17 ultra-light laptop weighing only 1.35kg with Intel Core Ultra 7, 17-inch WQXGA.', 'vendor': 'LG', 'tags': 'Laptop,LG,Ultralight', 'price': 1499.99, 'compare_at': 1699.99},
    {'handle': 'razer-blade-16', 'title': 'Razer Blade 16', 'body': 'Razer Blade 16 with RTX 5080, Intel Core i9, 32GB RAM, 240Hz OLED, aluminum chassis.', 'vendor': 'Razer', 'tags': 'Laptop,Gaming,Razer', 'price': 2999.99, 'compare_at': 3199.99},
    {'handle': 'framework-16', 'title': 'Framework Laptop 16', 'body': 'Framework 16 fully modular laptop with AMD Ryzen 7, upgradeable GPU, DIY repairable design.', 'vendor': 'Framework', 'tags': 'Laptop,Framework,Modular', 'price': 1399.99, 'compare_at': 1499.99},
]
lap_count = add_synthetic('Laptops', laptops)
print(f"Laptops: {lap_count} products")

# --- Watches ---
watches = [
    {'handle': 'apple-watch-ultra-3', 'title': 'Apple Watch Ultra 3', 'body': 'Apple Watch Ultra 3 with titanium case, 49mm display, dual-frequency GPS, dive computer.', 'vendor': 'Apple', 'tags': 'Watch,Apple,Smartwatch', 'price': 799.99, 'compare_at': 849.99},
    {'handle': 'samsung-galaxy-watch-8', 'title': 'Samsung Galaxy Watch 8 Classic', 'body': 'Samsung Galaxy Watch 8 Classic with rotating bezel, BioActive sensor, Wear OS 5.', 'vendor': 'Samsung', 'tags': 'Watch,Samsung,Smartwatch', 'price': 449.99, 'compare_at': 499.99},
    {'handle': 'garmin-epix-pro', 'title': 'Garmin Epix Pro Gen 2', 'body': 'Garmin Epix Pro with 51mm AMOLED display, topo maps, multi-band GNSS, 31-day battery.', 'vendor': 'Garmin', 'tags': 'Watch,Garmin,Fitness', 'price': 899.99, 'compare_at': 949.99},
    {'handle': 'rolex-submariner', 'title': 'Rolex Submariner Date', 'body': 'Rolex Submariner Date with 41mm Oystersteel case, Cerachrom bezel, automatic movement.', 'vendor': 'Rolex', 'tags': 'Watch,Luxury,Rolex', 'price': 9500.00, 'compare_at': None},
    {'handle': 'omega-speedmaster', 'title': 'Omega Speedmaster Moonwatch', 'body': 'Omega Speedmaster Professional Moonwatch with manual-winding chronograph, hesalite crystal.', 'vendor': 'Omega', 'tags': 'Watch,Luxury,Omega', 'price': 7200.00, 'compare_at': None},
    {'handle': 'fossil-gen-7', 'title': 'Fossil Gen 7 Wellness Edition', 'body': 'Fossil Gen 7 smartwatch with Snapdragon W5+, 1.28-inch AMOLED, heart rate tracking.', 'vendor': 'Fossil', 'tags': 'Watch,Fossil,Smartwatch', 'price': 299.99, 'compare_at': 349.99},
    {'handle': 'citizen-tsuyosa', 'title': 'Citizen Tsuyosa Automatic', 'body': 'Citizen Tsuyosa with automatic movement, 40mm stainless steel case, integrated bracelet.', 'vendor': 'Citizen', 'tags': 'Watch,Citizen,Automatic', 'price': 395.00, 'compare_at': 450.00},
    {'handle': 'seiko-prospex', 'title': 'Seiko Prospex PADI Turtle', 'body': 'Seiko Prospex PADI Turtle automatic diver watch with 200m water resistance, 45mm case.', 'vendor': 'Seiko', 'tags': 'Watch,Seiko,Diver', 'price': 595.00, 'compare_at': 650.00},
    {'handle': 'ticwatch-pro-5', 'title': 'Mobvoi TicWatch Pro 5', 'body': 'Mobvoi TicWatch Pro 5 with Snapdragon W5+, dual-layer display, 80-hour smart mode.', 'vendor': 'Mobvoi', 'tags': 'Watch,TicWatch,Smartwatch', 'price': 349.99, 'compare_at': 399.99},
    {'handle': 'hublot-big-bang', 'title': 'Hublot Big Bang Unico', 'body': 'Hublot Big Bang Unico chronograph with 45mm ceramic case, skeleton dial, rubber strap.', 'vendor': 'Hublot', 'tags': 'Watch,Luxury,Hublot', 'price': 18500.00, 'compare_at': None},
    {'handle': 'amazfit-t-rex-3', 'title': 'Amazfit T-Rex 3', 'body': 'Amazfit T-Rex 3 rugged smartwatch with 1.5-inch AMOLED, 20-day battery, 10 ATM water resistance.', 'vendor': 'Amazfit', 'tags': 'Watch,Amazfit,Rugged', 'price': 249.99, 'compare_at': 299.99},
]
watch_count = add_synthetic('Watches', watches)
print(f"Watches: {watch_count} products")

# --- Books ---
books = [
    {'handle': 'atomic-habits', 'title': 'Atomic Habits', 'body': 'Atomic Habits by James Clear — An Easy & Proven Way to Build Good Habits & Break Bad Ones.', 'vendor': 'Penguin Books', 'tags': 'Book,Self-Help,Bestseller', 'price': 16.99, 'compare_at': 24.99},
    {'handle': 'think-and-grow-rich', 'title': 'Think and Grow Rich', 'body': 'Think and Grow Rich by Napoleon Hill — The timeless classic on success and wealth creation.', 'vendor': 'TarcherPerigee', 'tags': 'Book,Success,Classic', 'price': 12.99, 'compare_at': 18.99},
    {'handle': 'the-alchemist', 'title': 'The Alchemist', 'body': 'The Alchemist by Paulo Coelho — A magical fable about following your dream.', 'vendor': 'HarperOne', 'tags': 'Book,Fiction,Classic', 'price': 14.99, 'compare_at': 19.99},
    {'handle': 'deep-work', 'title': 'Deep Work', 'body': 'Deep Work by Cal Newport — Rules for Focused Success in a Distracted World.', 'vendor': 'Grand Central Publishing', 'tags': 'Book,Productivity,Focus', 'price': 15.99, 'compare_at': 22.99},
    {'handle': 'sapiens', 'title': 'Sapiens: A Brief History of Humankind', 'body': 'Sapiens by Yuval Noah Harari — A brief history of humankind from the Stone Age to the AI age.', 'vendor': 'Harper Perennial', 'tags': 'Book,History,Science', 'price': 18.99, 'compare_at': 25.99},
    {'handle': 'the-psychology-of-money', 'title': 'The Psychology of Money', 'body': 'The Psychology of Money by Morgan Housel — Timeless lessons on wealth, greed, and happiness.', 'vendor': 'Harriman House', 'tags': 'Book,Finance,Investing', 'price': 14.99, 'compare_at': 21.99},
    {'handle': 'zero-to-one', 'title': 'Zero to One', 'body': 'Zero to One by Peter Thiel — Notes on Startups, or How to Build the Future.', 'vendor': 'Crown Business', 'tags': 'Book,Business,Startup', 'price': 16.99, 'compare_at': 22.99},
    {'handle': 'the-subtle-art', 'title': 'The Subtle Art of Not Giving a F*ck', 'body': 'The Subtle Art of Not Giving a F*ck by Mark Manson — A counterintuitive approach to living a good life.', 'vendor': 'HarperOne', 'tags': 'Book,Self-Help,Life', 'price': 13.99, 'compare_at': 19.99},
    {'handle': 'rich-dad-poor-dad', 'title': 'Rich Dad Poor Dad', 'body': 'Rich Dad Poor Dad by Robert Kiyosaki — What the Rich Teach Their Kids About Money That the Poor and Middle Class Do Not.', 'vendor': 'Plata Publishing', 'tags': 'Book,Finance,Wealth', 'price': 11.99, 'compare_at': 17.99},
    {'handle': 'dopamine-detox', 'title': 'Dopamine Detox', 'body': 'Dopamine Detox by Thibaut Meurisse — A short guide to removing distractions and getting your brain to do hard things.', 'vendor': 'TCKPublishing', 'tags': 'Book,Self-Help,MentalHealth', 'price': 9.99, 'compare_at': 14.99},
    {'handle': 'the-48-laws', 'title': 'The 48 Laws of Power', 'body': 'The 48 Laws of Power by Robert Greene — Amoral, cunning, ruthless, and instructive, this book is a modern classic.', 'vendor': 'Penguin Books', 'tags': 'Book,Power,Strategy', 'price': 18.99, 'compare_at': 26.99},
]
books_count = add_synthetic('Books', books)
print(f"Books: {books_count} products")

# --- Beauty ---
beauty = [
    {'handle': 'loreal-paris-foundation', 'title': "L'Oreal Paris True Match Foundation", 'body': "L'Oreal Paris True Match super-blendable foundation with SPF 17, 30+ shades available.", 'vendor': "L'Oreal Paris", 'tags': 'Beauty,Foundation,Makup', 'price': 14.99, 'compare_at': 19.99},
    {'handle': 'maybelline-lipstick', 'title': 'Maybelline SuperStay Matte Ink Lipstick', 'body': 'Maybelline SuperStay Matte Ink long-lasting liquid lipstick with up to 16-hour wear.', 'vendor': 'Maybelline', 'tags': 'Beauty,Lipstick,Makeup', 'price': 10.99, 'compare_at': 14.99},
    {'handle': 'cerave-moisturizer', 'title': 'CeraVe Moisturizing Cream', 'body': 'CeraVe Moisturizing Cream with hyaluronic acid and ceramides for dry skin, 19oz.', 'vendor': 'CeraVe', 'tags': 'Beauty,Skincare,Moisturizer', 'price': 18.99, 'compare_at': 24.99},
    {'handle': 'neutrogena-sunscreen', 'title': 'Neutrogena Ultra Sheer Dry-Touch Sunscreen SPF 70', 'body': 'Neutrogena Ultra Sheer Dry-Touch sunscreen with Helioplex technology for superior sun protection.', 'vendor': 'Neutrogena', 'tags': 'Beauty,Sunscreen,Skincare', 'price': 12.99, 'compare_at': 16.99},
    {'handle': 'nars-blush', 'title': 'NARS Blush in Orgasm', 'body': 'NARS Blush in the iconic Orgasm shade — a peachy-pink with golden shimmer for a natural flush.', 'vendor': 'NARS', 'tags': 'Beauty,Blush,Makeup', 'price': 30.00, 'compare_at': 35.00},
    {'handle': 'the-ordinary-serum', 'title': "The Ordinary Niacinamide 10% + Zinc 1%", 'body': 'The Ordinary high-strength vitamin and mineral blemish-fighting formula with niacinamide and zinc.', 'vendor': 'The Ordinary', 'tags': 'Beauty,Serum,Skincare', 'price': 6.99, 'compare_at': 9.99},
    {'handle': 'olaplex-hair-treatment', 'title': 'Olaplex No.3 Hair Perfector', 'body': 'Olaplex No.3 bonding treatment that repairs damaged hair and prevents breakage.', 'vendor': 'Olaplex', 'tags': 'Beauty,Hair,Repair', 'price': 28.00, 'compare_at': 32.00},
    {'handle': 'charlotte-tilbury-eyeshadow', 'title': 'Charlotte Tilbury Pillow Talk Eyeshadow Palette', 'body': 'Charlotte Tilbury Pillow Talk quad eyeshadow palette with 4 iconic shades for a dreamy eye look.', 'vendor': 'Charlotte Tilbury', 'tags': 'Beauty,Eyeshadow,Makeup', 'price': 53.00, 'compare_at': 58.00},
    {'handle': 'kiehls-face-wash', 'title': "Kiehl's Ultra Facial Cleanser", 'body': "Kiehl's Ultra Facial gentle foaming facial cleanser that removes impurities without stripping skin.", 'vendor': "Kiehl's", 'tags': 'Beauty,Cleanser,Skincare', 'price': 22.00, 'compare_at': 26.00},
    {'handle': 'dior-perfume', 'title': 'Dior Sauvage Eau de Parfum', 'body': 'Dior Sauvage Eau de Parfum for men with bergamot, pepper, and ambroxan — a bold fresh fragrance.', 'vendor': 'Dior', 'tags': 'Beauty,Perfume,Fragrance', 'price': 95.00, 'compare_at': 110.00},
    {'handle': 'mac-powder', 'title': 'M·A·C Studio Fix Powder Plus Foundation', 'body': 'M·A·C Studio Fix Powder Plus foundation with oil-control and medium-to-full buildable coverage.', 'vendor': 'M·A·C', 'tags': 'Beauty,Powder,Makeup', 'price': 33.00, 'compare_at': 38.00},
]
beauty_count = add_synthetic('Beauty', beauty)
print(f"Beauty: {beauty_count} products")

# --- Shoes ---
shoes = [
    {'handle': 'nike-air-max-270', 'title': 'Nike Air Max 270 React', 'body': 'Nike Air Max 270 React with large Air unit in heel, React foam midsole, and breathable mesh upper.', 'vendor': 'Nike', 'tags': 'Shoes,Nike,Casual', 'price': 159.99, 'compare_at': 189.99},
    {'handle': 'adidas-ultraboost-25', 'title': 'Adidas Ultraboost 25', 'body': 'Adidas Ultraboost 25 with Light BOOST midsole, Primeknit+ upper, and Continental rubber outsole.', 'vendor': 'Adidas', 'tags': 'Shoes,Adidas,Running', 'price': 189.99, 'compare_at': 219.99},
    {'handle': 'puma-rs-x', 'title': 'Puma RS-X3 Puzzle', 'body': 'Puma RS-X3 Puzzle chunky sneaker with mesh and leather upper, EVA midsole, and retro design.', 'vendor': 'Puma', 'tags': 'Shoes,Puma,Casual', 'price': 119.99, 'compare_at': 149.99},
    {'handle': 'new-balance-990v6', 'title': 'New Balance 990v6', 'body': 'New Balance 990v6 made in USA with FuelCell midsole, pigskin suede and mesh upper.', 'vendor': 'New Balance', 'tags': 'Shoes,Balance,Running', 'price': 199.99, 'compare_at': 229.99},
    {'handle': 'timberland-boots', 'title': 'Timberland 6-Inch Premium Boots', 'body': 'Timberland 6-inch Premium waterproof boots with nubuck leather, seam-sealed construction.', 'vendor': 'Timberland', 'tags': 'Shoes,Boots,Waterproof', 'price': 209.99, 'compare_at': 239.99},
    {'handle': 'converse-chuck-70', 'title': 'Converse Chuck 70 High Top', 'body': 'Converse Chuck 70 high top canvas sneakers with vintage details, OrthoLite insole, and egret sole.', 'vendor': 'Converse', 'tags': 'Shoes,Converse,Casual', 'price': 85.00, 'compare_at': 100.00},
    {'handle': 'vans-old-skool', 'title': 'Vans Old Skool', 'body': 'Vans Old Skool classic skate shoe with suede and canvas upper, padded collar, and signature side stripe.', 'vendor': 'Vans', 'tags': 'Shoes,Vans,Skate', 'price': 75.00, 'compare_at': 90.00},
    {'handle': 'reebok-classic-leather', 'title': 'Reebok Classic Leather', 'body': 'Reebok Classic Leather sneakers with soft garment leather upper, EVA midsole, and retro style.', 'vendor': 'Reebok', 'tags': 'Shoes,Reebok,Casual', 'price': 74.99, 'compare_at': 89.99},
    {'handle': 'hoka-bondi-9', 'title': 'Hoka Bondi 9', 'body': 'Hoka Bondi 9 maximalist cushioning running shoe with plush foam, engineered mesh, and meta-rocker.', 'vendor': 'Hoka', 'tags': 'Shoes,Hoka,Running', 'price': 169.99, 'compare_at': 194.99},
    {'handle': 'dr-martens-1460', 'title': 'Dr. Martens 1460 Smooth Leather Boots', 'body': 'Dr. Martens 1460 8-eye boots with smooth leather, air-cushioned sole, and yellow stitching.', 'vendor': 'Dr. Martens', 'tags': 'Shoes,Boots,Martens', 'price': 179.99, 'compare_at': 209.99},
    {'handle': 'under-armour-curry-12', 'title': 'Under Armour Curry 12', 'body': 'Under Armour Curry 12 basketball shoe with UA Flow cushioning, woven upper, and herringbone traction.', 'vendor': 'Under Armour', 'tags': 'Shoes,Basketball,Curry', 'price': 159.99, 'compare_at': 189.99},
]
shoes_count = add_synthetic('Shoes', shoes)
print(f"Shoes: {shoes_count} products")

# --- Bags ---
bags = [
    {'handle': 'nike-air-max-270-react', 'title': 'Louis Vuitton Neverfull GM', 'body': 'Louis Vuitton Neverfull GM tote bag in Monogram canvas with leather trim, spacious interior.', 'vendor': 'Louis Vuitton', 'tags': 'Bag,Luxury,Tote', 'price': 1850.00, 'compare_at': None},
    {'handle': 'gucci-marmont', 'title': 'Gucci GG Marmont Matelasse', 'body': 'Gucci GG Marmont matelasse mini bag with chevron quilting, chain strap, and GG logo.', 'vendor': 'Gucci', 'tags': 'Bag,Luxury,Gucci', 'price': 2550.00, 'compare_at': None},
    {'handle': 'herschel-settlement', 'title': 'Herschel Settlement Backpack', 'body': 'Herschel Settlement backpack with padded laptop sleeve, drawstring closure, and classic design.', 'vendor': 'Herschel', 'tags': 'Bag,Backpack,Herschel', 'price': 59.99, 'compare_at': 69.99},
    {'handle': 'nike-brasilia-duffel', 'title': 'Nike Brasilia Training Duffel Bag', 'body': 'Nike Brasilia large duffel bag with multiple compartments, water-resistant fabric, 60L capacity.', 'vendor': 'Nike', 'tags': 'Bag,Duffel,Nike', 'price': 54.99, 'compare_at': 64.99},
    {'handle': 'samsonite-luggage', 'title': 'Samsonite Omni PC Spinner 28', 'body': 'Samsonite Omni PC Hardside expandable spinner luggage with micro-diamond texture, 4-wheel spinner.', 'vendor': 'Samsonite', 'tags': 'Bag,Luggage,Travel', 'price': 169.99, 'compare_at': 199.99},
    {'handle': 'kipling-art', 'title': 'Kipling Art Large Shoulder Bag', 'body': 'Kipling Art shoulder bag with water-repellent nylon, multiple pockets, and signature monkey keychain.', 'vendor': 'Kipling', 'tags': 'Bag,Shoulder,Kipling', 'price': 89.99, 'compare_at': 109.99},
    {'handle': 'tumi-alpha-3', 'title': 'Tumi Alpha 3 Brief Pack', 'body': 'Tumi Alpha 3 backpack with laptop compartment, USB port, and expandable organizer section.', 'vendor': 'Tumi', 'tags': 'Bag,Business,Tumi', 'price': 695.00, 'compare_at': 745.00},
    {'handle': 'jansport-big-student', 'title': 'JanSport Big Student Backpack', 'body': 'JanSport Big Student backpack with padded back panel, front utility pocket, and 25-year warranty.', 'vendor': 'JanSport', 'tags': 'Bag,Backpack,School', 'price': 49.99, 'compare_at': 59.99},
    {'handle': 'coach-outlet-parker', 'title': 'Coach Parker Carryall', 'body': 'Coach Parker carryall bag in glovetanned leather with tea rose applique and chain strap.', 'vendor': 'Coach', 'tags': 'Bag,Luxury,Coach', 'price': 495.00, 'compare_at': 595.00},
    {'handle': 'fossil-jaylie-crossbody', 'title': 'Fossil Jaylie Crossbody Bag', 'body': 'Fossil Jaylie crossbody bag with saffiano leather, magnetic snap closure, and adjustable strap.', 'vendor': 'Fossil', 'tags': 'Bag,Crossbody,Fossil', 'price': 128.00, 'compare_at': 158.00},
    {'handle': 'patagonia-black-hole', 'title': 'Patagonia Black Hole Duffel 55L', 'body': 'Patagonia Black Hole duffel bag with recycled polyester ripstop, waterproof, and 55L capacity.', 'vendor': 'Patagonia', 'tags': 'Bag,Duffel,Outdoor', 'price': 169.00, 'compare_at': 199.00},
]
bags_count = add_synthetic('Bags', bags)
print(f"Bags: {bags_count} products")

# --- Toys ---
toys = [
    {'handle': 'lego-technic-porsche', 'title': 'LEGO Technic Porsche 911 RSR', 'body': 'LEGO Technic Porsche 911 RSR building set with 1,580 pieces, 6-cylinder engine, and detailed interior.', 'vendor': 'LEGO', 'tags': 'Toy,LEGO,Car', 'price': 149.99, 'compare_at': 179.99},
    {'handle': 'nerf-elite-20', 'title': 'Nerf Elite 2.0 Commander RD-6', 'body': 'Nerf Elite 2.0 Commander RD-6 blaster with 6-dart rotating drum, 12 darts, and tactical rails.', 'vendor': 'Nerf', 'tags': 'Toy,Nerf,Blaster', 'price': 29.99, 'compare_at': 36.99},
    {'handle': 'barbie-dreamhouse', 'title': 'Barbie Dreamhouse 2025', 'body': 'Barbie Dreamhouse with 3 floors, 10 rooms, working elevator, pool, slide, and 70+ accessories.', 'vendor': 'Mattel', 'tags': 'Toy,Barbie,Dollhouse', 'price': 249.99, 'compare_at': 299.99},
    {'handle': 'hot-wheels-track', 'title': 'Hot Wheels Super Ultimate Garage', 'body': 'Hot Wheels Super Ultimate Garage playset with 4 levels, parking for 140 cars, and motorized elevator.', 'vendor': 'Mattel', 'tags': 'Toy,HotWheels,Cars', 'price': 99.99, 'compare_at': 129.99},
    {'handle': 'monopoly-board-game', 'title': 'Monopoly Classic Board Game', 'body': 'Monopoly classic board game with original properties, community chest, and 8 player tokens.', 'vendor': 'Hasbro', 'tags': 'Toy,BoardGame,Classic', 'price': 24.99, 'compare_at': 29.99},
    {'handle': 'playstation-5-slim', 'title': 'PlayStation 5 Slim Digital Edition', 'body': 'PlayStation 5 Slim digital edition with 1TB SSD, DualSense controller, and 4K Blu-ray support.', 'vendor': 'Sony', 'tags': 'Toy,Gaming,PlayStation', 'price': 449.99, 'compare_at': 499.99},
    {'handle': 'nintendo-switch-2', 'title': 'Nintendo Switch 2', 'body': 'Nintendo Switch 2 with 7.9-inch HDR display, Joy-Con 2 controllers, and backward compatibility.', 'vendor': 'Nintendo', 'tags': 'Toy,Gaming,Nintendo', 'price': 399.99, 'compare_at': 449.99},
    {'handle': 'xbox-series-x', 'title': 'Xbox Series X 2TB Galaxy Edition', 'body': 'Xbox Series X 2TB Galaxy Black special edition with 4K gaming, quick resume, and Game Pass.', 'vendor': 'Microsoft', 'tags': 'Toy,Gaming,Xbox', 'price': 599.99, 'compare_at': 649.99},
    {'handle': 'furby-2025', 'title': 'Furby 2025 Interactive Toy', 'body': 'Furby 2025 interactive plush with 600+ responses, touch sensors, LED eyes, and voice recognition.', 'vendor': 'Hasbro', 'tags': 'Toy,Furby,Interactive', 'price': 69.99, 'compare_at': 79.99},
    {'handle': 'rubiks-cube-speed', 'title': 'GAN 15 MagLev Speed Cube', 'body': 'GAN 15 MagLev speed cube with magnetic levitation system, adjustable tension, and smooth turning.', 'vendor': 'GAN', 'tags': 'Toy,Puzzle,Cube', 'price': 59.99, 'compare_at': 69.99},
    {'handle': 'squishmallow-pikachu', 'title': 'Squishmallow Pokemon Pikachu 20"', 'body': 'Squishmallow Pikachu 20-inch plush with ultra-soft marshmallow texture, embroidered details.', 'vendor': 'Jazwares', 'tags': 'Toy,Plush,Pokemon', 'price': 49.99, 'compare_at': 59.99},
]
toys_count = add_synthetic('Toys', toys)
print(f"Toys: {toys_count} products")

# --- Clothing additions (formerly Dresses) ---
dresses = [
    {'handle': 'evening-gown-silk', 'title': 'Silk Evening Gown', 'body': 'Elegant floor-length silk evening gown with V-neckline, empire waist, and flowing skirt.', 'vendor': 'EleganceWear', 'tags': 'Dress,Women,Evening', 'price': 299.99, 'compare_at': 349.99, 'gender': 'Women'},
    {'handle': 'summer-midi-dress', 'title': 'Floral Summer Midi Dress', 'body': 'Lightweight floral midi dress with smocked bodice, short puff sleeves, and tiered skirt.', 'vendor': 'FashionHub', 'tags': 'Dress,Women,Summer', 'price': 79.99, 'compare_at': 99.99, 'gender': 'Women'},
    {'handle': 'little-black-dress', 'title': 'Classic Little Black Dress', 'body': 'Timeless little black dress with crew neck, short sleeves, A-line silhouette, and knee-length hem.', 'vendor': 'FashionHub', 'tags': 'Dress,Women,Classic', 'price': 89.99, 'compare_at': 109.99, 'gender': 'Women'},
    {'handle': 'maxi-sundress', 'title': 'Boho Print Maxi Sundress', 'body': 'Boho-chic maxi sundress with adjustable spaghetti straps, elastic waist, and flowy hem.', 'vendor': 'BohoVibes', 'tags': 'Dress,Women,Boho', 'price': 69.99, 'compare_at': 89.99, 'gender': 'Women'},
    {'handle': 'bodycon-mini-dress', 'title': 'Ribbed Bodycon Mini Dress', 'body': 'Ribbed knit bodycon mini dress with square neckline, long sleeves, and stretchy fitted silhouette.', 'vendor': 'TrendyWear', 'tags': 'Dress,Women,Bodycon', 'price': 54.99, 'compare_at': 69.99, 'gender': 'Women'},
    {'handle': 'linen-shirt-dress', 'title': 'Oversized Linen Shirt Dress', 'body': 'Relaxed fit linen shirt dress with button front, roll-tab sleeves, and side pockets.', 'vendor': 'NaturalWear', 'tags': 'Dress,Women,Casual', 'price': 94.99, 'compare_at': 114.99, 'gender': 'Women'},
    {'handle': 'suit-set-men', 'title': "Men's Slim Fit Suit Set", 'body': "Men's slim fit 2-piece suit with tailored blazer and flat-front trousers, wrinkle-resistant fabric.", 'vendor': 'GentlemanStyle', 'tags': 'Dress,Men,Suit', 'price': 349.99, 'compare_at': 399.99, 'gender': 'Men'},
    {'handle': 'casual-blazer-men', 'title': "Men's Casual Blazer", 'body': "Men's unlined casual blazer with notch lapel, patch pockets, and stretch cotton blend.", 'vendor': 'GentlemanStyle', 'tags': 'Dress,Men,Blazer', 'price': 159.99, 'compare_at': 189.99, 'gender': 'Men'},
    {'handle': 'slim-chinos-men', 'title': "Men's Slim Fit Chinos", 'body': "Men's slim fit chino pants in stretch cotton twill with mid-rise waist and tapered leg.", 'vendor': 'ClassicWear', 'tags': 'Dress,Men,Pants', 'price': 69.99, 'compare_at': 84.99, 'gender': 'Men'},
    {'handle': 'formal-shirt-men', 'title': "Men's Non-Iron Formal Shirt", 'body': "Men's non-iron formal dress shirt with spread collar, button cuffs, and wrinkle-free fabric.", 'vendor': 'FormalEdge', 'tags': 'Dress,Men,Shirt', 'price': 59.99, 'compare_at': 74.99, 'gender': 'Men'},
    {'handle': 'wedding-guest-dress', 'title': 'Lace Wedding Guest Dress', 'body': 'Elegant lace fit-and-flare dress with scalloped hem, three-quarter sleeves, and back zipper.', 'vendor': 'EleganceWear', 'tags': 'Dress,Women,Wedding', 'price': 159.99, 'compare_at': 189.99, 'gender': 'Women'},
]
dresses_count = add_synthetic('Clothing', dresses)
print(f"Clothing (dresses): {dresses_count} additional products")

# --- Extra Garden products (to bring to 10+) ---
extra_garden = [
    {'handle': 'garden-pruning-set', 'title': 'Professional Garden Pruning Set', 'body': '3-piece pruning set with bypass pruners, hedge shears, and gardening gloves — ergonomic handles.', 'vendor': 'GardenPro', 'tags': 'Garden,Tools,Pruning', 'price': 44.99, 'compare_at': 54.99},
    {'handle': 'hanging-planter-set', 'title': 'Macrame Hanging Planter Set of 3', 'body': 'Boho macrame hanging planters with cotton ropes, fits 4-6 inch pots, indoor or outdoor use.', 'vendor': 'HomeDecor', 'tags': 'Garden,Planter,Boho', 'price': 27.99, 'compare_at': 34.99},
    {'handle': 'solar-garden-lights', 'title': 'Solar Garden Pathway Lights - 8 Pack', 'body': '8-pack solar-powered LED garden lights with stainless steel housing, warm glow, auto on/off.', 'vendor': 'GardenPro', 'tags': 'Garden,Lighting,Solar', 'price': 39.99, 'compare_at': 49.99},
]
extra_garden_count = add_synthetic('Garden', extra_garden)
print(f"Garden extra: {extra_garden_count} products")

# --- Write combined CSV ---
with open(OUTPUT_FILE, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction='ignore')
    writer.writeheader()
    writer.writerows(all_products)

total = len([p for p in all_products if p['Title']])
print(f"\n=== Complete Dataset Generated ===")
print(f"File: {OUTPUT_FILE}")
print(f"Total products (unique): {total}")
print(f"Total CSV rows: {len(all_products)}")

# Count by category
from collections import Counter
cats = Counter()
for p in all_products:
    if p['Title']:
        cats[p['Type']] += 1
print(f"\nProducts by category:")
for cat, count in sorted(cats.items(), key=lambda x: -x[1]):
    print(f"  {cat}: {count}")
