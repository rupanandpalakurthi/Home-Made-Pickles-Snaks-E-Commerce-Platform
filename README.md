# HomeMade Pickles & Snacks - E-Commerce Platform

A production-ready full-stack cloud application built to showcase and sell traditional homemade pickles and snacks. 

## Tech Stack
- **Frontend**: HTML5, CSS3 (Vanilla Premium UI), JavaScript (Vanilla)
- **Backend**: Python 3, Flask, Gunicorn
- **Database**: Amazon DynamoDB (`boto3`)
- **Infrastructure**: AWS EC2, AWS IAM, AWS SNS (mocked structure)
- **Server**: Nginx & Gunicorn

## Project Structure
```text
homemade-pickles-ecommerce/
├── app.py              # Main Flask application entrypoint
├── config.py           # AWS & Environment Config
├── database.py         # DynamoDB connection and table initialization
├── seed_data.py        # Utility to seed DynamoDB with mock products
├── requirements.txt    # Python dependencies
├── .env                # Environment variables setup
├── deploy_scripts/     # EC2 bash scripts
│   └── setup_ec2.sh   
├── routes/             # Backend Flask Blueprint Logic
│   ├── auth.py
│   ├── products.py
│   ├── orders.py
│   ├── admin.py
│   └── subscriptions.py
├── static/             # Frontend Assets
│   ├── css/style.css
│   └── js/app.js
└── templates/          # Jinja HTML Templates
    ├── base.html
    ├── index.html
    ├── shop.html
    ├── product.html
    ├── dashboard.html
    └── admin.html
```

## Running Locally

### 1. Prerequisites
- Python 3.9+
- AWS CLI configured or `dynamodb-local` running on port 8000.

### 2. Setup Database
If running locally, you must provide AWS credentials or configure a local DynamoDB instance. 
1. Copy `.env` file credentials.
2. Run database initialization and seeder to create tables and mock products:
```bash
python seed_data.py
```

### 3. Run Flask App
1. Install dependencies:
```bash
python -m venv venv
source venv/bin/activate # Windows: venv\Scripts\activate
pip install -r requirements.txt
```
2. Start the development server:
```bash
python app.py
```
3. Visit `http://localhost:5000`.

## AWS Deployment Guide (EC2)

1. Provision an **Ubuntu 22.04 LTS** instance on AWS EC2.
2. Assign an **IAM Role** to the EC2 instance featuring `AmazonDynamoDBFullAccess` and `AmazonSNSFullAccess`.
3. SSH into the instance and clone your project into `/home/ubuntu/homemade-pickles-ecommerce`.
4. Run the setup script to configure Nginx, Python, and the Gunicorn systemd service:
```bash
cd deploy_scripts
chmod +x setup_ec2.sh
./setup_ec2.sh
```

## Features Implemented
- **Premium UI**: Crafted bespoke aesthetic with earthy color tokens, micro-animations, and fully responsive layouts. 
- **User Authentication**: Secure robust registration and login powered by session cookies and `bcrypt`.
- **Product Store**: Filtering via categories, inventory checking.
- **Recommendations**: Simulated ML engine to surface "Favorites" dynamically.
- **Shopping Cart & Checkout**: Real-time stock decrements upon simulated order placements. 
- **Subscription Engine**: Allow users to opt-in to Monthly/Weekly traditional plan deliveries.
- **Admin Panel**: Visualized DynamoDB statistical queries for total orders, users, low stock items, and dynamic stock incrementing capabilities. 
