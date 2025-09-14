-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers for updated_at
CREATE TRIGGER update_platforms_updated_at BEFORE UPDATE ON platforms
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_audiences_updated_at BEFORE UPDATE ON audiences
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Function to automatically create monthly partitions
CREATE OR REPLACE FUNCTION create_monthly_partition(table_name TEXT, start_date DATE)
RETURNS VOID AS $$
DECLARE
    partition_name TEXT;
    end_date DATE;
BEGIN
    partition_name := table_name || '_' || to_char(start_date, 'YYYY_MM');
    end_date := start_date + INTERVAL '1 month';
    
    EXECUTE format('CREATE TABLE IF NOT EXISTS %I PARTITION OF %I
                    FOR VALUES FROM (%L) TO (%L)',
                   partition_name, table_name, start_date, end_date);
END;
$$ LANGUAGE plpgsql;

-- Function to get sync performance metrics
CREATE OR REPLACE FUNCTION get_sync_performance_metrics(
    p_start_date TIMESTAMP WITH TIME ZONE DEFAULT NOW() - INTERVAL '24 hours',
    p_end_date TIMESTAMP WITH TIME ZONE DEFAULT NOW()
)
RETURNS TABLE (
    platform_name VARCHAR(50),
    total_operations BIGINT,
    successful_operations BIGINT,
    failed_operations BIGINT,
    avg_processing_time_ms NUMERIC,
    success_rate NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        p.name as platform_name,
        COUNT(*) as total_operations,
        COUNT(*) FILTER (WHERE asl.status = 'success') as successful_operations,
        COUNT(*) FILTER (WHERE asl.status = 'failed') as failed_operations,
        ROUND(AVG(asl.processing_time_ms), 2) as avg_processing_time_ms,
        ROUND(
            (COUNT(*) FILTER (WHERE asl.status = 'success')::NUMERIC / COUNT(*)) * 100, 
            2
        ) as success_rate
    FROM audience_sync_logs asl
    JOIN platforms p ON asl.platform_id = p.id
    WHERE asl.created_at BETWEEN p_start_date AND p_end_date
    GROUP BY p.id, p.name
    ORDER BY total_operations DESC;
END;
$$ LANGUAGE plpgsql;