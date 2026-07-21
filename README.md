# Brazilian E-Commerce Analytics Dashboard

Dashboard interaktif untuk menganalisis:

- ketepatan pengiriman dan skor ulasan;
- kinerja kategori produk;
- segmentasi pelanggan menggunakan RFM.

## Menjalankan Dashboard

### 1. Instal dependensi

~~~bash
pip install -r requirements.txt
~~~

### 2. Jalankan aplikasi

~~~bash
streamlit run dashboard.py
~~~

## Dataset

Brazilian E-Commerce Public Dataset by Olist.

## Periode Analisis

Analisis mencakup transaksi dari Januari 2017 hingga 29 Agustus 2018.

Data 2018Q3 merupakan kuartal parsial karena hanya tersedia hingga 29 Agustus 2018.

## Fitur Dashboard

- Pengiriman dan ulasan pelanggan
- Kinerja kategori produk
- Segmentasi pelanggan menggunakan RFM

## Library Utama

- Streamlit
- pandas
- NumPy
- Matplotlib
- seaborn
