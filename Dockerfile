# Hospital System - Secure Dockerfile
# SECURE: All vulnerabilities fixed

# SECURE: Updated to Python 3.11 (fixes CVEs)
FROM python:3.11-slim-bookworm

# SECURE: Update OS packages to fix Debian CVEs
RUN apt-get update && \
    apt-get upgrade -y && \
    apt-get dist-upgrade -y && \
    rm -rf /var/lib/apt/lists/*

# SECURE: Create non-root user BEFORE copying files
RUN groupadd -r appuser && \
    useradd -r -g appuser -u 1000 appuser && \
    mkdir -p /app /app/logs /app/data && \
    chown -R appuser:appuser /app

WORKDIR /app

# Install dependencies as root (before switching user)
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application with correct ownership
COPY --chown=appuser:appuser . .

# CRITICAL: Switch to non-root user
USER appuser

# SECURE: Only expose necessary port
EXPOSE 5001

# SECURE: Add healthcheck
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python3 -c "import requests; requests.get('http://localhost:5001/', timeout=2)" || exit 1

# SECURE: Run with production settings (no debug, no secrets in ENV)
# Secrets will come from Docker secrets or environment files
CMD ["python3", "app.py"]
