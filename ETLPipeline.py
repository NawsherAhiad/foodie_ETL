import pandas as pd
from sqlalchemy import create_engine, text
import logging
import time
from tenacity import retry, stop_after_attempt, wait_fixed

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# PostgreSQL connection
@retry(stop=stop_after_attempt(5), wait=wait_fixed(5))
def get_db_engine():
    """Attempts to connect to the PostgreSQL database with retries."""
    logging.info("Attempting to connect to PostgreSQL database...")
    engine = create_engine("postgresql+psycopg2://postgres:**********@localhost:5432/foodie")
    # Test connection
    with engine.connect() as connection:
        logging.info("Successfully connected to PostgreSQL database.")
    return engine

try:
    engine = get_db_engine()
except Exception as e:
    logging.error(f"Failed to connect to the database after multiple retries: {e}")
    exit(1)

# Ensure the 'orders' table has the 'amount_category' column
def ensure_orders_table_schema(engine):
    with engine.connect() as connection:
        # Check if the column exists
        result = connection.execute(text(
            "SELECT column_name FROM information_schema.columns WHERE table_name = 'orders' AND column_name = 'amount_category';"
        )).fetchone()
        if not result:
            logging.info("Adding 'amount_category' column to 'orders' table.")
            connection.execute(text("ALTER TABLE orders ADD COLUMN amount_category VARCHAR(10);"))
            connection.commit()
        else:
            logging.info("'amount_category' column already exists in 'orders' table.")

# Call this function before loading orders data
try:
    ensure_orders_table_schema(engine)
except Exception as e:
    logging.error(f"Error ensuring 'orders' table schema: {e}")
    exit(1)


logging.info("Starting Extract phase...")
users = pd.read_csv("data/users.csv")
restaurants = pd.read_csv("data/restaurants.csv")
orders = pd.read_csv("data/orders.csv")
coupons = pd.read_csv("data/coupons.csv")
delivery = pd.read_csv("data/delivery.csv")
riders = pd.read_csv("data/riders.csv")
logging.info("Extract phase completed.")

# 2️⃣ Transform
logging.info("Starting Transform phase...")
def categorize_amount(x):
    if x < 300:
        return "Low"
    elif x < 700:
        return "Mid"
    else:
        return "High"

orders["amount_category"] = orders["total_amount"].apply(categorize_amount)

# Merge delivery for analysis (not loaded into DB)
orders_delivery = orders.merge(delivery, on="order_id", how="left")

# Revenue summary
restaurant_summary = orders_delivery.groupby("restaurant_id").agg(
    total_revenue=("total_amount", "sum"),
    avg_delivery_time=("delivery_time", "mean"),
    order_count=("order_id", "count")
).reset_index()
logging.info("Transform phase completed.")

# Coupon summary
coupon_summary = orders.groupby("coupon_id").agg(
    coupon_usage_count=("order_id", "count"),
    avg_order_amount=("total_amount", "mean")
).reset_index()

# 3️⃣ Load (FIXED ORDER)
logging.info("Starting Load phase...")

tables_to_load = {
    'users': users,
    'restaurants': restaurants,
    'riders': riders,
    'coupons': coupons,
    'orders': orders,
    'delivery': delivery,
    'restaurant_summary': restaurant_summary,
    'coupon_summary': coupon_summary,
}

for table_name, dataframe in tables_to_load.items():
    try:
        if table_name in ['users', 'restaurants', 'riders', 'coupons', 'orders', 'delivery']:
            dataframe.to_sql(table_name, engine, if_exists='append', index=False)
            logging.info(f"Successfully loaded {table_name} into the database.")
        else:
            dataframe.to_sql(table_name, engine, if_exists='replace', index=False)
            logging.info(f"Successfully loaded {table_name} into the database.")
    except Exception as e:
        logging.error(f"Error loading {table_name} into the database: {e}")

logging.info("Load phase completed. ETL pipeline finished successfully.")