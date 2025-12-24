import streamlit as st
import pandas as pd
import plotly.express as px


st.set_page_config(
    page_title="Visualisasi Co-benefits UK",
    page_icon="🇬🇧",
    layout="wide"
)

st.title("Dashboard Visualisasi Co-benefits UK")
st.markdown("""
Visualisasi Interaktif dari UK Co-benefits (Level 1).
Pada tugas ini kami melakukan analisis dampak setiap Co-Benefits wilayah UK.
""")

@st.cache_data
def load_data(file):
    df = pd.read_csv(file)
    return df

tab1, tab2 = st.tabs(["Dashboard Visualisasi", "Laporan"])

with tab1: # buat visualisasinya

    uploaded_file = st.file_uploader("Upload file Level_1.csv", type=["csv"])

    if uploaded_file is not None:
        df = load_data(uploaded_file)
        

        indicator_cols = [
            'air_quality', 'congestion', 'dampness', 'diet_change', 
            'excess_cold', 'excess_heat', 'hassle_costs', 'noise', 
            'physical_activity', 'road_repairs', 'road_safety', 'sum'
        ]

        indicator_cols = [col for col in indicator_cols if col in df.columns]

        filter_cols = [col for col in indicator_cols if col != 'sum']
        
        if not all(col in df.columns for col in ['sum', 'physical_activity']):
             st.error("File CSV yang diupload tidak memiliki kolom 'sum' atau 'physical_activity' yang diperlukan.")
             st.stop()

        with st.expander("Informasi mengenai Kolom Dataset"):
            st.markdown("""
            | Nama Kolom | Penjelasan |
            | :--- | :--- |
            | small_area | Kode unik untuk wilayah di UK. |
            | air_quality | Skor dampak kualitas Udara. |
            | congestion | Skor dampak kemacetan lalu lintas. |
            | dampness | Skor dampak kelembapan ruangan. |
            | diet_change | Skor dampak dari perubahan pola makan. |
            | excess_cold | Skor dampak udara dingin yang berlebih. |
            | excess_heat | Skor dampak udara panas yang berlebih. |
            | hassle_costs | Skor dampak biaya transisi. |
            | noise | Skor dampak polusi suara. |
            | physical_activity | Skor dampak aktivitas fisik. |
            | road_repairs | Skor dampak perbaikan jalan. |
            | road_safety | Skor dampak keamanan jalan. |
            | sum | Total skor gabungan dari semua co-benefits. |
            """)

        st.divider()
        st.header("Visualisasi Data Co-benefits")

        # Visualisasi kesatu
        st.subheader("1. Rangkuman Statistik Dataset")
        st.dataframe(df[indicator_cols].describe())
        
        st.divider()

        # Visualisasi kedua
        st.subheader("2. Heatmap Korelasi Antar Co-Benefits")
        st.info("Pilih minimal 2 indikator melalui kotak di bawah untuk menampilkan heatmap korelasi.")

        selected_corr_cols = st.multiselect(
            "Pilih indikator untuk dibandingkan:",
            options=indicator_cols,
            default=[]
        )

        if len(selected_corr_cols) >= 2:
            corr = df[selected_corr_cols].corr()

            fig_heatmap = px.imshow(
                corr,
                text_auto=True,
                aspect="auto",
                title="Heatmap Korelasi Interaktif",
                color_continuous_scale='RdYlGn',
                zmin=-1,
                zmax=1
            )
            st.plotly_chart(fig_heatmap, use_container_width=True)
        else:
            st.warning("Silakan pilih setidaknya 2 indikator untuk melihat hubungan korelasi.")

        st.divider()

        # Visualisasi ketiga
        st.subheader("3. Hubungan Physical Activity vs. Total Score (Sum)")
        st.info("Visualisasi ini menunjukkan korelasi kuat antara physical_activity dan sum.")

        corr_static = df['sum'].corr(df['physical_activity'], method='pearson')
        st.metric(label="Score korelasi (Sum vs. Physical Activity)", value=f"{corr_static:.4f}")

        fig_scatter_static = px.scatter(
            df,
            x="sum",
            y="physical_activity",
            hover_data=["small_area"],
            title="Korelasi: Sum vs Physical Activity (Statis)",
            labels={"sum": "Total Score (Sum)", "physical_activity": "Physical Activity Score"}
        )
        st.plotly_chart(fig_scatter_static, use_container_width=True)

        st.divider()

        # Visualisasi keempat
        st.subheader("4. Analisis Korelasi (Pilihan vs. Sum)")
        st.markdown("Pilih satu indikator untuk melihat hubungannya dengan *Total Score (Sum)*.")

        default_index = filter_cols.index('physical_activity') if 'physical_activity' in filter_cols else 0
        selected_col = st.selectbox(
            "Pilih Indikator Vertikal:",
            filter_cols,
            index=default_index
        )

        if selected_col:
            corr_dynamic = df['sum'].corr(df[selected_col], method='pearson')
            col_title_name = selected_col.replace('_', ' ').title()
            plot_title = f"Korelasi: Sum vs {col_title_name} (Score korelasi: {corr_dynamic:.4f})"

            fig_dynamic_scatter = px.scatter(
                df,
                x="sum",
                y=selected_col,
                hover_data=["small_area"],
                title=plot_title,
                labels={"sum": "Total Score (Sum)", selected_col: col_title_name},
                opacity=0.7 
            )
            
            fig_dynamic_scatter.update_layout(
                xaxis=dict(showgrid=True, gridwidth=1, gridcolor='LightGray', griddash='dash'),
                yaxis=dict(showgrid=True, gridwidth=1, gridcolor='LightGray', griddash='dash'),
                plot_bgcolor='white'
            )
            st.plotly_chart(fig_dynamic_scatter, use_container_width=True)

        st.divider()

        # Visualisasi kelima
        st.subheader("5. Kekuatan Pendorong Manfaat (Korelasi terhadap Total Score)")
        
        correlations = df[indicator_cols].corr()['sum'].drop('sum').sort_values(ascending=False).reset_index()
        correlations.columns = ['Indikator', 'Score korelasi']
        
        fig_bar_corr = px.bar(
            correlations, 
            x='Score korelasi', 
            y='Indikator', 
            orientation='h',
            title="Peringkat Indikator Berdasarkan Dampak ke Total Manfaat",
            color='Score korelasi',
            color_continuous_scale='Greens'
        )
        st.plotly_chart(fig_bar_corr, use_container_width=True)

        st.divider()

        # Visualisasi keenam
        st.subheader("6. Simulator Dampak Perubahan Parameter (What-If Analysis)")
        st.markdown("Pilih wilayah untuk mensimulasikan perubahan kebijakan.")

        area_list = df['small_area'].unique()
        selected_area = st.selectbox("Cari dan Pilih Wilayah (small_area):", area_list)

        if selected_area:
            area_data = df[df['small_area'] == selected_area].iloc[0]
            
            if 'current_area' not in st.session_state or st.session_state['current_area'] != selected_area:
                st.session_state['current_area'] = selected_area
                for col in filter_cols:
                    st.session_state[f"val_{col}"] = float(area_data[col])

            st.write(f"### Simulasi untuk Wilayah: *{selected_area}*")
            
            col_sim1, col_sim2 = st.columns(2)
            simulated_values = {}

            for i, col in enumerate(filter_cols):
                if i % 2 == 0:
                    with col_sim1:
                        simulated_values[col] = st.number_input(
                            f"{col.replace('_', ' ').title()}", 
                            value=st.session_state[f"val_{col}"], 
                            step=0.1, 
                            key=f"input_{col}"
                        )
                else:
                    with col_sim2:
                        simulated_values[col] = st.number_input(
                            f"{col.replace('_', ' ').title()}", 
                            value=st.session_state[f"val_{col}"], 
                            step=0.1, 
                            key=f"input_{col}"
                        )

            original_sum = area_data['sum']
            simulated_sum = sum(simulated_values.values())
            diff = simulated_sum - original_sum

            st.divider()
            
            res1, res2, res3 = st.columns(3)
            res1.metric("Total Score Asli", f"{original_sum:.4f}")
            res2.metric("Total Score Simulasi", f"{simulated_sum:.4f}", delta=f"{diff:.4f}" if abs(diff) > 0.0001 else None)
            
            if diff > 0.0001:
                st.success(f"Strategi ini meningkatkan total manfaat wilayah sebesar *{diff:.4f}* poin!")
            elif diff < -0.0001:
                st.warning(f"Strategi ini menurunkan total manfaat wilayah sebesar *{diff:.4f}* poin.")
            else:
                st.info("Nilai simulasi identik dengan data asli wilayah.")

        st.divider()
        st.caption("Sumber Data: UK Co-benefits Atlas (Level 1)")

    else:
        st.info("Silakan upload file Level_1.csv untuk memulai analisis.")

with tab2: # Laporan/Read Me
    st.title("Laporan Tugas")

    st.header("Latar Belakang")
    st.markdown("""
    Proyek ini dibuat untuk kompetisi Data Visualisation 2025.
    Di sini kami menggunakan dataset Level 1 dari ECCI digunakan untuk menilai manfaat social-ekonomi dari aksi iklim di UK.
    """)

    st.markdown("""
    *1. Who is your audience? (Target audiens)*
    
    Pada tugas visualisasi ini, yang menjadi target audiens ini adalah staf perencanaan 
    tata kota. 
    
    *2. What’s the story? (Cerita yang ingin disampaikan pada tugas ini)*
    
    Visualisasi ini menggambarkan manfaat positif yang diperoleh suatu area. Dengan 
    informasi yang didapatkan dari visualisasi tersebut diharapkan dapat memberi 
    gambaran kepada target audiens untuk memperbaiki dan mengembangkan tata kota. 
    
    *3. How will you tell your story?*
    
    Terdapat beberapa tampilan data yang kita rencanakan, tampilan tersebut berfungsi 
    untuk menceritakan dan menggambarkan bagaimana persebaran dan korelasi 
    antardata, dengan melakukan hal tersebut diharapkan dapat memberi pemahaman 
    kepada target audiens untuk memahami data secara keseluruhan.
    """)

    st.divider()

    st.header("Anggota Kelompok")
    st.markdown("""
    * Nama: Muhamad Abdullah Khrayeef, Johan Samser Naibaho, Nadhif  Faris Andrifa Spaer
    * NIM: 1301220030, 1301220012, 1301220434
    """)
