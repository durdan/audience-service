const { metricsService } = require('./metrics');

class AlertingService {
  constructor() {
    this.config = {
      syncSuccessThreshold: parseFloat(process.env.SYNC_SUCCESS_THRESHOLD) || 0.95,
      apiQuotaThreshold: parseFloat(process.env.API_QUOTA_THRESHOLD) || 0.90,
      checkInterval: parseInt(process.env.ALERT_CHECK_INTERVAL) || 5 * 60 * 1000, // 5 minutes
      webhookUrl: process.env.ALERT_WEBHOOK_URL
    };
    
    this.alertHistory = new Map();
    this.intervalId = null;
  }
  
  start() {
    console.log('Starting alerting service...');
    this.intervalId = setInterval(() => {
      this.checkAlerts();
    }, this.config.checkInterval);
  }
  
  stop() {
    if (this.intervalId) {
      clearInterval(this.intervalId);
      this.intervalId = null;
    }
    console.log('Alerting service stopped');
  }
  
  checkAlerts() {
    const metrics = metricsService.getHealthMetrics();
    
    // Check sync success rate
    if (metrics.syncSuccessRate < this.config.syncSuccessThreshold) {
      this.triggerAlert('SYNC_SUCCESS_LOW', {
        current: metrics.syncSuccessRate,
        threshold: this.config.syncSuccessThreshold,
        message: `Sync success rate (${(metrics.syncSuccessRate * 100).toFixed(1)}%) is below threshold (${(this.config.syncSuccessThreshold * 100)}%)`
      });
    }
    
    // Check API quota usage
    if (metrics.apiQuotaPercentage > this.config.apiQuotaThreshold) {
      this.triggerAlert('API_QUOTA_HIGH', {
        current: metrics.apiQuotaPercentage,
        threshold: this.config.apiQuotaThreshold,
        usage: metrics.apiQuotaUsage,
        message: `API quota usage (${(metrics.apiQuotaPercentage * 100).toFixed(1)}%) exceeds threshold (${(this.config.apiQuotaThreshold * 100)}%)`
      });
    }
  }
  
  triggerAlert(alertType, details) {
    const alertKey = `${alertType}_${Date.now()}`;
    const lastAlert = this.alertHistory.get(alertType);
    const now = Date.now();
    
    // Prevent spam - only alert once per hour for same issue
    if (lastAlert && now - lastAlert < 60 * 60 * 1000) {
      return;
    }
    
    this.alertHistory.set(alertType, now);
    
    const alert = {
      type: alertType,
      timestamp: new Date().toISOString(),
      severity: this.getAlertSeverity(alertType),
      details
    };
    
    console.error('🚨 ALERT:', JSON.stringify(alert, null, 2));
    
    // Send to external alerting system
    this.sendAlert(alert);
  }
  
  getAlertSeverity(alertType) {
    const severityMap = {
      'SYNC_SUCCESS_LOW': 'HIGH',
      'API_QUOTA_HIGH': 'MEDIUM'
    };
    return severityMap[alertType] || 'LOW';
  }
  
  async sendAlert(alert) {
    if (!this.config.webhookUrl) {
      return; // No webhook configured
    }
    
    try {
      const response = await fetch(this.config.webhookUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(alert)
      });
      
      if (!response.ok) {
        console.error('Failed to send alert:', response.statusText);
      }
    } catch (error) {
      console.error('Error sending alert:', error.message);
    }
  }
}

const alertingService = new AlertingService();
module.exports = { alertingService };