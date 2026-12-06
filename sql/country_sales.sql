SELECT country,
       ROUND(SUM(revenue), 2) AS revenue,
       COUNT(DISTINCT invoice) AS orders,
       COUNT(DISTINCT customer_id) AS customers,
       ROUND(SUM(revenue) / COUNT(DISTINCT invoice), 2) AS average_order_value
FROM sales
GROUP BY country
ORDER BY revenue DESC;
