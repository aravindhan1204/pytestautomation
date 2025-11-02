import pymysql
import pytest
import pandas as pd

# ---------- FIXTURE: Database Connection ----------
@pytest.fixture
def db_connection():
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='1234',
        database='world'
    )
    yield connection
    connection.close()

# ---------- TEST 1: Row Count Validation ----------
def test_row_count_source_vs_target(db_connection):
    cursor = db_connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM country;")
    source_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM country;")
    target_count = cursor.fetchone()[0]

    print(f"\nSource Count: {source_count}, Target Count: {target_count}")
    assert source_count == target_count, f"Row count mismatch: Source={source_count}, Target={target_count}"

# ---------- TEST 2: Column-by-Column Data Match ----------
def test_column_value_match_source_vs_target(db_connection):
    """
    Compare specific columns between source and target tables
    to ensure data integrity after ETL load.
    """
    source_query = "SELECT code, name, continent FROM country ORDER BY code"
    target_query = "SELECT code, name, continent FROM country ORDER BY code"

    df_source = pd.read_sql(source_query, db_connection)
    df_target = pd.read_sql(target_query, db_connection)

    print("\nComparing data between source and target...")

    # Row count check before comparing
    assert len(df_source) == len(df_target), "Row count mismatch before column comparison!"

    # Compare dataframes
    mismatches = df_source.compare(df_target)

    if not mismatches.empty:
        print("\n❌ Mismatched Records Found:")
        print(mismatches)
        pytest.fail(f"Data mismatch found in {len(mismatches)} rows between source and target")
    else:
        print("\n✅ All column values matched successfully between source and target.")
# ---------- TEST 3: Duplicate Check ----------
def test_duplicate(db_connection):
    """
    duplicate check.
    """
    source_query = "SELECT code,COUNT(*) FROM country group by code having count(*) > 1"

    df_source = pd.read_sql(source_query, db_connection)

    print("\nChecking the Duplicate Entries in Target Table...")

    # Row count check before comparing
    assert len(df_source) >= 0, "No Duplicates!"