SELECT count(*) AS n, sum(ss_net_paid) AS total_paid
FROM store_sales
WHERE ss_quantity BETWEEN 20 AND 80
