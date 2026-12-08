import unittest
from group_logic import member, total_budget, interest_counts, build_request, split_cost, vote_counts, winners, cents, signature, submitted_count, valid_ballot, approval_limit
from backend import get_recommendations

class GroupTests(unittest.TestCase):
    def setUp(self):
        self.members=[member('Emma',30,['music','tech'],'speaker'),member('James',25,['music','travel'],'speaker'),member('Sophia',40,['music'],'headphones'),member('Daniel',25,['music'],'')]
        self.group=dict(recipient='Alex',relationship='Friend',occasions=['birthday'],description='Music gifts')
    def test_budget(self): self.assertEqual(total_budget(self.members),120)
    def test_merge(self):
        req=build_request(self.group,self.members); self.assertEqual(req['interests'],['music','tech','travel']); self.assertEqual(interest_counts(self.members)['music'],4); self.assertEqual(req['query'],'Music gifts; speaker; headphones'); self.assertEqual(req['budget'],120)
    def test_split_equal(self): self.assertEqual(list(split_cost(84,self.members).values()),[21]*4)
    def test_split_caps(self): self.assertEqual(list(split_cost(110,self.members).values()),[30,25,30,25])
    def test_split_penny(self): self.assertEqual(list(split_cost(89.99,self.members).values()),[22.5,22.5,22.5,22.49])
    def test_overbudget(self):
        with self.assertRaises(ValueError): split_cost(120.01,self.members)
    def test_zero_cap(self): self.assertEqual(list(split_cost(15,[member('a',0),member('b',20)]).values()),[0,15])
    def test_split_exhaustive(self):
        ms=[member('a',.05),member('b',.11),member('c',.21)]
        for p in range(38):
            shares=split_cost(p/100,ms); self.assertEqual(sum(cents(x) for x in shares.values()),p); self.assertTrue(all(shares[m['id']]<=m['cap'] for m in ms))
    def test_voting(self):
        ps=[{'product_id':'a'},{'product_id':'b'}]; ids=[m['id'] for m in self.members]; votes=dict(zip(ids,[['a'],['b'],['a'],['b']])); votes['outsider']=['a']; self.assertEqual(winners(ps,self.members,votes),['a','b']); votes[ids[1]]=['a']; self.assertEqual(winners(ps,self.members,votes),['a']); self.assertEqual(sum(vote_counts(ps,self.members,votes).values()),4)
    def test_signature(self):
        old=signature(self.group,self.members); self.members[0]['cap']=31; self.assertNotEqual(old,signature(self.group,self.members))
    def test_adapter(self):
        req=build_request(self.group,self.members); result=get_recommendations(req); self.assertTrue(result['products']); self.assertTrue(all(p['price']<=120 for p in result['products'])); self.assertNotIn('bundle',result); self.assertLessEqual(len(result['products']),5)

    def test_vote_replacement(self):
        ps=[{'product_id':'a'},{'product_id':'b'}]; mid=self.members[0]['id']; votes={mid:['a']}; votes[mid]=['b']
        self.assertEqual(vote_counts(ps,self.members,votes),{'b':1})
    def test_demo_end_to_end(self):
        result=get_recommendations(build_request(self.group,self.members)); products=result['products']; winner=str(products[0]['product_id'])
        votes={m['id']:[winner] for m in self.members}; self.assertEqual(winners(products,self.members,votes),[winner]); shares=split_cost(products[0]['price'],self.members)
        self.assertEqual(sum(cents(v) for v in shares.values()),cents(products[0]['price'])); self.assertTrue(all(cents(shares[m['id']])<=cents(m['cap']) for m in self.members))
    def test_no_eligible_gift(self):
        req=build_request(self.group,self.members); req['budget']=1; self.assertEqual(get_recommendations(req)['products'],[])
    def test_exact_109_split(self):
        self.assertEqual(list(split_cost(109,self.members).values()),[29.5,25,29.5,25])

    def test_multiple_approvals(self):
        ps=[{'product_id':x} for x in 'abc']; ids=[m['id'] for m in self.members]
        votes=dict(zip(ids,[['a','b'],['a','c'],['a'],['b']]))
        self.assertEqual(vote_counts(ps,self.members,votes),{'a':3,'b':2,'c':1})
        self.assertEqual(submitted_count(ps,self.members,votes),4)
        self.assertEqual(winners(ps,self.members,votes),['a'])
    def test_approval_tie(self):
        ps=[{'product_id':x} for x in 'abc']; ids=[m['id'] for m in self.members]
        votes=dict(zip(ids,[['a','b'],['a','c'],['a','b'],['b']]))
        self.assertEqual(winners(ps,self.members,votes),['a','b'])
    def test_invalid_approval_ballots(self):
        ps=[{'product_id':x} for x in 'abc']; ids=[m['id'] for m in self.members]
        for ballot in ([],['a','a'],['a','b','c'],['a','missing'],'a',None):
            self.assertFalse(valid_ballot(ps,ballot))
        votes=dict(zip(ids,[['a','a'],['a','b','c'],['a','missing'],['b']]))
        self.assertEqual(submitted_count(ps,self.members,votes),1)
        self.assertEqual(vote_counts(ps,self.members,votes),{'b':1})
    def test_single_candidate(self):
        ps=[{'product_id':'a'}]
        self.assertEqual(approval_limit(ps),1)
        self.assertEqual(approval_limit([]),0)
        self.assertTrue(valid_ballot(ps,['a']))
    def test_clear_and_replace_approval(self):
        ps=[{'product_id':x} for x in 'abc']; mid=self.members[0]['id']
        votes={mid:['a','b']}; votes[mid]=['c']
        self.assertEqual(vote_counts(ps,self.members,votes),{'c':1})
        votes[mid]=[]
        self.assertEqual(submitted_count(ps,self.members,votes),0)
        self.assertEqual(vote_counts(ps,self.members,votes),{})

if __name__=='__main__': unittest.main()
