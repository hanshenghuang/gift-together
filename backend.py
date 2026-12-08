
import os
import csv
from pathlib import Path

MODE = os.getenv('GIFT_BACKEND', 'demo').strip().lower()

if MODE not in ('demo', 'live'):
    raise ValueError('GIFT_BACKEND must be demo or live')


def load_product_links():
    path = Path(__file__).resolve().parent / 'product_images.csv'

    with path.open(encoding='utf-8-sig', newline='') as f:
        return {
            row['product_id']: row
            for row in csv.DictReader(f)
        }


def get_recommendations(request):
    if MODE == 'live':
        from recommendation_engine import recommend
    else:
        from mock_backend import recommend

    result = recommend(
        query=request['query'],
        interests=request['interests'],
        occasions=request['occasions'],
        budget=request['budget'],
        k=5,
        min_relevance=.05,
        include_bundle=False
    )

    # Attach product images and purchase links
    if MODE == 'live':
        links = load_product_links()

        for product in result['products']:
            pid = str(product['product_id'])
            metadata = links.get(pid, {})

            product['image_url'] = metadata.get('image_url', '')
            product['product_url'] = metadata.get('product_url', '')

    return result
