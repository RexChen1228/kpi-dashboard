import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import json
import os
from datetime import datetime, date

# ─────────────────────────────────────────
# PASSWORD PROTECTION
# ─────────────────────────────────────────
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("🔒 部門 KPI Dashboard")
    password = st.text_input("輸入訪問密碼", type="password", key="password_input")
    if password == "kpi2024":  # 請更改為你的密碼
        st.session_state.authenticated = True
        st.rerun()
    elif password:
        st.error("密碼錯誤")
    st.stop()

# ─────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────
st.set_page_config(
    page_title="部門 KPI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
}
.stApp {
    background: #060b18;
}
section[data-testid="stSidebar"] {
    background: #0d1526 !important;
    border-right: 1px solid rgba(100,160,255,0.12);
}
section[data-testid="stSidebar"] * { color: #8fa3c8 !important; }
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 { color: #e8f0ff !important; }

.block-container { padding: 1.5rem 2rem !important; }

/* metric cards */
.kpi-card {
    background: #0d1526;
    border: 1px solid rgba(100,160,255,0.12);
    border-radius: 14px;
    padding: 18px 20px;
    position: relative;
    overflow: hidden;
    height: 100%;
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--accent);
    border-radius: 14px 14px 0 0;
}
.kpi-label {
    font-size: 0.62rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #4a5f80;
    margin-bottom: 6px;
    font-family: 'JetBrains Mono', monospace;
}
.kpi-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 2rem;
    font-weight: 700;
    line-height: 1;
    margin-bottom: 4px;
}
.kpi-unit { font-size: 1rem; color: #8fa3c8; }
.kpi-target { font-size: 0.65rem; color: #4a5f80; margin-top: 4px; }
.kpi-note { font-size: 0.65rem; color: #ffb547; margin-top: 3px; }

.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.62rem;
    font-family: 'JetBrains Mono', monospace;
    margin-top: 7px;
}
.badge-ok   { background: rgba(46,222,152,0.12); color: #2ede98; }
.badge-warn { background: rgba(255,181,71,0.12);  color: #ffb547; }
.badge-bad  { background: rgba(255,92,110,0.12);  color: #ff5c6e; }

.alert-box {
    padding: 11px 16px;
    border-radius: 9px;
    margin-bottom: 8px;
    border-left: 3px solid;
    font-size: 0.8rem;
    color: #8fa3c8;
    display: flex;
    gap: 12px;
    align-items: flex-start;
}
.alert-dept {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    font-weight: 700;
    min-width: 40px;
}

.section-title {
    font-size: 0.6rem;
    color: #4a5f80;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    padding-bottom: 8px;
    border-bottom: 1px solid rgba(100,160,255,0.10);
    margin-bottom: 14px;
    margin-top: 8px;
}

.dept-header {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1rem;
    font-weight: 600;
    margin-bottom: 4px;
}

/* hide streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display:none; }

/* 完全隱藏原生 « 收合按鈕，改用自訂按鈕 */
[data-testid="collapsedControl"] { display: none !important; }

/* Streamlit 新版的 sidebar 收合按鈕 */
[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapsedControl"],
button[data-testid="baseButton-header"],
.st-emotion-cache-ujm5ma,
section[data-testid="stSidebar"] button:first-of-type {
    display: none !important;
    visibility: hidden !important;
}


</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# DATA FILE
# ─────────────────────────────────────────
DATA_FILE = os.path.join(os.path.dirname(__file__), "kpi_data.json")

DEPT_COLORS = {
    "RDPM": "#4f8ef7",
    "QTC":  "#8b6fff",
    "GTSD": "#00e5c8",
    "EQM":  "#ffb547",
    "SQA":  "#2ede98",
}

DEFAULT_DATA = {
    "week": 10,
    "updated": str(date.today()),
    "depts": {
        "RDPM": {
            "score": 87, "delta": 3,
            "kpis": [
                {"key": "milestone",  "label": "里程碑達成率",  "value": 90.0, "unit": "%",  "target_op": "≥", "target_val": 90.0,  "note": ""},
                {"key": "ontime",     "label": "準時交付率",    "value": 85.0, "unit": "%",  "target_op": "≥", "target_val": 85.0,  "note": ""},
                {"key": "budget",     "label": "預算執行率",    "value": 78.0, "unit": "%",  "target_op": "≥", "target_val": 85.0,  "note": "偏低需關注"},
                {"key": "progress",   "label": "專案整體進度",  "value": 82.0, "unit": "%",  "target_op": "≥", "target_val": 80.0,  "note": ""},
                {"key": "active",     "label": "進行中專案",    "value": 14.0, "unit": "件", "target_op": "≤", "target_val": 16.0,  "note": ""},
                {"key": "quality",    "label": "交付品質評分",  "value": 88.0, "unit": "%",  "target_op": "≥", "target_val": 85.0,  "note": ""},
            ]
        },
        "QTC": {
            "score": 92, "delta": 5,
            "kpis": [
                {"key": "quote",      "label": "報價時效達成率","value": 95.0, "unit": "%",   "target_op": "≥", "target_val": 90.0,  "note": ""},
                {"key": "convert",    "label": "訂單轉換率",    "value": 88.0, "unit": "%",   "target_op": "≥", "target_val": 85.0,  "note": ""},
                {"key": "csat",       "label": "客戶滿意度",    "value": 4.6,  "unit": "/5",  "target_op": "≥", "target_val": 4.5,   "note": ""},
                {"key": "collect",    "label": "應收帳款回收率","value": 93.0, "unit": "%",   "target_op": "≥", "target_val": 90.0,  "note": ""},
                {"key": "complaint",  "label": "客訴案件數",    "value": 2.0,  "unit": "件",  "target_op": "≤", "target_val": 3.0,   "note": ""},
                {"key": "turnaround", "label": "報價週轉天數",  "value": 1.8,  "unit": "天",  "target_op": "≤", "target_val": 2.0,   "note": ""},
            ]
        },
        "GTSD": {
            "score": 79, "delta": -2,
            "kpis": [
                {"key": "ontime",   "label": "準時交付率",     "value": 82.0, "unit": "%",  "target_op": "≥", "target_val": 90.0,  "note": "連續下滑"},
                {"key": "support",  "label": "技術支援回應率", "value": 75.0, "unit": "%",  "target_op": "≥", "target_val": 85.0,  "note": ""},
                {"key": "doc",      "label": "文件完整度",     "value": 70.0, "unit": "%",  "target_op": "≥", "target_val": 85.0,  "note": "落後最多"},
                {"key": "sites",    "label": "全球站點覆蓋",   "value": 8.0,  "unit": "站", "target_op": "≥", "target_val": 8.0,   "note": ""},
                {"key": "resolve",  "label": "問題解決率",     "value": 80.0, "unit": "%",  "target_op": "≥", "target_val": 85.0,  "note": ""},
                {"key": "sla",      "label": "SLA 達成率",     "value": 78.0, "unit": "%",  "target_op": "≥", "target_val": 85.0,  "note": ""},
            ]
        },
        "EQM": {
            "score": 84, "delta": 0,
            "kpis": [
                {"key": "oee",       "label": "設備稼動率",      "value": 88.0, "unit": "%",  "target_op": "≥", "target_val": 85.0, "note": ""},
                {"key": "pm",        "label": "保養執行率",      "value": 80.0, "unit": "%",  "target_op": "≥", "target_val": 90.0, "note": "待改善"},
                {"key": "mttr",      "label": "平均故障排除時間","value": 4.2,  "unit": "hr", "target_op": "≤", "target_val": 4.0,  "note": "略超標"},
                {"key": "incident",  "label": "設備異常件數",    "value": 3.0,  "unit": "件", "target_op": "≤", "target_val": 5.0,  "note": ""},
                {"key": "quality",   "label": "製程品質合格率",  "value": 91.0, "unit": "%",  "target_op": "≥", "target_val": 90.0, "note": ""},
                {"key": "calibrate", "label": "量測儀器校正率",  "value": 95.0, "unit": "%",  "target_op": "≥", "target_val": 95.0, "note": ""},
            ]
        },
        "SQA": {
            "score": 96, "delta": 1,
            "kpis": [
                {"key": "audit",    "label": "供應商稽核完成率","value": 98.0, "unit": "%",  "target_op": "≥", "target_val": 95.0, "note": ""},
                {"key": "defect",   "label": "來料不良品率",    "value": 0.6,  "unit": "%",  "target_op": "≤", "target_val": 1.0,  "note": "歷史最低"},
                {"key": "capa",     "label": "矯正措施完成率",  "value": 95.0, "unit": "%",  "target_op": "≥", "target_val": 90.0, "note": ""},
                {"key": "agrade",   "label": "A級供應商佔比",   "value": 72.0, "unit": "%",  "target_op": "≥", "target_val": 70.0, "note": ""},
                {"key": "ncr",      "label": "NCR 件數",        "value": 4.0,  "unit": "件", "target_op": "≤", "target_val": 8.0,  "note": ""},
                {"key": "incoming", "label": "來料檢驗合格率",  "value": 98.0, "unit": "%",  "target_op": "≥", "target_val": 97.0, "note": ""},
            ]
        },
    }
}

# ─────────────────────────────────────────
# LOAD / SAVE
# ─────────────────────────────────────────
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return json.loads(json.dumps(DEFAULT_DATA))

def save_data(d):
    d["updated"] = str(date.today())
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

# ─────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────
def get_status(kpi):
    op, tgt, val = kpi["target_op"], kpi["target_val"], kpi["value"]
    if op == "≥":
        if val >= tgt: return "ok"
        if val >= tgt * 0.92: return "warn"
        return "bad"
    else:  # ≤
        if val <= tgt: return "ok"
        if val <= tgt * 1.1: return "warn"
        return "bad"

def status_badge(st):
    m = {"ok": ("badge-ok","✓ 達標"), "warn": ("badge-warn","⚠ 注意"), "bad": ("badge-bad","✗ 未達標")}
    cls, txt = m.get(st, m["ok"])
    return f'<span class="badge {cls}">{txt}</span>'

def recalc_score(dept_data):
    pct_kpis = [k for k in dept_data["kpis"] if k["unit"] == "%"]
    if pct_kpis:
        dept_data["score"] = round(sum(k["value"] for k in pct_kpis) / len(pct_kpis))

def make_gauge(value, target, color, title):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={"text": title, "font": {"size": 12, "color": "#8fa3c8", "family": "Space Grotesk"}},
        number={"font": {"size": 28, "color": "#e8f0ff", "family": "JetBrains Mono"}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": "#4a5f80", "tickfont": {"size": 9, "color": "#4a5f80"}},
            "bar": {"color": color, "thickness": 0.25},
            "bgcolor": "#121e35",
            "borderwidth": 0,
            "steps": [
                {"range": [0, target * 0.9], "color": "rgba(255,92,110,0.08)"},
                {"range": [target * 0.9, target], "color": "rgba(255,181,71,0.08)"},
                {"range": [target, 100], "color": "rgba(46,222,152,0.06)"},
            ],
            "threshold": {"line": {"color": color, "width": 2}, "thickness": 0.8, "value": target},
        }
    ))
    fig.update_layout(
        height=160, margin=dict(l=10, r=10, t=30, b=10),
        paper_bgcolor="#0d1526", plot_bgcolor="#0d1526", font_color="#e8f0ff",
    )
    return fig

def make_bar_chart(depts_data, metric_fn, title, colors):
    names, vals, cols = [], [], []
    for d, dept in depts_data.items():
        k = metric_fn(dept)
        if k:
            names.append(d)
            vals.append(k["value"])
            cols.append(colors[d])
    fig = go.Figure(go.Bar(
        x=names, y=vals, marker_color=cols,
        text=[f"{v}%" for v in vals], textposition="outside",
        textfont={"size": 11, "color": "#e8f0ff", "family": "JetBrains Mono"},
    ))
    fig.update_layout(
        title=dict(text=title, font=dict(size=11, color="#4a5f80"), x=0),
        height=220, margin=dict(l=0, r=0, t=30, b=0),
        paper_bgcolor="#0d1526", plot_bgcolor="#0d1526",
        xaxis=dict(showgrid=False, tickfont=dict(color="#8fa3c8", family="JetBrains Mono", size=11)),
        yaxis=dict(showgrid=True, gridcolor="rgba(100,160,255,0.06)", tickfont=dict(color="#4a5f80", size=9)),
        showlegend=False,
    )
    return fig

def hex_to_rgba(hex_color, alpha=0.15):
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"

def make_radar(dept_data, color, dept_name):
    labels = [k["label"] for k in dept_data["kpis"]]
    values = [min(k["value"], 100) if k["unit"] == "%" else min(k["value"] / max(k["target_val"], 1) * 100, 100)
              for k in dept_data["kpis"]]
    labels_closed = labels + [labels[0]]
    values_closed = values + [values[0]]
    fill_color = hex_to_rgba(color, 0.15) if color.startswith("#") else color
    fig = go.Figure(go.Scatterpolar(
        r=values_closed, theta=labels_closed, fill="toself",
        fillcolor=fill_color,
        line=dict(color=color, width=2),
        marker=dict(color=color, size=5),
    ))
    fig.update_layout(
        polar=dict(
            bgcolor="#121e35",
            radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(100,160,255,0.1)",
                          tickfont=dict(color="#4a5f80", size=8)),
            angularaxis=dict(gridcolor="rgba(100,160,255,0.1)", tickfont=dict(color="#8fa3c8", size=9)),
        ),
        height=280, margin=dict(l=30, r=30, t=20, b=20),
        paper_bgcolor="#0d1526", plot_bgcolor="#0d1526",
        showlegend=False,
    )
    return fig

# ─────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────
if "data" not in st.session_state:
    st.session_state.data = load_data()
if "show_sidebar" not in st.session_state:
    st.session_state.show_sidebar = True

data = st.session_state.data

# ─────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────
# ── Sidebar toggle button (always visible in main area) ──
toggle_label = "◀ 隱藏側欄" if st.session_state.show_sidebar else "▶ 顯示側欄"
if st.button(toggle_label, key="sidebar_toggle"):
    st.session_state.show_sidebar = not st.session_state.show_sidebar
    st.rerun()

# ── Sidebar content ──
if st.session_state.show_sidebar:
    with st.sidebar:
        st.markdown("### 📊 部門 KPI 管控")
        st.markdown("---")

        page = st.radio(
            "選擇頁面",
            ["🏠 總覽", "📁 RDPM", "📁 QTC", "📁 GTSD", "📁 EQM", "📁 SQA"],
            label_visibility="collapsed",
        )

        st.markdown("---")
        st.markdown("**週次設定**")
        week = st.number_input("第幾週", min_value=1, max_value=52,
                               value=data.get("week", 10), key="week_input")

        st.markdown("---")
        st.markdown("**各部門達成率**")
        for d, dept in data["depts"].items():
            score = dept["score"]
            bar_pct = score / 100
            icon = "✅" if score >= 90 else "⚠️" if score >= 80 else "🔴"
            st.markdown(f"{icon} **{d}** — `{score}%`")
            st.progress(bar_pct)

        st.markdown("---")
        st.caption(f"最後更新：{data.get('updated', '—')}")
        st.caption(f"W{week} · {datetime.now().strftime('%H:%M')}")
else:
    # sidebar hidden: still need page and week values with defaults
    page = st.session_state.get("last_page", "🏠 總覽")
    week = data.get("week", 10)

# save last page
if st.session_state.show_sidebar:
    st.session_state.last_page = page

# ─────────────────────────────────────────
# MAIN CONTENT
# ─────────────────────────────────────────

# ── OVERVIEW ──────────────────────────────
if page == "🏠 總覽":
    st.markdown(f"## 週報總覽 · W{week}")
    st.caption(f"{datetime.now().strftime('%Y年%m月%d日')} · 5 部門")

    # Score cards
    cols = st.columns(5)
    for i, (d, dept) in enumerate(data["depts"].items()):
        score = dept["score"]
        delta = dept["delta"]
        delta_txt = f"+{delta}%" if delta > 0 else f"{delta}%" if delta < 0 else "持平"
        with cols[i]:
            st.metric(label=d, value=f"{score}%", delta=delta_txt)
            for k in dept["kpis"][:3]:
                status = get_status(k)
                icon = "✅" if status=="ok" else "⚠️" if status=="warn" else "🔴"
                st.caption(f"{icon} {k['label']}: **{k['value']}{k['unit']}**")

    

    # Alerts
    st.markdown("**🚨 本週警示**")
    st.divider()
    alerts = []
    for d, dept in data["depts"].items():
        for k in dept["kpis"]:
            status = get_status(k)
            if status in ("bad", "warn"):
                alerts.append((d, k, status))
    alerts.sort(key=lambda x: 0 if x[2]=="bad" else 1)

    if not alerts:
        st.success("✅ 本週所有部門 KPI 均達標！")
    else:
        for dept_name, kpi, severity in alerts[:6]:
            target_str = f"{kpi['target_op']} {kpi['target_val']}{kpi['unit']}"
            note = f"  ·  {kpi['note']}" if kpi['note'] else ""
            severity_emoji = "🔴 未達標" if severity=="bad" else "⚠️ 注意"
            msg = f"**{dept_name}**  |  {kpi['label']}  {kpi['value']}{kpi['unit']}（目標 {target_str}）{note}  —  {severity_emoji}"
            if severity == "bad":
                st.error(msg, icon="🚨")
            else:
                st.warning(msg, icon="⚠️")

    

    # Charts
    st.markdown("**三大維度比較**")
    st.divider()
    c1, c2, c3 = st.columns(3)

    def first_pct_kpi(dept_data):
        return next((k for k in dept_data["kpis"] if k["unit"]=="%"), None)

    with c1:
        fig = make_bar_chart(data["depts"], first_pct_kpi, "進度 / 完成率", DEPT_COLORS)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    with c2:
        def quality_kpi(d):
            keys = ["quality","csat","defect","oee","audit"]
            return next((k for k in d["kpis"] if k["key"] in keys), None)
        fig2 = make_bar_chart(data["depts"], quality_kpi, "品質指標", DEPT_COLORS)
        st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
    with c3:
        def delivery_kpi(d):
            keys = ["ontime","collect","calibrate"]
            return next((k for k in d["kpis"] if k["key"] in keys), None)
        fig3 = make_bar_chart(data["depts"], delivery_kpi, "時程 / 交付", DEPT_COLORS)
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

# ── DEPT PAGES ────────────────────────────
else:
    dept_key = page.split(" ")[1]
    dept = data["depts"][dept_key]
    color = DEPT_COLORS[dept_key]
    score = dept["score"]
    delta = dept["delta"]

    st.markdown(f"## {dept_key}")
    st.caption(f"W{week} · 整體達成率 {score}%")

    # Top 3 metrics
    c1, c2, c3 = st.columns(3)
    for col_obj, kpi in zip([c1, c2, c3], dept["kpis"][:3]):
        st_key = get_status(kpi)
        badge_emoji = {"ok": "✅ 達標", "warn": "⚠️ 注意", "bad": "🔴 未達標"}[st_key]
        target_str = f"{kpi['target_op']} {kpi['target_val']}{kpi['unit']}"
        with col_obj:
            with st.container(border=True):
                st.caption(kpi['label'])
                st.metric(label="", value=f"{kpi['value']}{kpi['unit']}", label_visibility="collapsed")
                st.caption(f"目標：{target_str}")
                if kpi.get("note"):
                    st.caption(f"⚠️ {kpi['note']}")
                st.write(badge_emoji)

    

    # Gauges + Radar
    gc1, gc2 = st.columns([2, 1])
    with gc1:
        st.markdown("**各 KPI 達成度**")
        st.divider()
        g_cols = st.columns(3)
        for i, kpi in enumerate(dept["kpis"]):
            pct_val = kpi["value"] if kpi["unit"] == "%" else min(kpi["value"] / max(kpi["target_val"], 0.01) * 100, 100)
            tgt_pct = 100.0 if kpi["unit"] != "%" else kpi["target_val"]
            with g_cols[i % 3]:
                st.plotly_chart(make_gauge(pct_val, tgt_pct, color, kpi["label"]),
                                use_container_width=True, config={"displayModeBar": False})
    with gc2:
        st.markdown("**雷達圖**")
        st.divider()
        st.plotly_chart(make_radar(dept, color, dept_key),
                        use_container_width=True, config={"displayModeBar": False})

    # KPI Table
    st.markdown("**詳細指標一覽**")
    st.divider()
    rows = []
    for kpi in dept["kpis"]:
        st_key = get_status(kpi)
        icon = {"ok": "✅", "warn": "⚠️", "bad": "🔴"}[st_key]
        rows.append({
            "指標": kpi["label"],
            "目前數值": f"{kpi['value']}{kpi['unit']}",
            "目標": f"{kpi['target_op']} {kpi['target_val']}{kpi['unit']}",
            "達成": icon,
            "備註": kpi.get("note", ""),
        })
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True,
                 column_config={"達成": st.column_config.TextColumn(width="small")})

    # ── EDIT FORM ──
    
    with st.expander(f"✏️ 更新 {dept_key} 數據（每週填寫）", expanded=False):
        st.caption(f"W{week} · 整體達成率 {score}%")

        new_vals = {}
        kpis = dept["kpis"]
        for i in range(0, len(kpis), 2):
            row_cols = st.columns(2)
            for j, col_obj in enumerate(row_cols):
                if i + j < len(kpis):
                    kpi = kpis[i + j]
                    with col_obj:
                        new_vals[kpi["key"]] = st.number_input(
                            f"{kpi['label']} ({kpi['unit']})  ←  目標 {kpi['target_op']} {kpi['target_val']}",
                            value=float(kpi["value"]),
                            step=0.1,
                            key=f"edit_{dept_key}_{kpi['key']}"
                        )

        delta_new = st.number_input("vs 上週增減（%，負數填負值）", value=float(dept["delta"]), step=1.0, key=f"delta_{dept_key}")
        note_general = st.text_input("本週重點說明（選填）", value="", key=f"note_{dept_key}")

        if st.button(f"💾 儲存 {dept_key} 本週數據", type="primary", key=f"save_{dept_key}"):
            for kpi in data["depts"][dept_key]["kpis"]:
                if kpi["key"] in new_vals:
                    kpi["value"] = new_vals[kpi["key"]]
            data["depts"][dept_key]["delta"] = int(delta_new)
            recalc_score(data["depts"][dept_key])
            data["week"] = week
            save_data(data)
            st.session_state.data = data
            st.success(f"✅ {dept_key} W{week} 數據已儲存！")
            st.rerun()