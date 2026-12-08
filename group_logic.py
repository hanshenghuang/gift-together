"""Pure, testable UI-side group planning rules. No payment or model training."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from uuid import uuid4

INTERESTS = ['3d printing', 'active play', 'animals', 'baby clothes', 'backyard', 'baking', 'basketball', 'beauty', 'bilingual', 'blind box', 'bluey', 'building', 'camping', 'capybara', 'card games', 'cars', 'charcuterie', 'cocoa', 'coffee', 'collecting', 'cologne', 'cooking', 'country music', 'cozy', 'crafts', 'cute', 'cycling', 'desserts', 'dinosaurs', 'disney', 'diy', 'dolls', 'drawing', 'drinks', 'entertaining', 'family game night', 'fashion', 'fidget', 'fitness', 'football', 'fragrance', 'games', 'gaming', 'golf', 'grilling', 'grinch', 'grooming', 'guitar', 'hair', 'hair styling', 'healthy eating', 'hello kitty', 'holiday', 'home', 'home decor', 'humor', 'jewelry', 'k-beauty', 'k-pop', 'kids drinkware', 'learning', 'lego', 'loungewear', 'marvel', 'minecraft', 'movies', 'music', 'nfl', 'organization', 'outdoor play', 'outdoors', 'party', 'pasta', 'perfume', 'pets', 'photography', 'plants', 'plush', 'podcast', 'pokémon', 'pretend play', 'puzzles', 'rc', 'reading', 'retro', 'riding', 'romantasy', 'running', 'school', 'science', 'scrapbooking', 'self-care', 'sensory', 'skincare', 'sleep', 'slime', 'sports', 'squishy', 'stationery', 'stem', 'stickers', 'stories', 'streaming', 'stress relief', 'tech', 'tech toy', 'tools', 'travel', 'vinyl', 'vlogging', 'vr', 'walking', 'wellness', 'wnba', 'writing']
OCCASIONS = ['baby shower', 'birthday', 'christmas', 'graduation', 'holiday', 'housewarming', 'office exchange', 'office gift exchange', 'stocking stuffer', 'wedding', 'white elephant']
RELATIONSHIPS = ['Friend','Coworker','Family member','Partner','Teacher','Other']

def cents(value):
    d=Decimal(str(value))
    if not d.is_finite() or d<0: raise ValueError('Amount must be finite and nonnegative')
    return int((d*100).quantize(Decimal('1'),rounding=ROUND_HALF_UP))

def member(name='',cap=25,interests=(),idea=''):
    return dict(id=uuid4().hex,name=name,cap=float(cap),interests=list(interests),idea=idea)

def display_name(m,i): return m['name'].strip() or f'Member {i+1}'

def total_budget(members): return sum(cents(m['cap']) for m in members)/100

def interest_counts(members):
    return Counter(t for m in members for t in {x.strip().lower() for x in m['interests'] if x.strip()})

def build_request(group,members):
    counts=interest_counts(members)
    # Existing engine accepts unweighted tags. Keep vote frequency for UI display only.
    ideas=list(dict.fromkeys(s.strip() for s in [group['description'],*(m['idea'] for m in members)] if s.strip()))
    return dict(query='; '.join(ideas),interests=sorted(counts),occasions=list(group['occasions']),budget=total_budget(members))

def signature(group,members):
    return (group['recipient'],group['relationship'],tuple(group['occasions']),group['description'],tuple((m['id'],m['name'],cents(m['cap']),tuple(sorted(m['interests'])),m['idea']) for m in members))

def split_cost(price,members):
    """Equal-as-possible allocation subject to each cap; integer cents, stable penny ties."""
    target=cents(price); caps=[cents(m['cap']) for m in members]
    if target>sum(caps): raise ValueError('Gift exceeds pooled budget')
    if not caps:
        if target: raise ValueError('No members')
        return {}
    lo,hi=0,max(caps)
    while lo<hi:
        mid=(lo+hi+1)//2
        if sum(min(c,mid) for c in caps)<=target: lo=mid
        else: hi=mid-1
    shares=[min(c,lo) for c in caps]; remainder=target-sum(shares)
    for i,c in enumerate(caps):
        if remainder and shares[i]<c: shares[i]+=1; remainder-=1
    assert remainder==0 and sum(shares)==target
    return {m['id']:v/100 for m,v in zip(members,shares)}

MAX_APPROVALS = 2

def approval_limit(products):
    return min(MAX_APPROVALS, len({str(p['product_id']) for p in products}))

def valid_ballot(products, ballot):
    """One or two distinct eligible products, never duplicate approvals."""
    if not isinstance(ballot, (list, tuple)):
        return False
    ids = {str(p['product_id']) for p in products}
    return (1 <= len(ballot) <= approval_limit(products)
            and all(isinstance(v, str) and v in ids for v in ballot)
            and len(set(ballot)) == len(ballot))

def submitted_count(products, members, votes):
    return sum(valid_ballot(products, votes.get(m['id'])) for m in members)

def vote_counts(products, members, votes):
    counts = Counter()
    for m in members:
        ballot = votes.get(m['id'])
        if valid_ballot(products, ballot):
            counts.update(ballot)
    return counts

def winners(products, members, votes):
    counts = vote_counts(products, members, votes)
    if not counts: return []
    best = max(counts.values())
    return [str(p['product_id']) for p in products if counts[str(p['product_id'])] == best]
