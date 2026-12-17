import base64
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ==========================================
# 1. KONFIGURASI HALAMAN
# ==========================================
st.set_page_config(
    page_title="CMRY Stock Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)


def img_to_base64(path_str: str) -> str | None:
    path = Path(path_str)
    if path.exists():
        return base64.b64encode(path.read_bytes()).decode("utf-8")
    return None


def fmt_rp(val: float) -> str:
    if pd.isna(val):
        return "-"
    return f"Rp {float(val):,.0f}".replace(",", ".")


def fmt_id(val: float, decimals: int = 4) -> str:
    if pd.isna(val):
        return "-"
    s = f"{float(val):,.{decimals}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


# ==========================================
# 2. CUSTOM CSS (PALET WARNA & TATA LETAK)
# ==========================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    #MainMenu, footer, header { visibility: hidden; }
    .block-container {
        padding: 1.2rem 1.8rem 1.5rem 1.8rem !important;
        max-width: 100% !important;
    }
    .stApp {
        background: linear-gradient(135deg, #DCE8F2 0%, #EEF4F9 45%, #F8FAFC 100%);
    }

    /* Sidebar Deep Navy (#102542) */
    section[data-testid="stSidebar"] {
        background-color: #102542 !important;
        min-width: 230px !important;
        max-width: 230px !important;
    }
    section[data-testid="stSidebar"] > div { padding: 1.2rem 0.9rem; }
    section[data-testid="stSidebar"] .stButton > button {
        width: 100%;
        justify-content: flex-start;
        background-color: transparent;
        color: #E2E8F0;
        border: none;
        border-radius: 10px;
        padding: 0.65rem 0.9rem;
        font-size: 0.92rem;
        font-weight: 500;
        margin-bottom: 0.25rem;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background-color: rgba(255, 255, 255, 0.1);
        color: #FFFFFF;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background-color: #D64545 !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 10px rgba(214, 69, 69, 0.35);
    }

    /* Header & Date Pill */
    .main-title {
        font-size: 2.15rem;
        font-weight: 800;
        color: #102542;
        line-height: 1.15;
        margin: 0;
    }
    .sub-title { font-size: 1rem; font-weight: 500; color: #334155; margin-top: 0.2rem; }
    .date-pill {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 8px;
        padding: 0.55rem 1rem;
        color: #1E293B;
        font-size: 0.88rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        float: right;
        margin-top: 0.35rem;
    }

    /* 4 Kartu KPI */
    .kpi-card {
        border-radius: 12px;
        padding: 1rem 1.15rem;
        color: #FFFFFF;
        display: flex;
        align-items: center;
        gap: 0.95rem;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.08);
        min-height: 102px;
    }
    .kpi-navy  { background: linear-gradient(135deg, #17345E 0%, #0F2342 100%); }
    .kpi-red   { background: linear-gradient(135deg, #DE4E4E 0%, #C43737 100%); }
    .kpi-sage  { background: linear-gradient(135deg, #63967F 0%, #4D7865 100%); }
    .kpi-slate { background: linear-gradient(135deg, #223E66 0%, #152844 100%); }
    .kpi-icon {
        font-size: 1.8rem;
        background: rgba(255, 255, 255, 0.14);
        width: 48px;
        height: 48px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .kpi-label { font-size: 0.8rem; color: rgba(255, 255, 255, 0.9); margin-bottom: 0.15rem; }
    .kpi-value { font-size: 1.6rem; font-weight: 800; line-height: 1.15; }
    .kpi-delta { font-size: 0.8rem; font-weight: 600; margin-top: 0.2rem; }

    /* Header & Body Panel */
    .panel-header-navy, .panel-header-sage {
        color: #FFFFFF;
        padding: 0.55rem 0.95rem;
        border-radius: 10px 10px 0 0;
        font-weight: 600;
        font-size: 0.95rem;
        margin-top: 0.75rem;
    }
    .panel-header-navy { background-color: #13294B; }
    .panel-header-sage { background-color: #5B8C76; }
    .panel-body {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-top: none;
        border-radius: 0 0 10px 10px;
        padding: 0.75rem 0.9rem;
    }

    /* Tabel Perbandingan Model */
    .model-table { width: 100%; border-collapse: collapse; font-size: 0.83rem; color: #1E293B; }
    .model-table th {
        text-align: left;
        padding: 0.5rem;
        border-bottom: 1.5px solid #CBD5E1;
        font-weight: 700;
    }
    .model-table td { padding: 0.62rem 0.5rem; border-bottom: 1px solid #E2E8F0; }
    .badge-best {
        background-color: #5B8C76;
        color: #FFFFFF;
        padding: 0.22rem 0.62rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
        display: inline-block;
    }

    /* Box Forecast & Ringkasan */
    .forecast-box {
        background-color: #F1F5F9;
        border: 1px solid #CBD5E1;
        border-radius: 8px;
        padding: 0.65rem 0.75rem;
        font-size: 0.78rem;
        color: #1E293B;
    }
    .summary-list { list-style: none; padding: 0; margin: 0.2rem 0; }
    .summary-list li {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        margin-bottom: 0.6rem;
        font-size: 0.87rem;
        color: #1E293B;
        font-weight: 500;
    }
    .check-circle {
        background-color: #5B8C76;
        color: #FFFFFF;
        width: 19px;
        height: 19px;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 0.72rem;
        flex-shrink: 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================
# 3. PEMBACAAN 4 FILE CSV HASIL R
# ==========================================
@st.cache_data
def load_r_outputs():
    # 1. Historis & Volatilitas GARCH
    df_hist = pd.read_csv("data/1_Historis_GARCH.csv")
    df_hist["Date"] = pd.to_datetime(df_hist["Tanggal"])
    df_hist = df_hist.sort_values("Date").reset_index(drop=True)
    # Konversi log return & sigma desimal ke persentase
    df_hist["Return_Pct"] = df_hist["Log_Return"] * 100
    df_hist["Vol_Pct"] = df_hist["Volatilitas_Sigma"] * 100

    # 2. Forecast Gabungan (30 hari aktual terakhir + 10 hari forecast)
    df_fc = pd.read_csv("data/2_Forecast_Gabungan.csv")
    df_fc["Date"] = pd.to_datetime(df_fc["Tanggal"])

    # 3. Ringkasan Perbandingan Model (write.csv2 dari R menggunakan ';' dan ',')
    df_models = pd.read_csv("data/3_Ringkasan_Model1.csv", sep=";", decimal=",")
    if df_models.shape[1] == 1:
        df_models = pd.read_csv("data/3_Ringkasan_Model1.csv", sep=",")

    # 4. Evaluasi Out-of-Sample Data Uji (238 observasi)
    df_uji = pd.read_csv("data/4_Evaluasi_Test.csv")
    df_uji["Date"] = pd.to_datetime(df_uji["Tanggal"])

    return df_hist, df_fc, df_models, df_uji


try:
    df_hist, df_fc, df_models, df_uji = load_r_outputs()
except FileNotFoundError as e:
    st.error(
        f"File CSV hasil R tidak ditemukan: {e}. "
        "Pastikan keempat file CSV dari folder Looker_CMRY sudah disalin ke folder `data/`."
    )
    st.stop()


# ==========================================
# 4. SIDEBAR NAVIGASI
# ==========================================
if "active_menu" not in st.session_state:
    st.session_state.active_menu = "Ringkasan"

with st.sidebar:
    logo_b64 = img_to_base64("assets/logo_cimory.png")
    if logo_b64:
        st.markdown(
            f'<div style="text-align:center; margin-bottom:1.2rem;">'
            f'<img src="data:image/png;base64,{logo_b64}" style="width:165px;"></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div style="text-align:center; padding: 0.4rem 0 1.2rem 0;">
                <div style="font-size:2.1rem; font-weight:900; color:#D64545;
                            text-shadow: -1.5px -1.5px 0 #FFF, 1.5px -1.5px 0 #FFF,
                                         -1.5px 1.5px 0 #FFF, 1.5px 1.5px 0 #FFF;
                            font-style:italic; line-height:1;">Cimory</div>
                <div style="color:#E2E8F0; font-size:0.75rem; font-style:italic; margin-top:4px;">
                    Real Good. Real Nutrition.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    for label, key in [
        ("🏠  Ringkasan", "Ringkasan"),
        ("📊  Analisis ARIMA-GARCH", "Analisis ARIMA-GARCH"),
        ("📅  Forecast", "Forecast"),
        ("ℹ️  Tentang", "Tentang"),
    ]:
        btn_type = "primary" if st.session_state.active_menu == key else "secondary"
        if st.button(label, key=f"nav_{key}", type=btn_type):
            st.session_state.active_menu = key
            st.rerun()

    st.markdown("<div style='height: 140px;'></div>", unsafe_allow_html=True)
    cow_b64 = img_to_base64("assets/cow_illustration.png")
    if cow_b64:
        st.markdown(
            f'<div style="margin:-0.9rem;"><img src="data:image/png;base64,{cow_b64}" '
            f'style="width:100%; border-radius:0 0 8px 8px;"></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div style="background: linear-gradient(180deg, #5FA8D3 0%, #90C67C 62%, #4D8B31 100%);
                        border-radius: 12px; padding: 1rem; text-align: center; color: #FFFFFF;
                        font-size: 0.78rem; font-weight: 600;">
                🐄 Cimory Dairy Farm<br><span style="font-weight:400; font-size:0.7rem;">IDX: CMRY</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ==========================================
# 5. HEADER & METRIK KPI OTOMATIS DARI CSV
# ==========================================
start_str = df_hist["Date"].min().strftime("%d %b %Y")
end_str = df_hist["Date"].max().strftime("%d %b %Y")

col_title, col_date = st.columns([3, 1.35])
with col_title:
    st.markdown('<h1 class="main-title">CMRY Stock Analytics</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-title">Cimory – Historical Performance & ARIMA(2,0,2)-GARCH(1,1) Forecast</p>',
        unsafe_allow_html=True,
    )
with col_date:
    st.markdown(
        f'<div class="date-pill">📅 &nbsp; {start_str} – {end_str} &nbsp; ⌄</div>',
        unsafe_allow_html=True,
    )

last_close = df_hist["Harga_Close_Rp"].iloc[-1]
last_ret = df_hist["Return_Pct"].iloc[-1]
prev_ret = df_hist["Return_Pct"].iloc[-2] if len(df_hist) > 1 else last_ret
diff_ret = last_ret - prev_ret

last_vol = df_hist["Vol_Pct"].iloc[-1]
prev_vol = df_hist["Vol_Pct"].iloc[-2] if len(df_hist) > 1 else last_vol
diff_vol = last_vol - prev_vol

best_row = df_models[df_models["Status"].str.contains("Terpilih", case=False, na=False)]
best_model_name = best_row["Model"].iloc[0] if not best_row.empty else df_models["Model"].iloc[0]
best_rmse = best_row["RMSE"].iloc[0] if not best_row.empty else df_models["RMSE"].iloc[0]


# ==========================================
# 6. KONTEN HALAMAN BERDASARKAN MENU AKTIF
# ==========================================
if st.session_state.active_menu == "Tentang":
    st.markdown(
        '<div class="panel-header-navy">ℹ️ &nbsp; Metodologi Pemodelan ARIMA(2,0,2)-GARCH(1,1)</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="panel-body">
            <p>Dashboard ini memvisualisasikan hasil pemodelan deret waktu saham <b>PT Cisarua Mountain Dairy Tbk (CMRY)</b>
            yang diestimasi menggunakan paket <code>rugarch</code> pada RStudio.</p>
            <ul>
                <li><b>Rentang Observasi:</b> {start_str} hingga {end_str} ({len(df_hist)} hari bursa).</li>
                <li><b>Pembagian Data:</b> 80% Data Latih (948 observasi) dan 20% Data Uji (238 observasi).</li>
                <li><b>Spesifikasi Model Terbaik:</b> <code>{best_model_name}</code> dengan distribusi inovasi normal dan RMSE uji sebesar <b>{fmt_id(best_rmse, 4)}</b>.</li>
                <li><b>Sumber Data Otomatis:</b> Membaca langsung 4 file ekspor R pada direktori <code>data/</code>.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

else:
    # BARIS 1: 4 KARTU KPI
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        ret_arrow = "▲" if last_ret >= 0 else "▼"
        ret_color = "#4ADE80" if last_ret >= 0 else "#FCA5A5"
        ret_str = f"{last_ret:+.2f}%".replace(".", ",")
        st.markdown(
            f"""
            <div class="kpi-card kpi-navy">
                <div class="kpi-icon">📈</div>
                <div>
                    <div class="kpi-label">Harga Saham Terakhir</div>
                    <div class="kpi-value">{fmt_rp(last_close)}</div>
                    <div class="kpi-delta" style="color:{ret_color};">{ret_arrow} {ret_str}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with k2:
        d_ret_arrow = "▲" if diff_ret >= 0 else "▼"
        d_ret_str = f"{diff_ret:+.2f}%".replace(".", ",")
        st.markdown(
            f"""
            <div class="kpi-card kpi-red">
                <div class="kpi-icon">📊</div>
                <div>
                    <div class="kpi-label">Log Return Terakhir</div>
                    <div class="kpi-value">{fmt_id(last_ret, 2)}%</div>
                    <div class="kpi-delta">{d_ret_arrow} {d_ret_str}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with k3:
        d_vol_arrow = "▲" if diff_vol >= 0 else "▼"
        d_vol_str = f"{diff_vol:+.2f}%".replace(".", ",")
        st.markdown(
            f"""
            <div class="kpi-card kpi-sage">
                <div class="kpi-icon">〰️</div>
                <div>
                    <div class="kpi-label">Volatilitas Terakhir</div>
                    <div class="kpi-value">{fmt_id(last_vol, 2)}%</div>
                    <div class="kpi-delta">{d_vol_arrow} {d_vol_str}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with k4:
        st.markdown(
            """
            <div class="kpi-card kpi-slate">
                <div class="kpi-icon">⚙️</div>
                <div>
                    <div class="kpi-label">Model Terpilih</div>
                    <div class="kpi-value" style="font-size:1.35rem;">ARIMA-GARCH</div>
                    <div class="kpi-delta" style="font-weight:400;">(2,0,2)-(1,1)</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # BARIS 2: PERGERAKAN HARGA & RETURN SAHAM (Menu Ringkasan)
    if st.session_state.active_menu == "Ringkasan":
        r2_left, r2_right = st.columns(2)
        with r2_left:
            st.markdown(
                '<div class="panel-header-navy">📈 &nbsp; Pergerakan Harga Saham CMRY</div>',
                unsafe_allow_html=True,
            )
            fig_price = go.Figure()
            fig_price.add_trace(
                go.Scatter(
                    x=df_hist["Date"],
                    y=df_hist["Harga_Close_Rp"],
                    mode="lines",
                    line=dict(color="#13294B", width=2),
                    fill="tozeroy",
                    fillcolor="rgba(19, 41, 75, 0.08)",
                    hovertemplate="Tanggal: %{x|%d %b %Y}<br>Harga: Rp %{y:,.0f}<extra></extra>",
                )
            )
            fig_price.add_trace(
                go.Scatter(
                    x=[df_hist["Date"].iloc[-1]],
                    y=[last_close],
                    mode="markers",
                    marker=dict(color="#13294B", size=8),
                )
            )
            fig_price.add_annotation(
                x=df_hist["Date"].iloc[-1],
                y=last_close,
                text=f"<b>{fmt_rp(last_close)}</b>",
                showarrow=False,
                yshift=20,
                xshift=-22,
                bgcolor="#13294B",
                font=dict(color="#FFFFFF", size=11),
                borderpad=4,
            )
            fig_price.update_layout(
                height=215,
                margin=dict(l=48, r=18, t=14, b=28),
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                showlegend=False,
                yaxis=dict(
                    title="Harga (Rp)",
                    title_font=dict(size=11, color="#334155"),
                    gridcolor="#E2E8F0",
                    tickfont=dict(size=10, color="#475569"),
                ),
                xaxis=dict(gridcolor="#F1F5F9", tickfont=dict(size=10, color="#475569"), dtick="M12", tickformat="%Y"),
            )
            st.plotly_chart(fig_price, use_container_width=True, config={"displayModeBar": False})

        with r2_right:
            st.markdown(
                '<div class="panel-header-navy">📊 &nbsp; Log Return Harian Saham</div>',
                unsafe_allow_html=True,
            )
            fig_ret = go.Figure()
            fig_ret.add_trace(
                go.Scatter(
                    x=df_hist["Date"],
                    y=df_hist["Return_Pct"],
                    mode="lines",
                    line=dict(color="#C83E3E", width=1.1),
                    hovertemplate="Tanggal: %{x|%d %b %Y}<br>Log Return: %{y:.2f}%<extra></extra>",
                )
            )
            fig_ret.add_hline(y=0, line_width=1, line_color="#64748B")
            fig_ret.update_layout(
                height=215,
                margin=dict(l=42, r=18, t=14, b=28),
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                showlegend=False,
                yaxis=dict(ticksuffix="%", gridcolor="#E2E8F0", tickfont=dict(size=10, color="#475569")),
                xaxis=dict(gridcolor="#F1F5F9", tickfont=dict(size=10, color="#475569"), dtick="M12", tickformat="%Y"),
            )
            st.plotly_chart(fig_ret, use_container_width=True, config={"displayModeBar": False})

    # BARIS 3: VOLATILITAS GARCH & PERBANDINGAN MODEL
    if st.session_state.active_menu in ["Ringkasan", "Analisis ARIMA-GARCH"]:
        r3_left, r3_right = st.columns(2)
        with r3_left:
            st.markdown(
                '<div class="panel-header-sage">〰️ &nbsp; Volatilitas Bersyarat GARCH (Sigma)</div>',
                unsafe_allow_html=True,
            )
            fig_vol = go.Figure()
            fig_vol.add_trace(
                go.Scatter(
                    x=df_hist["Date"],
                    y=df_hist["Vol_Pct"],
                    mode="lines",
                    line=dict(color="#4E7A66", width=1.5),
                    fill="tozeroy",
                    fillcolor="rgba(91, 140, 118, 0.14)",
                    hovertemplate="Tanggal: %{x|%d %b %Y}<br>Volatilitas: %{y:.2f}%<extra></extra>",
                )
            )
            fig_vol.update_layout(
                height=195,
                margin=dict(l=45, r=18, t=14, b=28),
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                showlegend=False,
                yaxis=dict(
                    title="Volatilitas",
                    title_font=dict(size=11, color="#334155"),
                    ticksuffix="%",
                    gridcolor="#E2E8F0",
                    tickfont=dict(size=10, color="#475569"),
                ),
                xaxis=dict(gridcolor="#F1F5F9", tickfont=dict(size=10, color="#475569"), dtick="M12", tickformat="%Y"),
            )
            st.plotly_chart(fig_vol, use_container_width=True, config={"displayModeBar": False})

        with r3_right:
            st.markdown(
                '<div class="panel-header-sage">🏆 &nbsp; Perbandingan Kinerja Model</div>',
                unsafe_allow_html=True,
            )
            rows_html = ""
            for _, r in df_models.iterrows():
                status_text = str(r["Status"])
                is_best = "terpilih" in status_text.lower()
                model_cell = f"<b>{r['Model']}</b>" if is_best else r["Model"]
                status_cell = (
                    '<span class="badge-best">✓ Terpilih</span>'
                    if is_best
                    else f'<span style="color:#64748B; font-size:0.78rem;">{status_text}</span>'
                )
                rows_html += (
                    f"<tr>"
                    f"<td>{model_cell}</td>"
                    f"<td>{fmt_id(r['AIC'], 4)}</td>"
                    f"<td>{fmt_id(r['RMSE'], 4)}</td>"
                    f"<td style='text-align:center;'>{status_cell}</td>"
                    f"</tr>"
                )
            st.markdown(
                f"""
                <div class="panel-body" style="min-height: 195px;">
                    <table class="model-table">
                        <thead>
                            <tr>
                                <th>Model</th>
                                <th>AIC ↓</th>
                                <th>RMSE ↓</th>
                                <th style="text-align:center;">Status</th>
                            </tr>
                        </thead>
                        <tbody>{rows_html}</tbody>
                    </table>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # PANEL TAMBAHAN KHUSUS TAB ANALISIS ARIMA-GARCH (Evaluasi Out-of-Sample 238 Observasi)
    if st.session_state.active_menu == "Analisis ARIMA-GARCH":
        st.markdown(
            '<div class="panel-header-navy">🧪 &nbsp; Evaluasi Out-of-Sample Data Uji (238 Observasi)</div>',
            unsafe_allow_html=True,
        )
        fig_uji = go.Figure()
        fig_uji.add_trace(
            go.Scatter(
                x=df_uji["Date"],
                y=df_uji["Aktual_LogRet"] * 100,
                mode="lines",
                name="Aktual Log Return",
                line=dict(color="#13294B", width=1.3),
            )
        )
        fig_uji.add_trace(
            go.Scatter(
                x=df_uji["Date"],
                y=df_uji["Prediksi_LogRet"] * 100,
                mode="lines",
                name="Prediksi Mean ARIMA(2,0,2)",
                line=dict(color="#D64545", width=1.8),
            )
        )
        fig_uji.update_layout(
            height=220,
            margin=dict(l=45, r=18, t=28, b=28),
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            yaxis=dict(ticksuffix="%", gridcolor="#E2E8F0", tickfont=dict(size=10)),
            xaxis=dict(gridcolor="#F1F5F9", tickfont=dict(size=10)),
        )
        st.plotly_chart(fig_uji, use_container_width=True, config={"displayModeBar": False})

    # BARIS 4: FORECAST 10 HARI BURSA & RINGKASAN ANALISIS
    if st.session_state.active_menu in ["Ringkasan", "Forecast"]:
        r4_left, r4_right = st.columns(2)
        with r4_left:
            st.markdown(
                '<div class="panel-header-navy">📅 &nbsp; Forecast 10 Periode Berikutnya</div>',
                unsafe_allow_html=True,
            )
            fc_chart_col, fc_list_col = st.columns([2.25, 1.15])

            # Ambil 10 hari aktual terakhir + 10 hari forecast agar proporsi grafik rapi
            df_fc_plot = df_fc.tail(20).copy()
            df_fc_plot["Label"] = df_fc_plot["Date"].dt.strftime("%d %b")

            with fc_chart_col:
                fig_fc = go.Figure()
                fc_valid = df_fc_plot.dropna(subset=["Batas_Bawah_95", "Batas_Atas_95"])
                fig_fc.add_trace(
                    go.Scatter(
                        x=list(fc_valid["Label"]) + list(fc_valid["Label"])[::-1],
                        y=list(fc_valid["Batas_Atas_95"]) + list(fc_valid["Batas_Bawah_95"])[::-1],
                        fill="toself",
                        fillcolor="rgba(214, 69, 69, 0.16)",
                        line=dict(color="rgba(255,255,255,0)"),
                        name="95% CI",
                        hoverinfo="skip",
                    )
                )
                fig_fc.add_trace(
                    go.Scatter(
                        x=df_fc_plot["Label"],
                        y=df_fc_plot["Harga_Aktual"],
                        mode="lines+markers",
                        name="Aktual",
                        line=dict(color="#13294B", width=2.2),
                        marker=dict(size=5, color="#13294B"),
                    )
                )
                fig_fc.add_trace(
                    go.Scatter(
                        x=df_fc_plot["Label"],
                        y=df_fc_plot["Harga_Forecast"],
                        mode="lines+markers",
                        name="Prediksi",
                        line=dict(color="#D64545", width=2.2),
                        marker=dict(size=5, color="#D64545"),
                    )
                )
                fig_fc.update_layout(
                    height=205,
                    margin=dict(l=48, r=8, t=28, b=28),
                    paper_bgcolor="#FFFFFF",
                    plot_bgcolor="#FFFFFF",
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5, font=dict(size=10)),
                    yaxis=dict(
                        title="Harga (Rp)",
                        title_font=dict(size=11, color="#334155"),
                        gridcolor="#E2E8F0",
                        tickfont=dict(size=10, color="#475569"),
                    ),
                    xaxis=dict(gridcolor="#F1F5F9", tickfont=dict(size=9, color="#475569"), nticks=7),
                )
                st.plotly_chart(fig_fc, use_container_width=True, config={"displayModeBar": False})

            with fc_list_col:
                fc_only = df_fc[df_fc["Harga_Aktual"].isna()].reset_index(drop=True)
                lines_html = "".join(
                    f"<div><b>H+{i+1}</b> ({r['Date'].strftime('%d/%m')}): {fmt_rp(r['Harga_Forecast'])}</div>"
                    for i, r in fc_only.head(5).iterrows()
                )
                st.markdown(
                    f"""
                    <div class="forecast-box" style="margin-top:0.5rem;">
                        <div style="font-weight:700; color:#102542; margin-bottom:0.35rem; font-size:0.78rem;">
                            Forecast Harga (H+1 s.d. H+10)
                        </div>
                        <div style="line-height:1.52; font-size:0.74rem; color:#1E293B;">
                            {lines_html}
                            <div style="color:#64748B; margin-top:2px;">H+10: <b>{fmt_rp(fc_only['Harga_Forecast'].iloc[-1])}</b></div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with r4_right:
            st.markdown(
                '<div class="panel-header-navy">ℹ️ &nbsp; Ringkasan Analisis</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f"""
                <div class="panel-body" style="min-height: 205px; display:flex; justify-content:space-between; align-items:flex-end;">
                    <ul class="summary-list">
                        <li><span class="check-circle">✓</span> Model terbaik: <b>{best_model_name}</b></li>
                        <li><span class="check-circle">✓</span> Akurasi uji baik (<b>RMSE: {fmt_id(best_rmse, 4)}</b>)</li>
                        <li><span class="check-circle">✓</span> Efek ARCH/GARCH tertangkap signifikan</li>
                        <li><span class="check-circle">✓</span> Forecast 10 hari berada dalam pita 95% CI</li>
                    </ul>
                    <div style="text-align:right; padding-left:0.5rem; flex-shrink:0;">
                        <div style="font-size:1.55rem; font-weight:900; color:#D64545;
                                    text-shadow: -1px -1px 0 #13294B, 1px -1px 0 #13294B,
                                                 -1px 1px 0 #13294B, 1px 1px 0 #13294B;
                                    font-style:italic; line-height:1;">Cimory</div>
                        <div style="color:#13294B; font-size:0.72rem; font-style:italic; font-weight:600; margin-top:3px;">
                            Untuk Hidup Lebih Baik
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
