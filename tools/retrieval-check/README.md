# Retrieval Check

Score saved rankings offline with Python 3.10 or newer. The adapter accepts either ID strings or the document_id field from Code Sarthi retrieval rows. Use synthetic IDs only. No text, model, key, server or API is needed.

## Quick start

Run from this folder with no installation.

    python3 retrieval_check.py example.json -k 3
    python3 -m unittest discover -s tests

For an optional installation in a clean local environment that already has setuptools 68+ and wheel support, run the following.

    python3 -m pip install --no-index --no-build-isolation --no-deps .
    retrieval-check example.json -k 3

## Contract

Each case has a nonempty expected array and an ordered results array. Keep rank order. A repeated hit occupies a slot and earns credit once. Missing results contribute zero. Each case contributes equally. The top k prefix is read once. Time scales with the number of reference IDs plus k. Only distinct matching IDs need additional storage per query.

    from retrieval_check import score
    print(score(["A", "B"], ["C", "A", "A"], k=3))

This example returns 0.5 recall and 0.5 reciprocal rank. The latter uses the position of the first relevant result. Use evaluate(cases, k) for mean recall and mean reciprocal rank. Unjudged queries and malformed IDs are rejected to avoid misleading scores.

## Limits and contributions

These are ranking metrics. They say nothing about the truth of generated answers. Provide tests with synthetic IDs for any changes. Never commit sensitive query text or records. This development snapshot has no published release or distribution license. No package was uploaded.

## Compare cutoffs locally

Run the same fixture at several depths with Python and SQLite 3.25 or newer.

    python3 history_sqlite.py example.json -k 1 2 3

The default database lives in memory. For a persistent comparison, pass
`--database /path/to/local.sqlite` outside your checkout. The installed
command is `retrieval-history`. No service or API credentials are involved.

Each row stores the SHA-256 digest of the sorted-key JSON fixture, cutoff,
query count, mean recall, MRR and a timestamp. Repeating a cutoff does not
add another row. The gain compares adjacent stored cutoffs for the same
fixture. Changing the rankings starts a different comparison. The digest
is a fingerprint, not encryption. Keep the database private and use only
synthetic IDs.

Call `history_sqlite.record(connection, cases, k)` to reuse a SQLite
connection. It returns the ordered comparison rows and respects any
transaction already open on the connection. A caller can roll back both
the measurement and its own pending work.
