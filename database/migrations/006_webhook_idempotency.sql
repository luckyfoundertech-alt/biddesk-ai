CREATE TABLE IF NOT EXISTS billing_webhook_events (
 event_id TEXT PRIMARY KEY,
 event_type TEXT NOT NULL,
 provider_order_id TEXT,
 payload_hash TEXT NOT NULL,
 received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 processed_at TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS billing_webhook_order_idx ON billing_webhook_events(provider_order_id,received_at DESC);