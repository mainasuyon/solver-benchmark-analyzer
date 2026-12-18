WITH TrialStatus AS (
    SELECT 
        p.grid_size,
        p.file_name,
        t.trial_no,
        t.clue_count - p.theoretical_min AS diff,
        CASE WHEN t.clue_count <= p.theoretical_min + 2 THEN 1 ELSE 0 END AS is_pass
    FROM problems p
    JOIN trials t ON p.problem_id = t.problem_id
)
SELECT 
    grid_size AS サイズ,
    COUNT(*) AS 総試行数,
    SUM(is_pass) AS 合格試行数,
    ROUND(100.0 * AVG(is_pass), 1) AS 総合合格率_pct,
    ROUND(AVG(diff), 2) AS 理論値との平均乖離
FROM TrialStatus
GROUP BY grid_size;

