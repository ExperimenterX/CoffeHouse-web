-- Reporting functions. All date ranges are inclusive calendar days.
--
-- revenue       : ledger amounts of type 'order' and 'refund' (net of discounts and refunds)
-- discounts     : discounts on orders paid in the range and not cancelled
-- cogs          : ingredient cost, captured at payment, for stock actually consumed
-- gross_profit  : revenue - cogs (wages, rent and other overheads are not modelled)
-- restock_spend : cash spent on refills (inventory purchases, not part of gross profit)

CREATE FUNCTION report_sales_summary(p_start DATE, p_end DATE)
RETURNS TABLE (
    revenue NUMERIC, discounts NUMERIC, cogs NUMERIC, gross_profit NUMERIC,
    restock_spend NUMERIC, orders_count BIGINT, items_sold BIGINT, lines_missing_cost BIGINT
) LANGUAGE sql STABLE AS $$
    WITH ledger AS (
        SELECT COALESCE(SUM(t.amount) FILTER (WHERE t.type IN ('order','refund')), 0) AS revenue,
               COALESCE(-SUM(t.amount) FILTER (WHERE t.type = 'refill'), 0) AS restock_spend
        FROM transactions t
        WHERE t.timestamp >= p_start AND t.timestamp < p_end + 1
    ),
    lines AS (
        SELECT o.order_id, o.status, o.stock_returned, c.item_quant, c.unit_cost, c.discount_amt
        FROM orders o
        JOIN customer_orders c ON c.order_id = o.order_id
        WHERE o.paid_at >= p_start AND o.paid_at < p_end + 1
    ),
    sales AS (
        SELECT COALESCE(SUM(discount_amt) FILTER (WHERE status <> 'cancelled'), 0) AS discounts,
               COALESCE(SUM(unit_cost * item_quant) FILTER (WHERE NOT stock_returned), 0) AS cogs,
               COUNT(DISTINCT order_id) FILTER (WHERE status <> 'cancelled') AS orders_count,
               COALESCE(SUM(item_quant) FILTER (WHERE status <> 'cancelled'), 0) AS items_sold,
               COUNT(*) FILTER (WHERE unit_cost IS NULL AND status <> 'cancelled') AS lines_missing_cost
        FROM lines
    )
    SELECT l.revenue, s.discounts, round(s.cogs, 2), round(l.revenue - s.cogs, 2),
           l.restock_spend, s.orders_count, s.items_sold::BIGINT, s.lines_missing_cost
    FROM ledger l CROSS JOIN sales s
$$;

CREATE FUNCTION report_current_month()
RETURNS TABLE (
    revenue NUMERIC, discounts NUMERIC, cogs NUMERIC, gross_profit NUMERIC,
    restock_spend NUMERIC, orders_count BIGINT, items_sold BIGINT, lines_missing_cost BIGINT
) LANGUAGE sql STABLE AS $$
    SELECT * FROM report_sales_summary(date_trunc('month', CURRENT_DATE)::DATE, CURRENT_DATE)
$$;

CREATE FUNCTION report_item_sales(p_start DATE, p_end DATE)
RETURNS TABLE (
    item_name VARCHAR, quantity BIGINT, net_sales NUMERIC, discounts NUMERIC,
    cogs NUMERIC, share_of_units NUMERIC
) LANGUAGE sql STABLE AS $$
    WITH sold AS (
        SELECT c.menu_item,
               SUM(c.item_quant) AS quantity,
               -- NULL (unknown), not a partial total, if any line predates price/cost capture.
               CASE WHEN COUNT(c.unit_price) = COUNT(*)
                    THEN SUM(c.unit_price * c.item_quant - c.discount_amt) END AS net_sales,
               SUM(c.discount_amt) AS discounts,
               CASE WHEN COUNT(c.unit_cost) = COUNT(*) THEN SUM(c.unit_cost * c.item_quant) END AS cogs
        FROM customer_orders c
        WHERE c.order_id IN (
            SELECT o.order_id FROM orders o
            WHERE o.paid_at >= p_start AND o.paid_at < p_end + 1 AND o.status <> 'cancelled'
        )
        GROUP BY c.menu_item
    )
    SELECT m.name, s.quantity, s.net_sales, s.discounts, round(s.cogs, 2),
           round(100.0 * s.quantity / (SELECT SUM(quantity) FROM sold), 1)
    FROM sold s
    JOIN menuItem m ON m.name = s.menu_item
    ORDER BY s.quantity DESC, m.name
$$;

CREATE FUNCTION report_discounts(p_start DATE, p_end DATE)
RETURNS TABLE (promo_id INT, description TEXT, orders_count BIGINT, items BIGINT, total_discount NUMERIC)
LANGUAGE sql STABLE AS $$
    SELECT p.promo_id, p.description, COUNT(DISTINCT o.order_id),
           SUM(c.item_quant), SUM(c.discount_amt)
    FROM customer_orders c
    JOIN orders o ON o.order_id = c.order_id
    JOIN promotion p ON p.promo_id = c.promo_id
    WHERE o.paid_at >= p_start AND o.paid_at < p_end + 1 AND o.status <> 'cancelled'
    GROUP BY p.promo_id, p.description
    ORDER BY SUM(c.discount_amt) DESC
$$;

-- Hours a barista was *assigned* in the range, derived from the weekly schedule.
-- This is not a record of attendance.
CREATE FUNCTION report_assigned_hours(p_start DATE, p_end DATE)
RETURNS TABLE (ssn CHAR(11), name VARCHAR, shifts BIGINT, hours NUMERIC)
LANGUAGE sql STABLE AS $$
    WITH calendar AS (
        SELECT d::DATE AS work_date, trim(to_char(d, 'Day')) AS day_name
        FROM generate_series(p_start::TIMESTAMP, p_end::TIMESTAMP, INTERVAL '1 day') AS d
    ),
    assigned AS (
        SELECT s.barista_ssn, s.end_time - s.start_time AS length
        FROM shift_schedule s
        JOIN calendar c ON c.day_name = s.day_of_week
         AND c.work_date >= s.effective_from
         AND (s.effective_to IS NULL OR c.work_date < s.effective_to)
    )
    SELECT e.ssn, e.name, COUNT(a.length),
           round(COALESCE(EXTRACT(EPOCH FROM SUM(a.length)), 0) / 3600.0, 2)
    FROM barista b
    JOIN employee e ON e.ssn = b.ssn
    LEFT JOIN assigned a ON a.barista_ssn = b.ssn
    WHERE e.is_active OR a.length IS NOT NULL
    GROUP BY e.ssn, e.name
    ORDER BY e.name
$$;
