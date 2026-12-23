-- PostgreSQL initial schema for BidDesk AI.
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE users (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 email TEXT NOT NULL UNIQUE,
 full_name TEXT NOT NULL,
 password_hash TEXT,
 email_verified_at TIMESTAMPTZ,
 status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','active','suspended')),
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE workspaces (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 kind TEXT NOT NULL CHECK (kind IN ('personal','company')),
 name TEXT NOT NULL,
 owner_user_id UUID NOT NULL REFERENCES users(id),
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE companies (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 workspace_id UUID NOT NULL UNIQUE REFERENCES workspaces(id) ON DELETE CASCADE,
 legal_name TEXT NOT NULL,
 trade_name TEXT,
 gstin TEXT,
 pan_last4 TEXT,
 udyam_number TEXT,
 state TEXT,
 city TEXT,
 categories TEXT[] NOT NULL DEFAULT '{}',
 annual_turnover NUMERIC(16,2),
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE workspace_members (
 workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
 user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 role TEXT NOT NULL CHECK (role IN ('owner','admin','bid_manager','member','viewer')),
 invited_by UUID REFERENCES users(id),
 joined_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY (workspace_id,user_id)
);

CREATE TABLE plans (
 id TEXT PRIMARY KEY,
 name TEXT NOT NULL,
 monthly_price_paise INTEGER NOT NULL DEFAULT 0 CHECK (monthly_price_paise >= 0),
 limits JSONB NOT NULL DEFAULT '{}'::jsonb,
 active BOOLEAN NOT NULL DEFAULT true
);

CREATE TABLE subscriptions (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 workspace_id UUID NOT NULL REFERENCES workspaces(id),
 plan_id TEXT NOT NULL REFERENCES plans(id),
 provider TEXT NOT NULL DEFAULT 'razorpay',
 provider_subscription_id TEXT,
 status TEXT NOT NULL CHECK (status IN ('trialing','active','past_due','cancelled','expired')),
 current_period_start TIMESTAMPTZ,
 current_period_end TIMESTAMPTZ,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE payments (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 workspace_id UUID NOT NULL REFERENCES workspaces(id),
 subscription_id UUID REFERENCES subscriptions(id),
 provider_order_id TEXT UNIQUE,
 provider_payment_id TEXT UNIQUE,
 amount_paise INTEGER NOT NULL CHECK (amount_paise >= 0),
 currency CHAR(3) NOT NULL DEFAULT 'INR',
 status TEXT NOT NULL CHECK (status IN ('created','authorized','captured','failed','refunded')),
 webhook_event_id TEXT UNIQUE,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE tenders (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 source TEXT NOT NULL CHECK (source IN ('gem','cppp','state','other')),
 source_tender_id TEXT NOT NULL,
 title TEXT NOT NULL,
 buyer TEXT,
 department TEXT,
 state TEXT,
 category TEXT,
 estimated_value NUMERIC(18,2),
 emd_amount NUMERIC(18,2),
 published_at TIMESTAMPTZ,
 deadline_at TIMESTAMPTZ,
 source_url TEXT NOT NULL,
 document_url TEXT,
 content_hash TEXT,
 raw_metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
 fetched_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 UNIQUE(source,source_tender_id)
);
CREATE INDEX tenders_deadline_idx ON tenders(deadline_at);
CREATE INDEX tenders_state_category_idx ON tenders(state,category);

CREATE TABLE tender_documents (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 tender_id UUID NOT NULL REFERENCES tenders(id) ON DELETE CASCADE,
 document_type TEXT NOT NULL,
 source_url TEXT NOT NULL,
 storage_key TEXT,
 checksum TEXT,
 extracted_text TEXT,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE company_tender_matches (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
 tender_id UUID NOT NULL REFERENCES tenders(id) ON DELETE CASCADE,
 match_score NUMERIC(5,2),
 status TEXT NOT NULL DEFAULT 'new',
 reasons JSONB NOT NULL DEFAULT '[]'::jsonb,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 UNIQUE(workspace_id,tender_id)
);

CREATE TABLE tender_analyses (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
 tender_id UUID NOT NULL REFERENCES tenders(id),
 status TEXT NOT NULL DEFAULT 'queued',
 eligibility TEXT CHECK (eligibility IN ('eligible','ineligible','conditional','unknown')),
 summary JSONB NOT NULL DEFAULT '{}'::jsonb,
 requirements JSONB NOT NULL DEFAULT '[]'::jsonb,
 risks JSONB NOT NULL DEFAULT '[]'::jsonb,
 evidence JSONB NOT NULL DEFAULT '[]'::jsonb,
 model_name TEXT,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE company_documents (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
 document_type TEXT NOT NULL,
 display_name TEXT NOT NULL,
 storage_key TEXT NOT NULL,
 expires_on DATE,
 verification_status TEXT NOT NULL DEFAULT 'pending',
 created_by UUID REFERENCES users(id),
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE bid_workspaces (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
 tender_id UUID NOT NULL REFERENCES tenders(id),
 title TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'preparing',
 owner_user_id UUID REFERENCES users(id),
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 UNIQUE(workspace_id,tender_id)
);

CREATE TABLE bid_checklists (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 bid_workspace_id UUID NOT NULL REFERENCES bid_workspaces(id) ON DELETE CASCADE,
 requirement TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'pending',
 evidence_document_id UUID REFERENCES company_documents(id),
 notes TEXT
);

CREATE TABLE boq_items (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 bid_workspace_id UUID NOT NULL REFERENCES bid_workspaces(id) ON DELETE CASCADE,
 description TEXT NOT NULL,
 quantity NUMERIC(16,3) NOT NULL DEFAULT 0,
 unit_cost NUMERIC(16,2) NOT NULL DEFAULT 0,
 tax_percent NUMERIC(6,3) NOT NULL DEFAULT 0,
 margin_percent NUMERIC(6,3) NOT NULL DEFAULT 0
);

CREATE TABLE notifications (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
 user_id UUID REFERENCES users(id),
 kind TEXT NOT NULL,
 title TEXT NOT NULL,
 body TEXT NOT NULL,
 read_at TIMESTAMPTZ,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE ai_usage_logs (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 workspace_id UUID NOT NULL REFERENCES workspaces(id),
 user_id UUID REFERENCES users(id),
 feature TEXT NOT NULL,
 model TEXT,
 input_tokens INTEGER DEFAULT 0,
 output_tokens INTEGER DEFAULT 0,
 cost_paise INTEGER DEFAULT 0,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE admin_audit_logs (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 actor_user_id UUID REFERENCES users(id),
 action TEXT NOT NULL,
 target_type TEXT,
 target_id TEXT,
 metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO plans(id,name,monthly_price_paise,limits) VALUES
 ('free','Free',0,'{"ai_analyses":2,"seats":1}'),
 ('starter','Starter',49900,'{"ai_analyses":25,"seats":1}'),
 ('professional','Professional',99900,'{"ai_analyses":100,"seats":3}'),
 ('business','Business',249900,'{"ai_analyses":300,"seats":10}'),
 ('enterprise','Enterprise',599900,'{"ai_analyses":1000,"seats":25}')
ON CONFLICT(id) DO NOTHING;
