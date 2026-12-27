-- Sample values for a local demo database only. Applied by `migrate.py --init`.
-- Dietary flags are illustrative and are NOT verified allergen information.

UPDATE inventory SET stock_quantity = 50 WHERE unit = 'piece' AND stock_quantity = 0;

UPDATE menuItem SET is_gluten_free = v.gf, is_vegan = v.vegan, contains_dairy = v.dairy
FROM (VALUES
    ('Espresso',  TRUE,  TRUE,  FALSE),
    ('Latte',     TRUE,  FALSE, TRUE),
    ('Iced Tea',  TRUE,  TRUE,  FALSE),
    ('Mocha',     TRUE,  FALSE, TRUE),
    ('Smoothie',  TRUE,  FALSE, TRUE),
    ('Crossiant', FALSE, FALSE, TRUE),
    ('donut',     FALSE, FALSE, TRUE)
) AS v(name, gf, vegan, dairy)
WHERE menuItem.name = v.name;

-- Give the sample orders from schema.sql the price, cost and ledger data that
-- the current application records, so demo reports are complete.
UPDATE customer_orders c
SET unit_price = m.price,
    unit_cost = (SELECT SUM(ri.quantity * i.price)
                 FROM recipe r
                 JOIN recipe_ingredients ri ON ri.recipe_id = r.recipe_id
                 JOIN inventory i ON i.name = ri.inventory_name
                 WHERE r.recipe_name = c.menu_item)
FROM menuItem m
WHERE m.name = c.menu_item;

UPDATE orders o
SET total_amt = (SELECT SUM(unit_price * item_quant) FROM customer_orders c WHERE c.order_id = o.order_id);

UPDATE transactions t SET amount = o.total_amt
FROM order_update u JOIN orders o ON o.order_id = u.order_id
WHERE u.trans_id = t.trans_id;

WITH missing AS (
    SELECT o.order_id, o.total_amt, nextval('transactions_trans_id_seq') AS trans_id
    FROM orders o
    WHERE NOT EXISTS (SELECT 1 FROM order_update u WHERE u.order_id = o.order_id)
),
entries AS (
    INSERT INTO transactions (trans_id, type, amount, balance)
    SELECT trans_id, 'order', total_amt, 10000 FROM missing
)
INSERT INTO order_update (trans_id, order_id) SELECT trans_id, order_id FROM missing;
