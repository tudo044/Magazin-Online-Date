SELECT invoice,
       customer_id,
       country,
       MIN(invoice_date) AS invoice_date,
       COUNT(*) AS lines,
       SUM(quantity) AS units,
       ROUND(SUM(revenue), 2) AS order_value
FROM sales
GROUP BY invoice;
