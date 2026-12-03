#!/bin/bash
# Run on the DRIVER: copy scripts and queries into place and distribute generated data to the workers.
# Usage: copy_to_cluster.sh SF [SF ...]     e.g. copy_to_cluster.sh 1 2 4 8
set -e
cd "$(dirname "$0")"
mkdir -p ~/tpcds/queries ~/results
cp ../queries/*.sql ~/tpcds/queries/
cp run_queries.py run_experiment.sh run_all.sh run_fix.sh run_diag.sh diagnose.py monitor.sh explain_queries.py gen_tpcds.py ~/
chmod +x ~/run_experiment.sh ~/run_all.sh ~/run_fix.sh ~/run_diag.sh ~/monitor.sh
for w in spark-worker-1 spark-worker-2 spark-worker-3; do
  scp -q ~/monitor.sh $w:~/
  ssh -n $w "mkdir -p ~/tpcds"
  for sf in "$@"; do scp -rq ~/tpcds/sf$sf $w:~/tpcds/; done
done
