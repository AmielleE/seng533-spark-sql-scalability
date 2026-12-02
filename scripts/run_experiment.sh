#!/bin/bash
# usage: run_experiment.sh LABEL SF QUERIES WORKERS [SHUFFLE_PARTITIONS] [EXECUTOR_MEMORY]
# Env: RUNS (measured runs, default 5), WARMUPS (default 2). Skips experiments already done.
label=$1; sf=$2; queries=$3; workers=$4; shuf=${5:-200}; mem=${6:-768m}
runs=${RUNS:-5}
ws="spark-worker-1 spark-worker-2 spark-worker-3"
mkdir -p ~/results/monitor ~/results/done ~/results/logs
if [ -f ~/results/done/$label ]; then echo "skip $label (already done)"; exit 0; fi
for w in $ws; do
  ssh -n $w "nohup ~/monitor.sh /tmp/mon_${label}.csv >/dev/null 2>&1 </dev/null & echo \$! > /tmp/mon.pid"
done
~/spark/bin/spark-submit --master spark://spark-driver:7077 \
  --driver-memory 1g --executor-memory $mem --executor-cores 2 \
  --total-executor-cores $((2*workers)) \
  --conf spark.sql.shuffle.partitions=$shuf \
  ~/run_queries.py $sf $queries $workers $runs $label > ~/results/logs/$label.log 2>&1
grep -E "^RUN" ~/results/logs/$label.log
for w in $ws; do
  ssh -n $w "kill \$(cat /tmp/mon.pid)"
  scp -q $w:/tmp/mon_${label}.csv ~/results/monitor/${label}_${w}.csv
done
if grep -q "^RUN" ~/results/logs/$label.log; then touch ~/results/done/$label; fi
echo "finished $label"
