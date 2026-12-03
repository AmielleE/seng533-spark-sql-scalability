# Evaluating the Scalability of Apache Spark SQL

SENG 533, Group 10

Amielle El Makhzoumi, Hana Hassan, Grazia Mena, Jolie Jony, Matthew Liu, Ryan Razi

This repo has the scripts, queries, raw measurements, and analysis code for our final report. We measured how Apache Spark SQL 3.5.3 scales on a four-VM cluster on the Cybera Rapid Access Cloud (RAC), using ten TPC-DS based queries. The report has the results and discussion. This README covers how to set up the cluster and rerun everything.

## Cluster setup

We used four `m1.small` VMs (2 vCPUs, 2 GB RAM each) on Cybera RAC with Ubuntu 24.04 and OpenJDK 17. One VM is the Spark master and driver, and three are workers (Spark 3.5.3, standalone mode).

1. **Instances.** In the RAC portal (Compute > Instances > Launch Instance), create four `m1.small` instances from an Ubuntu 24.04 image, with one imported SSH key pair (`ssh-keygen -t ed25519`, then paste the `.pub` line).
2. **Security group.** Allow all TCP from the same security group. Allow SSH (TCP 22) and ICMP from the VPN range (`10.254.0.0/16`) and from the RAC network (`10.1.0.0/20`).
3. **VPN and SSH.** Connect with the Cybera VPN (OpenVPN), then `ssh -i cloud.key ubuntu@DRIVER_IP`.
4. **Install software.** Edit the four IP addresses at the top of `scripts/setup_node.sh`, then run it on every VM. It installs Java and Spark and turns off automatic updates.
5. **Connect the nodes.** Set up passwordless SSH from the driver to the three workers, then run `scripts/configure_cluster.sh` on the driver.

## Data

Data is generated with DuckDB's TPC-DS extension, exported as Parquet, and copied to the same path on every worker (there is no shared file system). On the driver, from the repository root with a Python virtual environment active:

```
python -m pip install duckdb
python scripts/gen_tpcds.py 4 # repeat for SF 1, 2, 8 (writes ~/tpcds/sfN)
scripts/copy_to_cluster.sh 1 2 4 8 # copies scripts and queries, distributes the data to the workers
```

## Running the experiments

On the driver, with the cluster running and the data in place:

```
~/run_all.sh # all 13 experiments, about 3 to 4 hours, safe to restart (finished experiments are skipped)
~/run_diag.sh # shuffle and spill diagnostics, writes ~/results/diagnostics.csv
~/run_experiment.sh LABEL SF QUERIES WORKERS [SHUFFLE_PARTITIONS] [EXECUTOR_MEMORY] # one experiment
```

`run_experiment.sh` starts `monitor.sh` on the workers (CPU and memory once per second), runs `run_queries.py` in one Spark session, and copies the logs back. Timings are appended to `~/results/results.csv`.

## Reproducing the analysis

On your own computer (Python 3):

```
pip install pandas matplotlib scipy
python scripts/analyze_final.py results/final analysis
```

This reads `results/final/results.csv` and `results/final/monitor/` and writes the tables, figures and
`analysis_printout.txt` into `analysis/`.

## Notes on the data

- `results/final/` has the raw data used in the report. `results.csv` has one row per query run, `diagnostics.csv` has shuffle and spill volumes from single runs, and `monitor/` has CPU and memory logs for each experiment and worker.
- `results/excluded/` has the first attempt at the executor-memory experiments (`mem512_sf4_w2` and `mem1g_sf4_w2`). One worker could not launch executors, so these runs effectively used one worker. They are not used in the analysis. We turned off automatic updates, reran both experiments with `scripts/run_fix.sh`, and the rerun has no failed executors. `results/final/run_logs/failed_events.txt` lists the failed-executor count for every experiment in `results/final/` (all 0).
- `results/midterm_summary/` has summary tables from the midterm batch. The final report does not use them.
