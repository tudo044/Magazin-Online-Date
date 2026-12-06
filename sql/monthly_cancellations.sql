WITH sold AS (
    SELECT strftime('%Y-%m', invoice_date) AS month,
           SUM(revenue) AS sold_value
    FROM sales
    GROUP BY month
),
cancelled AS (
    SELECT strftime('%Y-%m', invoice_date) AS month,
           -SUM(revenue) AS cancelled_value,
           COUNT(DISTINCT invoice) AS cancelled_invoices
    FROM cancellations
    GROUP BY month
)
SELECT sold.month,
       ROUND(sold.sold_value, 2) AS sold_value,
       ROUND(COALESCE(cancelled.cancelled_value, 0), 2) AS cancelled_value,
       COALESCE(cancelled.cancelled_invoices, 0) AS cancelled_invoices
FROM sold
LEFT JOIN cancelled ON cancelled.month = sold.month
ORDER BY sold.month;
