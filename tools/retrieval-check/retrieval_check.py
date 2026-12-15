"""Evaluate ranked document IDs without importing an application or model."""
import argparse
from collections.abc import Iterable, Mapping
from itertools import islice
import json
from pathlib import Path
from statistics import fmean


def _identifier(value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected a nonempty document ID")
    return value.strip()


def score(expected: Iterable[str], results: Iterable, k: int = 5) -> dict[str, float]:
    """Score a single ranked prefix. Repeated hits occupy slots but count once."""
    if type(k) is not int or k <= 0:
        raise ValueError("k must be a positive integer")
    if any(isinstance(v, (str, bytes, Mapping)) or not isinstance(v, Iterable)
           for v in (expected, results)):
        raise ValueError("Expected two sequences of IDs or ranked records")
    gold = {_identifier(value) for value in expected}
    if not gold:
        raise ValueError("At least one reference ID is required")
    found = set()
    reciprocal = 0.0
    for rank, row in enumerate(islice(results, k), 1):
        doc = _identifier(row.get("document_id") if isinstance(row, Mapping) else row)
        if doc in gold:
            if not found:
                reciprocal = 1.0 / rank
            found.add(doc)
    return {"recall": len(found) / len(gold), "reciprocal_rank": reciprocal}


def evaluate(cases: list[dict], k: int = 5) -> dict:
    """Calculate unweighted macro means for a nonempty set of queries."""
    if not isinstance(cases, list) or not cases:
        raise ValueError("Provide a nonempty JSON array of cases")
    rows = []
    for index, case in enumerate(cases, 1):
        try:
            if not isinstance(case, dict):
                raise ValueError("Expected an object")
            rows.append(score(case["expected"], case["results"], k))
        except (ValueError, KeyError) as exc:
            raise ValueError(f"Case {index} is invalid ({exc})") from exc
    return {"queries": len(rows), "k": k,
            "mean_recall": fmean(r["recall"] for r in rows),
            "mrr": fmean(r["reciprocal_rank"] for r in rows)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("-k", type=int, default=5)
    args = parser.parse_args()
    try:
        print(json.dumps(evaluate(json.loads(args.fixture.read_text(encoding="utf-8")), args.k)))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
