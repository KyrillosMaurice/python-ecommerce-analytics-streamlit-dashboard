import numpy as np
import pandas as pd
from pathlib import Path


class CustomerTransactionGenerator:
    """Generates a realistic 12-month e-commerce transaction dataset for retention, RFM, and statistical analysis."""

    def __init__(self, n_customers: int = 500, n_orders: int = 3500, seed: int = 42):
        # Store simulation parameters for reproducibility
        self.n_customers = n_customers
        self.n_orders = n_orders
        self.seed = seed

    def generate_and_save(self, output_path: str) -> Path:
        # Fix random seed so generated dataset is identical every run
        np.random.seed(self.seed)

        # Create customer pool with different loyalty profiles (VIP, Regular, One-time)
        customer_ids = [f"CUST-{1000 + i}" for i in range(self.n_customers)]
        customer_weights = np.random.dirichlet(np.ones(self.n_customers) * 0.8)

        # Assign each customer a fixed home region and preferred acquisition channel
        regions = np.random.choice(["Cairo", "Alexandria", "Giza", "Delta", "Upper Egypt"], size=self.n_customers, p=[0.40, 0.20, 0.20, 0.12, 0.08])
        channels = np.random.choice(["Organic Search", "Social Media", "Email Campaign", "Referral"], size=self.n_customers, p=[0.35, 0.35, 0.15, 0.15])
        customer_profile = pd.DataFrame({
            "customer_id": customer_ids,
            "region": regions,
            "acquisition_channel": channels
        })

        # Sample customer IDs for each order using loyalty weights
        sampled_customers = np.random.choice(customer_ids, size=self.n_orders, p=customer_weights)

        # Generate order dates across 2025 with higher volume in Q4 (Nov/Dec peak season)
        month_probs = [0.06, 0.06, 0.07, 0.07, 0.08, 0.08, 0.08, 0.08, 0.09, 0.09, 0.12, 0.12]
        months = np.random.choice(range(1, 13), size=self.n_orders, p=month_probs)
        days = np.random.randint(1, 29, size=self.n_orders)
        order_dates = pd.to_datetime([f"2025-{m:02d}-{d:02d}" for m, d in zip(months, days)])

        # Assign product categories and realistic base prices
        categories = np.random.choice(
            ["Electronics", "Clothing", "Home & Kitchen", "Beauty", "Sports"],
            size=self.n_orders,
            p=[0.28, 0.25, 0.20, 0.15, 0.12]
        )
        category_base_price = {
            "Electronics": (180, 70),
            "Clothing": (55, 20),
            "Home & Kitchen": (95, 35),
            "Beauty": (40, 15),
            "Sports": (80, 30)
        }

        # Generate unit prices from normal distribution per category
        unit_prices = np.array([
            max(10.0, np.random.normal(*category_base_price[cat]))
            for cat in categories
        ]).round(2)

        quantities = np.random.choice([1, 2, 3, 4], size=self.n_orders, p=[0.55, 0.25, 0.13, 0.07])
        payment_methods = np.random.choice(["Credit Card", "Cash on Delivery", "Mobile Wallet"], size=self.n_orders, p=[0.45, 0.35, 0.20])

        # Apply higher discount rates during Q4 peak months
        discount_pct = np.where(
            np.isin(months, [11, 12]),
            np.random.choice([0.0, 0.10, 0.20, 0.25], size=self.n_orders, p=[0.2, 0.3, 0.3, 0.2]),
            np.random.choice([0.0, 0.05, 0.10], size=self.n_orders, p=[0.6, 0.25, 0.15])
        )

        # Build main transactions DataFrame
        df = pd.DataFrame({
            "order_id": [f"ORD-{10000 + i}" for i in range(self.n_orders)],
            "customer_id": sampled_customers,
            "order_date": order_dates,
            "category": categories,
            "unit_price": unit_prices,
            "quantity": quantities,
            "discount_pct": discount_pct,
            "payment_method": payment_methods
        })

        # Merge customer demographic attributes
        df = df.merge(customer_profile, on="customer_id", how="left")

        # Calculate net revenue after discount (Credit Card users get slightly higher basket sizes on average)
        df["gross_amount"] = np.round(df["unit_price"] * df["quantity"], 2)
        df["net_revenue"] = np.round(df["gross_amount"] * (1 - df["discount_pct"]), 2)

        # Sort chronologically and reset index
        df = df.sort_values("order_date").reset_index(drop=True)

        # Save to CSV
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output, index=False)

        print(f"Generated {len(df)} transactions for {df['customer_id'].nunique()} customers -> {output}")
        return output