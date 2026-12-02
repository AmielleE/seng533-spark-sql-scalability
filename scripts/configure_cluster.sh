#!/bin/bash
# Run on the DRIVER after setup_node.sh has run on all four VMs and passwordless SSH
# from the driver to the workers works (ssh-keygen on the driver, public key into each worker's ~/.ssh/authorized_keys).
set -e
cd ~/spark/conf
cp -n spark-env.sh.template spark-env.sh
cat >> spark-env.sh <<'ENV_EOF'
export SPARK_MASTER_HOST=spark-driver
export SPARK_WORKER_CORES=2
export SPARK_WORKER_MEMORY=1g
ENV_EOF
printf "spark-worker-1\nspark-worker-2\nspark-worker-3\n" > workers
for w in spark-worker-1 spark-worker-2 spark-worker-3; do scp spark-env.sh $w:~/spark/conf/; done
~/spark/sbin/start-all.sh
# smoke test: should print 100000000 and no FAILED lines
~/spark/bin/spark-sql --master spark://spark-driver:7077 --driver-memory 1g --executor-memory 768m --executor-cores 2 --total-executor-cores 6 -e "SELECT count(*) FROM range(100000000)" 2>&1 | grep -E "^[0-9]+$|FAILED"
