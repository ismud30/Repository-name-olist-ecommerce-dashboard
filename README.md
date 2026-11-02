# Brazilian E-Commerce Analytics

A data analysis portfolio by **Iskandar Muda**, developed as a learning project in the **DBS Foundation Coding Camp with Dicoding, Data Science learning path**.

The dashboard explores delivery performance, product category demand and customer segmentation using prepared extracts from the Brazilian E-Commerce Public Dataset by Olist. It demonstrates business-question framing, exploratory analysis and communication through a Streamlit application.

[Open the live dashboard](https://olist-ecommerce-analytics-ismud30.streamlit.app/) · [View the source code](https://github.com/ismud30/Repository-name-olist-ecommerce-dashboard)

## Business questions

1. How do review scores differ between on-time and late deliveries?
2. Which categories lead in product sales value and order count by quarter?
3. Which customer segments warrant further investigation for retention or reactivation?

## Findings from the supplied data

| Finding | Interpretation and proposed next step |
| --- | --- |
| 95,560 reviewed orders; 6.67% classified as late | Investigate concentrations of delivery delays before choosing interventions. |
| Average review score of 4.29 for on-time orders and 2.27 for late orders | Delivery status is associated with customer experience. This comparison does not prove causation. |
| 93,104 customers; At Risk and Potential Loyalists account for 77.8% of recorded monetary value | Consider small reactivation and second-purchase experiments; historical value is not guaranteed future revenue. |
| 97.0% of customers have one recorded order | Interpret loyalty labels cautiously; observed repeat-purchase information is limited. |

These are descriptive findings and proposed actions. No campaign lift, cost savings or production deployment is claimed. All monetary figures are in Brazilian reais (BRL).

## Dashboard features

- Full-dataset business overview with clearly separated tab-level filters.
- Delivery analysis by order year, including average review scores and review mix.
- Product category rankings by quarter and configurable top-N selection.
- Customer segmentation filters, customer-level summary aggregation and CSV export.
- Clear empty-filter messages, English chart labels and educational-project attribution.

## Methods and limitations

### Delivery sample

The supplied delivery table contains one row per order and covers purchases from **5 January 2017 to 29 August 2018**. Review comparisons use this prepared sample, not necessarily every Olist order.

The original status is retained: `Late` means the supplied `delivery_difference_days` is greater than zero. This field matches `(actual_delivery_date - estimated_delivery_date).dt.days`, which floors elapsed time to whole days. A timestamp after the estimate by less than 24 hours can therefore remain classified as on time. The reported late rate is tied to that convention, not a newly validated SLA definition. Average delay is calculated only for orders classified as late.

### Product category analysis

Product sales exclude freight. Data are pre-aggregated by quarter and category. A multi-category order may appear in more than one category, so summing category order counts does not give unique platform orders. **2018Q3 is partial**, ending on 29 August 2018; avoid unadjusted comparisons with full quarters. Sales are not profit.

### RFM analysis

- Recency: precomputed days since last purchase at the original historical reference date.
- Frequency: recorded order count per customer.
- Monetary: recorded customer transaction value in the supplied RFM export.

The dashboard preserves the original R/F/M scores and segment assignments. It recomputes segment counts, means and totals directly from customer rows rather than relying on a separate rounded summary CSV.

The source notebook, scoring thresholds, segment-assignment rules and exact recency reference date are **not included** in this repository. Consequently, score construction and source-level preprocessing cannot be independently reproduced from these exports alone. Segment labels are descriptive, not predictions of loyalty or customer lifetime value.

RFM monetary value totals **R$15,375,875.44**, while category product sales total **R$13,175,786.55**. These exports do not establish equivalent populations or value definitions. The dashboard deliberately does not reconcile or equate them without the upstream notebook.

### Filter scope

The business overview uses the complete prepared datasets. Year, quarter and segment filters affect only their respective tabs. Clearing a multi-select displays a prompt rather than silently reverting to all data.

## Run locally

Use Python 3.10 or later. Place the Python file and CSV files in the same directory.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run dashboard.py
```

## Repository files

| File | Purpose |
| --- | --- |
| `dashboard.py` | English Streamlit dashboard and presentation logic |
| `delivery_review_data.csv` | Prepared order-level delivery and review records |
| `quarterly_category_data.csv` | Prepared quarterly category aggregates |
| `rfm_customer_data.csv` | Customer-level RFM metrics, scores and segments |
| `rfm_segment_summary.csv` | Original summary retained for reference; not required by the revised app |
| `requirements.txt` | Runtime dependencies |
| `UPDATE_GUIDE.md` | Instructions for updating the existing deployment |

## Attribution

**Training context:** DBS Foundation Coding Camp with Dicoding, Data Science learning path.

**Dataset:** Brazilian E-Commerce Public Dataset by Olist. Data ownership remains with the original provider; retain the dataset's original usage and attribution terms.

This is an educational portfolio, not an official dashboard or commercial service of Olist, DBS Foundation or Dicoding. Mention of the programme does not imply endorsement. The English presentation and documentation were revised with AI assistance and should be reviewed by the author before publication.
