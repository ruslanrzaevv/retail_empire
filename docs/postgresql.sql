-- Run in psql connected to retail, after migration and registration.
SELECT current_database(), version();
SELECT id, username, display_name, game_id FROM users;
SELECT id, game_id, name, cash FROM stores ORDER BY game_id,id;
SELECT store_id, day, wave, status, count(*) FROM customer_orders GROUP BY store_id,day,wave,status ORDER BY store_id,day,wave;
SELECT s.id, s.cash, COALESCE(SUM(o.cash_delta),0) AS ledger_cash
FROM stores s LEFT JOIN operations o ON o.store_id=s.id GROUP BY s.id,s.cash;
