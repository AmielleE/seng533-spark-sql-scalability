#!/bin/bash
# Logs CPU busy % and memory used (MB) once per second to the CSV file given as $1.
out=$1
echo "ts,cpu_busy_pct,mem_used_mb" > $out
read -r _ u1 n1 s1 i1 w1 q1 sq1 st1 _ < /proc/stat
while true; do
  sleep 1
  read -r _ u2 n2 s2 i2 w2 q2 sq2 st2 _ < /proc/stat
  busy=$(( (u2+n2+s2+q2+sq2+st2) - (u1+n1+s1+q1+sq1+st1) ))
  idle=$(( (i2+w2) - (i1+w1) ))
  total=$((busy+idle))
  pct=$(( total>0 ? 100*busy/total : 0 ))
  mem=$(awk '/MemTotal/{t=$2}/MemAvailable/{a=$2}END{print int((t-a)/1024)}' /proc/meminfo)
  echo "$(date +%s),$pct,$mem" >> $out
  u1=$u2;n1=$n2;s1=$s2;i1=$i2;w1=$w2;q1=$q2;sq1=$sq2;st1=$st2
done
