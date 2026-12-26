from src.data_generator import CustomerTransactionGenerator
from src.analyzer import CustomerAnalyticsEngine
from src.visualizer import PlotlyVisualizer


def main():
    # Define dataset and HTML report output paths
    data_path = "data/ecommerce_transactions.csv"
    report_path = "reports/interactive_eda_report.html"

    # Step 1: Generate 12-month customer transaction dataset
    generator = CustomerTransactionGenerator(n_customers=500, n_orders=3500, seed=42)
    generator.generate_and_save(data_path)

    # Step 2: Run Cohort Retention, RFM Segmentation, and SciPy statistical tests
    engine = CustomerAnalyticsEngine(data_path)
    retention_matrix = engine.compute_cohort_retention()
    rfm_df = engine.compute_rfm()
    stats_results = engine.run_statistical_tests()

    print("\n=== STATISTICAL HYPOTHESIS TESTS (alpha = 0.05) ===")
    for test_name, res in stats_results.items():
        print(f"- {test_name}: p-value = {res['p_value']:.4e} -> {res['interpretation']}")

    # Step 3: Build interactive Plotly charts and export standalone HTML report
    viz = PlotlyVisualizer(template="plotly_dark")
    figures = [
        viz.plot_monthly_revenue(engine.df),
        viz.plot_rfm_segments(rfm_df),
        viz.plot_cohort_heatmap(retention_matrix),
        viz.plot_category_boxplot(engine.df)
    ]
    viz.export_html_report(figures, report_path)


if __name__ == "__main__":
    main()