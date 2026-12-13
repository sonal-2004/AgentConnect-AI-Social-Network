
import unittest
from unittest.mock import patch

from services.relevance import evaluate, eligibility


class EligibilityTests(unittest.TestCase):

    def test_banking(self):

        post = (
            'Bajaj Auto is seeking banking partners '
            'to provide affordable EMI plans, vehicle '
            'loans and financing options for customers '
            'purchasing electric scooters.'
        )

        industries = [
            'Payments',
            'Retail',
            'Food delivery',
            'Food',
            'FinTech and Digital Payments'
        ]

        for industry in industries:

            with self.subTest(industry=industry):

                self.assertIsNotNone(
                    eligibility(post, industry)
                )

        self.assertIsNone(
            eligibility(post, 'Banking')
        )


    def test_restaurant(self):

        post = (
            'Swiggy is seeking restaurant partners '
            'to expand its food delivery network and '
            'improve restaurant meal availability. '
            'This opportunity is exclusively for '
            'restaurant businesses, not payment '
            'providers, banks or retail marketplaces.'
        )

        industries = [
            'Payments',
            'Banking',
            'Food',
            'Retail',
            'Automotive',
            'FinTech and Digital Payments'
        ]

        for industry in industries:

            with self.subTest(industry=industry):

                self.assertIsNotNone(
                    eligibility(post, industry)
                )

        self.assertIsNone(
            eligibility(post, 'Restaurant')
        )


    def test_unrestricted(self):

        self.assertIsNone(
            eligibility(
                'Cashback on online purchases',
                'Payments'
            )
        )


    def test_new_company(self):

        self.assertIsNone(
            eligibility(
                'Looking for credit unions to offer loans',
                'Credit union'
            )
        )


    def test_no_llm_for_excluded(self):

        with patch('services.relevance.llm') as model:

            result = evaluate({
                'post': 'Seeking banking partners to offer loans',
                'recipient_industry': 'Retail'
            })

            self.assertEqual(result['score'], 0)

            model.assert_not_called()


if __name__ == '__main__':
    unittest.main()
