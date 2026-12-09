"""
Reusable DSA Research Analysis dashboard.
Algorithms (Linear Search, Binary Search, Quick Sort) are implemented manually.
"""
import sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="DSA Research Analysis", page_icon="🔎", layout="wide")
st.title("DSA Research Analysis")
st.write("Explore a dataset using manually implemented searching and sorting algorithms.")

# ---------- Manual algorithms ----------
def value_text(value):
    """Consistent text representation used for matching and binary-search keys."""
    if pd.isna(value):
        return ""
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    return str(value).strip().casefold()

def linear_search(records, column, target):
    """Scan every row and return all matches plus number of comparisons."""
    matches, comparisons = [], 0
    needle = value_text(target)
    for _, row in records.iterrows():
        comparisons += 1
        if value_text(row[column]) == needle:
            matches.append(row)
    return matches, comparisons

def binary_search_unique(records, column, target):
    """Manual binary search on a sorted field with unique non-missing values."""
    pairs = [(value_text(v), idx) for idx, v in records[column].items() if not pd.isna(v)]
    # Manual insertion-free ordering via Python's stable list sort is data preparation,
    # not the search algorithm; the actual search loop below is binary search.
    pairs.sort(key=lambda item: item[0])
    needle = value_text(target)
    low, high, comparisons = 0, len(pairs) - 1, 0
    while low <= high:
        mid = (low + high) // 2
        comparisons += 1
        if pairs[mid][0] == needle:
            return [records.loc[pairs[mid][1]]], comparisons
        if pairs[mid][0] < needle:
            low = mid + 1
        else:
            high = mid - 1
    return [], comparisons

def sort_key(value):
    """Safe comparable key: missing last, then numeric/date, then text."""
    if pd.isna(value):
        return (3, "")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return (0, float(value))
    if isinstance(value, pd.Timestamp):
        return (1, value.timestamp())
    try:
        parsed = pd.to_datetime(value, errors="raise")
        if isinstance(value, str) and any(ch in value for ch in "-/:"):
            return (1, parsed.timestamp())
    except Exception:
        pass
    return (2, str(value).casefold())

def quick_sort(items, key_func, reverse=False):
    """In-place recursive Quick Sort; uses a three-way partition for duplicates."""
    def partition_sort(low, high):
        if low >= high:
            return
        pivot = key_func(items[(low + high) // 2])
        i, lt, gt = low, low, high
        while i <= gt:
            current = key_func(items[i])
            if current < pivot:
                items[lt], items[i] = items[i], items[lt]
                lt += 1
                i += 1
            elif current > pivot:
                items[i], items[gt] = items[gt], items[i]
                gt -= 1
            else:
                i += 1
        partition_sort(low, lt - 1)
        partition_sort(gt + 1, high)
    partition_sort(0, len(items) - 1)
    if reverse:
        # Keep missing values at the bottom in either direction.
        present = [x for x in items if not pd.isna(x)]
        missing = [x for x in items if pd.isna(x)]
        present.reverse()
        items[:] = present + missing
    return items

# ---------- Dataset loading ----------
def load_database(upload):
    """Load a SQLite database file and choose a table from its schema."""
    conn = sqlite3.connect(upload)
    tables = pd.read_sql_query(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'", conn
    )["name"].tolist()
    if not tables:
        conn.close()
        raise ValueError("No user tables found in this SQLite database.")
    table = st.selectbox("Database table", tables)
    # Table names originate from SQLite schema; quote identifier safely.
    safe_table = '"' + table.replace('"', '""') + '"'
    df = pd.read_sql_query(f"SELECT * FROM {safe_table}", conn)
    conn.close()
    return df, table

uploaded = st.file_uploader("Upload CSV, Excel, or SQLite database", type=["csv", "xlsx", "xls", "db", "sqlite"])
sample_path = Path(__file__).with_name("Global_Superstore_Practice_Data.xlsx")
source_name = "Uploaded dataset"
if uploaded:
    try:
        suffix = Path(uploaded.name).suffix.lower()
        if suffix == ".csv":
            df = pd.read_csv(uploaded)
            source_name = uploaded.name
        elif suffix in (".xlsx", ".xls"):
            book = pd.ExcelFile(uploaded)
            sheet = st.selectbox("Excel sheet", book.sheet_names)
            df = pd.read_excel(book, sheet_name=sheet)
            source_name = f"{uploaded.name} — {sheet}"
        else:
            df, table = load_database(uploaded)
            source_name = f"{uploaded.name} — {table}"
    except Exception as exc:
        st.error(f"Could not load dataset: {exc}")
        st.stop()
elif sample_path.exists():
    book = pd.ExcelFile(sample_path)
    sheet = st.selectbox("Sample workbook sheet", book.sheet_names, index=0)
    df = pd.read_excel(sample_path, sheet_name=sheet)
    source_name = f"Global Superstore Practice Data — {sheet}"
else:
    st.info("Upload a CSV, Excel workbook, or SQLite database to begin.")
    st.stop()

if df.empty:
    st.warning("The selected dataset contains no records.")
    st.stop()

# Remove exact duplicate rows; report rather than silently hide the cleaning step.
duplicates = int(df.duplicated().sum())
df = df.drop_duplicates().reset_index(drop=True)
df.columns = [str(c) for c in df.columns]
missing_cells = int(df.isna().sum().sum())

st.header("1. Dataset Overview")
st.caption(f"Dataset: {source_name}")
a, b, c, d = st.columns(4)
a.metric("Total records", f"{len(df):,}")
b.metric("Total columns", f"{len(df.columns):,}")
c.metric("Missing cells", f"{missing_cells:,}")
d.metric("Duplicate rows removed", f"{duplicates:,}")
st.subheader("Dataset Preview")
st.dataframe(df.head(100), use_container_width=True)
st.caption("Preview shows up to 100 rows. Exact duplicate rows are removed for analysis.")

st.header("2. Search")
search_col = st.selectbox("Search column", df.columns.tolist(), key="search_column")
search_value = st.text_input("Search value", placeholder="Enter a value to find (case-insensitive exact match)")
unique_nonmissing = df[search_col].dropna().astype(str).nunique() == df[search_col].notna().sum()
if st.button("Run Search", type="primary"):
    if not search_value.strip():
        st.warning("Enter a search value first.")
    else:
        if unique_nonmissing and df[search_col].notna().all():
            found, comparisons = binary_search_unique(df, search_col, search_value)
            method = "Binary Search (unique, non-missing field)"
        else:
            found, comparisons = linear_search(df, search_col, search_value)
            method = "Linear Search (field may contain duplicates or missing values)"
        st.write(f"**Algorithm used:** {method}")
        st.write(f"**Comparisons:** {comparisons}")
        st.write(f"**Matching records:** {len(found)}")
        if found:
            st.dataframe(pd.DataFrame(found), use_container_width=True)
        else:
            st.info("No records matched that value.")

st.header("3. Sorting")
sort_col = st.selectbox("Sorting column", df.columns.tolist(), key="sort_column")
order = st.radio("Order", ["Ascending", "Descending"], horizontal=True)
if st.button("Sort Dataset"):
    rows = [row for _, row in df.iterrows()]
    quick_sort(rows, lambda row: sort_key(row[sort_col]), reverse=(order == "Descending"))
    sorted_df = pd.DataFrame(rows, columns=df.columns)
    st.write(f"**Algorithm:** Quick Sort")
    st.write(f"**Column:** {sort_col} | **Order:** {order}")
    st.dataframe(sorted_df, use_container_width=True)
    st.download_button("Download sorted CSV", sorted_df.to_csv(index=False).encode("utf-8"), "sorted_dataset.csv", "text/csv")

st.header("4. Algorithm Explanation")
st.markdown("""
- **Linear Search:** checks each record in sequence. Used when the selected field has duplicates or missing values; it can return every matching row.
- **Binary Search:** searches a sorted sequence by repeatedly halving the search interval. Used for a unique, non-missing field; values are prepared in sorted order first.
- **Quick Sort:** manually partitions records around a pivot and recursively sorts partitions. It supports mixed values through a safe comparison key and keeps missing values at the end.
""")
st.subheader("Time and Space Complexity")
st.markdown("""
| Algorithm | Average time | Worst-case time | Auxiliary space |
|---|---:|---:|---:|
| Linear Search | O(n) | O(n) | O(k) for matches |
| Binary Search | O(log n) search* | O(log n) search* | O(n) preparation |
| Quick Sort | O(n log n) | O(n²) | O(log n) average recursion; O(n) worst |

*Binary Search requires sorting/preparing the candidate values first, which takes O(n log n); the search loop itself is O(log n). The implementation returns one result for a unique field.
""")
st.header("5. Research Observations and Conclusion")
st.write(f"The selected dataset contains **{len(df):,} records** and **{len(df.columns):,} columns** after exact duplicate removal.")
st.write(f"**{missing_cells:,} missing cells** remain in the dataset. Missing values are preserved in the preview and placed last during sorting.")
st.write(f"Each column can be searched. The app chooses Binary Search only when the chosen field is unique and has no missing values; otherwise it uses Linear Search to ensure all duplicate matches can be found.")
st.write("Conclusion: this dashboard demonstrates how search and sort algorithm choice depends on field characteristics while retaining a consistent interface for different CSV, Excel, and SQLite datasets.")
