import numpy as np
import pandas as pd
from pathlib import Path
from scipy import stats


class CustomerAnalyticsEngine:
    """Performs Cohort Retention, RFM Segmentation, and SciPy statistical hypothesis testing."""

    def __init__(self, data_path: str):
        # Load transaction dataset and parse order_date as datetime
        self.data_path = Path(data_path)
        self.df = pd.read_csv(self.data_path, parse_dates=["order_date"])

    def compute_cohort_retention(self) -> pd.DataFrame:
        # Extract order month and each customer's first purchase (cohort) month
        df_c = self.df[["customer_id", "order_date"]].copy()
        df_c["order_month"] = df_c["order_date"].dt.to_period("M")
        df_c["cohort_month"] = df_c.groupby("customer_id")["order_month"].transform("min")

        # Calculate months elapsed since first purchase (0, 1, 2, ...)
        year_diff = df_c["order_month"].dt.year - df_c["cohort_month"].dt.year
        month_diff = df_c["order_month"].dt.month - df_c["cohort_month"].dt.month
        df_c["cohort_index"] = year_diff * 12 + month_diff

        # Count unique active customers per cohort and month offset
        cohort_counts = (
            df_c.groupby(["cohort_month", "cohort_index"])["customer_id"]
            .nunique()
            .unstack(fill_value=0)
        )

        # Normalize by initial cohort size (month 0) to get retention %
        cohort_sizes = cohort_counts.iloc[:, 0]
        retention_matrix = cohort_counts.divide(cohort_sizes, axis=0).round(4) * 100
        retention_matrix.index = retention_matrix.index.astype(str)
        return retention_matrix

    def compute_rfm(self) -> pd.DataFrame:
        # Set snapshot date to one day after the latest transaction
        snapshot_date = self.df["order_date"].max() + pd.Timedelta(days=1)

        # Compute Recency, Frequency, and Monetary metrics per customer
        rfm = self.df.groupby("customer_id").agg(
            recency=("order_date", lambda x: (snapshot_date - x.max()).days),
            frequency=("order_id", "count"),
            monetary=("net_revenue", "sum")
        ).reset_index()

        # Score R, F, M on a 1-4 scale using rank to handle ties safely
        rfm["r_score"] = pd.qcut(rfm["recency"].rank(method="first"), q=4, labels=[4, 3, 2, 1]).astype(int)
        rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), q=4, labels=[1, 2, 3, 4]).astype(int)
        rfm["m_score"] = pd.qcut(rfm["monetary"].rank(method="first"), q=4, labels=[1, 2, 3, 4]).astype(int)

        rfm["rfm_score"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]

        # Assign customer segments using vectorized NumPy conditions
        conditions = [
            (rfm["r_score"] >= 3) & (rfm["f_score"] >= 3) & (rfm["m_score"] >= 3),
            (rfm["f_score"] >= 3) & (rfm["m_score"] >= 2),
            (rfm["r_score"] >= 3) & (rfm["f_score"] <= 2),
            (rfm["r_score"] == 2),
            (rfm["r_score"] == 1)
        ]
        segments = ["Champions", "Loyal Customers", "Potential Loyalists", "At Risk", "Hibernating"]
        rfm["segment"] = np.select(conditions, segments, default="Other")
        return rfm

    def run_statistical_tests(self) -> dict:
        # Test 1: One-Way ANOVA comparing net_revenue across product categories
        category_groups = [
            group["net_revenue"].values
            for _, group in self.df.groupby("category")
        ]
        f_stat, anova_p = stats.f_oneway(*category_groups)

        # Test 2: Welch's T-Test comparing Q4 Peak (Nov-Dec) vs Non-Peak (Jan-Oct) order values
        is_q4 = self.df["order_date"].dt.month.isin([11, 12])
        q4_rev = self.df.loc[is_q4, "net_revenue"]
        non_q4_rev = self.df.loc[~is_q4, "net_revenue"]
        t_stat, ttest_p = stats.ttest_ind(q4_rev, non_q4_rev, equal_var=False)

        return {
            "category_anova": {
                "f_statistic": round(float(f_stat), 4),
                "p_value": float(anova_p),
                "significant": bool(anova_p < 0.05),
                "interpretation": "Significant revenue difference across categories"
                if anova_p < 0.05 else "No significant difference across categories"
            },
            "q4_peak_ttest": {
                "t_statistic": round(float(t_stat), 4),
                "p_value": float(ttest_p),
                "q4_mean": round(float(q4_rev.mean()), 2),
                "non_q4_mean": round(float(non_q4_rev.mean()), 2),
                "significant": bool(ttest_p < 0.05),
                "interpretation": "Significant difference in Q4 vs Non-Q4 order value"
                if ttest_p < 0.05 else "No significant net difference in Q4 vs Non-Q4"
            }
        }