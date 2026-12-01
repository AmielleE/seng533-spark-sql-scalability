#!/bin/bash
cd ~
Q="q9,q28,q19,q25,q1,q22,s1,j1,a1,a2"
cp ~/results/results.csv ~/results_backup_before_fix.csv
mkdir -p ~/results_bad/logs
for l in mem512_sf4_w2 mem1g_sf4_w2; do
  rm -f ~/results/done/$l
  mv ~/results/logs/$l.log ~/results_bad/logs/ 2>/dev/null
  mv ~/results/monitor/${l}_spark-worker-*.csv ~/results_bad/ 2>/dev/null
done
grep -v -E "^(mem512_sf4_w2|mem1g_sf4_w2)," ~/results/results.csv > ~/results/tmp.csv && mv ~/results/tmp.csv ~/results/results.csv
~/run_experiment.sh mem512_sf4_w2 4 $Q 2 200 512m
~/run_experiment.sh mem1g_sf4_w2 4 $Q 2 200 1g
bash ~/run_diag.sh
D="--master spark://spark-driver:7077 --driver-memory 1g --executor-cores 2 --conf spark.sql.shuffle.partitions=200"
for q in j1 q25; do
  ~/spark/bin/spark-submit $D --executor-memory 768m --total-executor-cores 4 ~/diagnose.py 8 $q 2 768m 2>&1 | grep "^DIAG" >> ~/results/diagnostics.csv
done
for l in mem512_sf4_w2 mem1g_sf4_w2; do echo "$l failed_events=$(grep -c 'is now FAILED' ~/results/logs/$l.log)"; done
echo "FIX DONE"
