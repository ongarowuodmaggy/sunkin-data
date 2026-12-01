import duckdb

con = duckdb.connect("sunking.duckdb")
for t in ["regions", "agents", "customers", "devices", "payments"]:
    con.execute(f"""
        CREATE OR REPLACE TABLE raw_{t} AS
        SELECT * FROM read_csv_auto('data/raw/{t}.csv')
    """)
    print(t, con.execute(f"SELECT COUNT(*) FROM raw_{t}").fetchone()[0])