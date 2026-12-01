#!/bin/bash
# Collects shuffle/spill/input volumes (Spark REST API) for selected queries at SF 4.
D="--master spark://spark-driver:7077 --driver-memory 1g --executor-cores 2 --conf spark.sql.shuffle.partitions=200"
OUT=~/results/diagnostics.csv
echo "tag,sf,query,workers,executor_memory,shuffle_read_mb,shuffle_write_mb,mem_spilled_mb,disk_spilled_mb,input_mb,executor_run_s" > $OUT
for q in q25 q22 j1 a2; do
  for n in 1 2 3; do
    ~/spark/bin/spark-submit $D --executor-memory 768m --total-executor-cores $((2*n)) ~/diagnose.py 4 $q $n 768m 2>&1 | grep "^DIAG" >> $OUT
  done
done
for m in 512m 1g; do
  ~/spark/bin/spark-submit $D --executor-memory $m --total-executor-cores 4 ~/diagnose.py 4 q25 2 $m 2>&1 | grep "^DIAG" >> $OUT
done
echo "DIAG DONE"
