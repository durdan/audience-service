const request = require('supertest');
const app = require('../server');

describe('Health Endpoint', () => {
  test('GET /health returns health status', async () => {
    const response = await request(app)
      .get('/health')
      .expect(200);
    
    expect(response.body).toHaveProperty('status');
    expect(response.body).toHaveProperty('uptime');
    expect(response.body).toHaveProperty('timestamp');
    expect(response.body).toHaveProperty('metrics');
    expect(response.body.metrics).toHaveProperty('totalRequests');
    expect(response.body.metrics).toHaveProperty('errorRate');
    expect(response.body.metrics).toHaveProperty('successRate');
  });
  
  test('Health status reflects system state', async () => {
    const response = await request(app)
      .get('/health')
      .expect(200);
    
    expect(['healthy', 'degraded']).toContain(response.body.status);
    expect(typeof response.body.uptime).toBe('number');
    expect(response.body.uptime).toBeGreaterThanOrEqual(0);
  });
});