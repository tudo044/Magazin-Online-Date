SELECT strftime('%Y-%m', invoice_date) AS month,
       COUNT(DISTINCT invoice) AS invoices,
       COUNT(*) AS rows
FROM raw_transactions
GROUP BY month
ORDER BY month;
