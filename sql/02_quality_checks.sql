-- CHECK 1: orphan device IDs (payments with no matching device)
SELECT COUNT(*) AS orphan_payments
FROM raw_payments p
LEFT JOIN raw_devices d ON p.device_id = d.device_id
WHERE d.device_id IS NULL;

-- CHECK 2: possible duplicate payments
SELECT device_id, payment_date, amount, channel, loaded_at,
       COUNT(*) AS copies
FROM raw_payments
GROUP BY device_id, payment_date, amount, channel, loaded_at
HAVING COUNT(*) > 1
ORDER BY copies DESC
LIMIT 20;

-- CHECK 3: how many payments are in duplicate groups
SELECT SUM(copies - 1) AS extra_rows
FROM (
  SELECT COUNT(*) AS copies
  FROM raw_payments
  GROUP BY device_id, payment_date, amount, channel, loaded_at
  HAVING COUNT(*) > 1
);

-- CHECK 4: messy region names
SELECT region, COUNT(*) AS customers
FROM raw_customers
GROUP BY region
ORDER BY region;

-- CHECK 5: negative or zero amounts
SELECT COUNT(*) AS bad_amounts
FROM raw_payments
WHERE amount <= 0;

-- CHECK 6: null phone numbers
SELECT COUNT(*) AS null_phones
FROM raw_customers
WHERE phone IS NULL;

-- CHECK 7: late-arriving payments
SELECT COUNT(*) AS late_payments
FROM raw_payments
WHERE date_diff('day', payment_date, loaded_at) > 7;

-- CHECK 8: distribution of loading lag, to see what "normal" looks like
SELECT date_diff('day', payment_date, loaded_at) AS lag_days,
       COUNT(*) AS n
FROM raw_payments
GROUP BY lag_days
ORDER BY lag_days;