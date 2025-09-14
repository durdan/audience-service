class MetricsService {
  constructor() {
    this.metrics = {
      requests: [],
      syncs: [],
      apiQuotaUsage: 0,
      maxApiQuota: parseInt(process.env.MAX_API_QUOTA) || 10000
    };
    
    // Clean old metrics every hour
    setInterval(() => this.cleanOldMetrics(), 60 * 60 * 1000);
  }
  
  recordRequest({ method, path, statusCode, duration, isError }) {
    this.metrics.requests.push({
      timestamp: Date.now(),
      method,
      path,
      statusCode,
      duration,
      isError
    });
    
    // Increment API quota usage for external API calls
    if (path.includes('/api/')) {
      this.metrics.apiQuotaUsage++;
    }
  }
  
  recordSyncSuccess(audienceSize) {
    this.metrics.syncs.push({
      timestamp: Date.now(),
      success: true,
      audienceSize
    });
  }
  
  recordSyncFailure() {
    this.metrics.syncs.push({
      timestamp: Date.now(),
      success: false,
      audienceSize: 0
    });
  }
  
  getHealthMetrics() {
    const now = Date.now();
    const oneHour = 60 * 60 * 1000;
    
    // Filter recent requests (last hour)
    const recentRequests = this.metrics.requests.filter(
      req => now - req.timestamp < oneHour
    );
    
    const recentSyncs = this.metrics.syncs.filter(
      sync => now - sync.timestamp < oneHour
    );
    
    const totalRequests = recentRequests.length;
    const errorRequests = recentRequests.filter(req => req.isError).length;
    const successfulSyncs = recentSyncs.filter(sync => sync.success).length;
    const totalSyncs = recentSyncs.length;
    
    const audienceSizes = recentSyncs
      .filter(sync => sync.success)
      .map(sync => sync.audienceSize);
    
    return {
      totalRequests,
      errorRate: totalRequests > 0 ? errorRequests / totalRequests : 0,
      successRate: totalRequests > 0 ? (totalRequests - errorRequests) / totalRequests : 1,
      syncSuccessRate: totalSyncs > 0 ? successfulSyncs / totalSyncs : 1,
      avgAudienceSize: audienceSizes.length > 0 
        ? audienceSizes.reduce((a, b) => a + b, 0) / audienceSizes.length 
        : 0,
      lastSyncTime: recentSyncs.length > 0 
        ? Math.max(...recentSyncs.map(s => s.timestamp))
        : null,
      apiQuotaUsage: this.metrics.apiQuotaUsage,
      apiQuotaPercentage: this.metrics.apiQuotaUsage / this.metrics.maxApiQuota
    };
  }
  
  cleanOldMetrics() {
    const now = Date.now();
    const twentyFourHours = 24 * 60 * 60 * 1000;
    
    this.metrics.requests = this.metrics.requests.filter(
      req => now - req.timestamp < twentyFourHours
    );
    
    this.metrics.syncs = this.metrics.syncs.filter(
      sync => now - sync.timestamp < twentyFourHours
    );
  }
  
  resetApiQuota() {
    this.metrics.apiQuotaUsage = 0;
  }
}

const metricsService = new MetricsService();
module.exports = { metricsService };