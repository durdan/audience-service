const fs = require('fs');
const path = require('path');

class DockerSecurityReviewer {
  constructor() {
    this.issues = [];
    this.warnings = [];
  }

  reviewDockerfile(dockerfilePath) {
    const content = fs.readFileSync(dockerfilePath, 'utf8');
    
    // Check for security best practices
    this.checkRootUser(content);
    this.checkMultiStage(content);
    this.checkHealthCheck(content);
    this.checkSecurityUpdates(content);
    this.checkSignalHandling(content);
    
    return this.generateReport();
  }

  reviewDockerCompose(composePath) {
    const content = fs.readFileSync(composePath, 'utf8');
    
    this.checkSecurityOptions(content);
    this.checkCapabilities(content);
    this.checkReadOnlyFilesystem(content);
    this.checkResourceLimits(content);
    
    return this.generateReport();
  }

  checkRootUser(content) {
    if (!content.includes('USER ') || content.includes('USER root')) {
      this.issues.push('Container runs as root user - security risk');
    }
  }

  checkMultiStage(content) {
    const stages = (content.match(/FROM .* AS /g) || []).length;
    if (stages < 2) {
      this.warnings.push('Consider using multi-stage build for smaller image size');
    }
  }

  checkHealthCheck(content) {
    if (!content.includes('HEALTHCHECK')) {
      this.warnings.push('No health check defined');
    }
  }

  checkSecurityUpdates(content) {
    if (!content.includes('apk update') && !content.includes('apt-get update')) {
      this.warnings.push('No security updates applied');
    }
  }

  checkSignalHandling(content) {
    if (!content.includes('dumb-init') && !content.includes('tini')) {
      this.warnings.push('No init system for proper signal handling');
    }
  }

  checkSecurityOptions(content) {
    if (!content.includes('no-new-privileges')) {
      this.issues.push('Missing no-new-privileges security option');
    }
  }

  checkCapabilities(content) {
    if (!content.includes('cap_drop')) {
      this.issues.push('No capabilities dropped - potential security risk');
    }
  }

  checkReadOnlyFilesystem(content) {
    if (!content.includes('read_only: true')) {
      this.warnings.push('Consider using read-only filesystem');
    }
  }

  checkResourceLimits(content) {
    if (!content.includes('resources:') && !content.includes('mem_limit:')) {
      this.warnings.push('No resource limits defined');
    }
  }

  generateReport() {
    return {
      issues: this.issues,
      warnings: this.warnings,
      score: this.calculateScore()
    };
  }

  calculateScore() {
    const totalChecks = 10;
    const issueWeight = 2;
    const warningWeight = 1;
    
    const deductions = (this.issues.length * issueWeight) + (this.warnings.length * warningWeight);
    return Math.max(0, ((totalChecks - deductions) / totalChecks) * 100);
  }
}

// Test the security reviewer
describe('Docker Security Review', () => {
  let reviewer;

  beforeEach(() => {
    reviewer = new DockerSecurityReviewer();
  });

  test('should review Dockerfile security', () => {
    const report = reviewer.reviewDockerfile('./Dockerfile');
    
    expect(report.score).toBeGreaterThan(70);
    expect(report.issues.length).toBeLessThan(3);
    
    console.log('Dockerfile Security Report:');
    console.log(`Score: ${report.score.toFixed(1)}/100`);
    console.log('Issues:', report.issues);
    console.log('Warnings:', report.warnings);
  });

  test('should review docker-compose security', () => {
    const report = reviewer.reviewDockerCompose('./docker-compose.yml');
    
    expect(report.score).toBeGreaterThan(60);
    
    console.log('Docker Compose Security Report:');
    console.log(`Score: ${report.score.toFixed(1)}/100`);
    console.log('Issues:', report.issues);
    console.log('Warnings:', report.warnings);
  });

  test('should validate security configuration', () => {
    const dockerfileContent = fs.readFileSync('./Dockerfile', 'utf8');
    const composeContent = fs.readFileSync('./docker-compose.yml', 'utf8');

    // Critical security checks
    expect(dockerfileContent).toMatch(/USER \w+/); // Non-root user
    expect(dockerfileContent).toMatch(/HEALTHCHECK/); // Health check
    expect(composeContent).toMatch(/no-new-privileges/); // Security options
    expect(composeContent).toMatch(/cap_drop/); // Capability dropping
  });
});

module.exports = DockerSecurityReviewer;