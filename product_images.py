"""Optional product photos; no catalog or algorithm changes needed."""
import csv
from pathlib import Path
from urllib.parse import urlsplit


def _source(value, root):
    if not isinstance(value, str) or not value.strip():
        return None
    value = value.strip()
    try:
        parsed = urlsplit(value)
        if parsed.scheme in ('https', 'http') and parsed.hostname:
            return value
        if parsed.scheme or parsed.netloc or Path(value).is_absolute():
            return None
        root = Path(root).resolve()
        candidate = (root / value).resolve()
        if (candidate.is_relative_to(root) and candidate.is_file()
                and candidate.suffix.lower() in ('.png', '.jpg', '.jpeg', '.webp', '.gif')):
            return str(candidate)
    except (OSError, ValueError):
        pass
    return None


def resolve_image(product, root):
    """Try backend fields, then optional product_images.csv (matched by product_id)."""
    for field in ('image_url', 'image_path'):
        found = _source(product.get(field), root)
        if found:
            return found
    try:
        with (Path(root) / 'product_images.csv').open(encoding='utf-8-sig', newline='') as f:
            for row in csv.DictReader(f):
                if str(row.get('product_id', '')).strip() == str(product.get('product_id', '')).strip():
                    for field in ('image_url', 'image_path'):
                        found = _source(row.get(field), root)
                        if found:
                            return found
    except (OSError, UnicodeError, csv.Error):
        pass
    return None
