import unittest
from collections import Counter
from math import hypot
from bubble_cloud import bubble_layout,cloud_html

class BubbleTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(bubble_layout({}),([],0))
        self.assertIn('Waiting',cloud_html({},0))
    def test_area_ratios(self):
        points,_=bubble_layout({'music':4,'tech':2,'travel':1})
        self.assertAlmostEqual(points[0][2]**2/points[2][2]**2,4)
        self.assertAlmostEqual(points[1][2]**2/points[2][2]**2,2)
    def test_layout(self):
        points,height=bubble_layout({f'tag{i}':12-i for i in range(12)})
        for i,(_,_,r,x,y) in enumerate(points):
            self.assertGreaterEqual(x-r,0); self.assertLessEqual(x+r,800)
            self.assertGreaterEqual(y-r,0); self.assertLessEqual(y+r,height)
            for _,_,r2,x2,y2 in points[i+1:]: self.assertGreaterEqual(hypot(x-x2,y-y2)+1e-6,r+r2)
    def test_limit_and_escaping(self):
        self.assertEqual(len(bubble_layout({str(i):1 for i in range(20)})[0]),12)
        result=cloud_html({'<script>':1},1)
        self.assertNotIn('<script>',result); self.assertIn('&lt;',result)
        self.assertIn('1/1',result)
if __name__=='__main__': unittest.main()
