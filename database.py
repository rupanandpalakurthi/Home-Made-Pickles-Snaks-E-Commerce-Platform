import boto3
from botocore.exceptions import ClientError
from config import config

# Initialize DynamoDB resource
def get_dynamodb_resource():
    session = boto3.Session(
        region_name=config.AWS_REGION,
        aws_access_key_id=config.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY
    )
    if config.DYNAMODB_ENDPOINT_URL:
        return session.resource('dynamodb', endpoint_url=config.DYNAMODB_ENDPOINT_URL)
    return session.resource('dynamodb')

if config.AWS_ACCESS_KEY_ID:
    dynamodb = get_dynamodb_resource()
    USE_MOCK = False
else:
    dynamodb = None
    USE_MOCK = True

import uuid
mock_db = {
    'Users': {},
    'Products': {
        '1': {'ProductID': '1', 'Name': 'Grandma\'s Mango Pickle', 'Category': 'Pickles', 'Price': 250, 'Stock': 50, 'ImageURL': 'https://plus.unsplash.com/premium_photo-1664300900349-af67eb631561?q=80&w=500&auto=format&fit=crop'},
        '2': {'ProductID': '2', 'Name': 'Spicy Lemon Pickle', 'Category': 'Pickles', 'Price': 200, 'Stock': 30, 'ImageURL': 'https://images.unsplash.com/photo-1596647960359-5433a0026e63?q=80&w=500&auto=format&fit=crop'},
        '3': {'ProductID': '3', 'Name': 'Garlic Murukku', 'Category': 'Snacks', 'Price': 150, 'Stock': 100, 'ImageURL': 'https://images.unsplash.com/photo-1604543501764-640a3ddb4a0f?q=80&w=500&auto=format&fit=crop'},
        '4': {'ProductID': '4', 'Name': 'Sweet Banana Chips', 'Category': 'Snacks', 'Price': 180, 'Stock': 80, 'ImageURL': 'https://images.unsplash.com/photo-1599598425947-33004a60032e?q=80&w=500&auto=format&fit=crop'},
        '5': {'ProductID': '5', 'Name': 'Andhra Tomato Pickle', 'Category': 'Pickles', 'Price': 220, 'Stock': 40, 'ImageURL': 'https://plus.unsplash.com/premium_photo-1694706599723-f36cf5e38eb8?q=80&w=500&auto=format&fit=crop'},
        '6': {'ProductID': '6', 'Name': 'Mixed Veg Pickle', 'Category': 'Pickles', 'Price': 210, 'Stock': 60, 'ImageURL': 'https://images.unsplash.com/photo-1627464069838-8959f6bceeb7?q=80&w=500&auto=format&fit=crop'},
        '7': {'ProductID': '7', 'Name': 'Spicy Mixture', 'Category': 'Snacks', 'Price': 160, 'Stock': 120, 'ImageURL': 'https://images.unsplash.com/photo-1598155550005-950eed158309?q=80&w=500&auto=format&fit=crop'},
        '8': {'ProductID': '8', 'Name': 'Amla (Gooseberry) Pickle', 'Category': 'Pickles', 'Price': 260, 'Stock': 30, 'ImageURL': 'https://plus.unsplash.com/premium_photo-1675806655184-7541604ad607?q=80&w=500&auto=format&fit=crop'},
        '9': {'ProductID': '9', 'Name': 'Roasted Peanuts', 'Category': 'Snacks', 'Price': 120, 'Stock': 150, 'ImageURL': 'https://images.unsplash.com/photo-1538356133090-ff676c5b9868?q=80&w=500&auto=format&fit=crop'},
        '10': {'ProductID': '10', 'Name': 'Ribbon Pakoda', 'Category': 'Snacks', 'Price': 140, 'Stock': 90, 'ImageURL': 'https://plus.unsplash.com/premium_photo-1695931885448-912df0bbbf0b?q=80&w=500&auto=format&fit=crop'}
    },
    'Orders': {},
    'Subscriptions': {}
}

class MockTable:
    def __init__(self, name):
        self.name = name
        self.data = mock_db.get(name, {})
        
    def scan(self, **kwargs):
        limit = kwargs.get('Limit', None)
        items = list(self.data.values())
        if limit:
            items = items[:limit]
        return {'Items': items, 'Count': len(items)}
        
    def get_item(self, Key):
        key_name = list(Key.keys())[0]
        key_val = Key[key_name]
        return {'Item': self.data.get(str(key_val))}
        
    def put_item(self, Item):
        key_val = Item.get(self.name[:-1] + 'ID') or Item.get('UserID') or Item.get('OrderID') or str(uuid.uuid4())
        self.data[str(key_val)] = Item
        
    def update_item(self, Key, UpdateExpression, ExpressionAttributeValues):
        key_name = list(Key.keys())[0]
        key_val = Key[key_name]
        if str(key_val) in self.data:
            if ':s' in ExpressionAttributeValues:
                self.data[str(key_val)]['Stock'] = ExpressionAttributeValues[':s']

def create_tables():
    """Create DynamoDB tables if they don't exist."""
    tables = [
        {
            'TableName': 'Users',
            'KeySchema': [{'AttributeName': 'UserID', 'KeyType': 'HASH'}],
            'AttributeDefinitions': [{'AttributeName': 'UserID', 'AttributeType': 'S'}],
            'ProvisionedThroughput': {'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
        },
        {
            'TableName': 'Products',
            'KeySchema': [{'AttributeName': 'ProductID', 'KeyType': 'HASH'}],
            'AttributeDefinitions': [{'AttributeName': 'ProductID', 'AttributeType': 'S'}],
            'ProvisionedThroughput': {'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
        },
        {
            'TableName': 'Orders',
            'KeySchema': [{'AttributeName': 'OrderID', 'KeyType': 'HASH'}],
            'AttributeDefinitions': [{'AttributeName': 'OrderID', 'AttributeType': 'S'}],
            'ProvisionedThroughput': {'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
        },
        {
            'TableName': 'Subscriptions',
            'KeySchema': [{'AttributeName': 'SubscriptionID', 'KeyType': 'HASH'}],
            'AttributeDefinitions': [{'AttributeName': 'SubscriptionID', 'AttributeType': 'S'}],
            'ProvisionedThroughput': {'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
        }
    ]

    if USE_MOCK:
        print("Using MOCK Database. Skipping table creation.")
        return [table['TableName'] for table in tables]

    created_tables = []
    for params in tables:
        try:
            table = dynamodb.create_table(**params)
            table.wait_until_exists()
            created_tables.append(params['TableName'])
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceInUseException':
                print(f"Table {params['TableName']} already exists.")
            else:
                raise e
    return created_tables

# Table references
def get_table(table_name):
    if USE_MOCK:
        return MockTable(table_name)
    return dynamodb.Table(table_name)
