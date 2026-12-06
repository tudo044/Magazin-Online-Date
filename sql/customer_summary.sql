SELECT customer_id,
       MAX(country) AS country,
       MIN(invoice_date) AS first_purchase,
       MAX(invoice_date) AS last_purchase,
       COUNT(DISTINCT invoice) AS orders,
       ROUND(SUM(revenue), 2) AS revenue
FROM sales
WHERE customer_id IS NOT NULL
GROUP BY customer_id;
