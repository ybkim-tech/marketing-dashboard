# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import glob, os
from datetime import timedelta

st.set_page_config(page_title="마케팅 성과 대시보드", layout="wide", page_icon="📊")

# ── CSS ──────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Pretendard:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Pretendard', sans-serif; }
.stApp { background: #F8F9FC; }
.block-container { padding: 2rem 2.5rem 3rem; max-width: 1400px; }
h1 { font-size: 1.5rem !important; font-weight: 700 !important; color: #0F172A !important; letter-spacing: -0.02em; }
h2, h3 { font-size: 1rem !important; font-weight: 600 !important; color: #374151 !important; }

[data-testid="stMetric"] {
    background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 14px;
    padding: 1.2rem 1.4rem !important;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04), 0 4px 16px rgba(0,0,0,0.03);
    transition: box-shadow 0.2s, border-color 0.2s;
}
[data-testid="stMetric"]:hover { box-shadow: 0 2px 8px rgba(0,0,0,0.06); border-color: #BFDBFE; }
[data-testid="stMetricLabel"] { font-size: 0.72rem !important; font-weight: 600 !important; color: #6B7280 !important; text-transform: uppercase; letter-spacing: 0.08em; }
[data-testid="stMetricValue"] { font-size: 2rem !important; font-weight: 800 !important; color: #0F172A !important; letter-spacing: -0.02em; line-height: 1.1 !important; }
[data-testid="stMetricDelta"] { font-size: 0.82rem !important; font-weight: 500 !important; }

[data-testid="stSidebar"] { background: #FFFFFF !important; border-right: 1px solid #E5E7EB; }
[data-testid="stTabs"] button { font-size: 0.83rem !important; font-weight: 500 !important; }
[data-testid="stTabs"] button[aria-selected="true"] { color: #2563EB !important; font-weight: 600 !important; }
[data-testid="baseButton-secondary"] {
    background: #FFFFFF !important; border: 1px solid #E5E7EB !important;
    color: #374151 !important; border-radius: 8px !important; font-size: 0.8rem !important;
}
[data-testid="stExpander"] { border: 1px solid #E5E7EB !important; border-radius: 12px !important; background: #FFFFFF; }
hr { border-color: #F1F5F9 !important; margin: 0.8rem 0 !important; }
.section-label {
    font-size: 0.7rem; font-weight: 700; color: #6B7280;
    text-transform: uppercase; letter-spacing: 0.1em;
    background: #F3F4F6; padding: 3px 10px; border-radius: 20px;
    display: inline-block; margin-bottom: 0.6rem; margin-top: 0.2rem;
}
.ch-card {
    background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 16px;
    padding: 1.2rem 1.4rem; height: 100%;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}
.ch-card-name { font-size: 0.72rem; font-weight: 700; color: #6B7280; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 0.3rem; }
.ch-card-signal { font-size: 1.2rem; display: inline-block; margin-bottom: 0.4rem; }
.ch-card-roas { font-size: 2rem; font-weight: 800; color: #0F172A; letter-spacing: -0.02em; line-height: 1; }
.ch-card-sub { font-size: 0.78rem; color: #6B7280; margin-top: 0.5rem; display: flex; gap: 1rem; }
.ch-card-sub span { display: flex; flex-direction: column; }
.ch-card-sub .sub-label { font-size: 0.65rem; text-transform: uppercase; letter-spacing: 0.06em; color: #9CA3AF; }
.ch-card-sub .sub-val { font-size: 0.82rem; font-weight: 600; color: #374151; }
.alert-box {
    padding: 0.8rem 1rem; border-radius: 10px; margin-bottom: 0.5rem;
    font-size: 0.83rem; font-weight: 500;
}
.alert-red { background: #FEF2F2; border: 1px solid #FECACA; color: #991B1B; }
.alert-yellow { background: #FFFBEB; border: 1px solid #FDE68A; color: #92400E; }
.alert-green { background: #F0FDF4; border: 1px solid #BBF7D0; color: #166534; }
</style>
""", unsafe_allow_html=True)

# ── Plotly 공통 테마 ──────────────────────────────────────────────
PALETTE = ["#2563EB", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#06B6D4"]

# 채널 고정 컬러
CH_COLOR = {
    "구글":  "#EF4444",   # Red
    "메타":  "#1877F2",   # Meta Blue
    "네이버": "#03C75A",  # Naver Green
}
CH_COLOR_LIGHT = {
    "구글":  "#FEE2E2",
    "메타":  "#DBEAFE",
    "네이버": "#DCFCE7",
}
CH_COLOR_TEXT = {
    "구글":  "#B91C1C",
    "메타":  "#1D4ED8",
    "네이버": "#15803D",
}
CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Pretendard, sans-serif", color="#374151", size=12),
    margin=dict(l=12, r=12, t=36, b=12),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
    hoverlabel=dict(bgcolor="#1E293B", font_color="#F8FAFC", font_size=12, bordercolor="#1E293B"),
    xaxis=dict(showgrid=False, zeroline=False, tickfont=dict(size=11, color="#9CA3AF")),
    yaxis=dict(showgrid=True, gridcolor="#F1F5F9", zeroline=False, tickfont=dict(size=11, color="#9CA3AF")),
)

def apply_theme(fig, **overrides):
    layout = {**CHART_LAYOUT, **overrides}
    fig.update_layout(**layout)
    fig.update_traces(marker_line_width=0)
    return fig

def ch_palette(channels):
    """채널 리스트 순서에 맞는 컬러 리스트 반환"""
    return [CH_COLOR.get(ch, "#94A3B8") for ch in channels]

# ── 데이터 경로 ───────────────────────────────────────────────────
ROOT_DIR = Path(__file__).parent
CH_DIR   = ROOT_DIR / "data" / "channel"
AF_DIR   = ROOT_DIR / "data" / "appsflyer"


def read_file(path: Path) -> pd.DataFrame:
    pq = path.with_suffix(".parquet")
    if pq.exists():
        return pd.read_parquet(pq)
    for enc in ["utf-8-sig", "utf-8", "cp949"]:
        try:
            return pd.read_csv(path, encoding=enc)
        except UnicodeDecodeError:
            continue
    return pd.read_csv(path, encoding="cp949", errors="replace")


def collect_files(folder: Path, suffix: str):
    pq_files  = sorted(folder.glob(f"*_{suffix}.parquet"))
    csv_files = sorted(folder.glob(f"*_{suffix}.csv"))
    pq_stems  = {f.stem for f in pq_files}
    return pq_files + [f for f in csv_files if f.stem not in pq_stems]


def get_file_signature() -> str:
    files = sorted(list(CH_DIR.glob("*_channel.*")) + list(AF_DIR.glob("*_appsflyer.*")))
    return "|".join(f"{f}:{os.path.getmtime(f)}" for f in files)


@st.cache_data(show_spinner="데이터 불러오는 중…")
def load_data(_sig: str) -> pd.DataFrame | None:
    ch_files = collect_files(CH_DIR, "channel")
    af_files = collect_files(AF_DIR, "appsflyer")
    if not ch_files:
        return None
    ch = pd.concat([pd.read_parquet(f) if f.suffix == ".parquet" else read_file(f)
                    for f in ch_files], ignore_index=True)
    af = pd.concat([pd.read_parquet(f) if f.suffix == ".parquet" else read_file(f)
                    for f in af_files], ignore_index=True)
    channel_map = {"googleadwords_int": "구글", "Facebook Ads": "메타", "naver_search": "네이버"}
    af["채널"] = af["미디어소스"].map(channel_map).fillna(af["미디어소스"])
    join_keys = ["일", "채널", "캠페인", "그룹", "소재"]
    merged = pd.merge(ch, af[join_keys + ["클릭", "회원가입", "구매", "구매매출"]],
                      on=join_keys, how="left", suffixes=("_ch", "_af"))
    merged["일"] = pd.to_datetime(merged["일"])
    return merged


# ── 소재 네이밍 파서 ──────────────────────────────────────────────
def parse_creatives(df: pd.DataFrame) -> pd.DataFrame:
    """소재명 → 포맷/카테고리/시즌/AB/버전 컬럼 추가"""
    def parse(name):
        parts = name.split("_")
        fmt     = parts[0]
        version = parts[-1] if parts[-1].startswith("v") else None
        rest    = parts[1:] if not version else parts[1:-1]
        # AB 여부: 마지막 rest가 단일 대문자(A/B/C)
        ab = None
        if rest and len(rest[-1]) == 1 and rest[-1].isupper():
            ab   = rest[-1]
            rest = rest[:-1]
        category = rest[0] if len(rest) > 0 else None
        season   = rest[1] if len(rest) > 1 else None
        return pd.Series({"포맷": fmt, "카테고리": category, "시즌": season, "AB": ab, "버전": version})
    parsed = df["소재"].apply(parse)
    return pd.concat([df, parsed], axis=1)


# ── KPI 헬퍼 ─────────────────────────────────────────────────────
ACQUISITION_STAGES = {
    "신규획득":    ["GGL_CMP_01_플러스가입", "META_CMP_01_신규유저", "META_CMP_02_룩얼라이크"],
    "리타겟팅/전환": ["GGL_CMP_02_리타겟팅", "GGL_CMP_03_첫구매"],
    "리텐션":     ["META_CMP_03_재구매", "NVR_CMP_03_재구매"],
    "브랜드/검색": ["NVR_CMP_01_브랜드KW", "NVR_CMP_02_일반KW"],
}

def col(df, name_ch, name_af=None):
    ch = f"{name_ch}_ch" if f"{name_ch}_ch" in df.columns else name_ch
    af = (f"{name_af}_af" if f"{name_af}_af" in df.columns else name_af) if name_af else None
    return ch, af

def kpi(df):
    clk_ch = "클릭_ch"  if "클릭_ch"  in df.columns else "클릭"
    reg_af = "회원가입_af" if "회원가입_af" in df.columns else "회원가입"
    pur_af = "구매_af"   if "구매_af"   in df.columns else "구매"
    rev_af = "구매매출_af" if "구매매출_af" in df.columns else "구매매출"
    clk_af = "클릭_af"  if "클릭_af"  in df.columns else None
    cost   = "비용"
    imp    = "노출"
    total_cost = df[cost].sum()
    total_pur  = df[pur_af].sum()
    total_rev  = df[rev_af].sum()
    total_clk  = df[clk_ch].sum()
    total_imp  = df[imp].sum()
    return {
        "비용":    total_cost,
        "구매":    total_pur,
        "구매매출": total_rev,
        "ROAS":   round(total_rev / total_cost * 100, 1) if total_cost else 0,
        "CPA":    round(total_cost / total_pur, 0) if total_pur else 0,
        "CTR":    round(total_clk / total_imp * 100, 2) if total_imp else 0,
        "회원가입": df[reg_af].sum(),
        "클릭_ch":  total_clk,
        "클릭_af":  df[clk_af].sum() if clk_af and clk_af in df.columns else None,
        "_cols": {"pur_af": pur_af, "rev_af": rev_af, "clk_ch": clk_ch, "clk_af": clk_af,
                  "reg_af": reg_af, "cost": cost, "imp": imp},
    }


# ── 이상치 감지 ───────────────────────────────────────────────────
def detect_anomalies(today_df, prev_df=None, prev_week_df=None):
    alerts = []
    cols = kpi(today_df)["_cols"]

    # 채널별 CTR 체크
    ch_agg = today_df.groupby("채널").agg(
        노출=(cols["imp"], "sum"), 클릭=(cols["clk_ch"], "sum"),
        비용=(cols["cost"], "sum"), 구매=(cols["pur_af"], "sum"),
        구매매출=(cols["rev_af"], "sum"),
    ).reset_index()
    ch_agg["CTR"]  = ch_agg["클릭"] / ch_agg["노출"] * 100
    ch_agg["ROAS"] = ch_agg["구매매출"] / ch_agg["비용"] * 100

    for _, row in ch_agg.iterrows():
        if row["CTR"] < 0.1:
            alerts.append(("red", f"[{row['채널']}] CTR {row['CTR']:.2f}% — 소재 피로 의심 (기준 < 0.1%)"))
        if row["ROAS"] < 100:
            alerts.append(("red", f"[{row['채널']}] ROAS {row['ROAS']:.1f}% — 적자 캠페인 (기준 < 100%)"))

    # 전일 대비 CTR 변화
    if prev_df is not None and not prev_df.empty:
        prev_agg = prev_df.groupby("채널").agg(
            노출=(cols["imp"], "sum"), 클릭=(cols["clk_ch"], "sum")).reset_index()
        prev_agg["CTR_prev"] = prev_agg["클릭"] / prev_agg["노출"] * 100
        merged = ch_agg.merge(prev_agg[["채널", "CTR_prev"]], on="채널", how="left")
        for _, row in merged.iterrows():
            if pd.notna(row.get("CTR_prev")) and row["CTR_prev"] > 0:
                change = (row["CTR"] - row["CTR_prev"]) / row["CTR_prev"] * 100
                if change <= -30:
                    alerts.append(("yellow", f"[{row['채널']}] CTR 전일 대비 {change:.1f}% — 입찰/소재 이슈 확인"))

    # 전주 동요일 대비 CPA
    if prev_week_df is not None and not prev_week_df.empty:
        pw_agg = prev_week_df.groupby("채널").agg(
            비용=(cols["cost"], "sum"), 구매=(cols["pur_af"], "sum")).reset_index()
        pw_agg["CPA_prev"] = pw_agg["비용"] / pw_agg["구매"].replace(0, pd.NA)
        ch_agg["CPA"] = ch_agg["비용"] / ch_agg["구매"].replace(0, pd.NA)
        merged2 = ch_agg.merge(pw_agg[["채널", "CPA_prev"]], on="채널", how="left")
        for _, row in merged2.iterrows():
            if pd.notna(row.get("CPA_prev")) and pd.notna(row.get("CPA")) and row["CPA_prev"] > 0:
                change = (row["CPA"] - row["CPA_prev"]) / row["CPA_prev"] * 100
                if change >= 30:
                    alerts.append(("yellow", f"[{row['채널']}] CPA 전주동요일 대비 +{change:.1f}% — 원인 파악 필요"))

    # 클릭 괴리 (채널 vs AF)
    if cols["clk_af"] and cols["clk_af"] in today_df.columns:
        for _, row in today_df.groupby("채널").agg(
            ch=(cols["clk_ch"], "sum"), af=(cols["clk_af"], "sum")).reset_index().iterrows():
            if row["ch"] > 0:
                gap = abs(row["ch"] - row["af"]) / row["ch"] * 100
                if gap > 30:
                    alerts.append(("yellow", f"[{row['채널']}] 클릭 채널 vs AF 괴리 {gap:.1f}% — 트래킹 이슈 의심"))

    return alerts


# ── 메인 ─────────────────────────────────────────────────────────
sig    = get_file_signature()
merged = load_data(sig)

col_title, col_btn = st.columns([10, 1])
col_title.title("마케팅 성과 대시보드")
if col_btn.button("새로고침", type="secondary"):
    load_data.clear()
    st.rerun()

if merged is None:
    st.error(f"`data/channel/` 폴더에 파일이 없습니다.")
    st.stop()

merged_parsed = parse_creatives(merged)

# ── 사이드바 ──────────────────────────────────────────────────────
with st.sidebar:
    st.header("필터")
    date_min = merged["일"].min().date()
    date_max = merged["일"].max().date()
    date_range = st.date_input("기간", value=(date_min, date_max),
                               min_value=date_min, max_value=date_max)
    channels  = st.multiselect("채널",   sorted(merged["채널"].unique()),   default=sorted(merged["채널"].unique()))
    campaigns = st.multiselect("캠페인", sorted(merged["캠페인"].unique()), default=sorted(merged["캠페인"].unique()))

d_from, d_to = (date_range if isinstance(date_range, (list, tuple)) and len(date_range) == 2
                else (date_range, date_range))

df = merged_parsed[
    (merged_parsed["일"] >= pd.to_datetime(d_from))
    & (merged_parsed["일"] <= pd.to_datetime(d_to))
    & (merged_parsed["채널"].isin(channels))
    & (merged_parsed["캠페인"].isin(campaigns))
].copy()

c = kpi(df)["_cols"]  # 컬럼명 단축

# ── 탭 ───────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "데일리 브리핑", "채널 & 캠페인", "소재 분석", "트렌드", "원본 데이터"
])

# ════════════════════════════════════════════════════════════════
# TAB 1 — 데일리 브리핑
# ════════════════════════════════════════════════════════════════
with tab1:
    all_dates = sorted(merged["일"].unique())
    latest    = pd.Timestamp(d_to)

    # 전일 & 전전일 자동 감지
    prev_dates = [d for d in all_dates if d < latest]
    today_df   = df[df["일"] == latest]
    prev_df    = df[df["일"] == prev_dates[-1]] if prev_dates else pd.DataFrame()
    prev_week_date = latest - pd.Timedelta(days=7)
    prev_week_df   = merged_parsed[merged_parsed["일"] == prev_week_date] if prev_week_date in all_dates else pd.DataFrame()

    date_label = latest.strftime("%Y-%m-%d")
    prev_label = prev_dates[-1].strftime("%Y-%m-%d") if prev_dates else "없음"

    st.markdown(f'<p class="section-label">📅 {date_label} 기준  ·  비교: {prev_label}</p>', unsafe_allow_html=True)

    # KPI 카드 (전일 대비 delta)
    today_k = kpi(today_df)
    prev_k  = kpi(prev_df) if not prev_df.empty else None

    def delta(key, fmt=None):
        if prev_k is None:
            return None
        d = today_k[key] - prev_k[key]
        if fmt == "pct":
            return f"{d:+.1f}%p"
        elif fmt == "won":
            return f"{d:+,.0f}원"
        return f"{d:+,.0f}"

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("ROAS",    f"{today_k['ROAS']:.1f}%",    delta("ROAS", "pct"))
    k2.metric("CPA",     f"₩{today_k['CPA']:,.0f}",    delta("CPA", "won"))
    k3.metric("총 비용",  f"₩{today_k['비용']:,.0f}",   delta("비용", "won"))
    k4.metric("구매건수", f"{today_k['구매']:,.0f}건",   delta("구매"))

    st.divider()

    alerts = detect_anomalies(today_df, prev_df if not prev_df.empty else None,
                              prev_week_df if not prev_week_df.empty else None)

    ch_today = today_df.groupby("채널").agg(
        비용=(c["cost"], "sum"), 구매매출=(c["rev_af"], "sum"),
        구매=(c["pur_af"], "sum"),
    ).reset_index()
    ch_today["ROAS"] = (ch_today["구매매출"] / ch_today["비용"] * 100).round(1)
    ch_today["CPA"]  = (ch_today["비용"] / ch_today["구매"].replace(0, pd.NA)).round(0)

    def signal(roas):
        if roas >= 300: return ("🟢", "#10B981", "#065F46")
        if roas >= 100: return ("🟡", "#F59E0B", "#92400E")
        return ("🔴", "#EF4444", "#991B1B")

    # 알람 + 채널 카드 2열
    al_col, ch_col = st.columns([1, 2])

    with al_col:
        st.markdown('<p class="section-label">이상치 알람</p>', unsafe_allow_html=True)
        if alerts:
            for level, msg in alerts:
                css = "alert-red" if level == "red" else "alert-yellow"
                icon = "🔴" if level == "red" else "🟡"
                st.markdown(f'<div class="alert-box {css}">{icon} {msg}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="alert-box alert-green">🟢 이상 없음 — 모든 지표 정상 범위</div>', unsafe_allow_html=True)

    with ch_col:
        st.markdown('<p class="section-label">채널별 ROAS</p>', unsafe_allow_html=True)
        ch_subcols = st.columns(len(ch_today))
        for i, (_, row) in enumerate(ch_today.iterrows()):
            sig_icon, _, _ = signal(row["ROAS"])
            ch_name  = row["채널"]
            ch_c     = CH_COLOR.get(ch_name, "#6B7280")
            ch_light = CH_COLOR_LIGHT.get(ch_name, "#F3F4F6")
            ch_text  = CH_COLOR_TEXT.get(ch_name, "#374151")
            cpa_str  = f"₩{row['CPA']:,.0f}" if pd.notna(row["CPA"]) else "-"
            cost_str = f"₩{row['비용']:,.0f}"
            ch_subcols[i].markdown(f"""
<div class="ch-card" style="border-top: 4px solid {ch_c}">
  <div style="display:inline-block; background:{ch_light}; color:{ch_text};
       font-size:0.68rem; font-weight:700; letter-spacing:0.06em;
       padding:2px 8px; border-radius:20px; margin-bottom:0.5rem;">{ch_name}</div>
  <div style="display:flex; align-items:baseline; gap:0.4rem; margin-bottom:0.4rem;">
    <span style="font-size:1rem">{sig_icon}</span>
    <span class="ch-card-roas" style="color:{ch_c}">{row['ROAS']:.1f}%</span>
  </div>
  <div class="ch-card-sub">
    <span><span class="sub-label">CPA</span><span class="sub-val">{cpa_str}</span></span>
    <span><span class="sub-label">비용</span><span class="sub-val">{cost_str}</span></span>
  </div>
</div>""", unsafe_allow_html=True)

    # 클릭 괴리
    if c["clk_af"] and c["clk_af"] in today_df.columns:
        st.divider()
        st.markdown('<p class="section-label">클릭 채널 vs AppsFlyer 괴리</p>', unsafe_allow_html=True)
        gap_df = today_df.groupby("채널").agg(
            클릭_채널=(c["clk_ch"], "sum"), 클릭_AF=(c["clk_af"], "sum")
        ).reset_index()
        gap_df["괴리율"] = ((gap_df["클릭_채널"] - gap_df["클릭_AF"]).abs()
                           / gap_df["클릭_채널"] * 100).round(1)
        gap_df["상태"] = gap_df["괴리율"].apply(lambda x: "🔴 주의" if x > 30 else "🟢 정상")
        gap_df["괴리율표시"] = gap_df["괴리율"].apply(lambda x: f"{x:.1f}%")
        st.dataframe(gap_df[["상태", "채널", "클릭_채널", "클릭_AF", "괴리율표시"]].rename(
            columns={"괴리율표시": "괴리율"}),
            use_container_width=True, hide_index=True)


# ════════════════════════════════════════════════════════════════
# TAB 2 — 채널 & 캠페인
# ════════════════════════════════════════════════════════════════
with tab2:
    ch_agg = df.groupby("채널").agg(
        비용=(c["cost"], "sum"), 노출=(c["imp"], "sum"), 클릭=(c["clk_ch"], "sum"),
        회원가입=(c["reg_af"], "sum"), 구매=(c["pur_af"], "sum"), 구매매출=(c["rev_af"], "sum"),
    ).reset_index()
    ch_agg["ROAS"] = (ch_agg["구매매출"] / ch_agg["비용"] * 100).round(1)
    ch_agg["CPA"]  = (ch_agg["비용"] / ch_agg["구매"].replace(0, pd.NA)).round(0)
    ch_agg["CTR"]  = (ch_agg["클릭"] / ch_agg["노출"] * 100).round(2)

    _cp = ch_palette(ch_agg["채널"].tolist())
    st.markdown('<p class="section-label">채널별 핵심 지표</p>', unsafe_allow_html=True)
    t1, t2, t3 = st.tabs(["비용 & 매출", "전환 지표", "효율 지표"])
    with t1:
        c1, c2 = st.columns(2)
        c1.plotly_chart(apply_theme(px.bar(ch_agg, x="채널", y="비용", color="채널",
            color_discrete_map=CH_COLOR, text_auto=True, title="채널별 비용")), width="stretch")
        c2.plotly_chart(apply_theme(px.bar(ch_agg, x="채널", y="구매매출", color="채널",
            color_discrete_map=CH_COLOR, text_auto=True, title="채널별 구매매출")), width="stretch")
    with t2:
        c1, c2 = st.columns(2)
        c1.plotly_chart(apply_theme(px.bar(ch_agg, x="채널", y="회원가입", color="채널",
            color_discrete_map=CH_COLOR, text_auto=True, title="채널별 회원가입")), width="stretch")
        c2.plotly_chart(apply_theme(px.bar(ch_agg, x="채널", y="구매", color="채널",
            color_discrete_map=CH_COLOR, text_auto=True, title="채널별 구매")), width="stretch")
    with t3:
        c1, c2, c3 = st.columns(3)
        c1.plotly_chart(apply_theme(px.bar(ch_agg, x="채널", y="ROAS", color="채널",
            color_discrete_map=CH_COLOR, text_auto=True, title="ROAS (%)")), width="stretch")
        c2.plotly_chart(apply_theme(px.bar(ch_agg, x="채널", y="CPA", color="채널",
            color_discrete_map=CH_COLOR, text_auto=True, title="CPA")), width="stretch")
        c3.plotly_chart(apply_theme(px.bar(ch_agg, x="채널", y="CTR", color="채널",
            color_discrete_map=CH_COLOR, text_auto=True, title="CTR (%)")), width="stretch")

    st.divider()

    # 획득 단계별
    st.markdown('<p class="section-label">획득 단계별 성과</p>', unsafe_allow_html=True)
    stage_map = {camp: stage for stage, camps in ACQUISITION_STAGES.items() for camp in camps}
    df_stage = df.copy()
    df_stage["획득단계"] = df_stage["캠페인"].map(stage_map).fillna("기타")
    stage_agg = df_stage.groupby("획득단계").agg(
        비용=(c["cost"], "sum"), 구매=(c["pur_af"], "sum"), 구매매출=(c["rev_af"], "sum"),
    ).reset_index()
    stage_agg["ROAS"] = (stage_agg["구매매출"] / stage_agg["비용"] * 100).round(1)

    c1, c2 = st.columns(2)
    c1.plotly_chart(apply_theme(px.bar(
        stage_agg, x="획득단계", y="비용", color="획득단계",
        color_discrete_sequence=PALETTE, text_auto=True, title="단계별 비용"
    )), width="stretch")
    c2.plotly_chart(apply_theme(px.bar(
        stage_agg, x="획득단계", y="ROAS", color="획득단계",
        color_discrete_sequence=PALETTE, text_auto=True, title="단계별 ROAS (%)"
    )), width="stretch")

    st.divider()

    # 캠페인 트리맵
    st.markdown('<p class="section-label">캠페인 트리맵 — 크기: 비용 · 색상: ROAS</p>', unsafe_allow_html=True)
    camp_agg = df.groupby(["채널", "캠페인"]).agg(
        비용=(c["cost"], "sum"), 구매=(c["pur_af"], "sum"), 구매매출=(c["rev_af"], "sum"),
    ).reset_index()
    camp_agg["ROAS"] = (camp_agg["구매매출"] / camp_agg["비용"] * 100).round(1)
    fig_tree = px.treemap(camp_agg, path=["채널", "캠페인"], values="비용", color="ROAS",
                          color_continuous_scale=[[0, "#EF4444"], [0.5, "#F59E0B"], [1, "#10B981"]])
    fig_tree.update_layout(**{k: v for k, v in CHART_LAYOUT.items() if k not in ("xaxis", "yaxis")})
    st.plotly_chart(fig_tree, width="stretch")


# ════════════════════════════════════════════════════════════════
# TAB 3 — 소재 분석
# ════════════════════════════════════════════════════════════════
with tab3:
    cr = df.copy()

    def cr_agg(group_col):
        agg = cr.groupby(group_col).agg(
            비용=(c["cost"], "sum"), 구매=(c["pur_af"], "sum"),
            구매매출=(c["rev_af"], "sum"), 노출=(c["imp"], "sum"), 클릭=(c["clk_ch"], "sum"),
        ).reset_index()
        agg["ROAS"] = (agg["구매매출"] / agg["비용"] * 100).round(1)
        agg["CPA"]  = (agg["비용"] / agg["구매"].replace(0, pd.NA)).round(0)
        agg["CTR"]  = (agg["클릭"] / agg["노출"] * 100).round(2)
        return agg

    # 포맷별
    st.markdown('<p class="section-label">포맷별 성과 (VID / IMG / CRS / TXT)</p>', unsafe_allow_html=True)
    fmt_agg = cr_agg("포맷")
    c1, c2 = st.columns(2)
    c1.plotly_chart(apply_theme(px.bar(fmt_agg, x="포맷", y="ROAS", color="포맷",
        color_discrete_sequence=PALETTE, text_auto=True, title="포맷별 ROAS (%)")), width="stretch")
    c2.plotly_chart(apply_theme(px.bar(fmt_agg, x="포맷", y="CTR", color="포맷",
        color_discrete_sequence=PALETTE, text_auto=True, title="포맷별 CTR (%)")), width="stretch")

    st.divider()

    # 카테고리별
    st.markdown('<p class="section-label">카테고리별 성과 (메시지 유형)</p>', unsafe_allow_html=True)
    cat_agg = cr_agg("카테고리").dropna(subset=["카테고리"])
    c1, c2 = st.columns(2)
    c1.plotly_chart(apply_theme(px.bar(cat_agg.sort_values("ROAS", ascending=False),
        x="카테고리", y="ROAS", color="카테고리",
        color_discrete_sequence=PALETTE, text_auto=True, title="카테고리별 ROAS (%)")), width="stretch")
    c2.plotly_chart(apply_theme(px.bar(cat_agg.sort_values("비용", ascending=False),
        x="카테고리", y="비용", color="카테고리",
        color_discrete_sequence=PALETTE, text_auto=True, title="카테고리별 비용")), width="stretch")

    st.divider()

    # A vs B 비교
    st.markdown('<p class="section-label">A/B 소재 비교</p>', unsafe_allow_html=True)
    ab_df = cr[cr["AB"].notna()].copy()
    if not ab_df.empty:
        ab_agg = ab_df.groupby(["카테고리", "AB"]).agg(
            비용=(c["cost"], "sum"), 구매=(c["pur_af"], "sum"),
            구매매출=(c["rev_af"], "sum"), 노출=(c["imp"], "sum"), 클릭=(c["clk_ch"], "sum"),
        ).reset_index()
        ab_agg["ROAS"] = (ab_agg["구매매출"] / ab_agg["비용"] * 100).round(1)
        ab_agg["CTR"]  = (ab_agg["클릭"] / ab_agg["노출"] * 100).round(2)
        c1, c2 = st.columns(2)
        c1.plotly_chart(apply_theme(px.bar(ab_agg, x="카테고리", y="ROAS", color="AB",
            barmode="group", color_discrete_sequence=PALETTE, text_auto=True,
            title="A/B별 ROAS (%)")), width="stretch")
        c2.plotly_chart(apply_theme(px.bar(ab_agg, x="카테고리", y="CTR", color="AB",
            barmode="group", color_discrete_sequence=PALETTE, text_auto=True,
            title="A/B별 CTR (%)")), width="stretch")
    else:
        st.info("현재 기간에 A/B 소재 데이터가 없습니다.")

    st.divider()

    # v1 vs v2 비교
    st.markdown('<p class="section-label">버전별 비교 (v1 vs v2)</p>', unsafe_allow_html=True)
    ver_agg = cr_agg("버전").dropna(subset=["버전"])
    if len(ver_agg) > 1:
        c1, c2 = st.columns(2)
        c1.plotly_chart(apply_theme(px.bar(ver_agg, x="버전", y="ROAS", color="버전",
            color_discrete_sequence=PALETTE, text_auto=True, title="버전별 ROAS (%)")), width="stretch")
        c2.plotly_chart(apply_theme(px.bar(ver_agg, x="버전", y="CTR", color="버전",
            color_discrete_sequence=PALETTE, text_auto=True, title="버전별 CTR (%)")), width="stretch")
    else:
        st.info("비교할 버전이 1개뿐입니다. 데이터가 더 쌓이면 비교 가능합니다.")

    st.divider()

    # 소재 피로 감지
    st.markdown('<p class="section-label">소재 피로 감지 — CTR 낮은 순</p>', unsafe_allow_html=True)
    fatigue = cr.groupby("소재").agg(
        노출=(c["imp"], "sum"), 클릭=(c["clk_ch"], "sum"),
        비용=(c["cost"], "sum"), ROAS_raw=(c["rev_af"], "sum"),
    ).reset_index()
    fatigue["CTR"]  = (fatigue["클릭"] / fatigue["노출"] * 100).round(2)
    fatigue["ROAS"] = (fatigue["ROAS_raw"] / fatigue["비용"] * 100).round(1)
    fatigue["위험"] = fatigue["CTR"].apply(lambda x: "🔴 위험" if x < 0.1 else ("🟡 주의" if x < 0.3 else "🟢 정상"))
    fatigue_sorted = fatigue.sort_values("CTR").head(10)[["위험", "소재", "CTR", "ROAS", "노출", "클릭"]]
    st.dataframe(fatigue_sorted, use_container_width=True, hide_index=True)


# ════════════════════════════════════════════════════════════════
# TAB 4 — 트렌드
# ════════════════════════════════════════════════════════════════
with tab4:
    trend = df.groupby(["일", "채널"]).agg(
        비용=(c["cost"], "sum"), 구매=(c["pur_af"], "sum"),
        구매매출=(c["rev_af"], "sum"), 노출=(c["imp"], "sum"), 클릭=(c["clk_ch"], "sum"),
    ).reset_index()
    trend["ROAS"] = (trend["구매매출"] / trend["비용"] * 100).round(1)
    trend["CPA"]  = (trend["비용"] / trend["구매"].replace(0, pd.NA)).round(0)
    trend["CTR"]  = (trend["클릭"] / trend["노출"] * 100).round(2)

    if trend["일"].nunique() < 2:
        st.info("트렌드 차트는 2일 이상 데이터가 있어야 표시됩니다. 현재 데이터를 더 추가해주세요.")
        st.markdown("**현재 데이터 요약**")
        total = trend.groupby("채널")[["비용", "ROAS", "CPA"]].mean().reset_index()
        st.dataframe(total, use_container_width=True, hide_index=True)
    else:
        metric_sel = st.selectbox("지표 선택", ["ROAS", "CPA", "비용", "CTR"], key="trend_metric")
        fig_trend = px.line(trend, x="일", y=metric_sel, color="채널",
                            color_discrete_map=CH_COLOR,
                            markers=True, title=f"일별 {metric_sel} 트렌드 (채널별)")
        fig_trend.update_layout(**CHART_LAYOUT)
        fig_trend.update_traces(line=dict(width=2.5))
        st.plotly_chart(fig_trend, width="stretch")

        # WoW 테이블
        st.divider()
        st.markdown('<p class="section-label">전주 동요일 대비 (WoW)</p>', unsafe_allow_html=True)
        latest_d = trend["일"].max()
        wow_curr = trend[trend["일"] == latest_d].groupby("채널")[["비용", "ROAS", "CPA"]].sum().reset_index()
        wow_prev_d = latest_d - pd.Timedelta(days=7)
        wow_prev = trend[trend["일"] == wow_prev_d].groupby("채널")[["비용", "ROAS", "CPA"]].sum().reset_index()
        if not wow_prev.empty:
            wow = wow_curr.merge(wow_prev, on="채널", suffixes=("_이번", "_전주"))
            wow["ROAS_변화"] = (wow["ROAS_이번"] - wow["ROAS_전주"]).apply(lambda x: f"{x:+.1f}%p")
            wow["CPA_변화"]  = (wow["CPA_이번"] - wow["CPA_전주"]).apply(lambda x: f"{x:+,.0f}원")
            st.dataframe(wow[["채널", "ROAS_이번", "ROAS_전주", "ROAS_변화", "CPA_이번", "CPA_전주", "CPA_변화"]],
                         use_container_width=True, hide_index=True)
        else:
            st.info(f"전주 동요일({wow_prev_d.date()}) 데이터가 없습니다.")


# ════════════════════════════════════════════════════════════════
# TAB 5 — 원본 데이터
# ════════════════════════════════════════════════════════════════
with tab5:
    st.dataframe(df, use_container_width=True, height=500)
    st.download_button(
        "CSV 다운로드",
        data=df.to_csv(index=False, encoding="utf-8-sig"),
        file_name="joined_data.csv", mime="text/csv",
    )
    ch_cnt = len(collect_files(CH_DIR, "channel"))
    af_cnt = len(collect_files(AF_DIR, "appsflyer"))
    st.caption(f"data/channel {ch_cnt}개 · data/appsflyer {af_cnt}개  |  parquet 우선 로드")
