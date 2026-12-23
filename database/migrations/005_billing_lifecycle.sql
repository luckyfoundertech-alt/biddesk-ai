ALTER TABLE payments ADD COLUMN IF NOT EXISTS plan_id TEXT REFERENCES plans(id);
ALTER TABLE payments ADD COLUMN IF NOT EXISTS billing_period_days INTEGER NOT NULL DEFAULT 30;
CREATE INDEX IF NOT EXISTS subscriptions_workspace_status_idx ON subscriptions(workspace_id,status,current_period_end DESC);
CREATE INDEX IF NOT EXISTS payments_workspace_created_idx ON payments(workspace_id,created_at DESC);