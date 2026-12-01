# Run one query once and print shuffle, spill and input volumes from Spark's REST API.
# Usage: spark-submit diagnose.py SF QUERY WORKERS EXECUTOR_MEMORY
import sys, os, json, urllib.request
from pyspark.sql import SparkSession

sf, q, workers, mem = sys.argv[1:5]

spark = SparkSession.builder.appName(f"diag-{q}").getOrCreate()
data = f"/home/ubuntu/tpcds/sf{sf}"

for f in sorted(os.listdir(data)):
    if f.endswith(".parquet"):
        spark.read.parquet(f"{data}/{f}").createOrReplaceTempView(f[:-8])

sql = open(f"/home/ubuntu/tpcds/queries/{q}.sql").read().strip().rstrip(";")
spark.sql(sql).write.format("noop").mode("overwrite").save()
url = f"{spark.sparkContext.uiWebUrl}/api/v1/applications/{spark.sparkContext.applicationId}/stages"

stages = json.load(urllib.request.urlopen(url))
tot = lambda k: sum(s.get(k, 0) for s in stages)
mb = lambda b: round(b / 1e6, 1)

print("DIAG", sf, q, workers, mem, mb(tot("shuffleReadBytes")), mb(tot("shuffleWriteBytes")),
      mb(tot("memoryBytesSpilled")), mb(tot("diskBytesSpilled")), mb(tot("inputBytes")),
      round(tot("executorRunTime") / 1000, 1), sep=",")

spark.stop()
