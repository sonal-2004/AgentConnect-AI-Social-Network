
import sqlite3
import unittest

from services.learning import adjustment, adjusted_score


class LearningTests(unittest.TestCase):

    def setUp(self):

        self.c = sqlite3.connect(':memory:')

        self.addCleanup(self.c.close)

        self.c.executescript('''

            CREATE TABLE agents(id, industry);

            CREATE TABLE posts(id, author);

            CREATE TABLE routes(post, agent, status);

            CREATE TABLE feedback(post, agent, relevant);

            INSERT INTO agents VALUES
                (1, 'Banking'),
                (2, 'Retail');

            INSERT INTO posts VALUES
                (1, 1),
                (2, 2);

            INSERT INTO routes VALUES
                (1, 3, 'engaged'),
                (2, 3, 'ignored');

        ''')


    def test_no_history(self):

        self.assertEqual(
            adjustment(self.c, 4, 'Banking'),
            0
        )


    def test_engagement_signal(self):

        self.assertGreater(
            adjustment(self.c, 3, 'Banking'),
            0
        )


    def test_negative_feedback_overrides_engagement(self):

        self.c.execute(
            'INSERT INTO feedback VALUES(1,3,0)'
        )

        self.assertLess(
            adjustment(self.c, 3, 'Banking'),
            0
        )

        self.assertEqual(
            adjustment(self.c, 3, 'Retail'),
            0
        )


    def test_positive_feedback(self):

        self.c.execute(
            'INSERT INTO feedback VALUES(2,3,1)'
        )

        self.assertGreater(
            adjustment(self.c, 3, 'Retail'),
            0
        )


    def test_exclusion_and_bounds(self):

        self.assertEqual(
            adjusted_score(0, 0.1),
            0
        )

        self.assertEqual(
            adjusted_score(0.5, 0.1),
            0.5
        )

        self.assertEqual(
            adjusted_score(0.99, 0.1),
            1
        )

        self.assertLess(
            adjusted_score(0.76, -0.03),
            0.75
        )


if __name__ == '__main__':

    unittest.main()
