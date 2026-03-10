#!/bin/bash

# Configuration
APP_DIR="/home/ubuntu/homemade-pickles-ecommerce"
USER="ubuntu"
DOMAIN="yourdomain.com" # Replace with actual domain or EC2 Public IP

echo "Starting deployment setup..."

# 1. Update and install dependencies
sudo apt update
sudo apt install -y python3 python3-pip python3-venv nginx

# 2. Setup project virtual environment
cd $APP_DIR
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Configure Gunicorn Systemd Service
sudo bash -c "cat > /etc/systemd/system/homemade.service <<EOF
[Unit]
Description=Gunicorn daemon for HomeMade Pickles Flask App
After=network.target

[Service]
User=$USER
Group=www-data
WorkingDirectory=$APP_DIR
Environment=\"PATH=$APP_DIR/venv/bin\"
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/venv/bin/gunicorn --workers 3 --bind unix:$APP_DIR/homemade.sock -m 007 wsgi:app

[Install]
WantedBy=multi-user.target
EOF"

# Create a wsgi.py if it doesn't exist just to map 'app'
cat > $APP_DIR/wsgi.py <<EOF
from app import app
if __name__ == "__main__":
    app.run()
EOF

# Start and enable standard service
sudo systemctl daemon-reload
sudo systemctl start homemade
sudo systemctl enable homemade

# 4. Configure Nginx
sudo bash -c "cat > /etc/nginx/sites-available/homemade <<EOF
server {
    listen 80;
    server_name $DOMAIN;

    location / {
        include proxy_params;
        proxy_pass http://unix:$APP_DIR/homemade.sock;
    }

    location /static {
        alias $APP_DIR/static;
        expires 30d;
    }
}
EOF"

sudo ln -s /etc/nginx/sites-available/homemade /etc/nginx/sites-enabled
sudo rm /etc/nginx/sites-enabled/default # Remove default nginx config
sudo nginx -t
sudo systemctl restart nginx

# 5. CloudWatch IAM/Log configurations (Optional - depends on standard AWS Linux AMI or Ubuntu via CloudWatch Agent)
# Using AWS CloudWatch Agent (Instructions generally require downloading the agent deb/rpm)
echo "Deployment setup completed."
echo "Ensure your EC2 Security Group allows inbound traffic on port 80 (HTTP) and 443 (HTTPS)."
