from faker import Faker
import pandas as pd
import random
from datetime import datetime, timedelta

fake = Faker()

# USERS
users = []
for _ in range(50):
    users.append({
        "name": fake.name(),
        "phone": fake.phone_number(),
        "email": fake.email(),
        "created_at": fake.date_time_this_year()
    })
users_df = pd.DataFrame(users)
users_df.to_csv("data/users.csv", index=False)

# RESTAURANTS
cuisines = ['Chinese', 'Italian', 'Bangladeshi', 'Fast Food', 'Indian']
restaurants = []
for _ in range(10):
    restaurants.append({
        "name": fake.company(),
        "city": fake.city()[:50],  # FIXED: avoid VARCHAR overflow
        "cuisine_type": random.choice(cuisines)
    })
restaurants_df = pd.DataFrame(restaurants)
restaurants_df.to_csv("data/restaurants.csv", index=False)

# COUPONS (valid date ranges)
coupons = []
for _ in range(5):
    start = fake.date_this_year()
    end = start + timedelta(days=random.randint(5, 30))
    coupons.append({
        "discount_amount": random.choice([5, 10, 15, 20]),
        "start_date": start,
        "end_date": end
    })
coupons_df = pd.DataFrame(coupons)
coupons_df.to_csv("data/coupons.csv", index=False)

# ORDERS
orders = []
for i in range(200):
    orders.append({
        "order_id": i + 1, 
        "user_id": random.randint(1, 50),
        "restaurant_id": random.randint(1, 10),
        "order_date": fake.date_time_this_year(),
        "total_amount": round(random.uniform(100, 1000), 2),
        "coupon_id": random.choice([None, 1, 2, 3, 4, 5]),
        "delivery_time": random.randint(20, 90)
    })
orders_df = pd.DataFrame(orders)
orders_df.to_csv("data/orders.csv", index=False)

# RIDERS
riders = []
for _ in range(15):
    riders.append({
        "name": fake.name(),
        "vehicle_type": random.choice(['Bike', 'Car']),
        "city": fake.city()[:50]  # FIXED
    })
riders_df = pd.DataFrame(riders)
riders_df.to_csv("data/riders.csv", index=False)

# DELIVERY
delivery = []
for i in range(200):
    delivery.append({
        "order_id": i + 1,
        "rider_id": random.randint(1, 15),
        "delivery_time_minutes": random.randint(20, 90),
        "status": random.choice(['Delivered', 'Pending', 'Cancelled'])
    })
delivery_df = pd.DataFrame(delivery)
delivery_df.to_csv("data/delivery.csv", index=False)
