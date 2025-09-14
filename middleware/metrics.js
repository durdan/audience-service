const { metricsService } = require('../services/metrics');

const metricsMiddleware = (req, res, next) => {
  const startTime = Date.now();
  
  // Override res.json to capture response status
  const originalJson = res.json;
  res.json = function(data) {
    const duration = Date.now() - startTime;
    const isError = res.statusCode >= 400;
    
    metricsService.recordRequest({
      method: req.method,
      path: req.path,
      statusCode: res.statusCode,
      duration,
      isError
    });
    
    return originalJson.call(this, data);
  };
  
  next();
};

module.exports = { metricsMiddleware };