import json
from pathlib import Path
from statistics import median
from timeit import repeat
from retrieval_check import evaluate

cases = json.loads(Path(__file__).with_name("example.json").read_text()) * 334
seconds = repeat(lambda: evaluate(cases, 3), repeat=7, number=10)
print("Median milliseconds per 1002 synthetic queries", median(seconds) * 100)
