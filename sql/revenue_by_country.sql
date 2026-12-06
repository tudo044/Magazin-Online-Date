SELECT country,
       ROUND(SUM(quantity * price), 2) AS revenue
FROM raw_transactions
GROUP BY country
ORDER BY revenue DESC
LIMIT 10;
