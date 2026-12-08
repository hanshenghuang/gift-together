import tempfile
import unittest
from pathlib import Path
from product_images import resolve_image

class ProductImagesTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.photo=self.root/'assets'/'speaker.jpg'; self.photo.parent.mkdir(); self.photo.write_bytes(b'test path only')
    def test_url(self):
        self.assertEqual(resolve_image({'product_id':'a','image_url':'https://example.com/a.jpg'},self.root),'https://example.com/a.jpg')
    def test_local_path(self):
        self.assertEqual(resolve_image({'product_id':'a','image_path':'assets/speaker.jpg'},self.root),str(self.photo))
    def test_csv_mapping(self):
        (self.root/'product_images.csv').write_text('product_id,image_url,image_path\n123,,assets/speaker.jpg\n')
        self.assertEqual(resolve_image({'product_id':123},self.root),str(self.photo))
        self.assertIsNone(resolve_image({'product_id':'wrong'},self.root))
    def test_fallback_and_path_safety(self):
        for v in (None,'','missing.jpg','../speaker.jpg','file:///tmp/a.jpg','javascript:alert(1)',str(self.photo)):
            self.assertIsNone(resolve_image({'product_id':'a','image_path':v},self.root))
    def test_priority(self):
        (self.root/'product_images.csv').write_text('product_id,image_url,image_path\na,,assets/speaker.jpg\n')
        self.assertEqual(resolve_image({'product_id':'a','image_url':'https://example.com/a.jpg'},self.root),'https://example.com/a.jpg')
        self.assertEqual(resolve_image({'product_id':'a','image_path':'missing.png'},self.root),str(self.photo))
