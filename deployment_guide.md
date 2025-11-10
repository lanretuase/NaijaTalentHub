# NaijaCareerHub Deployment Guide

## 🚀 **Production Deployment Strategy**

### **Phase 1: Local Development Setup**

#### **1. Environment Setup**
```bash
# Clone the repository
git clone https://github.com/your-org/naijacareer-hub.git
cd naijacareer-hub

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### **2. Database Setup**
```bash
# Initialize database
python -c "from app import app, db; app.app_context().push(); db.create_all()"

# Create admin user
python -c "
from app import app, db, User
from werkzeug.security import generate_password_hash
app.app_context().push()
admin = User(
    email='admin@naijacareer.com',
    password_hash=generate_password_hash('admin123'),
    first_name='Admin',
    last_name='User',
    is_premium=True
)
db.session.add(admin)
db.session.commit()
"
```

#### **3. Environment Variables**
Create `.env` file:
```env
# Flask Configuration
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///naijacareer.db

# Email Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USER=your-email@gmail.com
EMAIL_PASSWORD=your-app-password

# Nigerian Job Platforms API Keys
JOBBERMAN_API_KEY=your-jobberman-key
MYJOBMAG_API_KEY=your-myjobmag-key

# External Services
REDIS_URL=redis://localhost:6379
```

#### **4. Run Development Server**
```bash
python app.py
```
Access at: http://localhost:5000

### **Phase 2: Cloud Deployment (AWS/Heroku/DigitalOcean)**

#### **Option A: Heroku Deployment**

1. **Heroku Setup**
```bash
# Install Heroku CLI
# Create Heroku app
heroku create naijacareer-hub

# Set environment variables
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=your-production-secret-key
heroku config:set DATABASE_URL=postgresql://...

# Add PostgreSQL addon
heroku addons:create heroku-postgresql:hobby-dev

# Add Redis addon
heroku addons:create heroku-redis:hobby-dev
```

2. **Procfile**
```
web: gunicorn app:app
worker: python worker.py
```

3. **Deploy**
```bash
git add .
git commit -m "Deploy NaijaCareerHub"
git push heroku main
```

#### **Option B: AWS Deployment**

1. **EC2 Instance Setup**
```bash
# Launch Ubuntu 20.04 LTS instance
# SSH into instance
ssh -i your-key.pem ubuntu@your-ec2-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3 python3-pip python3-venv nginx postgresql redis-server -y
```

2. **Application Setup**
```bash
# Clone repository
git clone https://github.com/your-org/naijacareer-hub.git
cd naijacareer-hub

# Setup virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Setup PostgreSQL
sudo -u postgres createdb naijacareer
sudo -u postgres createuser naijacareer_user
sudo -u postgres psql -c "ALTER USER naijacareer_user WITH PASSWORD 'secure_password';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE naijacareer TO naijacareer_user;"
```

3. **Nginx Configuration**
```nginx
# /etc/nginx/sites-available/naijacareer
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /static {
        alias /home/ubuntu/naijacareer-hub/static;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

4. **Systemd Service**
```ini
# /etc/systemd/system/naijacareer.service
[Unit]
Description=NaijaCareerHub Flask App
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/naijacareer-hub
Environment=PATH=/home/ubuntu/naijacareer-hub/venv/bin
ExecStart=/home/ubuntu/naijacareer-hub/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:5000 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

5. **SSL Certificate (Let's Encrypt)**
```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

### **Phase 3: Mobile App Deployment**

#### **React Native App Store Deployment**

1. **iOS Deployment**
```bash
# Install dependencies
cd mobile-app
npm install

# iOS build
npx react-native run-ios --configuration Release

# Archive for App Store
# Open Xcode -> Product -> Archive
# Upload to App Store Connect
```

2. **Android Deployment**
```bash
# Generate signed APK
cd android
./gradlew assembleRelease

# Upload to Google Play Console
```

### **Phase 4: Monitoring and Analytics**

#### **Application Monitoring**
```python
# Add to app.py
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    file_handler = RotatingFileHandler('logs/naijacareer.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
```

#### **Performance Monitoring**
- **Sentry**: Error tracking and performance monitoring
- **New Relic**: Application performance monitoring
- **Google Analytics**: User behavior tracking

### **Phase 5: Scaling Strategy**

#### **Database Scaling**
1. **Read Replicas**: For read-heavy workloads
2. **Connection Pooling**: Using PgBouncer
3. **Caching**: Redis for session storage and job caching

#### **Application Scaling**
1. **Load Balancer**: AWS ALB or Nginx
2. **Auto Scaling**: Based on CPU/memory usage
3. **CDN**: CloudFlare for static assets

#### **Microservices Architecture** (Future)
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Frontend  │    │   Mobile App    │    │   Admin Panel   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   API Gateway   │
                    └─────────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         │                       │                       │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  User Service   │    │   Job Service   │    │ Matching Service│
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   Database      │
                    └─────────────────┘
```

### **Phase 6: Security Implementation**

#### **Security Checklist**
- [ ] HTTPS enforcement
- [ ] SQL injection prevention
- [ ] XSS protection
- [ ] CSRF tokens
- [ ] Rate limiting
- [ ] Input validation
- [ ] Secure headers
- [ ] Regular security audits

#### **Data Protection**
```python
# Add to app.py
from flask_talisman import Talisman

# Security headers
Talisman(app, force_https=True)

# Rate limiting
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)
```

### **Phase 7: Backup and Recovery**

#### **Database Backup**
```bash
# Daily backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump naijacareer > /backups/naijacareer_$DATE.sql
aws s3 cp /backups/naijacareer_$DATE.sql s3://naijacareer-backups/
```

#### **Application Backup**
- Code repository: GitHub/GitLab
- User uploads: AWS S3
- Configuration: Environment variables backup

### **Phase 8: Launch Strategy**

#### **Soft Launch (Beta)**
1. **Limited User Base**: 100 beta users
2. **Feature Testing**: Core functionality validation
3. **Performance Testing**: Load testing with realistic data
4. **Feedback Collection**: User experience improvements

#### **Public Launch**
1. **Marketing Campaign**: Social media, tech blogs, universities
2. **Partnership**: Nigerian universities, tech hubs, companies
3. **Press Release**: Tech publications, newspapers
4. **Influencer Outreach**: Nigerian tech influencers

#### **Growth Strategy**
1. **University Partnerships**: Campus recruitment events
2. **Corporate Partnerships**: HR departments, recruitment agencies
3. **Government Collaboration**: Youth employment programs
4. **Content Marketing**: Career advice, industry insights

### **Success Metrics**
- **User Acquisition**: 10K users in first 3 months
- **Job Applications**: 1K applications per month
- **Successful Placements**: 100 jobs per month
- **Platform Revenue**: ₦1M monthly by month 6
- **User Retention**: 70% monthly retention rate

This deployment strategy ensures a robust, scalable, and secure platform that can serve Nigerian youth effectively while maintaining high performance and reliability.
