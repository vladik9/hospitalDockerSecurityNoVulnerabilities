# MediVuln Hospital System - Setup Guide

Complete installation and setup instructions for the MediVuln Hospital System.

---

## Prerequisites

### Required Software

| Software | Version | Purpose |
|----------|---------|---------|
| Docker | 20.10+ | Container runtime |
| Docker Compose | 1.29+ | Multi-container orchestration |
| Web Browser | Latest | Access the application |
| Terminal/CMD | Any | Run commands |

### Optional Tools (for testing)

| Tool | Purpose | Installation |
|------|---------|--------------|
| Burp Suite Community | HTTP proxy, testing | https://portswigger.net/burp/communitydownload |
| curl | API testing | Pre-installed (macOS/Linux), Windows: https://curl.se/download.html |
| sqlmap | SQL injection testing | `git clone https://github.com/sqlmapproject/sqlmap.git` |
| nmap | Port scanning | https://nmap.org/download.html |
| MySQL Client | Direct database access | `brew install mysql-client` (macOS) |
| Wireshark | Traffic analysis | https://www.wireshark.org/download.html |

---

## Installation Methods

### Method 1: Docker (Recommended)

**Advantages:**
- Isolated environment
- Easy setup and teardown
- Simulates production-like deployment
- Tests container vulnerabilities

**Steps:**

1. **Clone or navigate to the project directory**

```bash
cd /path/to/HospitalCyberAtack
```

2. **Build and start containers**

```bash
docker-compose up --build
```

You should see output like:
```
Creating medivuln_db ... done
Creating medivuln_web ... done
Attaching to medivuln_db, medivuln_web
...
medivuln_web | * Running on http://0.0.0.0:5001
```

3. **Access the application**

Open your browser and navigate to:
```
http://localhost:5000
```

4. **Verify the application is running**

You should see the MediVuln Hospital landing page.

**To stop the application:**
```bash
# Press Ctrl+C in the terminal, then:
docker-compose down
```

**To restart with fresh data:**
```bash
docker-compose down -v  # Remove volumes (database)
docker-compose up --build
```

---

### Method 2: Local Python (Development)

**Advantages:**
- Faster iteration during development
- Direct access to code
- No Docker overhead

**Limitations:**
- Cannot test container-specific vulnerabilities
- Requires manual dependency management

**Steps:**

1. **Install Python dependencies**

```bash
pip3 install -r requirements.txt
```

2. **Generate patient data**

```bash
python3 data/generate_patients.py
```

3. **Initialize the database**

```bash
python3 data/init_db.py
```

You should see:
```
✓ Created user: admin / admin (role: admin)
✓ Created user: doctor / doctor123 (role: doctor)
✓ Created user: nurse / nurse123 (role: nurse)
✓ Loaded 25 patient records
```

4. **Run the application**

```bash
python3 app.py
```

5. **Access the application**

```
http://localhost:5001
```

**Note:** Local method uses SQLite instead of MySQL.

---

## Verification

### 1. Application Health Check

**Test the homepage:**
```bash
curl http://localhost:5000/
```

Should return HTML containing "MediVuln Hospital".

**Test the API:**
```bash
curl http://localhost:5000/api/patients | head -20
```

Should return JSON with patient data (demonstrates API vulnerability).

---

### 2. Docker Containers

**Check running containers:**
```bash
docker ps
```

Should show:
```
CONTAINER ID   IMAGE                  STATUS         PORTS                    NAMES
abc123...      hospitalcyberattack_web   Up X minutes   0.0.0.0:5000->5001/tcp   medivuln_web
def456...      mysql:5.7                 Up X minutes   0.0.0.0:3306->3306/tcp   medivuln_db
```

**View logs:**
```bash
# All containers
docker-compose logs

# Specific container
docker logs medivuln_web
docker logs medivuln_db
```

---

### 3. Database Connectivity

**Connect to MySQL (vulnerability test):**
```bash
mysql -h localhost -P 3306 -u hospital_admin -pHospital123!
```

Once connected:
```sql
SHOW DATABASES;
USE hospital_db;
SHOW TABLES;
SELECT COUNT(*) FROM patients;  -- Should show 25
SELECT * FROM users;            -- Shows plaintext passwords!
exit
```

---

### 4. Test Login

**Via Browser:**
1. Go to http://localhost:5000/login
2. Enter: `admin` / `admin`
3. Should successfully login

**Via curl:**
```bash
curl -X POST http://localhost:5000/login \\
  -d "username=admin&password=admin" \\
  -v
```

Look for `302 FOUND` response and `Set-Cookie` header.

---

## Configuration

### Environment Variables

The application uses environment variables defined in:
- `docker-compose.yml` (for Docker)
- `.env.example` (template)
- `app/config.py` (defaults)

**Key variables:**

| Variable | Default | Purpose |
|----------|---------|---------|
| FLASK_ENV | development | Flask environment |
| FLASK_DEBUG | 1 | Enable debug mode (VULNERABILITY) |
| SECRET_KEY | super_secret_key_123 | Session encryption (WEAK!) |
| DB_HOST | db | Database hostname |
| DB_PASSWORD | Hospital123! | Database password (EXPOSED!) |

**Note:** All default values are intentionally weak/exposed for educational purposes.

---

### Changing Port Mappings

**To use a different host port:**

Edit `docker-compose.yml`:
```yaml
ports:
  - "8080:5001"  # Change 5000 to 8080
```

Then access via `http://localhost:8080`

---

### Database Persistence

**Docker volumes:**
- Database data is persisted in Docker volume `db_data`
- To reset database: `docker-compose down -v`

**SQLite (local):**
- Database file: `hospital.db` in project root
- To reset: `rm hospital.db && python3 data/init_db.py`

---

## Troubleshooting

### Issue: Port Already in Use

**Error:**
```
Error starting userland proxy: listen tcp4 0.0.0.0:5000: bind: address already in use
```

**Solutions:**

1. **Find and kill the process:**
```bash
# macOS/Linux
lsof -ti:5000 | xargs kill -9

# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

2. **Use a different port** (edit docker-compose.yml)

---

### Issue: Database Connection Failed

**Error:**
```
Can't connect to MySQL server on 'db'
```

**Solutions:**

1. **Wait for MySQL to start:**
   - MySQL takes 20-30 seconds to initialize
   - Check logs: `docker logs medivuln_db`
   - Look for: "ready for connections"

2. **Restart containers:**
```bash
docker-compose down
docker-compose up
```

3. **Check network:**
```bash
docker network inspect hospitalcyberattack_hospital_net
```

---

### Issue: Cannot Access from Browser

**Symptoms:**
- "This site can't be reached"
- Connection timeout

**Solutions:**

1. **Verify containers are running:**
```bash
docker ps
```

2. **Check port mapping:**
```bash
docker port medivuln_web
```

3. **Try different URL:**
   - `http://localhost:5000`
   - `http://127.0.0.1:5000`
   - `http://0.0.0.0:5000`

4. **Check firewall settings**

---

### Issue: Import Errors (Local Python)

**Error:**
```
ModuleNotFoundError: No module named 'flask'
```

**Solution:**

1. **Verify Python version:**
```bash
python3 --version  # Should be 3.8+
```

2. **Reinstall dependencies:**
```bash
pip3 install -r requirements.txt --force-reinstall
```

3. **Check installation location:**
```bash
pip3 show Flask
```

---

### Issue: Permission Denied (Docker)

**Error:**
```
permission denied while trying to connect to the Docker daemon socket
```

**Solution:**

```bash
# Add user to docker group (Linux)
sudo usermod -aG docker $USER

# Restart terminal/computer
```

---

## Advanced Configuration

### Custom Patient Data

**Generate more patients:**

Edit `data/generate_patients.py`:
```python
# Change from 25 to desired number
for i in range(1, 101):  # 100 patients
```

Then regenerate:
```bash
python3 data/generate_patients.py
python3 data/init_db.py
```

---

### Adding New Users

**Via Python:**
```bash
docker exec -it medivuln_web python3
```

```python
from app import create_app
from app.models import db, User

app = create_app()
with app.app_context():
    user = User(username='test', password='test123', role='nurse')
    db.session.add(user)
    db.session.commit()
```

**Via MySQL:**
```sql
INSERT INTO users (username, password, role)
VALUES ('test', 'test123', 'nurse');
```

---

## Security Testing Setup

### Burp Suite Configuration

1. **Install Burp Suite Community**
2. **Configure browser proxy:**
   - Proxy: `127.0.0.1:8080`
3. **Add localhost to scope:**
   - Target → Scope → Add: `http://localhost:5000`
4. **Intercept requests:**
   - Proxy → Intercept → Turn on

### Browser DevTools

**Useful tabs:**
- **Network** - View all HTTP requests
- **Application** - Inspect cookies, local storage
- **Console** - Test JavaScript, view XSS output

**Tips:**
- Enable "Preserve log" to keep history
- Use "Disable cache" for testing
- Right-click requests → "Copy as curl"

---

## Cleanup

### Remove All Docker Resources

```bash
# Stop and remove containers, networks, volumes
docker-compose down -v

# Remove images
docker rmi hospitalcyberattack_web mysql:5.7

# Remove all unused Docker resources
docker system prune -a --volumes
```

### Remove Local Files

```bash
# Remove database
rm hospital.db

# Remove Python cache
find . -type d -name "__pycache__" -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
```

---

## Next Steps

After successful setup:

1. **Verify all 12 vulnerabilities** using the Quick Start guide
2. **Practice with testing tools** (Burp Suite, sqlmap)
3. **Document findings** using the template
4. **Learn remediation** by reviewing secure code examples
5. **Expand the application** with additional vulnerabilities (optional)

---

## Support

If you encounter issues not covered here:

1. Check Docker/Python versions match prerequisites
2. Review error logs carefully
3. Search for similar issues online
4. Open an issue on GitHub with:
   - Error message
   - Steps to reproduce
   - System information (`docker version`, `python3 --version`)

---

**Setup complete! Ready to start security testing. 🔐**
