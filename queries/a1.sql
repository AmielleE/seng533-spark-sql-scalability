SELECT ss_customer_sk, sum(ss_net_paid) AS total_paid, avg(ss_quantity) AS avg_qty, count(*) AS n
FROM store_sales
GROUP BY ss_customer_sk
