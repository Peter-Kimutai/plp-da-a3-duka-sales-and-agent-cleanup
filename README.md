# plp-da-a3-duka-sales-and-agent-cleanup

Two engagements.
**Engagement 1 — Duka Electronics.** 
Explores H1 2026 sales (Jan–Jun, 1,000 orders) to answer questions for the Head of Sales ahead of the half-year review. `duka_sales_exploration.ipynb` loads and inspects the data, derives `revenue`, `month`, `weekday`, `is_weekend` and `price_band`, then ranks branches and products, compares weekend vs weekday and best vs worst month, filters Premium online orders from Nairobi and Mombasa (exported to `outputs/premium_online_coast_capital.csv`), and verifies an Excel workbook of branch revenue (SUMIFS + XLOOKUP + PivotTable) against pandas.

**Engagement 2 — Mobile-Money Agent Network.** 
Audits and cleans a deliberately corrupted transaction extract before any analysis is trusted. `agent_cleanup.ipynb` uses `clean_agent_data(txns, agents)` from `cleaning_pipeline.py` to deduplicate, standardise `txn_type`, coerce `amount` and `txn_date`, impute missing amounts with a flag, flag IQR outliers, and left-join the agent register while keeping unknown agents. It produces a county summary and weekly pivot, and ends with a six-dimension Data Quality Report including a privacy paragraph under Kenya's DPA 2019. Cleaned output: `outputs/agent_transactions_clean.csv`.

**How to run the notebooks**

Restart the kernel before each run so outputs are baked into the committed file.
duka_sales_exploration.ipynb → Kernel → Restart & Run All
agent_cleanup.ipynb → Kernel → Restart & Run All

Dependencies: pandas, numpy, openpyxl, jupyter, tabulate.

**Duka Executive Summary**

Duka Electronics booked KES {total_rev} in revenue across {n_orders} orders in January–June 2026, an average order value of KES {aov}.
Nairobi leads with KES {nairobi_rev} ({nairobi_pct}%) of revenue, followed by Mombasa at KES {mombasa_rev} ({mombasa_pct}%), together {combined_pct}% of sales.
Laptops dominate revenue at KES {laptop_rev} ({laptop_pct}%), while Chargers lead unit volume at {charger_units} units.
Online contributes {online_orders} orders / KES {online_rev}, and the Premium Online segment in Nairobi+Mombasa alone is {pc_n} orders / KES {pc_rev}.
{best_month} was the strongest month at KES {best_rev} vs {worst_month} at KES {worst_rev} — a {swing_pct}% swing.

**Agent data — before & after row count**

Raw agent_transactions.csv	- 612
After clean_agent_data()	- 600
Duplicates removed	- 12
Amounts imputed	 - 20
IQR outliers flagged (kept)	 - 5 (all KES 250,000)
Unknown-agent rows kept (AG099)	 - 8
