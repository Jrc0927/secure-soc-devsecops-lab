CREATE TABLE events (
 event_id TEXT PRIMARY KEY,
 timestamp TEXT NOT NULL,
 epoch INTEGER NOT NULL,
 source_ip TEXT NOT NULL,
 user TEXT NOT NULL,
 event_type TEXT NOT NULL,
 outcome TEXT NOT NULL
);
CREATE INDEX events_source_epoch ON events(source_ip, epoch);
CREATE TABLE findings (
 finding_id TEXT PRIMARY KEY,
 rule TEXT NOT NULL,
 severity TEXT NOT NULL,
 timestamp TEXT NOT NULL,
 source_ip TEXT NOT NULL,
 evidence_ids TEXT NOT NULL,
 description TEXT NOT NULL
);
