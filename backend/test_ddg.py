from duckduckgo_search import DDGS
import requests

with DDGS() as ddgs:
    results = list(ddgs.images('Olaplex No.3 Hair Perfector product', max_results=3))
    for r in results:
        url = r.get('image', '')
        print('URL:', url)
        if url:
            try:
                r2 = requests.get(url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'}, allow_redirects=True)
                print('  Status:', r2.status_code, 'Size:', len(r2.content))
            except Exception as e:
                print('  Error:', e)
