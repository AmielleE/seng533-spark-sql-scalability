#!/bin/bash
# Run on EVERY VM (driver and workers). Edit the four IPs first.
set -e
DRIVER_IP=10.1.2.82; W1_IP=10.1.1.34; W2_IP=10.1.2.49; W3_IP=10.1.3.255
sudo apt-get update
sudo apt-get install -y openjdk-17-jdk-headless unzip python3-venv python3-pip
wget -q https://archive.apache.org/dist/spark/spark-3.5.3/spark-3.5.3-bin-hadoop3.tgz
tar xzf spark-3.5.3-bin-hadoop3.tgz
mv spark-3.5.3-bin-hadoop3 spark
sudo tee -a /etc/hosts <<HOSTS_EOF
$DRIVER_IP   spark-driver
$W1_IP   spark-worker-1
$W2_IP   spark-worker-2
$W3_IP   spark-worker-3
HOSTS_EOF
# keep the OS from updating Java underneath a running Spark worker (this caused failed executor launches)
sudo systemctl disable --now apt-daily.timer apt-daily-upgrade.timer unattended-upgrades.service || true
~/spark/bin/spark-submit --version
