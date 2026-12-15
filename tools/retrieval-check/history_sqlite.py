"""Keep aggregate retrieval measurements locally without saving document IDs."""
import argparse
import hashlib
import json
from pathlib import Path
from contextlib import closing
import sqlite3

from retrieval_check import evaluate


def record(connection, cases, k):
    metrics = evaluate(cases, k)
    payload = json.dumps(cases, sort_keys=True, separators=(',', ':'), allow_nan=False)
    digest = hashlib.sha256(payload.encode()).hexdigest()
    # A connection context manager commits every outstanding statement,
    # including work owned by our caller. A savepoint scopes this write.
    connection.execute("SAVEPOINT retrieval_measurement")
    try:
        connection.execute("""CREATE TABLE IF NOT EXISTS evaluation (
            digest TEXT NOT NULL, k INTEGER NOT NULL CHECK(k > 0),
            queries INTEGER NOT NULL CHECK(queries > 0),
            recall REAL NOT NULL CHECK(recall BETWEEN 0 AND 1),
            mrr REAL NOT NULL CHECK(mrr BETWEEN 0 AND 1),
            recorded_utc TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY(digest, k))""")
        connection.execute("""INSERT INTO evaluation(digest,k,queries,recall,mrr)
            VALUES(?,?,?,?,?) ON CONFLICT(digest,k) DO NOTHING""",
            (digest, k, metrics['queries'], metrics['mean_recall'], metrics['mrr']))
    except BaseException:
        connection.execute("ROLLBACK TO retrieval_measurement")
        raise
    finally:
        connection.execute("RELEASE retrieval_measurement")
    return connection.execute("""SELECT k, queries, recall, mrr,
            recall - lag(recall) OVER (ORDER BY k) AS gain
            FROM evaluation WHERE digest=? ORDER BY k""", (digest,)).fetchall()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('fixture', type=Path)
    parser.add_argument('--database', default=':memory:')
    parser.add_argument('-k', nargs='+', type=int, default=[1, 2, 3])
    args = parser.parse_args()
    try:
        cases = json.loads(args.fixture.read_text(encoding='utf-8'))
        with closing(sqlite3.connect(args.database)) as db:
            # Validate the entire batch before writing a partial history.
            for cutoff in args.k:
                evaluate(cases, cutoff)
            for cutoff in dict.fromkeys(args.k):
                rows = record(db, cases, cutoff)
        print('k | queries | mean recall | MRR | recall gain vs previous stored k')
        for row in rows:
            print(' | '.join('—' if item is None else str(item) for item in row))
    except (ValueError, OSError, sqlite3.Error, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
