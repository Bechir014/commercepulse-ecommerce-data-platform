-- Optional friendly aliases. Core analytics.kpi_* views are created by dbt and are Power BI ready.
CREATE OR REPLACE VIEW analytics.powerbi_executive_overview AS
SELECT * FROM analytics.kpi_overview;

CREATE OR REPLACE VIEW analytics.powerbi_monthly_sales AS
SELECT * FROM analytics.kpi_monthly_sales;

CREATE OR REPLACE VIEW analytics.powerbi_product_performance AS
SELECT * FROM analytics.kpi_top_products;

CREATE OR REPLACE VIEW analytics.powerbi_delivery_performance AS
SELECT * FROM analytics.kpi_delivery_performance;

CREATE OR REPLACE VIEW analytics.powerbi_customer_segments AS
SELECT * FROM analytics.customer_segments;

