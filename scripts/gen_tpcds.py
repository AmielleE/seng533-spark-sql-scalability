"""Generate TPC-DS data at scale factor SF with DuckDB and export it as Parquet.
Usage: python gen_tpcds.py SF      (run on the driver; output in ~/tpcds/sfSF)
The memory limit lets DuckDB spill to disk on a 2 GB VM."""
import duckdb, sys, os
sf = int(sys.argv[1])
db = f"/home/ubuntu/tpcds/tpcds_sf{sf}.db"
for p in (db, db + ".wal"):
    if os.path.exists(p):
        os.remove(p)
con = duckdb.connect(db)
con.execute("SET memory_limit='1GB'")
con.execute("INSTALL tpcds")
con.execute("LOAD tpcds")
con.execute(f"CALL dsdgen(sf={sf})")
con.execute(f"EXPORT DATABASE '/home/ubuntu/tpcds/sf{sf}' (FORMAT PARQUET)")
con.close()
os.remove(db)
print("done")
