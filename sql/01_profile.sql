SELECT 'customers' AS tbl, COUNT(*) AS n FROM raw_customers
UNION ALL SELECT 'devices', COUNT(*) FROM raw_devices
UNION ALL SELECT 'payments', COUNT(*) FROM raw_payments;

SELECT MIN(payment_date) AS first_payment,
       MAX(payment_date) AS last_payment,
       MIN(amount) AS min_amount,
       MAX(amount) AS max_amount
FROM raw_payments;