SELECT CAST(strftime('%w', invoice_date) AS INTEGER) AS weekday,
       CAST(strftime('%H', invoice_date) AS INTEGER) AS hour,
       ROUND(SUM(revenue), 2) AS revenue,
       COUNT(DISTINCT invoice) AS orders
FROM sales
GROUP BY weekday, hour
ORDER BY weekday, hour;
