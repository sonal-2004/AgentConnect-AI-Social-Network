import unittest
from unittest.mock import patch
from services.relevance import evaluate

class MultiRoleTests(unittest.TestCase):
    def check(self, post, author, recipient, interests, expected):
        with patch('services.relevance.llm', return_value={'score': .63, 'reason': 'Uncertain model judgment'}):
            result = evaluate(dict(post=post, author_industry=author, recipient_industry=recipient, interests=interests))
        self.assertEqual(result['score'] >= .75, expected, result)

    def test_food_card_and_upi(self):
        for role, interests, expected in [('Banking','Credit card discounts',True),('Payments','UPI',True),('Retail','Electronics',False),('Automotive','Motorcycles',False)]:
            with self.subTest(role=role):
                self.check('Restaurant orders through UPI cashback and credit card offers in a food delivery campaign','Food delivery',role,interests,expected)

    def test_retail_installment_and_card(self):
        for role, expected in [('Banking',True),('Payments',True),('Food delivery',False),('Automotive',False)]:
            with self.subTest(role=role):
                self.check('Zero-cost EMI on electronics, UPI cashback and credit card discounts','Retail',role,'',expected)

    def test_broad_installment(self):
        for role in ['Retail','Payments','Automotive','Food delivery','Quick commerce']:
            with self.subTest(role=role):
                self.check('EMI facility for online shopping, digital payment platforms, vehicle purchases and eligible food delivery and grocery orders','Banking',role,'',True)

    def test_exclusion(self):
        self.check('Credit card discounts for electronics, excluding banks.','Retail','Banking','Credit cards',False)

    def test_card_cancellation(self):
        self.check('Credit card discount campaign canceled for restaurant orders','Food delivery','Banking','Credit cards',False)
