-- All timestamps UTC. One row per source; counts are not compromise proof.
SELECT source_ip, COUNT(*) AS events,
 SUM(CASE WHEN event_type='login' AND outcome='failure' THEN 1 ELSE 0 END) AS failures
FROM events GROUP BY source_ip ORDER BY failures DESC, source_ip;
-- Every threshold-reaching event, 5 failures within the inclusive trailing 300 seconds.
SELECT e.event_id, e.timestamp, e.source_ip, COUNT(f.event_id) AS recent_failures
FROM events e JOIN events f ON f.source_ip=e.source_ip
 AND f.epoch BETWEEN e.epoch-300 AND e.epoch
 AND (f.epoch<e.epoch OR f.event_id<=e.event_id)
WHERE e.event_type='login' AND e.outcome='failure'
 AND f.event_type='login' AND f.outcome='failure'
GROUP BY e.event_id HAVING COUNT(f.event_id)>=5 ORDER BY e.timestamp,e.event_id;
-- Event sequence for the flagged source (documentation-only IP).
SELECT event_id,timestamp,user,event_type,outcome
FROM events WHERE source_ip='198.51.100.23' ORDER BY epoch,event_id;
-- Python-correlated findings and supporting IDs.
SELECT finding_id,rule,severity,timestamp,source_ip,evidence_ids FROM findings ORDER BY finding_id;
