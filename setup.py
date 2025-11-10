"""
NaijaTalentHub - Automated Setup Script
This script automates the setup process for NaijaTalentHub
"""

import os
import sys
import subprocess
import secrets
from pathlib import Path

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def run_command(command, description):
    """Run a shell command and handle errors"""
    print(f"➤ {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        print(f"✅ {description} - Success!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - Failed!")
        print(f"Error: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is 3.8+"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
        return True
    else:
        print(f"❌ Python 3.8+ required. Current: {version.major}.{version.minor}")
        return False

def create_virtual_environment():
    """Create Python virtual environment"""
    if os.path.exists("venv"):
        print("⚠️  Virtual environment already exists")
        response = input("Delete and recreate? (y/n): ").lower()
        if response == 'y':
            import shutil
            shutil.rmtree("venv")
        else:
            return True
    
    return run_command(f"{sys.executable} -m venv venv", 
                      "Creating virtual environment")

def install_dependencies():
    """Install required Python packages"""
    pip_path = "venv\\Scripts\\pip" if os.name == 'nt' else "venv/bin/pip"
    
    commands = [
        (f"{pip_path} install --upgrade pip", "Upgrading pip"),
        (f"{pip_path} install -r requirements.txt", "Installing dependencies")
    ]
    
    for cmd, desc in commands:
        if not run_command(cmd, desc):
            return False
    return True

def setup_environment_file():
    """Create .env file from template"""
    if os.path.exists(".env"):
        print("⚠️  .env file already exists")
        response = input("Overwrite with template? (y/n): ").lower()
        if response != 'y':
            print("✅ Keeping existing .env file")
            return True
    
    if not os.path.exists(".env.example"):
        print("❌ .env.example not found!")
        return False
    
    # Copy .env.example to .env
    with open(".env.example", 'r') as source:
        content = source.read()
    
    # Generate secure secret key
    secret_key = secrets.token_hex(32)
    content = content.replace("your-super-secret-key-change-this-in-production", 
                            secret_key)
    
    with open(".env", 'w') as dest:
        dest.write(content)
    
    print("✅ Created .env file with secure secret key")
    return True

def initialize_database():
    """Initialize SQLite database"""
    python_path = "venv\\Scripts\\python" if os.name == 'nt' else "venv/bin/python"
    
    # Create instance directory
    os.makedirs("instance", exist_ok=True)
    
    # Initialize database
    init_script = """
from app import app, db
with app.app_context():
    db.create_all()
    print('Database initialized successfully!')
"""
    
    try:
        result = subprocess.run([python_path, '-c', init_script],
                              capture_output=True, text=True, check=True)
        print("✅ Database initialized successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Database initialization failed: {e.stderr}")
        return False

def create_directories():
    """Create required directories"""
    directories = [
        "instance",
        "Logs",
        "Data",
        "Templates",
        "Generated_Applications"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    return True

def display_next_steps():
    """Display next steps after setup"""
    activate_cmd = "venv\\Scripts\\activate" if os.name == 'nt' else "source venv/bin/activate"
    
    print_header("Setup Complete! 🎉")
    print("Next steps:")
    print(f"\n1. Activate virtual environment:")
    print(f"   {activate_cmd}")
    print(f"\n2. Configure .env file with your settings:")
    print(f"   - Add email credentials (optional)")
    print(f"   - Add OpenAI API key (for AI features)")
    print(f"   - Configure other services as needed")
    print(f"\n3. Run the application:")
    print(f"   python app.py")
    print(f"\n4. Access the application:")
    print(f"   http://localhost:5000")
    print(f"\n5. Create your first account:")
    print(f"   http://localhost:5000/register")
    print(f"\nFor more information, see SETUP.md")
    print("\n" + "="*60 + "\n")

def main():
    """Main setup function"""
    print_header("NaijaTalentHub Setup")
    print("🇳🇬 Empowering Nigerian Youth, One Career at a Time\n")
    
    # Check Python version
    print_header("Step 1: Checking Python Version")
    if not check_python_version():
        sys.exit(1)
    
    # Create virtual environment
    print_header("Step 2: Creating Virtual Environment")
    if not create_virtual_environment():
        sys.exit(1)
    
    # Install dependencies
    print_header("Step 3: Installing Dependencies")
    if not install_dependencies():
        sys.exit(1)
    
    # Create directories
    print_header("Step 4: Creating Directories")
    if not create_directories():
        sys.exit(1)
    
    # Setup environment file
    print_header("Step 5: Setting Up Environment File")
    if not setup_environment_file():
        sys.exit(1)
    
    # Initialize database
    print_header("Step 6: Initializing Database")
    if not initialize_database():
        sys.exit(1)
    
    # Display next steps
    display_next_steps()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        sys.exit(1)
