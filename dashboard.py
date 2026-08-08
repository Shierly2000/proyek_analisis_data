import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
import datetime as dt

# Konfigurasi Halaman
st.set_page_config(page_title="E-Commerce Dashboard", page_icon="📦", layout="wide")

sns.set_theme(style="darkgrid")

# Fungsi untuk memuat data
# Membutuhkan file main_data.csv di direktori yang sama
@st.cache_data
def load_data():
    try:
        df = pd.read_csv("main_data.csv")
    except FileNotFoundError:
        st.error("File main_data.csv tidak ditemukan. Pastikan Anda telah mengekspor dataset gabungan dari Jupyter Notebook ke file 'main_data.csv' di folder yang sama dengan dashboard.py.")
        return pd.DataFrame()

    # Ubah kolom waktu ke tipe datetime
    datetime_columns = ["order_purchase_timestamp", "order_delivered_customer_date", "order_estimated_delivery_date"]
    for col in datetime_columns:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col])

    # Hanya pertimbangkan pesanan yang benar-benar berstatus 'delivered'.
    # Pesanan yang batal/tidak pernah terkirim memiliki order_delivered_customer_date
    # kosong (NaT), sehingga delay-nya NaN. Karena NaN > 0 selalu False, baris tersebut
    # akan salah dilabel 'Tepat Waktu' jika difilter SESUDAH klasifikasi. Maka dari itu,
    # filter status dilakukan di sini, SEBELUM delivery_delay_days & delivery_status dihitung.
    if 'order_status' in df.columns:
        df = df[df['order_status'] == 'delivered'].copy()

    # Buat kolom delivery_status jika belum ada di main_data.csv
    if 'delivery_status' not in df.columns and 'order_delivered_customer_date' in df.columns and 'order_estimated_delivery_date' in df.columns:
        df['delivery_delay_days'] = (df['order_delivered_customer_date'] - df['order_estimated_delivery_date']).dt.days
        df['delivery_status'] = df['delivery_delay_days'].apply(lambda x: 'Terlambat' if x > 0 else 'Tepat Waktu')

    # Isi missing values pada nama kategori
    if 'product_category_name_english' in df.columns and 'product_category_name' in df.columns:
        df['product_category_name_english'] = df['product_category_name_english'].fillna(df['product_category_name'])
        
    return df

df = load_data()

if not df.empty:
    # --- Sidebar ---
    with st.sidebar:
        st.title("📦 E-Commerce Dashboard")
        st.markdown("**Shierly Susanti**")
        st.markdown("ID Dicoding: Shierly Susanti")
        st.markdown("---")
        st.markdown("Dashboard interaktif ini menyajikan analisis performa e-commerce berdasarkan data publik, mencakup:")
        st.markdown("- Dampak Keterlambatan Pengiriman")
        st.markdown("- Performa Kategori & Tren Pendapatan")
        st.markdown("- Analisis RFM Pelanggan")
        st.markdown("---")

        # --- Filter Interaktif ---
        st.subheader("🔍 Filter Data")

        min_date = df["order_purchase_timestamp"].min().date()
        max_date = df["order_purchase_timestamp"].max().date()

        date_range = st.date_input(
            "Rentang Tanggal Pembelian",
            value=[min_date, max_date],
            min_value=min_date,
            max_value=max_date,
        )
        # Jaga-jaga jika pengguna baru memilih 1 tanggal
        if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
            start_date, end_date = date_range
        else:
            start_date, end_date = min_date, max_date

        state_options = sorted(df["customer_state"].dropna().unique().tolist())
        selected_states = st.multiselect(
            "Negara Bagian (Customer State)",
            options=state_options,
            default=state_options,
        )

    # --- Terapkan Filter ke DataFrame ---
    df = df[
        (df["order_purchase_timestamp"].dt.date >= start_date)
        & (df["order_purchase_timestamp"].dt.date <= end_date)
        & (df["customer_state"].isin(selected_states))
    ]

    # --- Main Content ---
    st.title("E-Commerce Public Dataset Analysis 📊")
    st.caption(
        f"Menampilkan data pesanan dari **{start_date}** sampai **{end_date}** "
        f"untuk **{len(selected_states)}** negara bagian terpilih "
        f"({len(df):,} baris data)."
    )
    st.markdown("---")

    if df.empty:
        st.warning("Tidak ada data yang cocok dengan filter yang dipilih. Silakan ubah rentang tanggal atau negara bagian.")
        st.stop()

    # 1. Keterlambatan Pengiriman & Skor Ulasan
    st.header("1. Dampak Keterlambatan Pengiriman")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Rata-rata Skor Ulasan: Tepat Waktu vs Terlambat")
        if 'delivery_status' in df.columns and 'review_score' in df.columns:
            review_by_status = df.groupby('delivery_status')['review_score'].mean().reset_index()

            fig1, ax1 = plt.subplots(figsize=(8, 5))
            colors_status = ["#4C72B0", "#C44E52"]
            sns.barplot(
                x='delivery_status', 
                y='review_score', 
                data=review_by_status.sort_values(by='review_score', ascending=False), 
                palette=colors_status, 
                ax=ax1
            )
            ax1.set_ylim(0, 5)
            ax1.set_ylabel("Rata-rata Review Score (1-5)")
            ax1.set_xlabel("Status Pengiriman")
            
            for p in ax1.patches:
                ax1.annotate(format(p.get_height(), '.2f'),
                             (p.get_x() + p.get_width() / 2., p.get_height()),
                             ha='center', va='center',
                             xytext=(0, 9), textcoords='offset points',
                             fontsize=12, fontweight='bold')
            st.pyplot(fig1)
        else:
            st.warning("Data status pengiriman atau review score tidak tersedia.")

    with col2:
        st.subheader("Top 5 Negara Bagian dengan Keterlambatan Tertinggi")
        if 'delivery_status' in df.columns and 'customer_state' in df.columns:
            late_df = df[df['delivery_status'] == 'Terlambat']
            late_by_state = late_df.groupby('customer_state')['order_id'].count().reset_index()
            late_by_state = late_by_state.rename(columns={'order_id': 'late_count'}).sort_values(by='late_count', ascending=False).head(5)

            fig2, ax2 = plt.subplots(figsize=(8, 5))
            sns.barplot(x='late_count', y='customer_state', data=late_by_state, palette="Reds_r", ax=ax2)
            ax2.set_xlabel("Jumlah Pesanan Terlambat")
            ax2.set_ylabel("Negara Bagian (State)")
            st.pyplot(fig2)
        else:
            st.warning("Data negara bagian pelanggan tidak tersedia.")

    st.markdown("---")

    # 2. Performa Kategori & Tren Pendapatan Q4 2017
    st.header("2. Performa Kategori & Tren Pendapatan (Q4 2017)")

    if 'order_purchase_timestamp' in df.columns and 'order_status' in df.columns and 'price' in df.columns and 'product_category_name_english' in df.columns:
        q4_mask = (df['order_purchase_timestamp'] >= '2017-10-01') & (df['order_purchase_timestamp'] <= '2017-12-31') & (df['order_status'] == 'delivered')
        q4_df = df[q4_mask].copy()

        if not q4_df.empty:
            revenue_by_cat = q4_df.groupby('product_category_name_english')['price'].sum().reset_index()
            revenue_by_cat = revenue_by_cat.rename(columns={'price': 'total_revenue'}).sort_values(by='total_revenue', ascending=False)

            col3, col4 = st.columns(2)

            with col3:
                st.subheader("Top 5 Kategori (Revenue Tertinggi)")
                fig3, ax3 = plt.subplots(figsize=(8, 5))
                sns.barplot(x='total_revenue', y='product_category_name_english', data=revenue_by_cat.head(5), palette='viridis', ax=ax3)
                ax3.set_xlabel("Total Revenue (BRL)")
                ax3.set_ylabel("Kategori Produk")
                st.pyplot(fig3)

            with col4:
                st.subheader("Top 5 Kategori (Revenue Terendah)")
                fig4, ax4 = plt.subplots(figsize=(8, 5))
                sns.barplot(x='total_revenue', y='product_category_name_english', data=revenue_by_cat.tail(5), palette='magma', ax=ax4)
                ax4.set_xlabel("Total Revenue (BRL)")
                ax4.set_ylabel("")
                st.pyplot(fig4)

            st.subheader("Tren Pendapatan Bulanan (Q4 2017)")
            q4_df['purchase_month'] = q4_df['order_purchase_timestamp'].dt.to_period('M').dt.to_timestamp()
            monthly_rev = q4_df.groupby('purchase_month')['price'].sum().reset_index()
            monthly_rev = monthly_rev.rename(columns={'price': 'total_revenue'})

            fig5, ax5 = plt.subplots(figsize=(12, 4))
            sns.lineplot(x='purchase_month', y='total_revenue', data=monthly_rev, marker='o', linewidth=3, markersize=8, color='#2ca02c', ax=ax5)
            ax5.set_xlabel("Bulan")
            ax5.set_ylabel("Total Revenue (BRL)")
            ax5.set_xticks(monthly_rev['purchase_month'])
            ax5.set_xticklabels([m.strftime('%B %Y') for m in monthly_rev['purchase_month']])
            st.pyplot(fig5)
        else:
            st.info("Data untuk periode Q4 2017 tidak ditemukan.")
    else:
        st.warning("Data yang diperlukan untuk analisis Q4 2017 tidak lengkap.")

    st.markdown("---")

    # 3. RFM Analysis
    st.header("3. RFM Analysis - Best Customers")

    if 'customer_unique_id' in df.columns and 'order_purchase_timestamp' in df.columns and 'order_id' in df.columns and 'price' in df.columns:
        recent_date = df['order_purchase_timestamp'].max() + dt.timedelta(days=1)
        rfm = df.groupby('customer_unique_id').agg({
            'order_purchase_timestamp': lambda x: (recent_date - x.max()).days,
            'order_id': 'nunique',
            'price': 'sum'
        }).reset_index()

        rfm.rename(columns={
            'order_purchase_timestamp': 'Recency',
            'order_id': 'Frequency',
            'price': 'Monetary'
        }, inplace=True)

        col5, col6, col7 = st.columns(3)
        colors = ["#4C72B0"] * 5

        with col5:
            st.subheader("By Recency")
            recency_df = rfm.sort_values(by="Recency", ascending=True).head(5)
            fig6, ax6 = plt.subplots(figsize=(6, 4))
            sns.barplot(y="Recency", x="customer_unique_id", data=recency_df, palette=colors, ax=ax6)
            ax6.set_ylabel("Days Since Last Purchase")
            ax6.set_xlabel("Customer Unique ID")
            ax6.set_xticklabels([f"{uid[:6]}..." for uid in recency_df['customer_unique_id']], rotation=45)
            st.pyplot(fig6)

        with col6:
            st.subheader("By Frequency")
            frequency_df = rfm.sort_values(by="Frequency", ascending=False).head(5)
            fig7, ax7 = plt.subplots(figsize=(6, 4))
            sns.barplot(y="Frequency", x="customer_unique_id", data=frequency_df, palette=colors, ax=ax7)
            ax7.set_ylabel("Number of Transactions")
            ax7.set_xlabel("Customer Unique ID")
            ax7.set_xticklabels([f"{uid[:6]}..." for uid in frequency_df['customer_unique_id']], rotation=45)
            st.pyplot(fig7)

        with col7:
            st.subheader("By Monetary")
            monetary_df = rfm.sort_values(by="Monetary", ascending=False).head(5)
            fig8, ax8 = plt.subplots(figsize=(6, 4))
            sns.barplot(y="Monetary", x="customer_unique_id", data=monetary_df, palette=colors, ax=ax8)
            ax8.set_ylabel("Total Spent (BRL)")
            ax8.set_xlabel("Customer Unique ID")
            ax8.set_xticklabels([f"{uid[:6]}..." for uid in monetary_df['customer_unique_id']], rotation=45)
            st.pyplot(fig8)
    else:
        st.warning("Data yang diperlukan untuk analisis RFM tidak lengkap.")

    st.caption("Dicoding Collection Dashboard - Proyek Analisis Data E-Commerce")
