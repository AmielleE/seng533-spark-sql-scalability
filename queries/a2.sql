SELECT ss_item_sk, ss_store_sk, sum(ss_net_profit) AS profit, avg(ss_sales_price) AS avg_price,
       count(DISTINCT ss_customer_sk) AS customers
FROM store_sales
GROUP BY ss_item_sk, ss_store_sk
