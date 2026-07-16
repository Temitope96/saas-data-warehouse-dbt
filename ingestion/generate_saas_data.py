from faker import Faker
import pandas as pd
import random
import os
from datetime import datetime, timedelta

fake = Faker()
random.seed(42)

OUTPUT_DIR = os.environ.get("DATA_OUTPUT_DIR", "../data")
os.makedirs(OUTPUT_DIR, exist_ok=True)

PLANS = ["starter", "growth", "business", "enterprise"]
PLAN_PRICES = {"starter": 29, "growth": 99, "business": 299, "enterprise": 999}
FEATURES = ["dashboard", "api_access", "sso", "analytics", "exports", "webhooks"]
COUNTRIES = ["US", "GB", "CA", "DE", "FR", "AU", "NG", "IN", "BR", "ZA"]

# def generate_customers(n=500):
#     customers = []
#     for i in range(1, n + 1):
#         signup = fake.date_between(start_date="-3y", end_date="-1m")
#         churned = random.random() < 0.25
#         churn_date = None
#         if churned:
#             churn_date = fake.date_between(
#                 start_date=signup + timedelta(days=30),
#                 end_date="today"
#             )
#         customers.append({
#             "customer_id": f"CUST{i:06d}",
#             "company_name": fake.company(),
#             "email": f"admin_{i}@{fake.domain_name()}",
#             "country_code": random.choice(COUNTRIES),
#             "plan": random.choice(PLANS),
#             "signup_date": signup,
#             "churn_date": churn_date,
#             "is_churned": churned,
#             "employee_count": random.choice([1,5,10,25,50,100,250,500,1000]),
#             "created_at": datetime.now().isoformat()
#         })
#     return pd.DataFrame(customers)

def generate_customers(n=500):
    customers = []
    for i in range(1, n + 1):
        signup = fake.date_between(start_date="-3y", end_date="-6m")  # at least 6 months ago
        churned = random.random() < 0.25
        churn_date = None
        if churned:
            churn_min = signup + timedelta(days=30)
            churn_max = datetime.today().date() - timedelta(days=1)
            if churn_min < churn_max:  # only assign if valid range exists
                churn_date = fake.date_between(
                    start_date=churn_min,
                    end_date=churn_max
                )
            else:
                churned = False  # skip churn if range is too tight
        customers.append({
            "customer_id": f"CUST{i:06d}",
            "company_name": fake.company(),
            "email": f"admin_{i}@{fake.domain_name()}",
            "country_code": random.choice(COUNTRIES),
            "plan": random.choice(PLANS),
            "signup_date": signup,
            "churn_date": churn_date,
            "is_churned": churned,
            "employee_count": random.choice([1,5,10,25,50,100,250,500,1000]),
            "created_at": datetime.now().isoformat()
        })
    return pd.DataFrame(customers)

def generate_subscriptions(customers_df):
    subscriptions = []
    for _, cust in customers_df.iterrows():
        plan = cust["plan"]
        price = PLAN_PRICES[plan]
        start = cust["signup_date"]
        end = cust["churn_date"] if cust["is_churned"] else None
        sub_id = f"SUB{_:06d}"
        subscriptions.append({
            "subscription_id": sub_id,
            "customer_id": cust["customer_id"],
            "plan": plan,
            "monthly_price_usd": price,
            "annual_value_usd": price * 12,
            "start_date": start,
            "end_date": end,
            "status": "cancelled" if cust["is_churned"] else "active",
            "billing_cycle": random.choice(["monthly", "annual"]),
            "created_at": datetime.now().isoformat()
        })
    return pd.DataFrame(subscriptions)

def generate_events(customers_df, n_events=5000):
    events = []
    active = customers_df[~customers_df["is_churned"]]
    cust_ids = active["customer_id"].tolist()
    for i in range(1, n_events + 1):
        events.append({
            "event_id": f"EVT{i:08d}",
            "customer_id": random.choice(cust_ids),
            "feature": random.choice(FEATURES),
            "event_type": random.choice(["viewed","clicked","used","exported"]),
            "occurred_at": fake.date_time_this_year().isoformat(),
            "session_duration_seconds": random.randint(10, 3600),
        })
    return pd.DataFrame(events)

if __name__ == "__main__":
    print("Generating customers...")
    cust_df = generate_customers(500)
    cust_df.to_csv(f"{OUTPUT_DIR}/customers.csv", index=False)

    print("Generating subscriptions...")
    sub_df = generate_subscriptions(cust_df)
    sub_df.to_csv(f"{OUTPUT_DIR}/subscriptions.csv", index=False)

    print("Generating events...")
    evt_df = generate_events(cust_df, 5000)
    evt_df.to_csv(f"{OUTPUT_DIR}/events.csv", index=False)

    print(f"\nDone!")
    print(f"  customers.csv:     {len(cust_df)} rows")
    print(f"  subscriptions.csv: {len(sub_df)} rows")
    print(f"  events.csv:        {len(evt_df)} rows")