"""Olist portfolio dashboard. Run with: streamlit run dashboard.py."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from matplotlib.ticker import FuncFormatter, MaxNLocator

BASE_DIR = Path(__file__).resolve().parent
GITHUB_URL = 'https://github.com/ismud30/Repository-name-olist-ecommerce-dashboard'
SEGMENTS = ['Champions', 'Loyal Customers', 'Potential Loyalists',
            'Recent Customers', 'At Risk', 'Hibernating']
COLORS = dict(zip(SEGMENTS, ['#238678', '#65AD99', '#647FB3', '#D8B75A', '#D17760', '#9AA6AF']))
STATUS = ['On time', 'Late']
st.set_page_config(page_title='Olist | Delivery and Customer Analytics', page_icon='📊', layout='wide')
sns.set_theme(style='whitegrid', font_scale=1.0)


def money(value):
    if abs(value) >= 1_000_000:
        return f'R$ {value / 1_000_000:,.2f}M'
    if abs(value) >= 1_000:
        return f'R$ {value / 1_000:,.1f}K'
    return f'R$ {value:,.2f}'


@st.cache_data
def load_data():
    delivery = pd.read_csv(BASE_DIR / 'delivery_review_data.csv', parse_dates=[
        'order_purchase_timestamp', 'actual_delivery_date', 'estimated_delivery_date'])
    category = pd.read_csv(BASE_DIR / 'quarterly_category_data.csv').rename(columns={
        'nilai_penjualan': 'product_sales', 'jumlah_pesanan': 'orders', 'jumlah_item': 'items'})
    rfm = pd.read_csv(BASE_DIR / 'rfm_customer_data.csv')
    if delivery.order_id.duplicated().any() or rfm.customer_unique_id.duplicated().any():
        raise ValueError('Duplicate order or customer IDs found in the prepared data.')
    delivery['delivery_status'] = delivery.delivery_status.replace({
        'Tepat Waktu': 'On time', 'Terlambat': 'Late'})
    if not delivery.delivery_status.isin(STATUS).all():
        raise ValueError('Unexpected delivery status in the prepared data.')
    return delivery, category, rfm


def segment_summary(data):
    # Recompute every summary from customer rows, avoiding stale summary CSV totals.
    return data.groupby('customer_segment').agg(
        Customers=('customer_unique_id', 'nunique'),
        Recency=('recency', 'mean'), Frequency=('frequency', 'mean'),
        Average_monetary=('monetary', 'mean'), Monetary=('monetary', 'sum')
    ).reindex([s for s in SEGMENTS if s in data.customer_segment.unique()])


def show_plot(fig):
    fig.tight_layout()
    st.pyplot(fig, width='stretch')
    plt.close(fig)


def delivery_tab(data):
    st.subheader('Delivery performance and customer reviews')
    st.write('How do review scores differ between orders delivered on time and orders delivered late?')
    years = sorted(data.order_purchase_timestamp.dt.year.unique().tolist())
    selected = st.multiselect('Order year', years, default=years, key='delivery_year_filter')
    if not selected:
        st.info('Select at least one order year to display results.')
        return
    data = data.loc[data.order_purchase_timestamp.dt.year.isin(selected)].copy()
    late = data.loc[data.delivery_status.eq('Late')]
    cols = st.columns(4)
    cols[0].metric('Orders analysed', f'{data.order_id.nunique():,}')
    cols[1].metric('Average review score', f'{data.review_score.mean():.2f} / 5')
    cols[2].metric('Late delivery rate', f'{len(late) / len(data):.2%}')
    delay = late.delivery_difference_days.mean()
    cols[3].metric('Average delay of late orders', f'{delay:.2f} days' if pd.notna(delay) else 'N/A')
    st.caption('Metrics and charts below follow the selected order years. Late means the supplied whole-day delay is greater than zero.')
    summary = data.groupby('delivery_status').review_score.agg(['mean', 'size']).reindex(STATUS).dropna()
    a, b = st.columns(2)
    with a:
        fig, ax = plt.subplots(figsize=(6.3, 4.2))
        bars = ax.bar(summary.index, summary['mean'], color=[{'On time':'#2E86AB','Late':'#D17760'}[s] for s in summary.index])
        ax.bar_label(bars, fmt='%.2f', padding=4, fontweight='bold')
        ax.set(title='Average review score', ylabel='Review score (1–5)', ylim=(0, 5.5))
        sns.despine(ax=ax)
        show_plot(fig)
    with b:
        groups = data.review_score.map({1:'Negative (1–2)',2:'Negative (1–2)',3:'Neutral (3)',4:'Positive (4–5)',5:'Positive (4–5)'})
        distribution = pd.crosstab(data.delivery_status, groups, normalize='index').mul(100)
        distribution = distribution.reindex(index=summary.index, columns=['Negative (1–2)','Neutral (3)','Positive (4–5)'], fill_value=0)
        fig, ax = plt.subplots(figsize=(6.3, 4.2))
        distribution.plot.bar(stacked=True, color=['#D17760','#D8B75A','#238678'], ax=ax, rot=0)
        for bars in ax.containers:
            ax.bar_label(bars, labels=[f'{v:.1f}%' if v >= 5 else '' for v in bars.datavalues], label_type='center', fontsize=9)
        ax.set(title='Review mix by delivery status', xlabel='', ylabel='Share of reviews (%)', ylim=(0,100))
        ax.legend(loc='upper center', bbox_to_anchor=(.5,-.12), ncol=3, fontsize=8, frameon=False)
        sns.despine(ax=ax)
        show_plot(fig)
    if all(s in summary.index for s in STATUS):
        gap = summary.loc['On time','mean'] - summary.loc['Late','mean']
        st.markdown(f'**Finding:** On-time orders average **{summary.loc["On time","mean"]:.2f}/5**, compared with '
                    f'**{summary.loc["Late","mean"]:.2f}/5** for late orders, a gap of **{gap:.2f} points** in this selection.')
    st.markdown('**Suggested next step:** Investigate where late deliveries concentrate and test earlier customer notifications or service-recovery actions. These are proposed actions, not measured improvements.')
    st.caption('The comparison describes an association, not a causal effect. Product quality, seller performance and other factors may also affect reviews. Results cover the supplied reviewed-order sample. The original classification floors elapsed time to whole days; arrivals less than 24 hours after the estimated timestamp can remain classified as on time.')


def category_tab(data):
    st.subheader('Product category performance')
    st.write('Which categories lead by product sales value and order count?')
    selected = st.selectbox('Quarter', ['All quarters'] + sorted(data.quarter.unique()), key='category_quarter_filter')
    top_n = st.slider('Number of categories', 5, 15, 10, key='category_top_n')
    filtered = data if selected == 'All quarters' else data.loc[data.quarter.eq(selected)]
    grouped = filtered.groupby('product_category_name_english')[['product_sales','orders','items']].sum()
    grouped.index = grouped.index.str.replace('_',' ').str.title()
    cols = st.columns(3)
    cols[0].metric('Product sales value', money(grouped.product_sales.sum()))
    cols[1].metric('Leading category by sales', grouped.product_sales.idxmax())
    cols[2].metric('Leading category by orders', grouped.orders.idxmax())
    if selected in ['All quarters', '2018Q3']:
        st.warning('2018Q3 is partial: the prepared analysis ends on 29 August 2018. Do not compare it with full quarters as if coverage were equal.')
    for col, field, title, color in zip(st.columns(2), ['product_sales','orders'],
            ['Product sales value','Order count'], ['#238678','#647FB3']):
        with col:
            ranked = grouped.nlargest(top_n, field).sort_values(field)
            fig, ax = plt.subplots(figsize=(7, 5.6))
            ax.barh(ranked.index, ranked[field], color=color)
            ax.set(title=f'Top {len(ranked)} categories by {title.lower()}', xlabel='BRL' if field == 'product_sales' else 'Orders')
            ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p: f'{v / 1_000_000:.1f}M' if abs(v) >= 1_000_000 else f'{v / 1_000:.0f}K') if field == 'product_sales' else FuncFormatter(lambda v,p: f'{v:,.0f}'))
            ax.xaxis.set_major_locator(MaxNLocator(nbins=5))
            sns.despine(ax=ax)
            show_plot(fig)
    st.markdown('**Suggested use:** Compare value and volume leaders when prioritising category-level planning. Sales alone do not establish profitability; costs, margins and service requirements are not available here.')
    st.caption('Product sales exclude freight. Category order counts must not be added to obtain unique platform orders: one order can contain multiple categories. Values come from the supplied quarterly aggregate.')


def rfm_tab(data):
    st.subheader('Customer segmentation')
    st.write('RFM summarises recency (days since last purchase), frequency (order count) and monetary value (recorded customer transaction value).')
    selected = st.multiselect('Customer segments', SEGMENTS, default=SEGMENTS, key='rfm_segment_filter')
    if not selected:
        st.info('Select at least one customer segment to display results.')
        return
    filtered = data.loc[data.customer_segment.isin(selected)]
    summary = segment_summary(filtered)
    cols = st.columns(4)
    cols[0].metric('Customers', f'{len(filtered):,}')
    cols[1].metric('Recorded monetary value', money(filtered.monetary.sum()))
    cols[2].metric('Average recency', f'{filtered.recency.mean():.1f} days')
    cols[3].metric('Orders per customer', f'{filtered.frequency.mean():.2f}')
    for col, field, title in zip(st.columns(2), ['Customers','Monetary'], ['Customers by segment','Monetary value by segment']):
        with col:
            ranked = summary.sort_values(field)
            fig, ax = plt.subplots(figsize=(6.5,4.5))
            ax.barh(ranked.index,ranked[field],color=[COLORS[s] for s in ranked.index])
            ax.set(title=title, xlabel='Customers' if field == 'Customers' else 'Recorded value (BRL)')
            ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p: f'{v:,.0f}') if field == 'Customers' else FuncFormatter(lambda v,p: f'{v / 1_000_000:.1f}M' if abs(v) >= 1_000_000 else f'{v / 1_000:.0f}K'))
            ax.xaxis.set_major_locator(MaxNLocator(nbins=5))
            sns.despine(ax=ax)
            show_plot(fig)
    st.markdown('**Segment comparison**')
    table = summary.rename(columns={'Recency':'Average recency (days)', 'Frequency':'Orders per customer',
        'Average_monetary':'Average monetary (BRL)', 'Monetary':'Total monetary (BRL)'})
    st.dataframe(table.style.format({'Customers':'{:,.0f}', 'Average recency (days)':'{:.1f}',
        'Orders per customer':'{:.2f}', 'Average monetary (BRL)':'{:,.2f}', 'Total monetary (BRL)':'{:,.2f}'}), width='stretch')
    if 'At Risk' in selected:
        st.markdown('**At Risk — proposed action:** Investigate inactivity and test a small reactivation campaign before committing a larger budget.')
    if 'Potential Loyalists' in selected:
        st.markdown('**Potential Loyalists — proposed action:** Test follow-up messaging or an offer for a second purchase, and evaluate incremental repeat orders.')
    one_order = data.frequency.eq(1).mean()
    st.caption(f'In the full customer dataset, {one_order:.1%} have only one recorded order. Segment names are descriptive labels, not proof of loyalty or future purchasing behaviour. Monetary value is historical, not customer lifetime value or forecast revenue.')
    with st.expander('RFM methodology and limitations'):
        st.write('The supplied customer table contains precomputed R, F and M scores and segment labels. This dashboard retains those assignments and recomputes segment summaries from customer rows. The source notebook, score thresholds, segment assignment rules and exact recency reference date were not included in this repository. They have not been reconstructed or independently validated.')
        st.write('RFM monetary value and category product sales have different totals. The available exports do not establish identical populations or value definitions, so these totals must not be treated as interchangeable. Recency describes the historical snapshot, not days since purchase today.')
    st.download_button('Download segment summary (CSV)', table.to_csv().encode('utf-8'),
                       'olist_segment_summary.csv', 'text/csv')


def main():
    try:
        delivery, category, rfm = load_data()
    except (OSError, ValueError, KeyError) as error:
        st.error(f'Unable to load the prepared datasets: {error}')
        st.stop()
    st.title('Brazilian E-Commerce Analytics')
    st.write('Delivery performance, product demand and customer segmentation using the Olist public dataset.')
    st.caption('By Iskandar Muda | Learning portfolio developed through the DBS Foundation Coding Camp with Dicoding, Data Science learning path.')
    st.caption(f'Delivery sample: {delivery.order_purchase_timestamp.min():%d %b %Y}–{delivery.order_purchase_timestamp.max():%d %b %Y}. Historical analysis; not a live operational dashboard.')
    with st.sidebar:
        st.header('About this project')
        st.write('An individual learning portfolio exploring how delivery performance and customer data can inform operational and commercial decisions.')
        st.markdown('**Author:** Iskandar Muda\n\n**Training programme:** DBS Foundation Coding Camp with Dicoding — Data Science learning path.')
        st.markdown(f'[Source code on GitHub]({GITHUB_URL})')
        st.markdown('**Data source:** Brazilian E-Commerce Public Dataset by Olist.')
        st.caption('Educational analysis using public data. Not an official Olist dashboard; no endorsement by Olist, DBS Foundation or Dicoding is implied.')
    with st.expander('Business overview — full dataset', expanded=True):
        late_rate = delivery.delivery_status.eq('Late').mean()
        scores = delivery.groupby('delivery_status').review_score.mean()
        priority = rfm.loc[rfm.customer_segment.isin(['At Risk','Potential Loyalists']), 'monetary'].sum() / rfm.monetary.sum()
        st.markdown(f'- **Delivery:** {late_rate:.2%} of {len(delivery):,} analysed orders were late. Average review scores were {scores["On time"]:.2f}/5 for on-time orders and {scores["Late"]:.2f}/5 for late orders.\n'
                    f'- **Customer priorities:** At Risk and Potential Loyalists account for {priority:.1%} of recorded monetary value across {len(rfm):,} customers. This suggests groups to investigate, not guaranteed campaign returns.\n'
                    '- **Planning:** Explore category rankings by quarter to separate sales-value leaders from order-volume leaders.')
        st.caption('This overview always uses the full prepared datasets. Tab filters change only their own results. Recommendations are proposals; no deployed business impact is claimed.')
    tabs = st.tabs(['Delivery Performance','Product Categories','Customer Segmentation'])
    with tabs[0]: delivery_tab(delivery)
    with tabs[1]: category_tab(category)
    with tabs[2]: rfm_tab(rfm)
    st.divider()
    st.caption('Iskandar Muda | DBS Foundation Coding Camp with Dicoding | Educational portfolio using Olist public data')


if __name__ == '__main__':
    main()
