import sqlite3
import unittest
from history_sqlite import record


class TestHistory(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.fixture = [{'expected': ['sample_id'], 'results': ['other', 'sample_id']}]

    def test_repeat_does_not_duplicate_metrics(self):
        record(self.db, self.fixture, 2)
        self.assertEqual(record(self.db, self.fixture, 2), [(2, 1, 1, .5, None)])
        self.assertNotIn('sample_id', ''.join(self.db.iterdump()))

    def test_comparison_uses_the_same_fixture_and_numeric_order(self):
        record(self.db, self.fixture, 2)
        record(self.db, [{'expected': ['a'], 'results': []}], 3)
        self.assertEqual(record(self.db, self.fixture, 1),
                         [(1, 1, 0, 0, None), (2, 1, 1, .5, 1)])

    def test_invalid_input_leaves_no_rows(self):
        record(self.db, self.fixture, 1)
        with self.assertRaises(ValueError):
            record(self.db, [{'expected': [], 'results': []}], 2)
        self.assertEqual(self.db.execute('SELECT count(*) FROM evaluation').fetchone()[0], 1)

    def test_record_does_not_commit_unrelated_changes(self):
        self.db.execute('CREATE TABLE unrelated(n)')
        self.db.execute('INSERT INTO unrelated VALUES(1)')
        record(self.db, self.fixture, 1)
        self.db.rollback()
        self.assertEqual(self.db.execute('SELECT * FROM unrelated').fetchall(), [])

    def test_failed_write_preserves_outer_transaction(self):
        self.db.execute('CREATE TABLE evaluation(other)')
        self.db.execute('INSERT INTO evaluation VALUES(1)')
        with self.assertRaises(sqlite3.OperationalError):
            record(self.db, self.fixture, 1)
        self.assertTrue(self.db.in_transaction)
        self.assertEqual(self.db.execute('SELECT * FROM evaluation').fetchall(), [(1,)])
