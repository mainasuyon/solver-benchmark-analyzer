SELECT 
    p.grid_size,
    p.file_name,
    p.theoretical_min AS 理論最小値,
    MIN(t.clue_count) AS 実測最小値,
    ROUND(AVG(t.clue_count), 2) AS 平均値,
    SUM(CASE WHEN t.clue_count <= p.theoretical_min + 2 THEN 1 ELSE 0 END) AS 合格数,
    ROUND(100.0 * SUM(CASE WHEN t.clue_count <= p.theoretical_min + 2 THEN 1 ELSE 0 END) / COUNT(*), 1) AS 合格率_pct
FROM problems p
JOIN trials t ON p.problem_id = t.problem_id
GROUP BY p.problem_id
ORDER BY p.grid_size, 合格率_pct DESC;
