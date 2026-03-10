from database import get_table, create_tables
from botocore.exceptions import ClientError
import uuid

def seed_products():
    print("Creating tables if they don't exist...")
    create_tables()

    products_table = get_table('Products')
    
    initial_products = [
        {
            'ProductID': '1',
            'Name': 'Grandma\'s Mango Pickle',
            'Category': 'Pickles',
            'Description': 'Authentic sun-dried mango pickle with traditional spices.',
            'Price': 250,
            'Stock': 50,
            'ImageURL': 'https://plus.unsplash.com/premium_photo-1664300900349-af67eb631561?q=80&w=500&auto=format&fit=crop'
        },
        {
            'ProductID': '2',
            'Name': 'Spicy Lemon Pickle',
            'Category': 'Pickles',
            'Description': 'Tangy and spicy lemon pickle, perfectly aged.',
            'Price': 200,
            'Stock': 30,
            'ImageURL': 'https://images.unsplash.com/photo-1596647960359-5433a0026e63?q=80&w=500&auto=format&fit=crop'
        },
        {
            'ProductID': '3',
            'Name': 'Garlic Murukku',
            'Category': 'Snacks',
            'Description': 'Crunchy and flavorful garlic murukku made with rice flour.',
            'Price': 150,
            'Stock': 100,
            'ImageURL': 'https://images.unsplash.com/photo-1604543501764-640a3ddb4a0f?q=80&w=500&auto=format&fit=crop'
        },
        {
            'ProductID': '4',
            'Name': 'Sweet Banana Chips',
            'Category': 'Snacks',
            'Description': 'Crispy Kerala style sweet banana chips.',
            'Price': 180,
            'Stock': 80,
            'ImageURL': 'https://images.unsplash.com/photo-1599598425947-33004a60032e?q=80&w=500&auto=format&fit=crop'
        },
        {
            'ProductID': '5',
            'Name': 'Andhra Tomato Pickle',
            'Category': 'Pickles',
            'Description': 'Spicy, tangy and delicious tomato pickle authentic to Andhra style.',
            'Price': 220,
            'Stock': 40,
            'ImageURL': 'https://plus.unsplash.com/premium_photo-1694706599723-f36cf5e38eb8?q=80&w=500&auto=format&fit=crop'
        },
        {
            'ProductID': '6',
            'Name': 'Mixed Veg Pickle',
            'Category': 'Pickles',
            'Description': 'A perfect blend of seasonal crunchy vegetables.',
            'Price': 210,
            'Stock': 60,
            'ImageURL': 'https://images.unsplash.com/photo-1627464069838-8959f6bceeb7?q=80&w=500&auto=format&fit=crop'
        },
        {
            'ProductID': '7',
            'Name': 'Spicy Mixture',
            'Category': 'Snacks',
            'Description': 'South Indian classic spicy mixture with peanuts.',
            'Price': 160,
            'Stock': 120,
            'ImageURL': 'https://images.unsplash.com/photo-1598155550005-950eed158309?q=80&w=500&auto=format&fit=crop'
        },
        {
            'ProductID': '8',
            'Name': 'Amla (Gooseberry) Pickle',
            'Category': 'Pickles',
            'Description': 'Healthy, tangy Amla pickle packed with vitamin C.',
            'Price': 260,
            'Stock': 30,
            'ImageURL': 'https://plus.unsplash.com/premium_photo-1675806655184-7541604ad607?q=80&w=500&auto=format&fit=crop'
        },
        {
            'ProductID': '9',
            'Name': 'Roasted Peanuts',
            'Category': 'Snacks',
            'Description': 'Crunchy roasted peanuts with a hint of salt and spice.',
            'Price': 120,
            'Stock': 150,
            'ImageURL': 'https://images.unsplash.com/photo-1538356133090-ff676c5b9868?q=80&w=500&auto=format&fit=crop'
        },
        {
            'ProductID': '10',
            'Name': 'Ribbon Pakoda',
            'Category': 'Snacks',
            'Description': 'Crispy ribbon-shaped savory snacks perfect for tea time.',
            'Price': 140,
            'Stock': 90,
            'ImageURL': 'https://plus.unsplash.com/premium_photo-1695931885448-912df0bbbf0b?q=80&w=500&auto=format&fit=crop'
        }
    ]

    print("Seeding products...")
    for product in initial_products:
        try:
            products_table.put_item(Item=product)
            print(f"Added: {product['Name']}")
        except ClientError as e:
            print(f"Error adding {product['Name']}: {e}")

if __name__ == '__main__':
    seed_products()
    print("Seeding complete.")
