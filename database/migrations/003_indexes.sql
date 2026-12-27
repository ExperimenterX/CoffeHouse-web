-- Each index backs a specific query. Primary and unique keys already cover lookups
-- by id, token and email. See the README for measured effects.

-- Barista queue: active orders only, so the index stays small as history grows.
CREATE INDEX orders_active_queue_idx ON orders (paid_at) WHERE status IN ('paid','preparing');

-- Period reports and "popular items" filter orders by payment time.
CREATE INDEX orders_paid_at_idx ON orders (paid_at);

-- Ledger totals by date range.
CREATE INDEX transactions_timestamp_idx ON transactions (timestamp);

-- Item-level aggregation (primary key is (order_id, menu_item), so item needs its own).
CREATE INDEX customer_orders_menu_item_idx ON customer_orders (menu_item);

-- Joins from an order or refill back to its ledger entry.
CREATE INDEX order_update_order_idx ON order_update (order_id);
CREATE INDEX refil_update_refill_idx ON refil_update (refill_id);

-- Menu: promotions by item, recipe by product, gluten-free filter.
CREATE INDEX promoted_menu_items_name_idx ON promoted_menu_items (name);
CREATE INDEX recipe_name_idx ON recipe (recipe_name);
CREATE INDEX menuitem_gluten_free_idx ON menuItem (name) WHERE is_gluten_free;

CREATE INDEX restock_request_open_idx ON restock_request (requested_at)
    WHERE status IN ('pending','approved');
