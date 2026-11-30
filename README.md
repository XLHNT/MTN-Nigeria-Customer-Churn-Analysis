# MTN Nigeria Customer Churn Analysis

![SQL](https://img.shields.io/badge/SQL-T--SQL%20%7C%20DuckDB-blue)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow)
![Domain](https://img.shields.io/badge/Domain-Telecom-orange)

Why do customers leave, and where should a retention budget go first?

| | |
|---|---|
| **Power BI** | [`powerbi/Churn Dashboard.pbip`](powerbi/Churn%20Dashboard.pbip) (current, customer-level) · Earlier version, which counted purchase rows as customers: [view online](https://app.powerbi.com/links/8-S8RimuXt?ctid=b61d2979-8126-486f-b13f-5007573345f0&pbi_source=linkShare) · [Download .pbix](https://github.com/XLHNT/MTN-Nigeria-Customer-Churn-Analysis/raw/refs/heads/main/data/visualizations/MTN%20Nigeria%20Customer%20Churn.pbix) |
| **SQL** | [`data/sql/MTN Churn Analysis.sql`](data/sql/MTN%20Churn%20Analysis.sql) (T-SQL) |
| **Reproduce every number** | [`analysis/verify_findings.py`](analysis/verify_findings.py) → [output](data/analysis/verified_output.txt) |
| **Data** | [`data/MTN Nigeria Customer Churn.xlsx`](data/) · [data dictionary](data/data_dictionary.md) |

![Power BI dashboard](powerbi/dashboard.png)

**Power BI:** open [`powerbi/Churn Dashboard.pbip`](powerbi/Churn%20Dashboard.pbip) in Power BI Desktop and click **Refresh**. The numbers are embedded in the file, so it needs no data download or connection.

---

## About the data
A public practice dataset modelled on MTN Nigeria's products: 974 rows, 17 columns, purchases dated 25 Jan to 25 Mar 2025. The records are **synthetic**. Names, ages and purchases are generated, not real MTN customers, so the findings below show the method rather than claims about MTN.

One thing to fix before any analysis: the 974 rows are purchases. There are only **496 unique customers**, many with several plan purchases. Counting rows as customers inflates every segment, so all churn rates below are calculated per customer. Every customer's rows agree on churn status, so the roll-up loses nothing.

## Key findings

### 1. 29.4% of customers churned, taking 29.1% of revenue with them
146 of 496 customers churned. They had generated **₦58.0M**, 29.1% of all revenue, so churners spent about as much as everyone else.

### 2. Half of all churn is about price and competitors
| Theme | Reasons in the data | Share of churners |
|---|---|---|
| **Price / competition** | better offers from competitors (19.9%), high call tariffs (17.8%), costly data plans (13.7%) | **51.4%** |
| Service quality | poor network (13.7%), poor customer service (12.3%) | 26.0% |
| Other | fast data consumption (12.3%), relocation (10.3%) | 22.6% |

I would start retention with price (targeted bundles, loyalty pricing for at-risk customers on the plans below) before spending on service campaigns.

### 3. Satisfaction, tenure and age do *not* predict churn here
| Satisfaction score | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Churn rate | 26.5% | 31.3% | 25.2% | 29.4% | 36.0% |

Customers who rated MTN **5/5 churned the most**. Churn by tenure (24–33%) and age band (27–33%) is just as flat. With about 100 customers per group, these differences are within noise.

An "alert when satisfaction drops below 3" system would miss most churners in this data. Targeting works better on the reasons customers give (finding 2) and the revenue at stake (finding 4).

### 4. Where the churned revenue sits
| Plan | Customers | Churn rate | Revenue from churned customers |
|---|---|---|---|
| 1.5TB Yearly Broadband | 25 | 28.0% | ₦15.3M |
| 165GB Monthly | 73 | 28.8% | ₦7.6M |
| 300GB FUP Monthly Unlimited | 72 | 30.6% | ₦6.9M |
| 450GB 3-Month Broadband | 25 | 24.0% | ₦4.4M |
| 200GB Monthly Broadband | 31 | **45.2%** | ₦4.1M |

The yearly broadband plan carries the most churned revenue from just 25 customers, which makes it the cheapest place for personal retention calls. The 200GB monthly plan, at 45% churn, needs a pricing review.

### 5. State-level differences are real but small-sample
The highest-churn states with at least 15 customers are Imo (56.3%), Benue (43.8%), Yobe (41.2%), Anambra (40.0%) and Edo (37.5%). Each has only 15–17 customers, so I would look into these before acting on them.

---

## SQL techniques used
CTEs, window functions for percent-of-total, multi-dimensional segmentation with `CASE`, and grain control (rolling purchase rows up to customers before computing rates).

## How to reproduce
```
pip install duckdb pandas openpyxl
python analysis/verify_findings.py
```

## Repository structure
```
├── analysis/verify_findings.py       # DuckDB: reproduces every README number
├── data/
│   ├── MTN Nigeria Customer Churn.xlsx
│   ├── data_dictionary.md · schema.sql
│   ├── sql/MTN Churn Analysis.sql     # T-SQL analysis
│   ├── analysis/                      # report + verified_output.txt
│   └── visualizations/                # .pbix + screenshots
└── README.md
```

---

**Analyst:** Isuekebho Excel · [GitHub](https://github.com/XLHNT)
Other projects: [Credit Risk](https://github.com/XLHNT/credit-risk-analysis) · [ER Wait Times](https://github.com/XLHNT/ER-Wait-Time-Analysis) · [Global Cancer Analysis](https://github.com/XLHNT/GLOBAL-CANCER-ANALYSIS)

MIT License.
