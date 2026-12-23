CREATE TABLE IF NOT EXISTS ai_analysis_runs (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
 created_by UUID NOT NULL REFERENCES users(id),
 title TEXT NOT NULL DEFAULT 'Tender analysis',
 input_text TEXT NOT NULL,
 input_hash TEXT NOT NULL,
 output_json JSONB NOT NULL,
 evidence JSONB NOT NULL DEFAULT '[]'::jsonb,
 model_name TEXT NOT NULL,
 prompt_version TEXT NOT NULL DEFAULT 'tender-analysis-v1',
 input_tokens INTEGER NOT NULL DEFAULT 0,
 output_tokens INTEGER NOT NULL DEFAULT 0,
 cost_paise INTEGER NOT NULL DEFAULT 0,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ai_analysis_runs_workspace_idx ON ai_analysis_runs(workspace_id,created_at DESC);
CREATE INDEX IF NOT EXISTS ai_analysis_runs_creator_idx ON ai_analysis_runs(created_by,created_at DESC);