-- Indexes for platforms
CREATE INDEX idx_platforms_name ON platforms(name);
CREATE INDEX idx_platforms_active ON platforms(is_active) WHERE is_active = true;

-- Indexes for audiences
CREATE INDEX idx_audiences_platform_id ON audiences(platform_id);
CREATE INDEX idx_audiences_sync_status ON audiences(sync_status);
CREATE INDEX idx_audiences_last_sync ON audiences(last_sync_at);
CREATE INDEX idx_audiences_external_id ON audiences(platform_id, external_id);

-- Indexes for sync_batches
CREATE INDEX idx_sync_batches_audience_id ON sync_batches(audience_id);
CREATE INDEX idx_sync_batches_status ON sync_batches(status);
CREATE INDEX idx_sync_batches_created_at ON sync_batches(created_at);

-- Indexes for audience_sync_logs (applied to all partitions)
CREATE INDEX idx_audience_sync_logs_batch_id ON audience_sync_logs(batch_id);
CREATE INDEX idx_audience_sync_logs_audience_id ON audience_sync_logs(audience_id);
CREATE INDEX idx_audience_sync_logs_platform_id ON audience_sync_logs(platform_id);
CREATE INDEX idx_audience_sync_logs_status ON audience_sync_logs(status);
CREATE INDEX idx_audience_sync_logs_operation ON audience_sync_logs(operation_type);
CREATE INDEX idx_audience_sync_logs_member ON audience_sync_logs(member_identifier, member_type);
CREATE INDEX idx_audience_sync_logs_created_at ON audience_sync_logs(created_at);

-- Indexes for GDPR compliance
CREATE INDEX idx_gdpr_member_identifier ON gdpr_compliance_logs(member_identifier, member_type);
CREATE INDEX idx_gdpr_operation_type ON gdpr_compliance_logs(operation_type);
CREATE INDEX idx_gdpr_platform_id ON gdpr_compliance_logs(platform_id);
CREATE INDEX idx_gdpr_processed_at ON gdpr_compliance_logs(processed_at);
CREATE INDEX idx_gdpr_consent_timestamp ON gdpr_compliance_logs(consent_timestamp);

-- Indexes for audience_members
CREATE INDEX idx_audience_members_audience_id ON audience_members(audience_id);
CREATE INDEX idx_audience_members_identifier ON audience_members(member_identifier, member_type);
CREATE INDEX idx_audience_members_status ON audience_members(status);
CREATE INDEX idx_audience_members_added_at ON audience_members(added_at);