#!/bin/bash
# Runs all 13 experiments of the final batch (about 3-4 hours). Resumable: finished experiments are skipped.
Q="q9,q28,q19,q25,q1,q22,s1,j1,a1,a2"
E=~/run_experiment.sh
cd ~
# A: dataset size, 2 workers, baseline settings
for sf in 1 2 4; do $E base_sf${sf}_w2 $sf $Q 2; done
# B: worker scaling at SF 4
for n in 1 3; do $E scale_sf4_w$n 4 $Q $n; done
# D: SF 8 (only if the data exists)
if [ -d ~/tpcds/sf8 ]; then
  $E base_sf8_w2 8 $Q 2
  $E scale_sf8_w3 8 $Q 3
  RUNS=3 $E scale_sf8_w1 8 $Q 1
fi
# C: sensitivity at SF 4, 2 workers
for p in 50 100 400; do $E shuf${p}_sf4_w2 4 $Q 2 $p 768m; done
$E mem512_sf4_w2 4 $Q 2 200 512m
$E mem1g_sf4_w2 4 $Q 2 200 1g
echo ALL DONE
