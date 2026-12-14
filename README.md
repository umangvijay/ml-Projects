# Machine learning and data processing experiments

This collection brings together grocery inventory experiments, speech and document processing utilities, and notebook exercises. Each script has its own inputs and dependencies.

## Where to start

| Area | Source | What to inspect |
| --- | --- | --- |
| Sales and inventory | [grocerymanagement.py](grocerymanagement.py) | Product lookup, sales models, stock forecasting and pricing experiments |
| Input data | [grocery_data_updated.csv](grocery_data_updated.csv) | The CSV filename used by the grocery script |
| Web utilities | [speech_to_text_web.py](speech_to_text_web.py) | Flask routes, text extraction and PDF creation |
| Notebook work | [gc.ipynb](gc.ipynb) | Interactive exploration |

## Local setup

Create a fresh environment from the repository root. The commands below use a POSIX shell.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -c "import pandas as pd; print(pd.read_csv('grocery_data_updated.csv').columns.tolist())"
```

The last command checks the dataset headers without changing the file. Work in a disposable copy when running the grocery script because it includes purchase and stock operations.

## Compatibility

The [dependency list](requirements.txt) pins older releases of Flask, pandas, NumPy, scikit-learn and statsmodels. Recent Python versions may lack compatible wheels. Some optional speech and OCR features need additional packages. The checked-in environment directory is machine-specific. Use a fresh environment for each experiment.

A useful next step is to separate the dependencies by project and add a small, reproducible dataset for forecast tests.
