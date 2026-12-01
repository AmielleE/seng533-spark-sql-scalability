"""Run a list of queries in one Spark session and append timings to results.csv.
Usage: spark-submit run_queries.py SF QUERIES WORKERS RUNS LABEL
  QUERIES  comma-separated names (files in ~/tpcds/queries/NAME.sql)
  RUNS     number of measured runs; WARMUPS env var = warm-up runs (default 2)
Each query is executed fully (no-op sink), so no result data is copied to the driver."""
import sys, time, csv, os
from pyspark.sql import SparkSession

sf, queries, workers = sys.argv[1], sys.argv[2].split(","), sys.argv[3]
runs, label = int(sys.argv[4]), sys.argv[5]
warm = int(os.environ.get("WARMUPS", "2"))

spark = SparkSession.builder.appName(label).getOrCreate()
data = f"/home/ubuntu/tpcds/sf{sf}"
for f in sorted(os.listdir(data)):
    if f.endswith(".parquet"):
        spark.read.parquet(f"{data}/{f}").createOrReplaceTempView(f[:-8])

shuf = spark.conf.get("spark.sql.shuffle.partitions")
mem = spark.conf.get("spark.executor.memory", "default")
out = "/home/ubuntu/results/results.csv"
new = not os.path.exists(out)
with open(out, "a", newline="") as fh:
    w = csv.writer(fh)
    if new:
        w.writerow(["label", "sf", "query", "run", "seconds", "workers",
                    "shuffle_partitions", "executor_memory", "status"])
    for q in queries:
        sql = open(f"/home/ubuntu/tpcds/queries/{q}.sql").read().strip().rstrip(";")
        for i in range(warm + runs):
            t0 = time.perf_counter()
            try:
                spark.sql(sql).write.format("noop").mode("overwrite").save()
            except Exception as e:
                print(f"RUN {label} {q} FAILED: {str(e)[:150]!r}", flush=True)
                w.writerow([label, sf, q, max(i - warm + 1, 0), "", workers, shuf, mem, "failed"])
                fh.flush()
                break
            dt = time.perf_counter() - t0
            tag = f"warmup{i+1}" if i < warm else str(i - warm + 1)
            print(f"RUN {label} {q} {tag}: {dt:.2f}s", flush=True)
            if i >= warm:
                w.writerow([label, sf, q, i - warm + 1, round(dt, 3), workers, shuf, mem, "ok"])
                fh.flush()
spark.stop()
