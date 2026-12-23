ALTER TABLE users ADD COLUMN IF NOT EXISTS is_platform_admin BOOLEAN NOT NULL DEFAULT false;
CREATE INDEX IF NOT EXISTS users_email_idx ON users(lower(email));
CREATE INDEX IF NOT EXISTS workspace_members_user_idx ON workspace_members(user_id);
CREATE INDEX IF NOT EXISTS tenders_source_deadline_idx ON tenders(source,deadline_at);
-- Never grant platform-admin privileges from public registration.
