-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- Platforms configuration table
CREATE TABLE platforms (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(50) NOT NULL UNIQUE,
    display_name VARCHAR(100) NOT NULL,
    api_endpoint VARCHAR(500),
    auth_config JSONB NOT NULL DEFAULT '{}',
    rate_limits JSONB NOT NULL DEFAULT '{}',
    is_active BOOLEAN NOT NULL DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

-- Audiences table
CREATE TABLE audiences (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    platform_id UUID NOT NULL REFERENCES platforms(id) ON DELETE CASCADE,
    external_id VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    audience_type VARCHAR(50) NOT NULL CHECK (audience_type IN ('custom', 'lookalike', 'saved', 'dynamic')),
    size_estimate INTEGER,
    last_sync_at TIMESTAMP WITH TIME ZONE,
    sync_status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (sync_status IN ('pending', 'syncing', 'completed', 'failed', 'paused')),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    UNIQUE(platform_id, external_id)
);

-- Sync batches for grouping related operations
CREATE TABLE sync_batches (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    audience_id UUID NOT NULL REFERENCES audiences(id) ON DELETE CASCADE,
    batch_type VARCHAR(20) NOT NULL CHECK (batch_type IN ('full', 'incremental', 'delete')),
    status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'completed', 'failed', 'cancelled')),
    total_records INTEGER NOT NULL DEFAULT 0,
    processed_records INTEGER NOT NULL DEFAULT 0,
    failed_records INTEGER NOT NULL DEFAULT 0,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

-- Audience sync logs (partitioned by date for performance)
CREATE TABLE audience_sync_logs (
    id UUID DEFAULT uuid_generate_v4(),
    batch_id UUID NOT NULL REFERENCES sync_batches(id) ON DELETE CASCADE,
    audience_id UUID NOT NULL REFERENCES audiences(id) ON DELETE CASCADE,
    platform_id UUID NOT NULL REFERENCES platforms(id) ON DELETE CASCADE,
    operation_type VARCHAR(20) NOT NULL CHECK (operation_type IN ('add', 'remove', 'update')),
    member_identifier VARCHAR(255) NOT NULL,
    member_type VARCHAR(20) NOT NULL CHECK (member_type IN ('email', 'phone', 'device_id', 'user_id')),
    status VARCHAR(20) NOT NULL CHECK (status IN ('pending', 'success', 'failed', 'skipped')),
    response_code INTEGER,
    response_message TEXT,
    processing_time_ms INTEGER,
    retry_count INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    PRIMARY KEY (id, created_at)
) PARTITION BY RANGE (created_at);

-- Create monthly partitions for audience_sync_logs
CREATE TABLE audience_sync_logs_2024_01 PARTITION OF audience_sync_logs
    FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');
CREATE TABLE audience_sync_logs_2024_02 PARTITION OF audience_sync_logs
    FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');
CREATE TABLE audience_sync_logs_2024_03 PARTITION OF audience_sync_logs
    FOR VALUES FROM ('2024-03-01') TO ('2024-04-01');

-- GDPR compliance tracking
CREATE TABLE gdpr_compliance_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    member_identifier VARCHAR(255) NOT NULL,
    member_type VARCHAR(20) NOT NULL CHECK (member_type IN ('email', 'phone', 'device_id', 'user_id')),
    operation_type VARCHAR(30) NOT NULL CHECK (operation_type IN ('consent_granted', 'consent_revoked', 'data_deletion', 'data_export', 'opt_out')),
    platform_id UUID REFERENCES platforms(id) ON DELETE SET NULL,
    audience_id UUID REFERENCES audiences(id) ON DELETE SET NULL,
    legal_basis VARCHAR(50),
    consent_timestamp TIMESTAMP WITH TIME ZONE,
    processed_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    processor_id VARCHAR(100),
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

-- Audience members tracking (partitioned for performance)
CREATE TABLE audience_members (
    id UUID DEFAULT uuid_generate_v4(),
    audience_id UUID NOT NULL REFERENCES audiences(id) ON DELETE CASCADE,
    member_identifier VARCHAR(255) NOT NULL,
    member_type VARCHAR(20) NOT NULL CHECK (member_type IN ('email', 'phone', 'device_id', 'user_id')),
    status VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'removed', 'opted_out')),
    added_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    removed_at TIMESTAMP WITH TIME ZONE,
    last_sync_at TIMESTAMP WITH TIME ZONE,
    PRIMARY KEY (id, added_at),
    UNIQUE (audience_id, member_identifier, member_type, added_at)
) PARTITION BY RANGE (added_at);

-- Create monthly partitions for audience_members
CREATE TABLE audience_members_2024_01 PARTITION OF audience_members
    FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');
CREATE TABLE audience_members_2024_02 PARTITION OF audience_members
    FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');
CREATE TABLE audience_members_2024_03 PARTITION OF audience_members
    FOR VALUES FROM ('2024-03-01') TO ('2024-04-01');