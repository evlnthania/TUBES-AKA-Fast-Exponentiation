import math
import inspect
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from algorithms import (
    ALGORITHMS,
    COMPLEXITIES,
    benchmark,
    benchmark_sizes,
    best_worst_sizes,
    parse_sizes,
    project_sales,
    tambah_kolom_perbandingan,
)


algoritma = ALGORITHMS


def grafik_running_time(hasil, log_y):
    """Grafik waktu vs n: sumbu x skala log agar n kecil tetap terbaca."""
    kolom_algoritma = [nama for nama in algoritma if nama in hasil.columns]
    kolom_id = ["n"] + (["Kasus"] if "Kasus" in hasil.columns else [])

    panjang = hasil.melt(
        kolom_id, value_vars=kolom_algoritma,
        var_name="Algoritma", value_name="Waktu (µs)"
    )

    tambahan = {}

    if "Kasus" in hasil.columns:
        tambahan["strokeDash"] = alt.StrokeDash("Kasus:N", title="Kasus")

    label_x = [v for v in (1, 10, 100, 1000, 10000) if v <= hasil["n"].max()]

    if log_y:
        skala_y = alt.Scale(type="log")
        judul_y = "Running time (µs), skala log"
    else:
        skala_y = alt.Scale(zero=True)
        judul_y = "Running time (µs)"

    return (
        alt.Chart(panjang)
        .mark_line(point=True)
        .encode(
            x=alt.X(
                "n:Q",
                scale=alt.Scale(type="log"),
                axis=alt.Axis(values=label_x, format="d"),
                title="Input size (n), skala log"
            ),
            y=alt.Y("Waktu (µs):Q", scale=skala_y, title=judul_y),
            color=alt.Color("Algoritma:N", title="Algoritma"),
            **tambahan,
            tooltip=[
                alt.Tooltip("Algoritma:N"),
                alt.Tooltip("n:Q", format="d", title="n"),
                alt.Tooltip("Waktu (µs):Q", format=".4f"),
            ],
        )
        .properties(height=400)
    )


st.set_page_config(
    page_title="Sales Growth Simulator",
    page_icon="📈",
    layout="wide"
)

data = pd.read_csv(
    Path(__file__).with_name("category_sales.csv")
)

total_semua = data["baseline_units"].sum()

data = data.nlargest(5, "baseline_units").copy()

total_awal = data["baseline_units"].sum()

data["persentase"] = (
    data["baseline_units"] / total_semua * 100
).round(2)

st.title("Sales Growth Simulator")

st.caption(
    "Analisis Kompleksitas Algoritma | E-Commerce & Retail"
)

tab1, tab2, tab3 = st.tabs([
    "Simulasi Penjualan",
    "Pengujian Algoritma",
    "Dataset & Algoritma"
])


with tab1:
    st.header("Simulasi Pertumbuhan Penjualan")

    kolom1, kolom2, kolom3 = st.columns(3)

    with kolom1:
        pertumbuhan = st.number_input(
            "Pertumbuhan Penjualan (%)",
            min_value=0.0,
            max_value=10.0,
            value=5.0,
            step=0.5
        )

    with kolom2:
        n = st.number_input(
            "Periode Proyeksi (Bulan)",
            min_value=1,
            max_value=120,
            value=12
        )

    with kolom3:
        pilihan = st.selectbox(
            "Pilih Algoritma",
            list(algoritma.keys())
        )

    r = pertumbuhan / 100
    a = 1 + r

    fungsi = algoritma[pilihan]

    total_proyeksi = project_sales(total_awal, pertumbuhan, n, pilihan)

    kolom1, kolom2, kolom3 = st.columns(3)

    kolom1.metric(
        "Penjualan Awal",
        f"{total_awal:,.0f} unit"
    )

    kolom2.metric(
        f"Proyeksi Bulan ke-{n}",
        f"{total_proyeksi:,.0f} unit"
    )

    kolom3.metric(
        "Growth per Bulan",
        f"{pertumbuhan}%"
    )

    tabel = []
    grafik = {"Bulan": list(range(n + 1))}

    for _, baris in data.iterrows():
        kategori = baris["category_name"]
        awal = baris["baseline_units"]

        akhir = project_sales(awal, pertumbuhan, n, pilihan)

        tabel.append({
            "Kategori": kategori,
            "Penjualan Awal": awal,
            "Proyeksi Penjualan": round(akhir)
        })

        grafik[kategori] = [
            awal * fungsi(a, bulan)
            for bulan in range(n + 1)
        ]

    st.subheader("Grafik Pertumbuhan Penjualan")

    st.line_chart(
        pd.DataFrame(grafik).set_index("Bulan"),
        height=400
    )

    st.subheader("Hasil Proyeksi Penjualan")

    tabel_df = pd.DataFrame(tabel)

    for kol in ["Penjualan Awal", "Proyeksi Penjualan"]:
        tabel_df[kol] = tabel_df[kol].map("{:,.0f}".format)

    st.dataframe(
        tabel_df,
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "Persentase pertumbuhan merupakan "
        "asumsi skenario simulasi."
    )


with tab2:
    st.header("Pengujian Running Time")

    daftar = st.multiselect(
        "Pilih Algoritma",
        [
            "Fast Iterative",
            "Fast Recursive",
            "Naive Iterative"
        ],
        default=[
            "Fast Iterative",
            "Fast Recursive"
        ]
    )

    batas = 10000

    if a > 1:
        batas = min(10000, int(700 / math.log(a)))

    maksimum = st.number_input(
        "Input Size Maksimum (n)",
        min_value=1,
        max_value=batas,
        value=batas
    )

    mode_ukuran = st.radio(
        "Ukuran Input",
        ["Standar", "Kasus terbaik & terburuk", "Kustom"],
        horizontal=True
    )

    label_kasus = {}
    ukuran_error = None

    if mode_ukuran == "Standar":
        ukuran = benchmark_sizes(maksimum)
    elif mode_ukuran == "Kasus terbaik & terburuk":
        label_kasus = best_worst_sizes(maksimum)
        ukuran = list(label_kasus)

        if not ukuran:
            ukuran_error = "Input size maksimum minimal 2."
    else:
        teks_ukuran = st.text_input(
            "Daftar n (pisahkan dengan koma)",
            value="1, 10, 100, 1000, 10000"
        )
        ukuran, ukuran_error = parse_sizes(teks_ukuran, maksimum)

    if ukuran_error:
        st.error(ukuran_error)
        ukuran = []

    st.caption(
        "Input size yang diuji: "
        + ", ".join(map(str, ukuran))
    )

    st.caption(
        f"Basis perpangkatan: {a:.4f} | "
        f"Growth: {pertumbuhan}%"
    )

    if batas < 10000:
        st.caption(
            "Batas input disesuaikan untuk "
            "menghindari overflow."
        )

    if st.button(
        "Jalankan Pengujian",
        type="primary",
        disabled=not daftar or not ukuran
    ):
        with st.spinner("Melakukan pengujian..."):
            hasil = pd.DataFrame(benchmark(ukuran, a, daftar))

        if label_kasus:
            hasil.insert(1, "Kasus", hasil["n"].map(label_kasus))

        st.session_state["benchmark_baru"] = {
            "daftar": daftar,
            "ukuran": list(ukuran),
            "a": a,
            "hasil": hasil
        }

    if "benchmark_baru" in st.session_state:
        simpan = st.session_state["benchmark_baru"]

        if (
            simpan["daftar"] == daftar
            and simpan["ukuran"] == list(ukuran)
            and simpan["a"] == a
        ):
            hasil = tambah_kolom_perbandingan(simpan["hasil"])

            st.subheader("Tabel Running Time")

            st.dataframe(
                hasil.round(4),
                hide_index=True,
                width="stretch"
            )

            st.download_button(
                "Unduh tabel (CSV)",
                hasil.round(4).to_csv(index=False).encode("utf-8"),
                file_name="running_time.csv",
                mime="text/csv"
            )

            st.subheader("Grafik Running Time")

            st.altair_chart(
                grafik_running_time(
                    hasil, log_y="Naive Iterative" in daftar
                ),
                width="stretch"
            )

            st.caption(
                "Sumbu X: Input Size (n) | "
                "Sumbu Y: Running Time (µs per pemanggilan) | "
                "Waktu = median 5 pengukuran, batch adaptif."
            )

        else:
            st.info(
                "Jalankan kembali pengujian "
                "untuk memperbarui hasil."
            )


with tab3:
    st.header("Dataset Amazon 2023")

    st.dataframe(
        data[
            [
                "category_name",
                "baseline_units",
                "persentase"
            ]
        ].rename(columns={
            "category_name": "Kategori",
            "baseline_units": "Jumlah Pembelian",
            "persentase": "Porsi dari Seluruh Dataset (%)"
        }),
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "Sumber: Amazon Products Dataset 2023. "
        "Persentase menunjukkan porsi pembelian terhadap total seluruh kategori, "
        "bukan pertumbuhan penjualan."
    )

    st.header("Kompleksitas Algoritma")

    kompleksitas = pd.DataFrame({
        "Algoritma": list(COMPLEXITIES),
        "Time Complexity": [waktu for waktu, _ in COMPLEXITIES.values()],
        "Space Complexity": [ruang for _, ruang in COMPLEXITIES.values()]
    })

    st.dataframe(
        kompleksitas,
        hide_index=True,
        width="stretch"
    )

    st.header("Source Code Algoritma")

    for nama, fungsi in algoritma.items():
        with st.expander(nama):
            st.code(
                inspect.getsource(fungsi),
                language="python"
            )   