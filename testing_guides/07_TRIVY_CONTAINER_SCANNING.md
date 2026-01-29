# Trivy Container Security Scanning Guide

**Trivy** is a comprehensive vulnerability scanner for containers. It will detect:
- ✅ CVEs in the base image (Python 3.8)
- ✅ Vulnerable dependencies
- ✅ Misconfigurations
- ✅ Exposed secrets
- ✅ OS package vulnerabilities

---

## 🚀 Installation

### macOS
```bash
brew install aquasecurity/trivy/trivy
```

### Linux
```bash
# Debian/Ubuntu
sudo apt-get install wget apt-transport-https gnupg lsb-release
wget -qO - https://aquasecurity.github.io/trivy-repo/deb/public.key | sudo apt-key add -
echo "deb https://aquasecurity.github.io/trivy-repo/deb $(lsb_release -sc) main" | sudo tee -a /etc/apt/sources.list.d/trivy.list
sudo apt-get update
sudo apt-get install trivy

# RHEL/CentOS
sudo rpm -ivh https://github.com/aquasecurity/trivy/releases/download/v0.48.0/trivy_0.48.0_Linux-64bit.rpm
```

### Docker (no installation needed)
```bash
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
  aquasec/trivy:latest image your-image-name
```

### Verify Installation
```bash
trivy version
```

---

## 🎯 Scanning the MediVuln Container

### 1. Build the Container First

```bash
cd /Users/dexy/Projects/HospitalCyberAtack
docker-compose build
```

### 2. Basic Image Scan

```bash
# Scan the web application image
trivy image hospitalcyberattack_web

# This will show ALL vulnerabilities including:
# - CVEs in Python 3.8-slim base image
# - Vulnerable Python packages
# - OS package vulnerabilities
```

**Expected Output:**
```
hospitalcyberattack_web (debian 10.13)
==================================

Total: 150+ vulnerabilities (50+ CRITICAL, 70+ HIGH, 30+ MEDIUM)

┌─────────────────┬────────────────┬──────────┬───────────────────┬───────────────┬─────────────────────────────┐
│    Library      │ Vulnerability  │ Severity │ Installed Version │ Fixed Version │           Title             │
├─────────────────┼────────────────┼──────────┼───────────────────┼───────────────┼─────────────────────────────┤
│ openssl         │ CVE-2022-XXXX  │ CRITICAL │ 1.1.1n           │ 1.1.1q        │ OpenSSL remote code exec... │
│ python3.8       │ CVE-2023-XXXX  │ HIGH     │ 3.8.12           │ 3.8.16        │ Python buffer overflow...   │
└─────────────────┴────────────────┴──────────┴───────────────────┴───────────────┴─────────────────────────────┘
```

### 3. Filter by Severity

```bash
# Show only CRITICAL vulnerabilities
trivy image --severity CRITICAL hospitalcyberattack_web

# Show CRITICAL and HIGH
trivy image --severity CRITICAL,HIGH hospitalcyberattack_web

# Ignore unfixed vulnerabilities (focus on what you CAN patch)
trivy image --ignore-unfixed hospitalcyberattack_web
```

### 4. Generate Detailed Reports

**HTML Report (Best for Sharing):**
```bash
trivy image --format template --template "@contrib/html.tpl" \
  -o trivy_report.html \
  hospitalcyberattack_web

# Open the report
open trivy_report.html  # macOS
xdg-open trivy_report.html  # Linux
```

**JSON Report (For Automation):**
```bash
trivy image --format json \
  -o trivy_report.json \
  hospitalcyberattack_web

# Pretty print
cat trivy_report.json | jq '.' > trivy_report_pretty.json
```

**Table Format (Markdown):**
```bash
trivy image --format table \
  -o trivy_report.txt \
  hospitalcyberattack_web
```

### 5. Scan for Secrets

```bash
# Scan for hardcoded secrets in the image
trivy image --scanners secret hospitalcyberattack_web

# This will find:
# - Hardcoded passwords in ENV variables
# - API keys
# - Private keys
# - Database credentials
```

**Expected findings:**
```
SECRET SCANNING RESULTS
======================

Dockerfile (secrets: 2)
┌──────────┬─────────────────────┬──────────┬─────────────────┐
│ Category │       Secret        │ Severity │    Location     │
├──────────┼─────────────────────┼──────────┼─────────────────┤
│ Password │ DB_PASSWORD         │ HIGH     │ Line 8          │
│ Secret   │ SECRET_KEY          │ MEDIUM   │ Line 9          │
└──────────┴─────────────────────┴──────────┴─────────────────┘
```

### 6. Scan for Misconfigurations

```bash
# Scan Dockerfile for misconfigurations
trivy config Dockerfile

# Scan docker-compose.yml
trivy config docker-compose.yml
```

**Expected findings:**
```
MISCONFIGURATION SCANNING RESULTS
==================================

Dockerfile (misconfigurations: 5)
┌──────────┬────────────────────────────┬──────────┬──────────────────────┐
│   Type   │          Issue             │ Severity │     Remediation      │
├──────────┼────────────────────────────┼──────────┼──────────────────────┤
│ Docker   │ Running as root            │ HIGH     │ Add USER directive   │
│ Docker   │ Secrets in ARG/ENV         │ HIGH     │ Use Docker secrets   │
│ Docker   │ No HEALTHCHECK             │ LOW      │ Add HEALTHCHECK      │
└──────────┴────────────────────────────┴──────────┴──────────────────────┘
```

---

## 📊 Complete Vulnerability Assessment

### Comprehensive Scan Command

```bash
#!/bin/bash
# comprehensive_trivy_scan.sh

echo "🔍 Starting Comprehensive Container Security Scan"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
REPORT_DIR="trivy_reports_${TIMESTAMP}"
mkdir -p "$REPORT_DIR"

echo "1️⃣ Scanning Docker Image for CVEs..."
trivy image --severity CRITICAL,HIGH,MEDIUM \
  --format json \
  -o "${REPORT_DIR}/image_vulnerabilities.json" \
  hospitalcyberattack_web

echo "2️⃣ Scanning for Secrets..."
trivy image --scanners secret \
  --format table \
  -o "${REPORT_DIR}/secrets_found.txt" \
  hospitalcyberattack_web

echo "3️⃣ Scanning Dockerfile Configuration..."
trivy config Dockerfile \
  --format json \
  -o "${REPORT_DIR}/dockerfile_misconfig.json"

echo "4️⃣ Scanning docker-compose.yml..."
trivy config docker-compose.yml \
  --format json \
  -o "${REPORT_DIR}/compose_misconfig.json"

echo "5️⃣ Generating HTML Report..."
trivy image --format template --template "@contrib/html.tpl" \
  -o "${REPORT_DIR}/full_report.html" \
  hospitalcyberattack_web

echo "✅ Scan Complete!"
echo "📁 Reports saved to: ${REPORT_DIR}/"
echo "🌐 Open HTML report: open ${REPORT_DIR}/full_report.html"
```

**Make executable and run:**
```bash
chmod +x comprehensive_trivy_scan.sh
./comprehensive_trivy_scan.sh
```

---

## 🎯 What Trivy Will Find in MediVuln

### Expected Vulnerabilities

**1. Base Image (Python 3.8-slim)**
- 50+ CRITICAL CVEs
- 100+ HIGH CVEs
- Outdated OpenSSL versions
- Vulnerable system libraries
- Unpatched kernel issues

**2. Python Packages**
- Old Flask version vulnerabilities
- SQLAlchemy security issues
- Werkzeug vulnerabilities

**3. Secrets**
- `DB_PASSWORD=Hospital123!` in Dockerfile
- `SECRET_KEY=super_secret_key_123` in ENV
- Hardcoded credentials in code

**4. Misconfigurations**
- Running as root (no USER directive)
- No HEALTHCHECK
- Privileged mode in docker-compose
- Exposed ports
- Missing resource limits

---

## 📈 Interpreting Results

### Severity Levels

| Severity | CVSS Score | Action |
|----------|------------|--------|
| CRITICAL | 9.0-10.0 | Immediate fix required |
| HIGH | 7.0-8.9 | Fix urgently |
| MEDIUM | 4.0-6.9 | Schedule fix |
| LOW | 0.1-3.9 | Monitor |

### Sample Finding

```json
{
  "VulnerabilityID": "CVE-2023-12345",
  "PkgName": "openssl",
  "InstalledVersion": "1.1.1n",
  "FixedVersion": "1.1.1q",
  "Severity": "CRITICAL",
  "Description": "OpenSSL remote code execution vulnerability",
  "References": [
    "https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2023-12345"
  ]
}
```

---

## 🔄 Continuous Scanning

### Scan Before Every Test

Add to your workflow:

```bash
# In your testing script
echo "Running Trivy scan before testing..."
trivy image --severity CRITICAL,HIGH hospitalcyberattack_web

# Continue with penetration testing...
```

### Automated CI/CD Integration

```yaml
# .github/workflows/security-scan.yml
name: Container Security Scan

on: [push, pull_request]

jobs:
  trivy-scan:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@v3

      - name: Build image
        run: docker-compose build

      - name: Run Trivy vulnerability scanner
        uses: aquasecurity/trivy-action@master
        with:
          image-ref: 'hospitalcyberattack_web'
          format: 'sarif'
          output: 'trivy-results.sarif'

      - name: Upload results
        uses: github/codeql-action/upload-sarif@v2
        with:
          sarif_file: 'trivy-results.sarif'
```

---

## 📝 Documentation Template

After running Trivy scan:

```markdown
# Trivy Container Scan Results

## Scan Information
- **Date:** 2025-12-03
- **Image:** hospitalcyberattack_web
- **Trivy Version:** 0.48.0
- **Scan Type:** Full (CVEs + Secrets + Misconfigurations)

## Summary
- Total Vulnerabilities: 150+
- CRITICAL: 52
- HIGH: 78
- MEDIUM: 25
- LOW: 10

## Top 5 Critical Issues

### 1. OpenSSL CVE-2023-XXXX
- **Severity:** CRITICAL (CVSS 9.8)
- **Package:** openssl 1.1.1n
- **Fixed Version:** 1.1.1q
- **Impact:** Remote code execution
- **Recommendation:** Update base image to use Python 3.11+

### 2. Python CVE-2023-YYYY
- **Severity:** CRITICAL (CVSS 9.1)
- **Package:** python3.8
- **Impact:** Buffer overflow
- **Recommendation:** Upgrade to Python 3.10+

## Secrets Found
- DB_PASSWORD in Dockerfile (Line 8)
- SECRET_KEY in ENV (Line 27)

## Misconfigurations
- Running as root user
- Privileged container mode
- No resource limits
- Missing HEALTHCHECK

## Files Generated
- `trivy_reports_20251203/full_report.html`
- `trivy_reports_20251203/image_vulnerabilities.json`
- `trivy_reports_20251203/secrets_found.txt`
```

---

## 🎓 Learning Exercise

**Challenge:** Use Trivy to answer these questions about MediVuln:

1. How many CRITICAL vulnerabilities exist in the base image?
2. What is the oldest vulnerability (by CVE year)?
3. Which package has the most vulnerabilities?
4. How many secrets did Trivy find?
5. What misconfigurations are present in the Dockerfile?

**Commands:**
```bash
# Question 1
trivy image --severity CRITICAL hospitalcyberattack_web | grep -c CVE

# Question 2
trivy image --format json hospitalcyberattack_web | jq '.Results[].Vulnerabilities[] | select(.VulnerabilityID) | .VulnerabilityID' | sort

# Question 5
trivy config Dockerfile
```

---

## 🚀 Next Steps

1. **Run your first Trivy scan**
   ```bash
   trivy image hospitalcyberattack_web
   ```

2. **Generate HTML report for documentation**
   ```bash
   trivy image --format template --template "@contrib/html.tpl" \
     -o trivy_report.html hospitalcyberattack_web
   ```

3. **Compare with Docker Scout**
   ```bash
   docker scout cves hospitalcyberattack_web
   ```

4. **Document findings** using the template above

5. **Include in final report** alongside Burp Suite and manual testing results

---

**Trivy is now part of your security testing toolkit! 🛡️**

It provides:
- ✅ Automated CVE detection
- ✅ Professional reports
- ✅ Secret scanning
- ✅ Configuration analysis
- ✅ Continuous monitoring capability

Combined with Burp Suite (for application testing) and asciinema (for recording), you have a **complete security testing suite**! 🎯
