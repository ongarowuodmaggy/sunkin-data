import sys
import duckdb

con = duckdb.connect("sunking.duckdb", read_only=True)
with open(sys.argv[1]) as f:
    statements = [s.strip() for s in f.read().split(";") if s.strip()]
for s in statements:
    print(con.execute(s).df().to_string(index=False), "\n")