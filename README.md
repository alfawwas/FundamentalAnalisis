# Proyek Analisis Data: Bike Sharing Dataset

Analisis data penyewaan sepeda Capital Bikeshare (Washington D.C., 2011-2012) beserta dashboard interaktif menggunakan Streamlit.

## Pertanyaan Bisnis

1. Pada jam berapa puncak penyewaan terjadi pada hari kerja vs akhir pekan/libur sepanjang 2012, dan berapa kontribusi 3 jam tersibuk?
2. Berapa persen penurunan penyewaan saat cuaca buruk dibanding cerah, dan musim apa yang tertinggi/terendah sepanjang 2012?

## Setup Environment

Disarankan memakai Python 3.9 atau lebih baru.

```
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
```

## Menjalankan Dashboard

Dari folder `submission`:

```
streamlit run dashboard/dashboard.py
```

Dashboard akan terbuka di browser pada `http://localhost:8501`. Gunakan filter **Rentang Waktu** di sidebar (bawaan: 1 Januari - 31 Desember 2012). Pilih tanggal awal dan tanggal akhir pada kalender.

## Menjalankan Notebook

Buka `notebook.ipynb` di Jupyter atau Google Colab. Letakkan `day.csv` dan `hour.csv` di folder `data/`. Bagian Cleaning Data menghasilkan `main_data.csv` dan `main_data_day.csv` ke folder `dashboard/`.
