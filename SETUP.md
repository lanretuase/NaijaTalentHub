# NaijaTalentHub Setup Guide

Complete guide to setting up NaijaTalentHub on your local machine or server.

## 📋 Prerequisites

### Required Software
- **Python 3.8+** - [Download](https://www.python.org/downloads/)
- **pip** (usually comes with Python)
- **Git** - [Download](https://git-scm.com/downloads)
- **Web Browser** (Chrome, Firefox, Edge, or Safari)

### Optional (for Production)
- **PostgreSQL** - For production database
- **Redis** - For caching and session management
- **Nginx** - For reverse proxy
- **Gunicorn** - For production WSGI server

## 🚀 Quick Start (Development)

### 1. Clone the Repository
```bash
git clone https://github.com/lanretuase/NaijaTalentHub.git
cd NaijaTalentHub
```

### 2. Create Virtual Environment
**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Set Up Environment Variables
```bash
# Copy the example environment file
copy .env.example .env  # Windows
cp .env.example .env    # macOS/Linux

# Edit .env with your actual values
notepad .env            # Windows
nano .env               # macOS/Linux
```

**Minimum Required Variables:**
```env
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
DEBUG=True
```

### 5. Initialize Database
```bash
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database initialized successfully!')"
```

### 6. Run the Application
```bash
python app.py
```

**Access the application:**
- Main App: http://localhost:5000
- Nigerian Resume Builder: http://localhost:5000/nigerian_resume
- CV Builder: http://localhost:5000/cv_builder
- Interview Coach: http://localhost:5000/interview_coach

### 7. Create Admin Account (Optional)
```bash
python -c "from app import app, db; from flask_bcrypt import Bcrypt; from app import User; app.app_context().push(); bcrypt = Bcrypt(); admin = User(username='admin', email='admin@naijatalent.com', password=bcrypt.generate_password_hash('admin123').decode('utf-8')); db.session.add(admin); db.session.commit(); print('Admin user created!')"
```

## 📦 Detailed Installation Steps

### Windows Installation

#### 1. Install Python
1. Download Python from [python.org](https://www.python.org/downloads/)
2. Run installer
3. ✅ Check "Add Python to PATH"
4. Click "Install Now"
5. Verify installation:
   ```bash
   python --version
   pip --version
   ```

#### 2. Install Git
1. Download Git from [git-scm.com](https://git-scm.com/downloads)
2. Run installer with default settings
3. Verify installation:
   ```bash
   git --version
   ```

#### 3. Clone and Setup
```bash
# Open Command Prompt or PowerShell
cd Documents
git clone https://github.com/lanretuase/NaijaTalentHub.git
cd NaijaTalentHub

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
copy .env.example .env

# Initialize database
python -c "from app import app, db; app.app_context().push(); db.create_all()"

# Run application
python app.py
```

### macOS Installation

#### 1. Install Homebrew (if not installed)
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

#### 2. Install Python and Git
```bash
brew install python3 git
```

#### 3. Clone and Setup
```bash
cd ~/Documents
git clone https://github.com/lanretuase/NaijaTalentHub.git
cd NaijaTalentHub

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env

# Initialize database
python -c "from app import app, db; app.app_context().push(); db.create_all()"

# Run application
python app.py
```

### Linux (Ubuntu/Debian) Installation

#### 1. Update System and Install Dependencies
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv git -y
```

#### 2. Clone and Setup
```bash
cd ~
git clone https://github.com/lanretuase/NaijaTalentHub.git
cd NaijaTalentHub

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env

# Initialize database
python -c "from app import app, db; app.app_context().push(); db.create_all()"

# Run application
python app.py
```

## 🔧 Configuration

### Environment Variables

Edit `.env` file with your configuration:

#### Essential Configuration
```env
SECRET_KEY=generate-a-secure-random-key-here
DATABASE_URL=sqlite:///instance/naijatalent.db
```

#### Email Configuration (for application emails)
```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USER=your-email@gmail.com
EMAIL_PASSWORD=your-app-specific-password
```

**Gmail Setup:**
1. Enable 2-factor authentication on Gmail
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Use the generated password in `EMAIL_PASSWORD`

#### OpenAI Configuration (for AI features)
```env
OPENAI_API_KEY=your-openai-api-key
```

**Get OpenAI API Key:**
1. Sign up at https://platform.openai.com/
2. Go to API Keys section
3. Create new secret key
4. Copy and paste into `.env`

### Generate Secret Key
```python
# Run this to generate a secure secret key
python -c "import secrets; print(secrets.token_hex(32))"
```

## 🗄️ Database Setup

### SQLite (Development - Default)
No additional setup needed. Database file created automatically at `instance/naijatalent.db`

### PostgreSQL (Production)

#### 1. Install PostgreSQL
**Windows:**
- Download from [postgresql.org](https://www.postgresql.org/download/windows/)
- Run installer and note your password

**macOS:**
```bash
brew install postgresql
brew services start postgresql
```

**Linux:**
```bash
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
```

#### 2. Create Database
```bash
# Connect to PostgreSQL
sudo -u postgres psql  # Linux
psql postgres          # macOS

# Create database and user
CREATE DATABASE naijatalent;
CREATE USER naijatalent_user WITH PASSWORD 'your-password';
GRANT ALL PRIVILEGES ON DATABASE naijatalent TO naijatalent_user;
\q
```

#### 3. Update .env
```env
DATABASE_URL=postgresql://naijatalent_user:your-password@localhost:5432/naijatalent
```

#### 4. Initialize Database
```bash
python -c "from app import app, db; app.app_context().push(); db.create_all()"
```

## 🐳 Docker Setup (Optional)

### Using Docker Compose
```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### Manual Docker Build
```bash
# Build image
docker build -t naijatalent .

# Run container
docker run -d -p 5000:5000 --name naijatalent naijatalent
```

## 🚀 Production Deployment

### Using Gunicorn

#### 1. Install Gunicorn
```bash
pip install gunicorn
```

#### 2. Run with Gunicorn
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Using Nginx (Reverse Proxy)

#### 1. Install Nginx
```bash
# Ubuntu/Debian
sudo apt install nginx

# macOS
brew install nginx
```

#### 2. Configure Nginx
Create `/etc/nginx/sites-available/naijatalent`:
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### 3. Enable and Restart
```bash
sudo ln -s /etc/nginx/sites-available/naijatalent /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Environment Variables for Production
```env
FLASK_ENV=production
DEBUG=False
SECRET_KEY=your-very-secure-secret-key
DATABASE_URL=postgresql://user:pass@localhost/naijatalent
```

## 🧪 Testing Installation

### 1. Check Application Access
```bash
# Development server should be running
curl http://localhost:5000
```

### 2. Test Database Connection
```bash
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database OK!')"
```

### 3. Test Email Configuration (if configured)
```bash
python -c "from email_manager import test_email_config; test_email_config()"
```

## 🔍 Troubleshooting

### Common Issues

#### Port Already in Use
```bash
# Find process using port 5000
# Windows
netstat -ano | findstr :5000

# macOS/Linux
lsof -i :5000

# Kill the process or use different port
python app.py --port 5001
```

#### Module Not Found Error
```bash
# Ensure virtual environment is activated
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

#### Database Error
```bash
# Remove existing database and recreate
rm instance/naijatalent.db  # macOS/Linux
del instance\naijatalent.db # Windows

# Recreate database
python -c "from app import app, db; app.app_context().push(); db.create_all()"
```

#### Permission Denied
```bash
# Linux/macOS - Fix permissions
chmod +x venv/bin/activate
chmod -R 755 instance/
```

### Getting Help
- Check [CONTRIBUTING.md](CONTRIBUTING.md) for community support
- Open an issue on GitHub
- Email: hello@naijatalent.com

## 📚 Next Steps

After successful setup:

1. **Explore Features**
   - Create an account at http://localhost:5000/register
   - Build a Nigerian CV at http://localhost:5000/nigerian_resume
   - Try the Interview Coach at http://localhost:5000/interview_coach

2. **Customize**
   - Add your logo and branding
   - Configure email templates
   - Set up job platforms integration

3. **Deploy**
   - Follow [deployment_guide.md](deployment_guide.md) for production deployment
   - Configure SSL/HTTPS
   - Set up monitoring and backups

4. **Contribute**
   - Read [CONTRIBUTING.md](CONTRIBUTING.md)
   - Report bugs or request features
   - Submit pull requests

---

## 📞 Support

Need help? We're here for you!

- **Documentation**: Check other .md files in the repository
- **GitHub Issues**: Report bugs or request features
- **Email**: hello@naijatalent.com
- **Community**: Join our Discord (coming soon)

---

*"Empowering Nigerian Youth, One Setup at a Time"* 🇳🇬✨
