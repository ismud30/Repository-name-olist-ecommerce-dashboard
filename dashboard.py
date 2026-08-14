
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from matplotlib.ticker import FuncFormatter

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid")


# =========================================================
# PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="Brazilian E-Commerce Analytics Dashboard",
    page_icon="🛒",
    layout="wide"
)


# =========================================================
# HELPER FUNCTIONS
# =========================================================
BASE_DIR = Path(__file__).resolve().parent


@st.cache_data
def load_data():
    """Memuat seluruh dataset yang digunakan dashboard."""

    delivery_df = pd.read_csv(
        BASE_DIR / "delivery_review_data.csv",
        parse_dates=[
            "order_purchase_timestamp",
            "actual_delivery_date",
            "estimated_delivery_date"
        ]
    )

    category_df = pd.read_csv(
        BASE_DIR / "quarterly_category_data.csv"
    )

    rfm_df = pd.read_csv(
        BASE_DIR / "rfm_customer_data.csv"
    )

    rfm_summary_df = pd.read_csv(
        BASE_DIR / "rfm_segment_summary.csv"
    )

    return (
        delivery_df,
        category_df,
        rfm_df,
        rfm_summary_df
    )


def format_integer(value):
    """Memformat bilangan bulat dengan pemisah ribuan."""
    return f"{int(value):,}"


def format_brl(value):
    """Memformat nilai dalam Brazilian Real."""
    if value >= 1_000_000:
        return f"R$ {value / 1_000_000:.2f}M"

    if value >= 1_000:
        return f"R$ {value / 1_000:.1f}K"

    return f"R$ {value:,.2f}"


def readable_category_name(series):
    """Mengubah nama kategori menjadi lebih mudah dibaca."""
    return (
        series
        .fillna("Unknown")
        .str.replace("_", " ", regex=False)
        .str.title()
    )


# =========================================================
# LOAD DATA
# =========================================================
(
    delivery_df,
    category_df,
    rfm_df,
    rfm_summary_df
) = load_data()


# =========================================================
# COLOR PALETTES
# =========================================================
delivery_colors = {
    "Tepat Waktu": "#2E86AB",
    "Terlambat": "#E76F51"
}

segment_colors = {
    "Champions": "#2A9D8F",
    "Loyal Customers": "#66C2A5",
    "Potential Loyalists": "#8DA0CB",
    "Recent Customers": "#E9C46A",
    "At Risk": "#E76F51",
    "Hibernating": "#A9A9A9"
}


# =========================================================
# DASHBOARD HEADER
# =========================================================
st.title("🛒 Brazilian E-Commerce Analytics Dashboard")

st.markdown(
    """
Dashboard interaktif ini menyajikan hasil analisis
**ketepatan pengiriman dan skor ulasan**,
**kinerja kategori produk**, serta
**segmentasi pelanggan menggunakan RFM**
pada Brazilian E-Commerce Public Dataset by Olist.
"""
)

st.caption(
    "Periode analisis utama: 5 Januari 2017–29 Agustus 2018. "
    "Data 2018Q3 merupakan kuartal parsial."
)


# =========================================================
# SIDEBAR
# =========================================================
with st.sidebar:

    st.header("Tentang Dashboard")

    st.markdown(
        """
**Pertanyaan Bisnis 1**

Bagaimana perbedaan skor ulasan antara pesanan yang tiba
tepat waktu dan terlambat?

**Pertanyaan Bisnis 2**

Kategori produk mana yang memiliki nilai penjualan dan
jumlah pesanan tertinggi pada setiap kuartal?

**Analisis Lanjutan**

Segmentasi pelanggan menggunakan metode **RFM**
untuk menentukan prioritas retensi dan loyalitas.
"""
    )

    st.divider()

    st.markdown(
        """
**Sumber Data**

Brazilian E-Commerce Public Dataset by Olist
"""
    )


# =========================================================
# DASHBOARD TABS
# =========================================================
tab_delivery, tab_category, tab_rfm = st.tabs(
    [
        "🚚 Pertanyaan 1 — Pengiriman & Ulasan",
        "📦 Pertanyaan 2 — Kategori Produk",
        "👥 Analisis Lanjutan — RFM"
    ]
)


# =========================================================
# TAB 1 — DELIVERY & REVIEW
# =========================================================
with tab_delivery:

    st.subheader(
        "Ketepatan Pengiriman dan Skor Ulasan Pelanggan"
    )

    st.markdown(
        """
Analisis ini membandingkan pengalaman pelanggan pada
pesanan yang tiba **tepat waktu** dan **terlambat**.
"""
    )

    available_years = sorted(
        delivery_df[
            "order_purchase_timestamp"
        ]
        .dt.year
        .dropna()
        .unique()
        .tolist()
    )

    selected_years = st.multiselect(
        "Pilih tahun transaksi",
        options=available_years,
        default=available_years,
        key="delivery_year_filter"
    )

    if selected_years:
        delivery_filtered_df = (
            delivery_df[
                delivery_df[
                    "order_purchase_timestamp"
                ]
                .dt.year
                .isin(selected_years)
            ]
            .copy()
        )
    else:
        delivery_filtered_df = delivery_df.copy()


    # =====================================================
    # METRICS
    # =====================================================
    total_orders = (
        delivery_filtered_df[
            "order_id"
        ].nunique()
    )

    average_review = (
        delivery_filtered_df[
            "review_score"
        ].mean()
    )

    late_orders = (
        delivery_filtered_df[
            "delivery_status"
        ]
        .eq("Terlambat")
        .sum()
    )

    late_rate = (
        late_orders / total_orders * 100
        if total_orders > 0
        else 0
    )

    average_delay_late = (
        delivery_filtered_df.loc[
            delivery_filtered_df[
                "delivery_status"
            ].eq("Terlambat"),
            "delivery_difference_days"
        ]
        .mean()
    )

    metric_1, metric_2, metric_3, metric_4 = (
        st.columns(4)
    )

    metric_1.metric(
        "Jumlah Pesanan",
        format_integer(total_orders)
    )

    metric_2.metric(
        "Rata-rata Skor Ulasan",
        f"{average_review:.2f}"
    )

    metric_3.metric(
        "Tingkat Keterlambatan",
        f"{late_rate:.2f}%"
    )

    metric_4.metric(
        "Rata-rata Keterlambatan",
        (
            f"{average_delay_late:.2f} hari"
            if pd.notna(average_delay_late)
            else "-"
        )
    )


    # =====================================================
    # SUMMARY
    # =====================================================
    delivery_summary_df = (
        delivery_filtered_df
        .groupby(
            "delivery_status",
            as_index=False
        )
        .agg(
            jumlah_pesanan=(
                "order_id",
                "nunique"
            ),
            rata_rata_skor=(
                "review_score",
                "mean"
            )
        )
    )

    status_order = [
        status
        for status in [
            "Tepat Waktu",
            "Terlambat"
        ]
        if status
        in delivery_summary_df[
            "delivery_status"
        ].values
    ]

    delivery_summary_df[
        "delivery_status"
    ] = pd.Categorical(
        delivery_summary_df[
            "delivery_status"
        ],
        categories=status_order,
        ordered=True
    )

    delivery_summary_df = (
        delivery_summary_df
        .sort_values(
            "delivery_status"
        )
    )


    # =====================================================
    # CHARTS
    # =====================================================
    chart_1, chart_2 = st.columns(2)

    with chart_1:

        fig, ax = plt.subplots(
            figsize=(7, 5)
        )

        sns.barplot(
            data=delivery_summary_df,
            x="delivery_status",
            y="rata_rata_skor",
            hue="delivery_status",
            palette=delivery_colors,
            legend=False,
            ax=ax
        )

        for index, row in (
            delivery_summary_df
            .reset_index(drop=True)
            .iterrows()
        ):
            ax.text(
                index,
                row["rata_rata_skor"] + 0.08,
                f'{row["rata_rata_skor"]:.2f}',
                ha="center",
                fontweight="bold"
            )

        ax.set_title(
            "Rata-rata Skor Ulasan"
        )

        ax.set_xlabel(
            "Status Pengiriman"
        )

        ax.set_ylabel(
            "Rata-rata Skor"
        )

        ax.set_ylim(0, 5)

        sns.despine(ax=ax)

        st.pyplot(
            fig,
            use_container_width=True
        )


    with chart_2:

        review_distribution_df = (
            pd.crosstab(
                delivery_filtered_df[
                    "delivery_status"
                ],
                delivery_filtered_df[
                    "review_score"
                ],
                normalize="index"
            )
            .mul(100)
        )

        grouped_review_df = pd.DataFrame(
            index=review_distribution_df.index
        )

        grouped_review_df[
            "Negatif (1–2)"
        ] = (
            review_distribution_df.get(1, 0)
            + review_distribution_df.get(2, 0)
        )

        grouped_review_df[
            "Netral (3)"
        ] = (
            review_distribution_df.get(3, 0)
        )

        grouped_review_df[
            "Positif (4–5)"
        ] = (
            review_distribution_df.get(4, 0)
            + review_distribution_df.get(5, 0)
        )

        grouped_review_df = (
            grouped_review_df
            .reindex(status_order)
        )

        fig, ax = plt.subplots(
            figsize=(7, 5)
        )

        grouped_review_df.plot(
            kind="bar",
            stacked=True,
            color=[
                "#E76F51",
                "#E9C46A",
                "#2A9D8F"
            ],
            ax=ax
        )

        for container in ax.containers:

            labels = [
                f"{value:.1f}%"
                if value >= 5
                else ""
                for value
                in container.datavalues
            ]

            ax.bar_label(
                container,
                labels=labels,
                label_type="center",
                fontsize=8,
                fontweight="bold"
            )

        ax.set_title(
            "Distribusi Kelompok Skor Ulasan"
        )

        ax.set_xlabel(
            "Status Pengiriman"
        )

        ax.set_ylabel(
            "Persentase Ulasan (%)"
        )

        ax.set_ylim(0, 100)

        ax.tick_params(
            axis="x",
            rotation=0
        )

        ax.legend(
            title="Kelompok Skor",
            loc="lower center",
            bbox_to_anchor=(0.5, -0.35),
            ncol=3
        )

        sns.despine(ax=ax)

        st.pyplot(
            fig,
            use_container_width=True
        )


    st.info(
        "Pesanan terlambat merupakan kelompok prioritas "
        "perbaikan karena memiliki rata-rata skor ulasan "
        "dan proporsi ulasan positif yang jauh lebih rendah."
    )


# =========================================================
# TAB 2 — PRODUCT CATEGORY
# =========================================================
with tab_category:

    st.subheader(
        "Kinerja Kategori Produk"
    )

    st.markdown(
        """
Analisis ini membandingkan kategori berdasarkan
**nilai penjualan** dan **jumlah pesanan**
pada setiap kuartal.
"""
    )

    available_quarters = sorted(
        category_df[
            "quarter"
        ]
        .dropna()
        .unique()
        .tolist()
    )

    quarter_options = (
        ["Semua Kuartal"]
        + available_quarters
    )

    selected_quarter = st.selectbox(
        "Pilih periode kuartal",
        options=quarter_options,
        key="category_quarter_filter"
    )

    top_n = st.slider(
        "Jumlah kategori yang ditampilkan",
        min_value=5,
        max_value=15,
        value=10,
        step=1
    )


    if selected_quarter == "Semua Kuartal":

        category_filtered_df = (
            category_df
            .groupby(
                "product_category_name_english",
                as_index=False
            )
            .agg(
                nilai_penjualan=(
                    "nilai_penjualan",
                    "sum"
                ),
                jumlah_pesanan=(
                    "jumlah_pesanan",
                    "sum"
                ),
                jumlah_item=(
                    "jumlah_item",
                    "sum"
                )
            )
        )

        period_label = "Seluruh Periode"

    else:

        category_filtered_df = (
            category_df[
                category_df[
                    "quarter"
                ].eq(selected_quarter)
            ]
            .copy()
        )

        period_label = selected_quarter


    category_filtered_df[
        "category_label"
    ] = readable_category_name(
        category_filtered_df[
            "product_category_name_english"
        ]
    )


    # =====================================================
    # METRICS
    # =====================================================
    total_sales = (
        category_filtered_df[
            "nilai_penjualan"
        ].sum()
    )

    top_sales_category = (
        category_filtered_df
        .sort_values(
            "nilai_penjualan",
            ascending=False
        )
        .iloc[0]
    )

    top_order_category = (
        category_filtered_df
        .sort_values(
            "jumlah_pesanan",
            ascending=False
        )
        .iloc[0]
    )

    category_metric_1, category_metric_2, category_metric_3 = (
        st.columns(3)
    )

    category_metric_1.metric(
        "Total Nilai Penjualan",
        format_brl(total_sales)
    )

    category_metric_2.metric(
        "Kategori Penjualan Tertinggi",
        top_sales_category[
            "category_label"
        ]
    )

    category_metric_2.caption(
        "Nilai penjualan: "
        + format_brl(
            top_sales_category[
                "nilai_penjualan"
            ]
        )
    )

    category_metric_3.metric(
        "Kategori Pesanan Tertinggi",
        top_order_category[
            "category_label"
        ]
    )

    category_metric_3.caption(
        "Jumlah pesanan: "
        + format_integer(
            top_order_category[
                "jumlah_pesanan"
            ]
        )
    )


    # =====================================================
    # CHART DATA
    # =====================================================
    top_sales_df = (
        category_filtered_df
        .nlargest(
            top_n,
            "nilai_penjualan"
        )
        .sort_values(
            "nilai_penjualan",
            ascending=True
        )
    )

    top_orders_df = (
        category_filtered_df
        .nlargest(
            top_n,
            "jumlah_pesanan"
        )
        .sort_values(
            "jumlah_pesanan",
            ascending=True
        )
    )


    # =====================================================
    # CHARTS
    # =====================================================
    category_chart_1, category_chart_2 = (
        st.columns(2)
    )

    with category_chart_1:

        fig, ax = plt.subplots(
            figsize=(8, 6)
        )

        sns.barplot(
            data=top_sales_df,
            x="nilai_penjualan",
            y="category_label",
            color="#2A9D8F",
            ax=ax
        )

        ax.set_title(
            f"Top {top_n} Nilai Penjualan — {period_label}"
        )

        ax.set_xlabel(
            "Nilai Penjualan"
        )

        ax.set_ylabel(
            "Kategori Produk"
        )

        ax.xaxis.set_major_formatter(
            FuncFormatter(
                lambda value, position:
                f"R$ {value / 1_000_000:.1f}M"
                if value >= 1_000_000
                else f"R$ {value / 1_000:.0f}K"
            )
        )

        sns.despine(ax=ax)

        st.pyplot(
            fig,
            use_container_width=True
        )


    with category_chart_2:

        fig, ax = plt.subplots(
            figsize=(8, 6)
        )

        sns.barplot(
            data=top_orders_df,
            x="jumlah_pesanan",
            y="category_label",
            color="#8DA0CB",
            ax=ax
        )

        ax.set_title(
            f"Top {top_n} Jumlah Pesanan — {period_label}"
        )

        ax.set_xlabel(
            "Jumlah Pesanan"
        )

        ax.set_ylabel(
            "Kategori Produk"
        )

        ax.xaxis.set_major_formatter(
            FuncFormatter(
                lambda value, position:
                f"{value:,.0f}"
            )
        )

        sns.despine(ax=ax)

        st.pyplot(
            fig,
            use_container_width=True
        )


    st.caption(
        "Nilai penjualan dihitung dari total harga produk "
        "dan tidak memasukkan biaya pengiriman."
    )

    if selected_quarter == "2018Q3":

        st.warning(
            "Data 2018Q3 hanya tersedia hingga "
            "29 Agustus 2018 sehingga kuartal tersebut "
            "belum lengkap."
        )


# =========================================================
# TAB 3 — RFM SEGMENTATION
# =========================================================
with tab_rfm:

    st.subheader(
        "Segmentasi Pelanggan Menggunakan RFM"
    )

    st.markdown(
        """
Analisis lanjutan RFM mengelompokkan pelanggan berdasarkan:

- **Recency:** waktu sejak transaksi terakhir.
- **Frequency:** jumlah pesanan pelanggan.
- **Monetary:** total nilai transaksi pelanggan.
"""
    )

    available_segments = (
        rfm_summary_df[
            "customer_segment"
        ]
        .tolist()
    )

    selected_segments = st.multiselect(
        "Pilih segmen pelanggan",
        options=available_segments,
        default=available_segments,
        key="rfm_segment_filter"
    )


    if selected_segments:

        rfm_filtered_df = (
            rfm_df[
                rfm_df[
                    "customer_segment"
                ].isin(selected_segments)
            ]
            .copy()
        )

        rfm_summary_filtered_df = (
            rfm_summary_df[
                rfm_summary_df[
                    "customer_segment"
                ].isin(selected_segments)
            ]
            .copy()
        )

    else:

        rfm_filtered_df = (
            rfm_df.copy()
        )

        rfm_summary_filtered_df = (
            rfm_summary_df.copy()
        )


    # =====================================================
    # METRICS
    # =====================================================
    total_customers = (
        rfm_filtered_df[
            "customer_unique_id"
        ].nunique()
    )

    total_monetary = (
        rfm_filtered_df[
            "monetary"
        ].sum()
    )

    average_recency = (
        rfm_filtered_df[
            "recency"
        ].mean()
    )

    average_frequency = (
        rfm_filtered_df[
            "frequency"
        ].mean()
    )

    rfm_metric_1, rfm_metric_2, rfm_metric_3, rfm_metric_4 = (
        st.columns(4)
    )

    rfm_metric_1.metric(
        "Jumlah Pelanggan",
        format_integer(total_customers)
    )

    rfm_metric_2.metric(
        "Total Monetary",
        format_brl(total_monetary)
    )

    rfm_metric_3.metric(
        "Rata-rata Recency",
        f"{average_recency:.2f} hari"
    )

    rfm_metric_4.metric(
        "Rata-rata Frequency",
        f"{average_frequency:.2f}"
    )


    # =====================================================
    # BAR CHARTS
    # =====================================================
    rfm_chart_1, rfm_chart_2 = (
        st.columns(2)
    )

    with rfm_chart_1:

        segment_count_df = (
            rfm_summary_filtered_df
            .sort_values(
                "jumlah_pelanggan",
                ascending=True
            )
        )

        bar_colors = (
            segment_count_df[
                "customer_segment"
            ]
            .map(segment_colors)
        )

        fig, ax = plt.subplots(
            figsize=(8, 6)
        )

        ax.barh(
            segment_count_df[
                "customer_segment"
            ],
            segment_count_df[
                "jumlah_pelanggan"
            ],
            color=bar_colors
        )

        ax.set_title(
            "Jumlah Pelanggan per Segmen"
        )

        ax.set_xlabel(
            "Jumlah Pelanggan"
        )

        ax.set_ylabel(
            "Segmen"
        )

        ax.xaxis.set_major_formatter(
            FuncFormatter(
                lambda value, position:
                f"{value:,.0f}"
            )
        )

        ax.grid(
            axis="x",
            linestyle="--",
            alpha=0.30
        )

        ax.grid(
            axis="y",
            visible=False
        )

        sns.despine(
            ax=ax,
            left=True
        )

        st.pyplot(
            fig,
            use_container_width=True
        )


    with rfm_chart_2:

        segment_monetary_df = (
            rfm_summary_filtered_df
            .sort_values(
                "total_monetary",
                ascending=True
            )
        )

        bar_colors = (
            segment_monetary_df[
                "customer_segment"
            ]
            .map(segment_colors)
        )

        fig, ax = plt.subplots(
            figsize=(8, 6)
        )

        ax.barh(
            segment_monetary_df[
                "customer_segment"
            ],
            segment_monetary_df[
                "total_monetary"
            ],
            color=bar_colors
        )

        ax.set_title(
            "Total Monetary per Segmen"
        )

        ax.set_xlabel(
            "Total Monetary"
        )

        ax.set_ylabel(
            "Segmen"
        )

        ax.xaxis.set_major_formatter(
            FuncFormatter(
                lambda value, position:
                f"R$ {value / 1_000_000:.1f}M"
            )
        )

        ax.grid(
            axis="x",
            linestyle="--",
            alpha=0.30
        )

        ax.grid(
            axis="y",
            visible=False
        )

        sns.despine(
            ax=ax,
            left=True
        )

        st.pyplot(
            fig,
            use_container_width=True
        )


    # =====================================================
    # PRIORITY MAP
    # =====================================================
    st.markdown(
        "#### Peta Prioritas Segmen"
    )

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    maximum_customers = (
        rfm_summary_filtered_df[
            "jumlah_pelanggan"
        ].max()
    )

    for _, row in (
        rfm_summary_filtered_df
        .iterrows()
    ):

        segment = row[
            "customer_segment"
        ]

        bubble_size = (
            row[
                "jumlah_pelanggan"
            ]
            / maximum_customers
            * 1600
            + 150
        )

        ax.scatter(
            row[
                "rata_rata_recency"
            ],
            row[
                "rata_rata_monetary"
            ],
            s=bubble_size,
            color=segment_colors.get(
                segment,
                "#A9A9A9"
            ),
            alpha=0.82,
            edgecolor="white",
            linewidth=1.3
        )

        ax.annotate(
            segment,
            (
                row[
                    "rata_rata_recency"
                ],
                row[
                    "rata_rata_monetary"
                ]
            ),
            xytext=(8, 8),
            textcoords="offset points",
            fontsize=9,
            fontweight="bold"
        )

    ax.set_title(
        "Recency dan Monetary Rata-rata per Segmen"
    )

    ax.set_xlabel(
        "Rata-rata Recency (Hari)"
    )

    ax.set_ylabel(
        "Rata-rata Monetary per Pelanggan"
    )

    ax.yaxis.set_major_formatter(
        FuncFormatter(
            lambda value, position:
            f"R$ {value:,.0f}"
        )
    )

    ax.grid(
        linestyle="--",
        alpha=0.25
    )

    sns.despine(ax=ax)

    st.pyplot(
        fig,
        use_container_width=True
    )


    st.info(
        "At Risk merupakan prioritas utama untuk reaktivasi, "
        "sedangkan Potential Loyalists merupakan prioritas "
        "untuk mendorong pembelian berikutnya dan "
        "pengembangan loyalitas."
    )


# =========================================================
# FOOTER
# =========================================================
st.divider()

st.caption(
    "Brazilian E-Commerce Public Dataset by Olist | "
    "Proyek Analisis Data"
)
