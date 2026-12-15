import unittest
from retrieval_check import evaluate, score


class RankedResults(unittest.TestCase):
    def test_duplicate_chunks_do_not_inflate_recall(self):
        result = score(["a", "b"], [{"document_id": "a"}, "a", "b"], 2)
        self.assertEqual(result, {"recall": 0.5, "reciprocal_rank": 1.0})

    def test_stop_consuming_after_k(self):
        def results():
            yield "x"
            yield "a"
            self.fail("read beyond prefix")
        self.assertEqual(score(["a"], results(), 2)["reciprocal_rank"], 0.5)

    def test_macro_means_include_misses(self):
        cases = [{"expected": ["a"], "results": ["b", "a"]},
                 {"expected": ["a"], "results": []}]
        self.assertEqual(evaluate(cases, 2),
                         {"queries": 2, "k": 2, "mean_recall": 0.5, "mrr": 0.25})

    def test_bad_reference_and_bad_result(self):
        for bad in ([], [""], [" "], "doc", None, [False]):
            with self.assertRaises(ValueError):
                score(bad, [])
        with self.assertRaisesRegex(ValueError, "Case 1"):
            evaluate([{"expected": ["a"], "results": [{}]}])

    def test_invalid_k(self):
        for k in (0, -1, 1.5, True):
            with self.assertRaises(ValueError):
                score(["id"], [], k)

    def test_missing_cases_and_keys(self):
        for data in ([], {}, [0], [{}]):
            with self.assertRaises(ValueError):
                evaluate(data)
