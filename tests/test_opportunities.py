import unittest
from unittest.mock import patch
from services.relevance import evaluate
from services.capabilities import opportunity_evidence

class OpportunityTests(unittest.TestCase):
    def score(self, post, industry, interests, author='Banking', score=.25):
        with patch('services.relevance.llm', return_value={'score':score,'reason':'Model judgment'}):
            return evaluate(dict(post=post, recipient_industry=industry, interests=interests, author_industry=author, semantic_similarity=.23))['score']
    def test_retail_card_campaign(self):
        self.assertGreaterEqual(self.score('Co-branded credit card and instant 10% discount campaign for upcoming online festive shopping sales','Retail','Online shopping'), .75)
    def test_payment_providers(self):
        for role in ('Payments','FinTech and Digital Payments'):
            self.assertGreaterEqual(self.score('UPI cashback partnership for electronics',''+role,'UPI payments','Retail'),.75)
    def test_grocery(self):
        self.assertGreaterEqual(self.score('Rapid grocery delivery partnership','Food delivery','Grocery orders','Retail'),.75)
    def test_new_grocery_company(self):
        self.assertGreaterEqual(self.score('Delivery partnership for daily essentials','Quick commerce','Local fulfillment','Retail'),.75)
    def test_unrelated_payment(self):
        self.assertLess(self.score('Rapid grocery delivery partnership','Payments','UPI payments','Retail'),.75)
    def test_vehicle_finance(self):
        self.assertGreaterEqual(self.score('Vehicle loans and flexible EMI plans','Banking','Vehicle financing','Automotive'),.75)
    def test_explicit_exclusion(self):
        self.assertEqual(self.score('Seeking banking partners, not payment providers.','Payments','UPI payments','Retail',.99),0)
    def test_unknown_domain_preserves_model(self):
        self.assertEqual(self.score('Cloud hosting partnership','Cloud infrastructure','Hosting services','Software',.88),.88)
    def test_multiple_topics(self):
        e=opportunity_evidence('UPI cashback on electronics and grocery orders','Retail','Online shopping','Payments')
        self.assertTrue({'payments','retail','grocery'} <= set(e['topics']))
    def test_negation_no_boost(self):
        self.assertLess(self.score('Credit card discount campaign canceled for online shopping','Retail','Online shopping'),.75)
    def test_optional_not_automatic(self):
        self.assertLess(self.score('Credit card discount campaign for online shopping','Food delivery','Food delivery'),.75)
