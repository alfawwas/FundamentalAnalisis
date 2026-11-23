from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title='Bike Sharing Dashboard', page_icon='🚲', layout='wide')

BASE_DIR = Path(__file__).parent
BIRU = '#72BCD4'
ABU = '#D3D3D3'
BIRU_TUA = '#1F4E79'
ORANYE = '#E08E0B'
URUT_MUSIM = ['Dingin', 'Semi', 'Panas', 'Gugur']
URUT_CUACA = ['Cerah', 'Berkabut/Berawan', 'Hujan/Salju Ringan', 'Hujan/Salju Lebat']


# ---------------------------------------------------------------- data
@st.cache_data
def load_data():
    df_hour = pd.read_csv(BASE_DIR / 'main_data.csv', parse_dates=['dteday'])
    df_day = pd.read_csv(BASE_DIR / 'main_data_day.csv', parse_dates=['dteday'])
    # Urutan kategori hilang saat disimpan ke CSV, jadi dibuat ulang di sini
    for df in (df_hour, df_day):
        df['musim'] = pd.Categorical(df['musim'], categories=URUT_MUSIM, ordered=True)
        df['cuaca'] = pd.Categorical(df['cuaca'], categories=URUT_CUACA, ordered=True)
    return df_hour, df_day


def rapikan(ax):
    ax.spines[['top', 'right']].set_visible(False)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f'{x:,.0f}'))


def bar_sorot(ax, labels, values, tambahan=None):
    """Batang dengan nilai tertinggi berwarna biru, sisanya abu-abu."""
    warna = [BIRU if v == max(values) else ABU for v in values]
    batang = ax.bar(range(len(values)), values, color=warna, width=0.6)
    for i, (b, v) in enumerate(zip(batang, values)):
        teks = f'{v:,.0f}' + (f'\n{tambahan[i]}' if tambahan and tambahan[i] else '')
        ax.text(b.get_x() + b.get_width() / 2, v, teks, ha='center', va='bottom', fontsize=9)
    ax.set_xticks(range(len(values)))
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, max(values) * 1.22)
    rapikan(ax)


df_hour, df_day = load_data()

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.title('🚲 Bike Sharing')
    st.caption('Capital Bikeshare, Washington D.C.')
    rentang = st.date_input(
        'Rentang Waktu',
        value=(date(2012, 1, 1), date(2012, 12, 31)),
        min_value=df_day['dteday'].min().date(),
        max_value=df_day['dteday'].max().date(),
    )
    st.caption('Pertanyaan bisnis pada proyek ini dibatasi pada tahun 2012 (bawaan).')

# Saat pengguna baru memilih tanggal awal, date_input hanya mengembalikan 1 tanggal
if not isinstance(rentang, (tuple, list)) or len(rentang) != 2:
    st.info('Pilih tanggal akhir pada kalender untuk melengkapi rentang waktu.')
    st.stop()

start_date, end_date = pd.Timestamp(rentang[0]), pd.Timestamp(rentang[1])
day_f = df_day[(df_day['dteday'] >= start_date) & (df_day['dteday'] <= end_date)]
hour_f = df_hour[(df_hour['dteday'] >= start_date) & (df_hour['dteday'] <= end_date)]

if day_f.empty:
    st.warning('Tidak ada data pada rentang waktu yang dipilih.')
    st.stop()

# ---------------------------------------------------------------- header + ringkasan
st.header('Bike Sharing Dashboard ✨')

st.subheader('Ringkasan Penyewaan')
rata_jam = hour_f.groupby('hr')['cnt'].mean()
col1, col2, col3 = st.columns(3)
col1.metric('Total penyewaan', f"{day_f['cnt'].sum():,.0f}")
col2.metric('Rata-rata per hari', f"{day_f['cnt'].mean():,.0f}")
col3.metric('Jam tersibuk', f'{rata_jam.idxmax():02d}:00')

fig, ax = plt.subplots(figsize=(16, 5))
ax.plot(day_f['dteday'], day_f['cnt'], marker='o', markersize=3, linewidth=1.5, color=BIRU)
ax.set_ylabel('Penyewaan per hari')
ax.tick_params(labelsize=10)
rapikan(ax)
st.pyplot(fig)

# ---------------------------------------------------------------- pertanyaan 1
st.subheader('Pertanyaan 1: Pola Penyewaan per Jam')

pola = hour_f.groupby(['tipe_hari', 'hr'])['cnt'].mean().unstack(0).reindex(range(24))
warna_tipe = {'Hari Kerja': BIRU_TUA, 'Akhir Pekan/Libur': ORANYE}

fig, ax = plt.subplots(figsize=(16, 6))
for tipe in pola.columns:
    ax.plot(pola.index, pola[tipe], marker='o', markersize=4, linewidth=2.5, color=warna_tipe[tipe], label=tipe)
    for hr, val in pola[tipe].nlargest(3).items():
        ax.annotate(f'{hr:02d}:00\n{val:.0f}', (hr, val), textcoords='offset points', xytext=(0, 9),
                    ha='center', fontsize=9, fontweight='bold', color=warna_tipe[tipe])
ax.set_xticks(range(24))
ax.set_xticklabels([f'{h:02d}' for h in range(24)])
ax.set_xlabel('Jam (0-23)')
ax.set_ylabel('Rata-rata penyewaan per jam')
ax.set_ylim(0, pola.max().max() * 1.2)
ax.legend(frameon=False, loc='upper left')
rapikan(ax)
st.pyplot(fig)

kolom = st.columns(max(len(pola.columns), 1))
for kol, tipe in zip(kolom, pola.columns):
    top3 = pola[tipe].nlargest(3)
    kol.metric(f'Kontribusi 3 jam tersibuk ({tipe})', f'{top3.sum() / pola[tipe].sum():.1%}')
    kol.caption('Jam tersibuk: ' + ', '.join(f'{h:02d}:00' for h in top3.index))

# ---------------------------------------------------------------- pertanyaan 2
st.subheader('Pertanyaan 2: Pengaruh Cuaca dan Musim')

per_cuaca = day_f.groupby('cuaca', observed=True)['cnt'].agg(['mean', 'count'])
per_musim = day_f.groupby('musim', observed=True)['cnt'].agg(['mean', 'count'])

col1, col2 = st.columns(2)
with col1:
    st.markdown('**Rata-rata penyewaan harian per cuaca**')
    fig, ax = plt.subplots(figsize=(8, 5.5))
    if 'Cerah' in per_cuaca.index:
        dasar = per_cuaca.loc['Cerah', 'mean']
        delta = [None if n == 'Cerah' else f'({(m / dasar - 1) * 100:.0f}%)'
                 for n, m in per_cuaca['mean'].items()]
    else:
        delta = None
    label = [f'{n.replace("/", "/" + chr(10))}\n(n={int(c)} hari)' for n, c in zip(per_cuaca.index, per_cuaca['count'])]
    bar_sorot(ax, label, per_cuaca['mean'].tolist(), delta)
    ax.set_ylabel('Rata-rata penyewaan harian')
    st.pyplot(fig)

with col2:
    st.markdown('**Rata-rata penyewaan harian per musim**')
    fig, ax = plt.subplots(figsize=(8, 5.5))
    label = [f'{n}\n(n={int(c)} hari)' for n, c in zip(per_musim.index, per_musim['count'])]
    bar_sorot(ax, label, per_musim['mean'].tolist())
    ax.set_ylabel('Rata-rata penyewaan harian')
    st.pyplot(fig)

st.caption('Musim mengikuti pola bulan pada data: Dingin (Des-Mar), Semi (Mar-Jun), Panas (Jun-Sep), Gugur (Sep-Des). '
           'Kategori dengan hari sedikit (n kecil) perlu dibaca hati-hati.')

# ---------------------------------------------------------------- analisis lanjutan
st.subheader('Analisis Lanjutan: Binning Permintaan dan Suhu')

col1, col2 = st.columns(2)
with col1:
    st.markdown('**Komposisi jam berdasarkan tingkat permintaan**')
    label_kat = ['Sepi (<50)', 'Sedang (50-199)', 'Ramai (200-399)', 'Puncak (>=400)']
    kat = pd.cut(hour_f['cnt'], bins=[0, 50, 200, 400, np.inf], labels=label_kat, right=False)
    komposisi = (pd.crosstab(hour_f['tipe_hari'], kat, normalize='index') * 100).reindex(columns=label_kat).fillna(0)

    fig, ax = plt.subplots(figsize=(8, 5))
    warna_kat = ['#D5DBE1', '#9AA5B1', '#4F81BD', BIRU_TUA]
    kiri = np.zeros(len(komposisi))
    for nama, warna in zip(label_kat, warna_kat):
        nilai = komposisi[nama].values
        ax.barh(komposisi.index, nilai, left=kiri, color=warna, label=nama, height=0.5)
        for y, (k, v) in enumerate(zip(kiri, nilai)):
            if v >= 6:
                ax.text(k + v / 2, y, f'{v:.0f}%', ha='center', va='center', fontsize=9,
                        color='#333333' if warna in warna_kat[:2] else 'white', fontweight='bold')
        kiri = kiri + nilai
    ax.set_xlabel('Persentase jam (%)')
    ax.legend(frameon=False, ncol=2, loc='upper center', bbox_to_anchor=(0.5, -0.18), fontsize=8)
    ax.spines[['top', 'right']].set_visible(False)
    st.pyplot(fig)

with col2:
    st.markdown('**Rata-rata penyewaan harian per rentang suhu**')
    label_suhu = ['<10 C', '10-20 C', '20-30 C', '>30 C']
    rentang_suhu = pd.cut(day_f['suhu_c'], bins=[0, 10, 20, 30, 45], labels=label_suhu)
    per_suhu = day_f.groupby(rentang_suhu, observed=True)['cnt'].agg(['mean', 'count'])

    fig, ax = plt.subplots(figsize=(8, 5))
    label = [f'{n}\n(n={int(c)} hari)' for n, c in zip(per_suhu.index.astype(str), per_suhu['count'])]
    bar_sorot(ax, label, per_suhu['mean'].tolist())
    ax.set_ylabel('Rata-rata penyewaan harian')
    st.pyplot(fig)

# ---------------------------------------------------------------- kesimpulan
st.subheader('Kesimpulan dan Rekomendasi')

kerja = pola['Hari Kerja'].nlargest(3) if 'Hari Kerja' in pola.columns else None
libur = pola['Akhir Pekan/Libur'].nlargest(3) if 'Akhir Pekan/Libur' in pola.columns else None
baris = []
if kerja is not None:
    baris.append(f"**Pertanyaan 1:** pada hari kerja, penyewaan memuncak pukul {', '.join(f'{h:02d}:00' for h in kerja.index)} "
                 f"(jam komuter), dengan 3 jam tersibuk menyumbang {kerja.sum() / pola['Hari Kerja'].sum():.1%} penyewaan harian.")
if libur is not None:
    baris.append(f"Pada akhir pekan/libur, puncaknya pukul {', '.join(f'{h:02d}:00' for h in sorted(libur.index))} "
                 f"dengan kontribusi {libur.sum() / pola['Akhir Pekan/Libur'].sum():.1%}.")
if 'Cerah' in per_cuaca.index and len(per_cuaca) > 1:
    buruk = per_cuaca.drop('Cerah')
    teks = '; '.join(f"{n} {(m / per_cuaca.loc['Cerah', 'mean'] - 1) * 100:.0f}%" for n, m in buruk['mean'].items())
    baris.append(f"**Pertanyaan 2:** dibanding hari cerah ({per_cuaca.loc['Cerah', 'mean']:,.0f} penyewaan/hari), perubahan rata-rata saat {teks}.")
if len(per_musim) > 1:
    baris.append(f"Musim tertinggi adalah **{per_musim['mean'].idxmax()}** ({per_musim['mean'].max():,.0f}/hari) dan "
                 f"terendah **{per_musim['mean'].idxmin()}** ({per_musim['mean'].min():,.0f}/hari).")
for b in baris:
    st.write('- ' + b)

st.markdown('**Rekomendasi Action Item** (berdasarkan analisis tahun 2012)')
st.write('- Redistribusi sepeda sebelum jam komuter hari kerja (sebelum 07:00 dan 16:00), dan jaga stok stasiun pada 10:00-17:00 di akhir pekan.')
st.write('- Jadwalkan perawatan armada pada jam sepi dini hari (sekitar 01:00-04:00).')
st.write('- Siapkan armada penuh pada musim Panas, Semi, dan Gugur; gunakan musim Dingin untuk perawatan besar dan promosi.')
st.write('- Kurangi sebaran sepeda saat prakiraan cuaca berkabut atau hujan.')

st.caption('Sumber data: Bike Sharing Dataset (Fanaee-T & Gama, 2013), hasil cleaning pada notebook.ipynb.')
