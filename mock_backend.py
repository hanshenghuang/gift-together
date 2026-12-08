"""Synthetic data for UI demonstrations only. No production recommendation logic."""
from itertools import combinations
import re

SCORE_NAMES = ('similarity_score', 'interest_score', 'occasion_score', 'trend_score')
BASE = dict(zip(SCORE_NAMES, (.45, .25, .15, .15)))
# id, fictional name, category, price, interest labels, occasion labels, mock trend
CATALOG = [
    ('DEMO01', 'Everyday pour-over coffee set', 'Coffee & kitchen', 29.95, 'coffee;cooking;home', 'housewarming;christmas;holiday;birthday', .72),
    ('DEMO02', 'Ceramic mug duo', 'Coffee & kitchen', 14.50, 'coffee;home;cozy', 'stocking stuffer;christmas;holiday;birthday', .81),
    ('DEMO03', 'Compact wireless speaker', 'Tech & music', 39.99, 'tech;music;travel', 'graduation;christmas;holiday;birthday', .88),
    ('DEMO04', 'Everyday wireless headphones', 'Tech & music', 49.95, 'music;tech;gaming', 'graduation;christmas;holiday;birthday', .83),
    ('DEMO05', 'Soft knit throw', 'Home & comfort', 24.99, 'cozy;home;self-care', 'housewarming;christmas;holiday;birthday', .76),
    ('DEMO06', 'Trail-ready insulated bottle', 'Outdoor & fitness', 19.95, 'outdoors;fitness;sports;camping;travel', 'christmas;holiday;birthday', .79),
    ('DEMO07', 'Creative sketchbook kit', 'Arts & crafts', 18.95, 'crafts;drawing;diy;stationery', 'christmas;holiday;birthday', .65),
    ('DEMO08', 'Mini skincare ritual set', 'Beauty & wellness', 22.00, 'skincare;beauty;wellness;self-care', 'stocking stuffer;christmas;holiday;birthday', .86),
    ('DEMO09', 'Family tabletop game', 'Play & games', 25.00, 'games;family game night;gaming', 'white elephant;christmas;holiday;birthday', .75),
    ('DEMO10', 'Weekend baking tools', 'Coffee & kitchen', 34.00, 'baking;cooking;home', 'housewarming;wedding;christmas;holiday;birthday', .67),
    ('DEMO11', 'Pocket photo accessory kit', 'Tech & music', 19.50, 'photography;tech;travel', 'graduation;christmas;holiday;birthday', .74),
    ('DEMO13', 'Premium portable speaker', 'Tech & music', 89.99, 'music;tech;travel', 'birthday;christmas;holiday;graduation', .94),
    ('DEMO14', 'Home espresso starter set', 'Coffee & kitchen', 99.50, 'coffee;cooking;home', 'birthday;christmas;holiday;housewarming', .90),
    ('DEMO15', 'Wireless over-ear headphones', 'Tech & music', 109.00, 'music;tech;gaming', 'birthday;christmas;holiday;graduation', .91),
    ('DEMO12', 'Reading night light', 'Home & comfort', 12.95, 'reading;cozy;home', 'office exchange;christmas;holiday;birthday', .64),
]

def tokens(s):
    return set(re.findall(r'\w+', s.lower()))

def recommend(query='', interests=(), occasions=(), budget=100, k=5,
              min_relevance=.05, include_bundle=False, max_items=3):
    """Mock payload mirrors teammate's recommend() contract, including contributions."""
    q = tokens(query)
    interests, occasions = set(interests), set(occasions)
    vocabulary = set().union(*(tokens(' '.join([x[1], x[2], x[4]])) for x in CATALOG))
    active = [bool(q & vocabulary), bool(interests), bool(occasions), True]
    w = {s: BASE[s] if a else 0.0 for s, a in zip(SCORE_NAMES, active)}
    total = sum(w.values())
    w = {s: v / total for s, v in w.items()}
    rows = []
    for pid, name, category, price, tags, events, trend in CATALOG:
        ts, es = set(tags.split(';')), set(events.split(';'))
        features = [len(q & tokens(' '.join([name, category, tags]))) / max(1, len(q)),
                    len(interests & ts) / max(1, len(interests)),
                    len(occasions & es) / max(1, len(occasions)), trend]
        if price > budget or (any(active[:3]) and max((v for v,a in zip(features[:3],active[:3]) if a),default=0) < max(min_relevance,1e-10)):
            continue
        item = dict(product_id=pid, product_name=name, price=price, category=category,
                    has_query=bool(q), query_in_vocabulary=active[0], has_interests=active[1], has_occasions=active[2])
        for s, v in zip(SCORE_NAMES, features):
            item[s] = v
            item[s.replace('_score','_contribution')] = v*w[s]
        item['final_score'] = sum(item[s.replace('_score','_contribution')] for s in SCORE_NAMES)
        rows.append(item)
    rows.sort(key=lambda r: (-r['final_score'], r['product_id']))
    result = dict(mode='personalized' if any(active[:3]) else 'trend_fallback', weights=w,
                  products=rows[:k], message='Recommendations available.' if rows else 'No eligible products.')
    if include_bundle:
        feasible = (c for n in range(min(max_items,len(rows))+1) for c in combinations(rows,n)
                    if round(sum(x['price'] for x in c),2) <= budget)
        best = max(feasible, key=lambda c: (sum(x['final_score'] for x in c), -sum(x['price'] for x in c)))
        result.update(bundle=list(best), bundle_total=round(sum(x['price'] for x in best),2))
    return result
