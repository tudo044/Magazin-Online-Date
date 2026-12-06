SELECT stock_code,
       MAX(description) AS description,
       SUM(quantity) AS units_sold,
       ROUND(SUM(revenue), 2) AS revenue,
       COUNT(DISTINCT invoice) AS orders
FROM sales
GROUP BY stock_code
ORDER BY revenue DESC;
