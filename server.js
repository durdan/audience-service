const express = require('express');
const { healthRouter } = require('./routes/health');
const { metricsMiddleware } = require('./middleware/metrics');
const { alertingService } = require('./services/alerting');
const { metricsService } = require('./services/metrics');

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(express.json());
app.use(metricsMiddleware);

// Routes
app.use('/health', healthRouter);

// Example API routes (for demonstration)
app.post('/api/sync', (req, res) => {
  // Simulate sync operation
  const success = Math.random() > 0.1; // 90% success rate for demo
  const audienceSize = Math.floor(Math.random() * 10000);
  
  if (success) {
    metricsService.recordSyncSuccess(audienceSize);
    res.json({ status: 'success', audienceSize });
  } else {
    metricsService.recordSyncFailure();
    res.status(500).json({ error: 'Sync failed' });
  }
});

// Start server
const server = app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
  
  // Start alerting service
  alertingService.start();
});

// Graceful shutdown
process.on('SIGTERM', () => {
  console.log('Shutting down gracefully...');
  alertingService.stop();
  server.close();
});

module.exports = app;