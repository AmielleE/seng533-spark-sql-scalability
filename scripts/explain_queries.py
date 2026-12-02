"""Print operator counts from Spark's physical plans (SF 1 data) for the ten queries.
Usage: spark-submit --master local[1] explain_queries.py"""
import os, re
from pyspark.sql import SparkSession
spark = SparkSession.builder.appName("explain").getOrCreate()
data = "/home/ubuntu/tpcds/sf1"
for f in sorted(os.listdir(data)):
    if f.endswith(".parquet"):
        spark.read.parquet(f"{data}/{f}").createOrReplaceTempView(f[:-8])
print("RESULT query,scans,joins,aggregates,exchanges,sorts,expands")
for q in ["q9", "q28", "q19", "q25", "q1", "q22", "s1", "j1", "a1", "a2"]:
    sql = open(f"/home/ubuntu/tpcds/queries/{q}.sql").read().strip().rstrip(";")
    plan = spark.sql(sql)._jdf.queryExecution().executedPlan().toString()
    c = lambda p: len(re.findall(p, plan))
    print(f"RESULT {q},{c('Scan parquet')},{c('Join')},{c('HashAggregate')},{c('Exchange')},{c('Sort ')},{c('Expand')}")
spark.stop()
