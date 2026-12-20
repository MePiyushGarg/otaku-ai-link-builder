import unittest
from src.quality import score_prospect
class TestQuality(unittest.TestCase):
    def test_relevant_https_scores(self):
        p={'url':'https://animecollector.example/blog','domain':'animecollector.example','title':'Anime Figure Collector Guide','snippet':'manga figures'}
        self.assertGreater(score_prospect(p,'otakuoriginals.shop'),50)
    def test_bad_domain_penalty(self):
        p={'url':'https://casino.example','domain':'casino.example','title':'Casino crypto betting','snippet':'adult gambling'}
        self.assertLess(score_prospect(p,'otakuoriginals.shop'),30)
if __name__=='__main__': unittest.main()
