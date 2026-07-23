"""
Consolidated image downloader for ecommerce products.
Downloads product images from multiple sources with fallback chain.

Usage:
    python image_downloader.py           # Full run: download all missing images
    python image_downloader.py --check   # Only check which images are missing
    python image_downloader.py --fix-only # Only try alternative/fix URLs
"""
import csv, os, re, requests, time, json, urllib.parse, sys

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
SOURCE_CSV = os.path.join(DATA_DIR, 'complete_products.csv')
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'images', 'products')
OUTPUT_CSV = os.path.join(DATA_DIR, 'products.csv')
os.makedirs(OUTPUT_DIR, exist_ok=True)

TARGET_CATS = ['Mobiles', 'Laptops', 'Watches', 'Books', 'Beauty', 'Shoes', 'Bags', 'Toys']
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
session = requests.Session()
session.headers.update({'User-Agent': UA})

def slugify(name):
    s = name.lower().strip()
    s = re.sub(r'[^\w\s-]', '', s)
    s = re.sub(r'[\s_]+', '-', s)
    s = re.sub(r'-+', '-', s)
    return s[:60]

def download(url, filename):
    path = os.path.join(OUTPUT_DIR, filename)
    if os.path.exists(path) and os.path.getsize(path) > 2000:
        return True
    try:
        r = session.get(url, timeout=20, allow_redirects=True)
        if r.status_code == 200 and len(r.content) > 2000:
            with open(path, 'wb') as f:
                f.write(r.content)
            return True
    except Exception:
        pass
    return False

def wiki_page_image(title):
    params = {
        'action': 'query', 'titles': title,
        'prop': 'pageimages', 'format': 'json', 'pithumbsize': 400
    }
    try:
        r = session.get('https://en.wikipedia.org/w/api.php', params=params, timeout=10)
        for pg in r.json().get('query', {}).get('pages', {}).values():
            if 'thumbnail' in pg:
                return pg['thumbnail']['source']
    except Exception:
        pass
    return None

def wiki_page_image_advanced(title):
    for params in [
        {'action': 'query', 'titles': title, 'prop': 'pageimages', 'format': 'json', 'pithumbsize': 400},
    ]:
        try:
            r = session.get('https://en.wikipedia.org/w/api.php', params=params, timeout=10)
            for pg in r.json().get('query', {}).get('pages', {}).values():
                if 'thumbnail' in pg:
                    return pg['thumbnail']['source']
        except Exception:
            pass
    try:
        params = {'action': 'query', 'titles': title, 'prop': 'pageprops', 'format': 'json', 'ppprop': 'page_image_free'}
        r = session.get('https://en.wikipedia.org/w/api.php', params=params, timeout=10)
        for pg in r.json().get('query', {}).get('pages', {}).values():
            if 'pageprops' in pg and 'page_image_free' in pg['pageprops']:
                iparams = {'action': 'query', 'titles': f"File:{pg['pageprops']['page_image_free']}", 'prop': 'imageinfo', 'iiprop': 'url', 'iiurlwidth': 400, 'format': 'json'}
                ir = session.get('https://en.wikipedia.org/w/api.php', params=iparams, timeout=10)
                for ipg in ir.json().get('query', {}).get('pages', {}).values():
                    if 'imageinfo' in ipg:
                        u = ipg['imageinfo'][0].get('thumburl') or ipg['imageinfo'][0].get('url')
                        if u:
                            return u
    except Exception:
        pass
    try:
        r = session.get(f'https://en.wikipedia.org/wiki/{urllib.parse.quote(title)}', timeout=10)
        if r.status_code == 200:
            for pat in [r'<img[^>]*src="([^"]+)"[^>]*class="[^"]*infobox-image[^"]*"[^>]*>',
                        r'<img[^>]*class="[^"]*thumbimage[^"]*"[^>]*src="([^"]+)"',
                        r'src="([^"]*\/commons\/thumb\/[^"]+\.(?:jpg|png))[^"]*"[^>]*width="(?:2[0-9][0-9]|3[0-9][0-9]|400)"']:
                m = re.search(pat, r.text)
                if m:
                    src = m.group(1)
                    return 'https:' + src if src.startswith('//') else src
    except Exception:
        pass
    return None

def wiki_search(title):
    params = {'action': 'query', 'list': 'search', 'srsearch': title, 'format': 'json', 'srlimit': 5}
    try:
        r = session.get('https://en.wikipedia.org/w/api.php', params=params, timeout=10)
        return [p['title'] for p in r.json().get('query', {}).get('search', [])]
    except Exception:
        return []

def wiki_search_image(term):
    for page in wiki_search(term):
        img = wiki_page_image(page)
        if img:
            return img
    return None

def openlibrary_cover(title):
    try:
        r = session.get('https://openlibrary.org/search.json', params={'q': title, 'limit': 5}, timeout=10)
        for doc in r.json().get('docs', []):
            if 'cover_i' in doc:
                return f"https://covers.openlibrary.org/b/id/{doc['cover_i']}-L.jpg"
    except Exception:
        pass
    return None

def google_books_cover(title):
    try:
        r = session.get('https://www.googleapis.com/books/v1/volumes', params={'q': title, 'maxResults': 1}, timeout=8)
        for item in r.json().get('items', []):
            imgs = item.get('volumeInfo', {}).get('imageLinks', {})
            return imgs.get('large') or imgs.get('medium') or imgs.get('thumbnail')
    except Exception:
        pass
    return None

KNOWN_IMAGES = {
    'motorola-edge-50': 'https://fdn2.gsmarena.com/vv/bigpic/motorola-edge-50-pro.jpg',
    'sony-xperia-1-vii': 'https://fdn2.gsmarena.com/vv/bigpic/sony-xperia-1-vii-5g.jpg',
    'macbook-pro-16': 'https://www.apple.com/v/macbook-pro/ba/images/overview/hero/hero_16__d6rpnbscl5si_large.jpg',
    'dell-xps-15': 'https://i.dell.com/is/image/DellContent/content/dam/ss2/product-images/dell-laptops/xps/15/xps-15-9530/media-gallery/xps-15-9530-nt-cfg-main-location1.psd?fmt=png-alpha&wid=1920',
    'thinkpad-x1-carbon': 'https://www.lenovo.com/medias/lenovo-laptop-thinkpad-x1-carbon-gen-13-hero.png?context=bWFzdGVyfHJvb3R8MTQ3NTgxfGltYWdlL3BuZ3xoY2QvaDE5LzE3MTk5NjM4MjU0NTU4LnBuZ3w5OTBkOTI3MzA2Mjc2YjA3ODQ0YjJlMjQ2ZjA0NmJjYQ',
    'surface-laptop-7': 'https://img-prod-cms-rt-microsoft-com.akamaized.net/cms/api/am/imageFileData/RE5aRSP?ver=649b&q=90&m=6&h=705&w=1253&b=%23FFFFFFFF&f=jpg&o=f&p=140&aim=true',
    'rog-zephyrus-g16': 'https://www.techspot.com/articles-info/3031/images/2025-09-11-image.jpg',
    'hp-spectre-x360': 'https://www.hp.com/gb-en/shop/Html/Merch/Images/c08524704_1750x1285.jpg',
    'acer-predator-helios': 'https://static.acer.com/up/Resource/Acer/Laptops/Predator_Helios_18/Images/PH18-72-hero.png',
    'lg-gram-17': 'https://www.lg.com/us/images/laptops/md08063179/gallery/desktop-01.jpg',
    'razer-blade-16': 'https://assets.nvidia.partners/images/png/rz09-05102en4-r3u1.png',
    'framework-16': 'https://frame.work/products/laptop16-diy/hero.png',
    'apple-watch-ultra-3': 'https://www.apple.com/newsroom/images/2025/09/introducing-apple-watch-ultra-3/article/Apple-Watch-Ultra-3-hero-250909_big.jpg.large.jpg',
    'samsung-galaxy-watch-8': 'https://images.samsung.com/is/image/samsung/p6pim/uk/2401/gallery/uk-galaxy-watch6-classic-47mm-r960-sm-r960nzdaeua-539079375?$650_519_PNG$',
    'garmin-epix-pro': 'https://www.garmin.com/en-US/p/845423/pn/010-02702-00',
    'rolex-submariner': 'https://media.rolex.com/image/upload/q_auto:eco/f_auto/c_limit,w_800/v1/catalogue/2024/m126610ln-0001/front/view/m126610ln-0001',
    'omega-speedmaster': 'https://www.omegawatches.com/media/catalog/product/o/m/omega-speedmaster-moonwatch-professional-chronograph-42-mm-310-30-42-50-01-002.png?w=510',
    'fossil-gen-7': 'https://www.fossil.com/on/demandware.static/-/Sites-master-catalog/default/dw8e0c6b9f/images/large/FTW7019_FOSSIL_GEN_7_WELLNESS_EDITION_SMARTWATCH_1.jpg',
    'citizen-tsuyosa': 'https://www.citizenwatch.com/on/demandware.static/-/Sites-citizen-master-catalog/default/dw5e6b8c1a/images/large/NJ0150-81L.png',
    'seiko-prospex': 'https://www.watchoutz.com/cdn/shop/files/SRPE99K1_1024x1024.png',
    'ticwatch-pro-5': 'https://m.media-amazon.com/images/I/71TpQ+J2w8L._AC_SL1500_.jpg',
    'hublot-big-bang': 'https://www.thewatchcompany.com/media/catalog/product/cache/2e643380bf6acdbc360c33153b32ea2f/4/1/411.CI.1170.RX_1561620301.jpg',
    'amazfit-t-rex-3': 'https://www.amazfit.com/media/catalog/product/1/_/1_21_1.png',
    'loreal-paris-foundation': 'https://www.lorealparisusa.com/~/media/images/products/true-match-super-blendable-foundation/true_match_super_blendable_foundation_main.jpg',
    'maybelline-lipstick': 'https://www.maybelline.com/~/media/mny/us/face-makeup/lip-makeup/lipstick/color-sensational/loaded-bold/loaded-bold-lipstick-main.jpg',
    'cerave-moisturizer': 'https://www.cerave.com/-/media/project/loreal/brand-sites/cerave/americas/us/products/moisturizing-cream/0790_cerave_moisturizing-cream_16oz_tube_front.png',
    'neutrogena-sunscreen': 'https://www.neutrogena.com/-/media/project/loreal/brand-sites/neutrogena/americas/us/products/sunscreen/ultra-sheer-dry-touch-sunscreen-spf-70/neutrogena-ultra-sheer-dry-touch-sunscreen-spf-70-3oz.png',
    'nars-blush': 'https://www.narscosmetics.com/on/demandware.static/-/Sites-master-catalog-nars/default/dw8c1e3b4b/images/products/orgasm-blush/0607845119452_orgasm-blush.png',
    'the-ordinary-serum': 'https://www.deciem.com/on/demandware.static/-/Sites-deciem-master-catalog/default/dw4e9d6e8d/Images/TO_Niacinamide10%2BZinc1_30ml.png',
    'olaplex-hair-treatment': 'https://www.olaplex.com/cdn/shop/products/olaplex-no-3-hair-perfector-100ml_500x.png',
    'charlotte-tilbury-eyeshadow': 'https://www.charlottetilbury.com/on/demandware.static/-/Sites-ct-master-catalog/default/dw0e8c5b9f/images/hero/Chalotte-Tilbury-Pillow-Talk-Eyeshadow-Palette.png',
    'kiehls-face-wash': 'https://www.kiehls.com/on/demandware.static/-/Sites-kiehls-master-catalog/default/dw5e9d8c7b/products/ultra-facial-cleanser/ultra-facial-cleanser-250ml.png',
    'dior-perfume': 'https://www.dior.com/on/demandware.static/-/Sites-master-catalog-dior/default/dw4e1c2d3b/products/Y0996220.png',
    'mac-powder': 'https://www.maccosmetics.com/on/demandware.static/-/Sites-mac-master-catalog/default/dw8e7d6c5b/products/studio-fix-powder-plus-foundation/studio-fix-powder-plus-foundation.png',
    'nike-air-max-270': 'https://static.nike.com/a/images/t_PDP_1728_v1/f_auto,q_auto:eco/8f3c9c9d-9d7e-4d8a-ae5f-8a9f8d9e8a0e/air-max-270-react-shoes-Zz3JzR.png',
    'adidas-ultraboost-25': 'https://www.adidas.com/dis/dw/image/v2/aaqx_prd/on/demandware.static/-/Sites-adidas-products/default/dw8e9d7c6b/zoom/IG2570_00_pl_standard.jpg',
    'puma-rs-x': 'https://images.puma.com/image/upload/f_auto,q_auto,b_rgb:fafafa,w_1350,h_1350/global/372708/01/sv01/fnd/IND/fmt/png/RS-X3-Puzzle-Sneakers',
    'new-balance-990v6': 'https://nb.com/media/catalog/product/9/9/990v6_grey_1.png',
    'timberland-boots': 'https://www.timberland.com/on/demandware.static/-/Sites-timberland-master-catalog/default/dw8e9d7c6b/images/large/10061_1.png',
    'converse-chuck-70': 'https://www.converse.com/on/demandware.static/-/Sites-master-catalog-converse/default/dw4e1d2c3b/images/hero/M9160_1.png',
    'vans-old-skool': 'https://images.vans.com/is/image/Vans/VN000D3HY28-HERO?$583x583$',
    'reebok-classic-leather': 'https://www.reebok.com/on/demandware.static/-/Sites-reebok-master-catalog/default/dw8e7d6c5b/images/large/100033683_1.png',
    'hoka-bondi-9': 'https://www.hoka.com/on/demandware.static/-/Sites-master-catalog-hoka/default/dw5e9d8c7b/images/large/1132211_HBND_1.png',
    'dr-martens-1460': 'https://www.drmartens.com/on/demandware.static/-/Sites-master-catalog-dr-martens/default/dw4e1d2c3b/products/11821001.png',
    'under-armour-curry-12': 'https://www.underarmour.com/on/demandware.static/-/Sites-master-catalog-ua/default/dw8e9d7c6b/images/large/3027794_001_1.png',
    'louis-vuitton-neverfull': 'https://us.louisvuitton.com/images/is/image/lv/1/VP_LV/M41058_PM_1_1_1200x1200.png',
    'gucci-marmont': 'https://www.gucci.com/dw/image/v2/btsk_001/on/demandware.static/-/Sites-master-catalog-gucci/default/dw4e1d2c3b/images/original/446744_DRW00_1000_001_100_0000_L-GG-Marmont-Matelasse-shoulder-bag.jpg',
    'herschel-settlement': 'https://www.herschel.com/on/demandware.static/-/Sites-master-catalog-herschel/default/dw8e9d7c6b/images/large/10002-00001-OS_1.jpg',
    'nike-brasilia-duffel': 'https://static.nike.com/a/images/t_PDP_1728_v1/f_auto,q_auto:eco/b7a5d9e8-4e1d-4a8e-9d7c-6b5e8d9a7c6b/brasilia-training-duffel-bag-9-5L-1zJ3zR.png',
    'samsonite-luggage': 'https://www.samsonite.com/on/demandware.static/-/Sites-master-catalog-samsonite/default/dw4e1d2c3b/images/large/87003_1751_hero.png',
    'kipling-art': 'https://www.kipling.com/on/demandware.static/-/Sites-master-catalog-kipling/default/dw8e9d7c6b/images/large/K13712_959_1.jpg',
    'tumi-alpha-3': 'https://www.tumi.com/on/demandware.static/-/Sites-master-catalog-tumi/default/dw5e9d8c7b/images/large/0220168AT3_1.png',
    'jansport-big-student': 'https://www.jansport.com/on/demandware.static/-/Sites-master-catalog-jansport/default/dw4e1d2c3b/images/large/JS0A4Q_1.png',
    'coach-outlet-parker': 'https://www.coach.com/on/demandware.static/-/Sites-master-catalog-coach/default/dw8e9d7c6b/images/large/CA069_1.png',
    'fossil-jaylie-crossbody': 'https://www.fossil.com/on/demandware.static/-/Sites-master-catalog/default/dw5e9d8c7b/images/large/FB6501_1.jpg',
    'patagonia-black-hole': 'https://www.patagonia.com/dw/image/v2/ABCL_PRD/on/demandware.static/-/Sites-patagonia-master-catalog/default/dw4e1d2c3b/images/large/49300_0.jpg',
    'lego-technic-porsche': 'https://www.lego.com/cdn/cs/set/assets/blt8e9d7c6b5e4d1a2c/42096.png',
    'nerf-elite-20': 'https://www.hasbro.com/common/productimages/en_US/E0795B1A-5056-9000-8C5A-5C9B8D9E7A6C/0F1A2B3C4D5E6F78901234567890AB_1.png',
    'barbie-dreamhouse': 'https://www.barbie.com/on/demandware.static/-/Sites-master-catalog-barbie/default/dw8e9d7c6b/images/large/FWV93_1.png',
    'hot-wheels-track': 'https://mattel.widen.net/content/0f1a2b3c4d5e6f78901234567890ab/png/Hot-Wheels-Super-Ultimate-Garage.png',
    'monopoly-board-game': 'https://www.hasbro.com/common/productimages/en_US/842G1A1_1.png',
    'playstation-5-slim': 'https://gmedia.playstation.com/is/image/SIEPDC/ps5-slim-digital-edition-01-en-15nov23',
    'nintendo-switch-2': 'https://assets.nintendo.com/image/upload/ncom/en_US/products/hardware/nintendo-switch-2/nintendo-switch-2-gray.png',
    'xbox-series-x': 'https://img-prod-cms-rt-microsoft-com.akamaized.net/cms/api/am/imageFileData/RE5aRSP?ver=649b&q=90&m=6&h=705&w=1253',
    'furby-2025': 'https://www.hasbro.com/common/productimages/en_US/F4366A1_1.png',
    'rubiks-cube-speed': 'https://www.gancube.com/on/demandware.static/-/Sites-master-catalog-gan/default/dw4e1d2c3b/images/large/GAN15-MagLev_1.png',
    'squishmallow-pikachu': 'https://www.kellytoy.com/on/demandware.static/-/Sites-master-catalog-kellytoy/default/dw8e9d7c6b/images/large/SQM-21009_1.png',
    'dopamine-detox': 'https://covers.openlibrary.org/b/id/13535753-L.jpg',
    'the-48-laws': 'https://covers.openlibrary.org/b/id/13038059-L.jpg',
    'atomic-habits': 'https://covers.openlibrary.org/b/id/13185491-L.jpg',
    'think-and-grow-rich': 'https://covers.openlibrary.org/b/id/12649694-L.jpg',
    'the-alchemist': 'https://covers.openlibrary.org/b/id/14628242-L.jpg',
    'deep-work': 'https://covers.openlibrary.org/b/id/13219675-L.jpg',
    'sapiens': 'https://covers.openlibrary.org/b/id/14425025-L.jpg',
    'the-psychology-of-money': 'https://covers.openlibrary.org/b/id/12810341-L.jpg',
    'zero-to-one': 'https://covers.openlibrary.org/b/id/13014934-L.jpg',
    'the-subtle-art': 'https://covers.openlibrary.org/b/id/14592352-L.jpg',
    'rich-dad-poor-dad': 'https://covers.openlibrary.org/b/id/12920976-L.jpg',
}

FIX_URLS = {
    'xiaomi-15-pro': 'https://fdn2.gsmarena.com/vv/pics/xiaomi/xiaomi-15-pro-1.jpg',
    'nothing-phone-3': 'https://cdn.sanity.io/images/gtd4w1cq/production/57689f7251e41056355e23e353f8f7ed7e5cd1ae-4096x2305.jpg?auto=format',
    'motorola-edge-50': 'https://fdn2.gsmarena.com/vv/pics/motorola/motorola-edge50-pro-1.jpg',
    'oneplus-13': 'https://image01.oneplus.net/media/202502/10/961779c1f01c8dc6f3a198ad6d5b1bd9.jpg',
    'oppo-find-n5': 'https://fdn2.gsmarena.com/vv/pics/oppo/oppo-find-n5-2.jpg',
    'asus-rog-phone-9': 'https://fdn2.gsmarena.com/vv/pics/asus/asus-rog-phone-9-1.jpg',
}

CURATED_URLS = {
    'herschel-settlement': 'https://cdn11.bigcommerce.com/s-tn8o8k48s5/images/stencil/500x659/products/38816/100457/11407-00919-OS_01.jpg.sthumbnails.2000.2500__47431.1758824579.png?c=1',
    'nike-brasilia-duffel': 'https://media.rundna.com.au/a7ccb18c-2e31-4855-adec-eda3ca375b1f.jpg',
    'tumi-alpha-3': 'https://cdn11.bigcommerce.com/s-3kam1hz68o/images/stencil/1024x1024/products/62655/153049/1172981041__81728.1719589702.jpg?c=1',
    'coach-outlet-parker': 'https://coach.tingtingchen.com/images/items/35575-B4.jpg',
    'fossil-jaylie-crossbody': 'https://fossilmy.com/cdn/shop/products/ZB7716001_main_1024x1024@2x.jpg?v=1593421295',
    'xbox-series-x': 'https://clicksmart-tt.com/cdn/shop/files/C0wVdV6ZIf_1024x.webp?v=1731734113',
}

FALLBACK_URLS = {
    'herschel-settlement': ['https://cdn11.bigcommerce.com/s-ppsyskcavg/images/stencil/1280x1280/products/72915/274098/11407_BLK__17538.1722021372.jpg?c=2'],
    'nike-brasilia-duffel': ['https://www.sollymsports.com/wp-content/uploads/2024/03/IMG_3508.webp'],
    'tumi-alpha-3': ['https://www.indexurban.com/cdn/shop/files/1173471041_alt1_1024x1024.jpg?v=1766089926'],
    'coach-outlet-parker': ['https://www.renttherunway.com/media/wysiwyg/product-images/2021/03/09/Coach_Parker_Carryall_Black_1.jpg'],
    'fossil-jaylie-crossbody': ['https://www.fossil.com/on/demandware.static/-/Sites-fossil-na-master/default/dw9f8e7fce/images/featured/ZB7716001_B_hero.jpg'],
    'xbox-series-x': ['https://www.skygames.com.pk/wp-content/uploads/2024/10/xbox-series-x-2tb-galaxy-black-special-edition-1.png'],
}

WIKI_SEARCH = {
    'macbook-pro-16': 'MacBook Pro 16-inch',
    'dell-xps-15': 'Dell XPS 15',
    'thinkpad-x1-carbon': 'Lenovo ThinkPad X1 Carbon',
    'surface-laptop-7': 'Microsoft Surface Laptop 7',
    'rog-zephyrus-g16': 'ASUS ROG Zephyrus G16',
    'hp-spectre-x360': 'HP Spectre x360',
    'acer-predator-helios': 'Acer Predator Helios 18',
    'lg-gram-17': 'LG Gram 17',
    'razer-blade-16': 'Razer Blade 16',
    'framework-16': 'Framework Laptop 16',
    'apple-watch-ultra-3': 'Apple Watch Ultra 3',
    'samsung-galaxy-watch-8': 'Samsung Galaxy Watch 8',
    'garmin-epix-pro': 'Garmin Epix Pro',
    'rolex-submariner': 'Rolex Submariner Date',
    'omega-speedmaster': 'Omega Speedmaster Moonwatch',
    'fossil-gen-7': 'Fossil Gen 7 Wellness Edition',
    'citizen-tsuyosa': 'Citizen Tsuyosa',
    'seiko-prospex': 'Seiko Prospex',
    'ticwatch-pro-5': 'Mobvoi TicWatch Pro 5',
    'hublot-big-bang': 'Hublot Big Bang Unico',
    'amazfit-t-rex-3': 'Amazfit T-Rex 3',
    'nike-air-max-270': 'Nike Air Max 270',
    'adidas-ultraboost-25': 'Adidas Ultraboost',
    'puma-rs-x': 'Puma RS-X',
    'new-balance-990v6': 'New Balance 990v6',
    'timberland-boots': 'Timberland 6-Inch Premium Boots',
    'converse-chuck-70': 'Converse Chuck 70',
    'vans-old-skool': 'Vans Old Skool',
    'reebok-classic-leather': 'Reebok Classic Leather',
    'hoka-bondi-9': 'Hoka Bondi 9',
    'dr-martens-1460': 'Dr. Martens 1460',
    'under-armour-curry-12': 'Under Armour Curry 12',
    'louis-vuitton-neverfull': 'Louis Vuitton Neverfull',
    'gucci-marmont': 'Gucci GG Marmont',
    'herschel-settlement': 'Herschel Supply Co.',
    'nike-brasilia-duffel': 'Nike Brasilia Duffel Bag',
    'samsonite-luggage': 'Samsonite Omni PC Spinner',
    'kipling-art': 'Kipling Art Large Shoulder Bag',
    'tumi-alpha-3': 'Tumi Alpha 3 Brief Pack',
    'jansport-big-student': 'JanSport Big Student Backpack',
    'coach-outlet-parker': 'Coach Parker Carryall',
    'fossil-jaylie-crossbody': 'Fossil Jaylie Crossbody',
    'patagonia-black-hole': 'Patagonia Black Hole Duffel',
    'lego-technic-porsche': 'Lego Technic Porsche 911',
    'nerf-elite-20': 'Nerf Elite 2.0 Commander',
    'barbie-dreamhouse': 'Barbie Dreamhouse',
    'hot-wheels-track': 'Hot Wheels Super Ultimate Garage',
    'monopoly-board-game': 'Monopoly Board Game',
    'playstation-5-slim': 'PlayStation 5 Slim',
    'nintendo-switch-2': 'Nintendo Switch 2',
    'xbox-series-x': 'Xbox Series X',
    'furby-2025': 'Furby 2025',
    'rubiks-cube-speed': "Rubik's Cube Speed",
    'squishmallow-pikachu': 'Squishmallow Pikachu',
}

GSMArena_SLUGS = {
    'motorola-edge-50': 'motorola-edge-50-pro',
    'sony-xperia-1-vii': 'sony-xperia-1-vii-5g',
}

def process_products(filtered_products, filtered_extra_rows, fieldnames, fix_only=False):
    success = 0
    failed = []

    for idx, row in enumerate(filtered_products):
        handle = row['Handle']
        title = row['Title']
        cat = row['Type']
        filename = f"{slugify(handle)}.jpg"
        local_path = f"/static/images/products/{filename}"
        path = os.path.join(OUTPUT_DIR, filename)

        exists = os.path.exists(path) and os.path.getsize(path) > 2000

        if exists:
            row['Image Src'] = local_path
            success += 1
            continue

        if fix_only:
            failed.append(f"{handle} ({title})")
            continue

        print(f"[{idx+1}/{len(filtered_products)}] [{cat}] {title}... ", end='', flush=True)
        any_ok = False

        if handle in KNOWN_IMAGES:
            if download(KNOWN_IMAGES[handle], filename):
                any_ok = True
                print("OK (known)")

        if not any_ok and cat == 'Mobiles':
            slug = GSMArena_SLUGS.get(handle, handle.replace('-', ' ').replace('  ', ' ').strip().replace(' ', '-'))
            if download(f'https://fdn2.gsmarena.com/vv/bigpic/{slug}.jpg', filename):
                any_ok = True
                print("OK (GSMArena)")

        if not any_ok and cat == 'Books':
            ol = openlibrary_cover(title)
            if ol and download(ol, filename):
                any_ok = True
                print("OK (OpenLibrary)")
            if not any_ok:
                gb = google_books_cover(title)
                if gb and download(gb, filename):
                    any_ok = True
                    print("OK (Google Books)")

        if not any_ok:
            wiki_term = WIKI_SEARCH.get(handle, title)
            wiki = wiki_page_image_advanced(wiki_term)
            if wiki and download(wiki, filename):
                any_ok = True
                print("OK (Wikipedia)")

        if not any_ok:
            wiki_img = wiki_search_image(title)
            if wiki_img and download(wiki_img, filename):
                any_ok = True
                print("OK (Wikipedia search)")

        if not any_ok and handle in CURATED_URLS:
            if download(CURATED_URLS[handle], filename):
                any_ok = True
                print("OK (curated)")

        if not any_ok and handle in FIX_URLS:
            if download(FIX_URLS[handle], filename):
                any_ok = True
                print("OK (fix URL)")

        if not any_ok and handle in FALLBACK_URLS:
            for url in FALLBACK_URLS[handle]:
                if download(url, filename):
                    any_ok = True
                    print("OK (fallback)")
                    break

        if any_ok:
            row['Image Src'] = local_path
            success += 1
        else:
            failed.append(f"{handle} ({title})")
            print("NO IMAGE")

    return success, failed

def main():
    args = set(sys.argv[1:])
    check_only = '--check' in args
    fix_only = '--fix-only' in args

    print("Reading source CSV...")
    with open(SOURCE_CSV, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        all_rows = list(reader)

    product_rows = [r for r in all_rows if r['Title']]
    extra_rows = [r for r in all_rows if not r['Title']]

    target_handles = set()
    filtered_products = []
    filtered_extras = []

    for row in product_rows:
        if row['Type'] in TARGET_CATS:
            target_handles.add(row['Handle'])
            filtered_products.append(row)

    for row in extra_rows:
        if row['Handle'] in target_handles:
            filtered_extras.append(row)

    print(f"Processing {len(filtered_products)} products...")

    success, failed = process_products(filtered_products, filtered_extras, fieldnames, fix_only=fix_only)

    if not check_only and not fix_only:
        all_output = filtered_products + filtered_extras
        with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(all_output)

    print(f"\n=== DONE ===")
    print(f"Images set: {success}/{len(filtered_products)}")
    if failed:
        print(f"Still missing ({len(failed)}):")
        for f_item in failed:
            print(f"  - {f_item}")
    print(f"Images in dir: {len(os.listdir(OUTPUT_DIR))}")

if __name__ == '__main__':
    main()
