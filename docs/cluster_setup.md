# Cluster setup notes (Cybera RAC)

1. **Instances.** In the RAC portal (Compute > Instances > Launch Instance) create four `m1.small` instances (2 vCPUs, 2 GB RAM,
   20 GB disk) from an Ubuntu 24.04 image, with one imported SSH key pair (`ssh-keygen -t ed25519`, paste the `.pub` line).
   Our project quota (8 instances, 8 vCPUs, 8 GB RAM) fits exactly four of them.
2. **Security group (`default`).** Allow ingress for: all TCP from the same security group (Spark needs many ports between VMs),
   SSH (TCP 22) and ICMP from your VPN range (we needed `10.254.0.0/16`) and from the RAC network `10.1.0.0/20`.
3. **VPN.** Use the Cybera VPN (OpenVPN) to reach the instances; log in with your RAC credentials.
4. **SSH.** `ssh -i cloud.key ubuntu@DRIVER_IP`. Never commit the private key.
5. **Software.** Run `scripts/setup_node.sh` on every VM, set up passwordless SSH from the driver to the workers, then run
   `scripts/configure_cluster.sh` on the driver.
6. **Spark UI.** Tunnel the master UI to see workers: `ssh -i cloud.key -L 18080:localhost:8080 ubuntu@DRIVER_IP`, then open
   http://localhost:18080.
