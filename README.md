# DSA Research Analysis Web Application

A reusable, beginner-friendly Streamlit dashboard demonstrating manually implemented Linear Search, Binary Search, and Quick Sort. The included workbook is **Global_Superstore_Practice_Data.xlsx**.

## Dataset inspection (included workbook)

The workbook has three sheets:
- **Orders:** 500 rows × 24 columns, covering order/customer/product fields, dates, sales, quantity, discount, profit, shipping cost, and priority. `Postal Code` has 365 missing values. No exact duplicate rows were found.
- **Returns:** 30 rows × 3 columns (`Returned`, `Order ID`, `Market`); no missing or duplicate rows.
- **People:** 14 rows × 2 columns (`Person`, `Region`); no missing or duplicate rows.

The app starts with the Orders sheet; choose another sheet in the Excel sheet selector.

## Features

- Upload CSV, Excel (`.xlsx` / `.xls`), or SQLite (`.db` / `.sqlite`) data.
- Detect columns dynamically; select a sheet or database table.
- Show record/column counts, missing cells, duplicates removed, and a preview.
- Search any column using exact case-insensitive matching.
- Binary Search for unique non-missing fields; Linear Search otherwise. Search results and comparison counts are shown.
- Manually implemented three-way Quick Sort supports ascending/descending order, mixed values, and missing values last.
- Download sorted results as CSV.

## Installation

Python 3.9+ recommended.

```bash
python -m venv .venv
```

Activate it:
- Windows: `.venv\\Scripts\\activate`
- macOS/Linux: `source .venv/bin/activate`

Install dependencies and run:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (usually `http://localhost:8501`).

## Streamlit Community Cloud deployment

1. Create a GitHub repository and upload `app.py`, `requirements.txt`, `README.md`, and the sample workbook.
2. Visit https://share.streamlit.io/ and sign in with GitHub.
3. Select **Create app**, choose your repository and branch, and set the main file path to `app.py`.
4. Deploy. The sample workbook is available in the app's directory.
5. For private or large databases, upload through the app's file uploader. Avoid committing credentials or confidential datasets to a public repository.

## Notes and algorithm details

- Matching is case-insensitive exact matching after converting values to text.
- Binary Search prepares a sorted list of field values, then performs the manual low/mid/high search. Preparation costs `O(n log n)`; the search loop costs `O(log n)`.
- Linear Search costs `O(n)` and scans all rows, allowing duplicate matches.
- Quick Sort is implemented in Python using a three-way partition. Average time is `O(n log n)`, worst case `O(n²)`.
- Exact duplicate rows are removed and reported. Missing values are preserved.
- This is an educational research dashboard, not a production database administration tool.
