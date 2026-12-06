SELECT strftime('%Y-%m', invoice_date) AS month,
       ROUND(SUM(revenue), 2) AS revenue,
       COUNT(DISTINCT invoice) AS orders,
       COUNT(DISTINCT customer_id) AS customers
FROM sales
GROUP BY month
ORDER BY month;
