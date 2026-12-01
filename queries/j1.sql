SELECT count(*) AS n
FROM store_sales ss JOIN store_returns sr
  ON ss.ss_item_sk = sr.sr_item_sk AND ss.ss_ticket_number = sr.sr_ticket_number
