# Dicoding Collection Dashboard ✨

## Deskripsi Proyek
Proyek ini merupakan hasil analisis data e-commerce menggunakan [Olist E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Analisis dilakukan untuk menjawab dua pertanyaan bisnis berikut:

1. Berapa besar perbedaan rata-rata skor ulasan (review score) antara pesanan yang terlambat dibandingkan pesanan tepat waktu, dan di 5 negara bagian (state) mana keterlambatan ini paling sering terjadi selama tahun 2017-2018?
2. Kategori produk apa yang menyumbang total pendapatan (Total Revenue) tertinggi dan terendah selama kuartal terakhir tahun 2017 (Q4 2017), serta bagaimana tren pertumbuhan penjualannya secara bulanan pada periode tersebut?

Hasil analisis disajikan dalam bentuk notebook (`notebook.ipynb`) dan dashboard interaktif berbasis Streamlit (`dashboard.py`).

## Struktur File
```
├── dashboard.py          # Kode dashboard Streamlit
├── main_data.csv         # Dataset hasil pembersihan & penggabungan, dipakai oleh dashboard
├── requirements.txt      # Daftar dependency Python
└── README.md
```

## Setup Environment - Anaconda
```
conda create --name main-ds python=3.9
conda activate main-ds
pip install -r requirements.txt
```

## Setup Environment - Shell/Terminal
```
mkdir proyek_analisis_data
cd proyek_analisis_data
pipenv install
pipenv shell
pip install -r requirements.txt
```

## Run Streamlit App
```
streamlit run dashboard.py
```

## Dashboard Live
Dashboard sudah di-deploy dan dapat diakses melalui:
👉 https://shierlysusanti.streamlit.app/
