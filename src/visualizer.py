import pandas as pd
import plotly.express as px
from pathlib import Path


class PlotlyVisualizer:
    """Builds interactive Plotly visualizations and exports a standalone HTML report."""

    def __init__(self, template: str = "plotly_dark"):
        # Set default Plotly theme across all charts
        self.template = template

    def plot_cohort_heatmap(self, retention_matrix: pd.DataFrame):
        # Render cohort retention matrix as an annotated interactive heatmap
        fig = px.imshow(
            retention_matrix,
            text_auto=".1f",
            color_continuous_scale="Teal",
            labels=dict(x="Months Since First Purchase", y="Cohort Month", color="Retention %"),
            title="Customer Cohort Retention Rate (%)",
            template=self.template
        )
        fig.update_layout(xaxis_side="top", height=500)
        return fig

    def plot_rfm_segments(self, rfm_df: pd.DataFrame):
        # Aggregate customer count, average spend, and total revenue per RFM segment
        summary = rfm_df.groupby("segment", as_index=False).agg(
            customers=("customer_id", "count"),
            avg_spend=("monetary", "mean"),
            total_revenue=("monetary", "sum")
        ).round(2)

        # Render treemap (box size = customer count, color = average spend)
        fig = px.treemap(
            summary,
            path=["segment"],
            values="customers",
            color="avg_spend",
            color_continuous_scale="Viridis",
            hover_data={"total_revenue": ":,.2f", "avg_spend": ":,.2f"},
            title="RFM Customer Segments (Size = Customers | Color = Avg Spend)",
            template=self.template
        )
        fig.update_layout(height=480)
        return fig

    def plot_monthly_revenue(self, df: pd.DataFrame):
        # Aggregate monthly net revenue and order counts
        monthly = (
            df.assign(month=df["order_date"].dt.to_period("M").astype(str))
            .groupby("month", as_index=False)
            .agg(net_revenue=("net_revenue", "sum"), orders=("order_id", "count"))
            .round(2)
        )

        # Render interactive line chart with markers
        fig = px.line(
            monthly,
            x="month",
            y="net_revenue",
            markers=True,
            hover_data={"orders": True, "net_revenue": ":,.2f"},
            labels={"month": "Month", "net_revenue": "Net Revenue ($)"},
            title="Monthly Net Revenue Trend (2025)",
            template=self.template
        )
        fig.update_traces(line=dict(color="#38bdf8", width=3), marker=dict(size=8))
        fig.update_layout(height=450)
        return fig

    def plot_category_boxplot(self, df: pd.DataFrame):
        # Render box plot showing order net revenue distribution across categories
        fig = px.box(
            df,
            x="category",
            y="net_revenue",
            color="category",
            labels={"category": "Product Category", "net_revenue": "Order Net Revenue ($)"},
            title="Order Value Distribution by Category (Visualizing ANOVA Results)",
            template=self.template
        )
        fig.update_layout(showlegend=False, height=450)
        return fig

    def export_html_report(self, figures: list, output_path: str) -> Path:
        # Combine all interactive Plotly figures into a single dark-themed HTML file
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)

        with open(output, "w", encoding="utf-8") as f:
            f.write("<html><head><title>E-Commerce Interactive Analytics Report</title></head>")
            f.write("<body style='background-color:#0b1120; color:white; font-family:Segoe UI, sans-serif; padding:24px;'>")
            f.write("<h1 style='text-align:center; color:#38bdf8;'>E-Commerce Customer & Revenue Interactive Report</h1>")

            for i, fig in enumerate(figures):
                include_js = "cdn" if i == 0 else False
                f.write("<div style='margin-bottom:40px;'>")
                f.write(fig.to_html(full_html=False, include_plotlyjs=include_js))
                f.write("</div>")

            f.write("</body></html>")

        print(f"Interactive HTML report saved to: {output}")
        return output