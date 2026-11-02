# Update the existing dashboard

The files in this package are ready for a repository update. The live site has not been changed.

1. Extract this ZIP on your computer.
2. Open your existing GitHub repository and choose **Add file > Upload files**.
3. Upload the revised `dashboard.py`, `README.md`, `requirements.txt` and this `UPDATE_GUIDE.md` into the repository root. Upload the files themselves, not the enclosing folder. The existing CSV files are unchanged and do not need to be replaced.
4. Review the filenames and commit the changes with a message such as `Update English analytics portfolio and programme attribution`.
5. Open your existing Streamlit deployment. If it tracks this repository and branch, it should rebuild after the commit. Check its deployment status or logs if the update does not appear.
6. Verify all three tabs, clear the year and segment filters, choose 2018Q3, and check the GitHub link and summary download.

Do not rename the repository, change the Streamlit URL or change the entry point from `dashboard.py` for this update.

## Changes included

- English interface, chart labels, recommendations and documentation.
- Author identification and DBS Foundation Coding Camp with Dicoding attribution.
- Data-derived full-dataset business overview; tab filters remain independent.
- Empty-filter prompts and filter-aware delivery findings.
- RFM summaries recomputed from customer rows, with a downloadable aggregate table.
- Explicit limitations for causal interpretation, partial quarters, delivery-day rounding and precomputed RFM assignments.
- Matplotlib figures closed after rendering to avoid accumulating open figures during repeated use.

## Before publishing

Confirm the official wording of your training programme and personal contribution. Add the original analysis notebook later if you want readers to reproduce source cleaning and RFM scoring. Do not invent missing thresholds or a recency date.

The charts and arithmetic can be checked against the prepared CSVs. The original Olist cleaning and segment-scoring pipeline cannot be audited without the source notebook and original tables.
