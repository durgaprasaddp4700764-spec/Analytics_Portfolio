-- SQLite. Each request has one final status as of 1 January 2026, 00:00.
-- The source contains identical repeats. Conflicting IDs fail an upstream check.
CREATE VIEW request_age AS
WITH unique_rows AS (
    SELECT DISTINCT request_id, employee_id, leave_type, submitted_at, decided_at, status
    FROM requests
)
SELECT r.request_id, e.department, r.leave_type, r.status,
       r.submitted_at, r.decided_at,
       (strftime('%s', coalesce(r.decided_at, '2026-01-01 00:00:00'))
        - strftime('%s', r.submitted_at)) / 60 AS elapsed_min
FROM unique_rows r
JOIN employees e ON e.employee_id = r.employee_id;

-- Calculate three service targets without mixing pending cases into resolved metrics.
CREATE VIEW team_performance AS
WITH targets(hours) AS (VALUES (24), (48), (72)),
summary AS (
    SELECT t.hours AS target_hours, a.department,
           COUNT(*) AS requests,
           COUNT(a.decided_at) AS decided,
           COUNT(*) - COUNT(a.decided_at) AS pending,
           SUM(CASE WHEN decided_at IS NOT NULL AND elapsed_min > hours*60
                    THEN 1 ELSE 0 END) AS late,
           SUM(CASE WHEN decided_at IS NULL AND elapsed_min > hours*60
                    THEN 1 ELSE 0 END) AS overdue_open,
           ROUND(AVG(CASE WHEN decided_at IS NOT NULL THEN elapsed_min END)/60.0, 2)
               AS mean_hours
    FROM request_age a CROSS JOIN targets t
    GROUP BY t.hours, a.department
), rates AS (
    SELECT *, ROUND(100.0 * late / NULLIF(decided, 0), 2) AS late_pct
    FROM summary
)
SELECT *, DENSE_RANK() OVER (PARTITION BY target_hours ORDER BY late_pct DESC) AS delay_rank
FROM rates;

-- The default exception queue is a list of open items, oldest first.
CREATE VIEW overdue_48h AS
SELECT request_id, department, leave_type, submitted_at,
       ROUND(elapsed_min/60.0, 1) AS pending_hours
FROM request_age
WHERE status='Pending' AND elapsed_min > 48*60
ORDER BY elapsed_min DESC, request_id;
