const express = require('express');
const { metricsService } = require('../services/metrics');

const router = express.Router();
const startTime = Date.now();

router.get('/', (req, res) => {
  const uptime = Date.now() - startTime;
  const metrics = metricsService.getHealthMetrics();
  
  const health = {
    status: 'healthy',
    uptime: Math.floor(uptime / 1000), // seconds
    timestamp: new Date().toISOString(),
    metrics: {
      totalRequests: metrics.totalRequests,
      errorRate: metrics.errorRate,
      successRate: metrics.successRate,
      avgAudienceSize: metrics.avgAudienceSize,
      lastSyncTime: metrics.lastSyncTime
    }
  };
  
  // Determine overall health status
  if (metrics.errorRate > 0.05) { // > 5% error rate
    health.status = 'degraded';
  }
  
  res.json(health);
});

module.exports = { healthRouter: router };