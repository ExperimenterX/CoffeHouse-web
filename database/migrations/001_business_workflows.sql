-- Extends the original schema (../../../schema.sql) without dropping existing data.

-- Employees: self-referencing manager relationship and soft deletion --------
ALTER TABLE employee
    ADD COLUMN manager_ssn CHAR(11) REFERENCES employee(ssn) ON DELETE SET NULL,
    ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT TRUE,
    ADD CONSTRAINT employee_not_own_manager CHECK (manager_ssn <> ssn);

CREATE UNIQUE INDEX employee_email_lower_key ON employee (lower(email));

-- Existing baristas report to the manager holding the largest share.
UPDATE employee e
SET manager_ssn = (SELECT m.ssn FROM manager m ORDER BY m.ownership DESC NULLS LAST, m.ssn LIMIT 1)
WHERE EXISTS (SELECT 1 FROM barista b WHERE b.ssn = e.ssn)
  AND NOT EXISTS (SELECT 1 FROM manager m WHERE m.ssn = e.ssn);

CREATE FUNCTION check_reports_to_manager() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.manager_ssn IS NOT NULL
       AND NOT EXISTS (SELECT 1 FROM manager WHERE ssn = NEW.manager_ssn) THEN
        RAISE EXCEPTION 'manager_ssn % does not belong to a manager', NEW.manager_ssn
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER employee_manager_is_manager
    BEFORE INSERT OR UPDATE OF manager_ssn ON employee
    FOR EACH ROW EXECUTE FUNCTION check_reports_to_manager();

-- Login credentials (only bcrypt hashes are stored)
CREATE TABLE account (
    account_id SERIAL PRIMARY KEY,
    employee_ssn CHAR(11) NOT NULL UNIQUE REFERENCES employee(ssn) ON DELETE CASCADE,
    password_hash TEXT NOT NULL,
    must_change_password BOOLEAN NOT NULL DEFAULT TRUE,
    token_version INT NOT NULL DEFAULT 1,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Weekly schedule with validity dates, so assigned hours stay correct after changes.
-- Supersedes day + barista.start_time/end_time, which are left in place untouched.
CREATE TABLE shift_schedule (
    schedule_id SERIAL PRIMARY KEY,
    barista_ssn CHAR(11) NOT NULL REFERENCES barista(ssn) ON DELETE CASCADE,
    day_of_week VARCHAR(10) NOT NULL CHECK (day_of_week IN
        ('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday')),
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    effective_from DATE NOT NULL DEFAULT CURRENT_DATE,
    effective_to DATE,  -- exclusive; NULL means still in effect
    CHECK (end_time > start_time),
    CHECK (effective_to IS NULL OR effective_to > effective_from)
);
CREATE UNIQUE INDEX shift_schedule_one_current
    ON shift_schedule (barista_ssn, day_of_week) WHERE effective_to IS NULL;

INSERT INTO shift_schedule (barista_ssn, day_of_week, start_time, end_time)
SELECT b.ssn, d.day, b.start_time, b.end_time
FROM barista b JOIN day d ON d.barista_ssn = b.ssn
WHERE b.end_time > b.start_time
  AND d.day IN ('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday');

COMMENT ON TABLE day IS 'Legacy: replaced by shift_schedule';

-- Customers (guest checkout; email is optional)
CREATE TABLE customer (
    customer_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE UNIQUE INDEX customer_email_lower_key ON customer (lower(email));

-- Menu: dietary attributes. NULL means "not recorded", never "no".
ALTER TABLE menuItem
    ADD COLUMN is_gluten_free BOOLEAN,
    ADD COLUMN is_vegan BOOLEAN,
    ADD COLUMN contains_dairy BOOLEAN;

-- Promotions
ALTER TABLE promotion ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT TRUE;

-- Order lifecycle
ALTER TABLE orders
    ADD COLUMN customer_id INT REFERENCES customer(customer_id),
    ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'completed'
        CHECK (status IN ('pending_payment','paid','preparing','completed','cancelled')),
    ADD COLUMN access_token VARCHAR(64) UNIQUE,
    ADD COLUMN paid_at TIMESTAMP,
    ADD COLUMN completed_at TIMESTAMP,
    ADD COLUMN stock_returned BOOLEAN NOT NULL DEFAULT FALSE;

-- Orders that predate the lifecycle were completed sales.
UPDATE orders SET paid_at = timestamp, completed_at = timestamp;
ALTER TABLE orders ALTER COLUMN status SET DEFAULT 'pending_payment';

-- Price, cost and discount captured per line at the time of sale.
-- Left NULL for historical lines: the old application never stored them.
ALTER TABLE customer_orders
    ADD COLUMN unit_price NUMERIC(8,2) CHECK (unit_price >= 0),
    ADD COLUMN unit_cost NUMERIC(10,4) CHECK (unit_cost >= 0),
    ADD COLUMN discount_amt NUMERIC(8,2) NOT NULL DEFAULT 0 CHECK (discount_amt >= 0),
    ADD COLUMN promo_id INT REFERENCES promotion(promo_id);

-- Inventory: fractional quantities, never negative
ALTER TABLE inventory
    ALTER COLUMN stock_quantity TYPE NUMERIC(12,2),
    ADD CONSTRAINT inventory_stock_non_negative CHECK (stock_quantity >= 0);
ALTER TABLE restocks ALTER COLUMN refill_quant TYPE NUMERIC(12,2);
ALTER TABLE refill ALTER COLUMN total_amt TYPE NUMERIC(12,2);

-- Ledger: signed amount per entry, plus refunds
ALTER TABLE transactions
    ALTER COLUMN balance TYPE NUMERIC(12,2),
    ADD COLUMN amount NUMERIC(12,2),
    DROP CONSTRAINT transactions_type_check,
    ADD CONSTRAINT transactions_type_check CHECK (type IN ('order','refill','refund'));

UPDATE transactions t SET amount = o.total_amt
FROM order_update u JOIN orders o ON o.order_id = u.order_id
WHERE u.trans_id = t.trans_id;

UPDATE transactions t SET amount = -r.total_amt
FROM refil_update u JOIN refill r ON r.refill_id = u.refill_id
WHERE u.trans_id = t.trans_id;

-- Restock requests
CREATE TABLE restock_request (
    request_id SERIAL PRIMARY KEY,
    inventory_name TEXT NOT NULL REFERENCES inventory(name),
    quantity NUMERIC(12,2) NOT NULL CHECK (quantity > 0),
    note VARCHAR(255),
    status VARCHAR(20) NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending','approved','fulfilled','rejected')),
    requested_by CHAR(11) NOT NULL REFERENCES employee(ssn),
    requested_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    reviewed_by CHAR(11) REFERENCES manager(ssn),
    reviewed_at TIMESTAMP,
    refill_id INT REFERENCES refill(refill_id)
);

-- Food items had no recipe, so they could not be ordered. Track each as a
-- one-piece stocked ingredient. Unit costs are SAMPLE values: adjust them.
-- Stock starts at zero; restock (or seed_demo.sql) before selling.
INSERT INTO inventory (name, unit, price, stock_quantity)
SELECT lower(m.name) || '_piece', 'piece', round(m.price * 0.4, 2), 0
FROM menuItem m
WHERE m.type = 'snack' AND NOT EXISTS (SELECT 1 FROM recipe r WHERE r.recipe_name = m.name);

WITH added AS (
    INSERT INTO recipe (recipe_name, description)
    SELECT m.name, 'Served as a single piece'
    FROM menuItem m
    WHERE m.type = 'snack' AND NOT EXISTS (SELECT 1 FROM recipe r WHERE r.recipe_name = m.name)
    RETURNING recipe_id, recipe_name
)
INSERT INTO recipe_ingredients (inventory_name, recipe_id, quantity)
SELECT lower(recipe_name) || '_piece', recipe_id, 1 FROM added;
