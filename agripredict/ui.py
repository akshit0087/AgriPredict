"""Styling, number formatting and HTML components for the Streamlit app."""
from __future__ import annotations

import html

import streamlit as st

from .config import CROP_EMOJI
from .i18n import crop_name, t

FONT_STACK = "'Mukta', 'Noto Sans Devanagari', 'Segoe UI', system-ui, sans-serif"

PALETTE = {
    "green900": "#173D24", "green700": "#2F6B3A", "green500": "#4C9A5B", "green100": "#E4F0E2",
    "gold": "#E3A21A", "gold100": "#FBF0D6", "soil": "#7A5634", "cream": "#FBF8F1",
    "sand": "#F2ECDD", "ink": "#1E2A20", "muted": "#66705F", "line": "#E6DFCC",
    "red": "#B5412F", "red100": "#F8E1DC", "amber": "#B7791F", "amber100": "#FBEBD0",
}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Mukta:wght@300;400;500;600;700;800&display=swap');
html, body, .stApp, p, li, label, input, textarea, select, button, h1, h2, h3, h4, h5, h6,
.stMarkdown, .stCaption, [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {
  font-family: FONT_STACK !important;
}
.block-container { padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1240px; }
h1, h2, h3 { color: #173D24; letter-spacing: -0.01em; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #173D24 0%, #20502F 100%); }
[data-testid="stSidebar"] * { color: #F4EFE3 !important; }
[data-testid="stSidebar"] [data-baseweb="radio"] div:first-child { border-color: #E3A21A !important; }
[data-testid="stSidebar"] [role="radiogroup"] label { border-radius:10px; padding:.28rem .5rem; transition:background .15s; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background:rgba(255,255,255,.07); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background:rgba(227,162,26,.25); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p { font-weight:700; }
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.15); }
.ap-brand { display:flex; align-items:center; gap:.6rem; margin:.2rem 0 .2rem; }
.ap-brand .logo { font-size:2rem; line-height:1; }
.ap-brand .name { font-size:1.45rem; font-weight:800; color:#FFF !important; }
.ap-brand .tag { font-size:.85rem; opacity:.8; margin-top:-.2rem; }
.ap-side-note { font-size:.78rem; line-height:1.35; opacity:.75; margin-top:1rem; }

.ap-hero { position:relative; overflow:hidden; border-radius:22px; padding:2.2rem 2.4rem 2rem;
  background: radial-gradient(1200px 300px at 110% -20%, rgba(227,162,26,.35), transparent 60%),
              linear-gradient(120deg, #173D24 0%, #2F6B3A 60%, #4C7F3A 100%);
  color:#fff; margin-bottom:1.3rem; box-shadow:0 10px 30px rgba(23,61,36,.18); }
.ap-hero:after { content:""; position:absolute; inset:auto -10% -55% -10%; height:120%;
  background: repeating-linear-gradient(100deg, rgba(255,255,255,.06) 0 2px, transparent 2px 26px);
  transform: perspective(500px) rotateX(55deg); transform-origin: bottom; pointer-events:none; }
.ap-hero h1 { color:#fff !important; font-size:2.35rem; font-weight:800; margin:0 0 .4rem; line-height:1.15; }
.ap-hero p { color:#E8F1E4; font-size:1.08rem; max-width:760px; margin:0; line-height:1.5; }
.ap-hero .eyebrow { display:inline-block; background:rgba(227,162,26,.95); color:#1E2A20; font-weight:700;
  font-size:.78rem; padding:.18rem .65rem; border-radius:999px; margin-bottom:.8rem; letter-spacing:.03em; }

.ap-page-title { margin:.2rem 0 1rem; }
.ap-page-title h2 { margin:0; font-size:1.9rem; font-weight:800; }
.ap-page-title p { margin:.15rem 0 0; color:#66705F; font-size:1.02rem; }

.ap-kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:.8rem; margin:.4rem 0 1.4rem; }
.ap-kpi { background:#fff; border:1px solid #E6DFCC; border-radius:16px; padding:.9rem 1rem; }
.ap-kpi .v { font-size:1.7rem; font-weight:800; color:#173D24; line-height:1.1; }
.ap-kpi .l { font-size:.86rem; color:#66705F; }

.ap-card { background:#fff; border:1px solid #E6DFCC; border-radius:18px; padding:1.1rem 1.2rem; height:100%;
  box-shadow:0 2px 0 rgba(23,61,36,.03); }
.ap-step { display:flex; gap:.8rem; align-items:flex-start; }
.ap-step .n { flex:none; width:2rem; height:2rem; border-radius:50%; background:#E4F0E2; color:#2F6B3A;
  display:flex; align-items:center; justify-content:center; font-weight:800; }
.ap-step h4 { margin:.1rem 0 .25rem; font-size:1.05rem; }
.ap-step p { margin:0; color:#4A5446; font-size:.95rem; line-height:1.45; }

.ap-q { display:flex; align-items:center; gap:.55rem; margin:1.1rem 0 .4rem; }
.ap-q .n { width:1.7rem; height:1.7rem; border-radius:50%; background:#2F6B3A; color:#fff; font-weight:800;
  display:flex; align-items:center; justify-content:center; font-size:.9rem; }
.ap-q .tx { font-size:1.15rem; font-weight:700; color:#173D24; }
.ap-note { font-size:.9rem; color:#66705F; background:#F2ECDD; border-radius:10px; padding:.45rem .7rem; margin:.2rem 0 .4rem; }

.ap-top { position:relative; border-radius:22px; padding:1.4rem 1.5rem; margin:.4rem 0 1rem;
  background: linear-gradient(135deg, #FFFDF7 0%, #FBF0D6 100%); border:2px solid #E3A21A;
  box-shadow:0 12px 28px rgba(183,121,31,.15); }
.ap-top .ribbon { position:absolute; top:-12px; left:20px; background:#E3A21A; color:#1E2A20; font-weight:800;
  font-size:.8rem; padding:.2rem .75rem; border-radius:999px; letter-spacing:.03em; }
.ap-top .head { display:flex; align-items:center; gap:1rem; flex-wrap:wrap; }
.ap-top .emoji { font-size:3.4rem; line-height:1; }
.ap-top .crop { font-size:2rem; font-weight:800; color:#173D24; line-height:1.1; }
.ap-top .big { margin-left:auto; text-align:right; }
.ap-top .big .v { font-size:2.1rem; font-weight:800; color:#2F6B3A; line-height:1; }
.ap-top .big .l { font-size:.85rem; color:#66705F; }
.ap-stats { display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:.6rem; margin:1rem 0 .6rem; }
.ap-stat { background:rgba(255,255,255,.8); border:1px solid #EFE6CF; border-radius:12px; padding:.55rem .75rem; }
.ap-stat .l { font-size:.8rem; color:#66705F; }
.ap-stat .v { font-size:1.15rem; font-weight:700; color:#1E2A20; }
.ap-stat .s { font-size:.78rem; color:#66705F; }

.ap-opt { background:#fff; border:1px solid #E6DFCC; border-radius:18px; padding:1rem 1.1rem; height:100%; }
.ap-opt .head { display:flex; align-items:center; gap:.6rem; }
.ap-opt .emoji { font-size:2rem; }
.ap-opt .crop { font-size:1.25rem; font-weight:800; color:#173D24; line-height:1.1; }
.ap-opt .rank { font-size:.78rem; color:#66705F; }
.ap-opt .money { font-size:1.4rem; font-weight:800; color:#2F6B3A; margin:.5rem 0 .1rem; }

.ap-meter { margin:.35rem 0; }
.ap-meter .row { display:flex; justify-content:space-between; font-size:.85rem; color:#4A5446; }
.ap-meter .bar { height:8px; background:#EFE9DA; border-radius:999px; overflow:hidden; margin-top:.15rem; }
.ap-meter .fill { height:100%; border-radius:999px; }

.ap-badge { display:inline-block; font-size:.78rem; font-weight:700; padding:.12rem .6rem; border-radius:999px; }
.ap-badge.low { background:#E4F0E2; color:#2F6B3A; }
.ap-badge.medium { background:#FBEBD0; color:#8A5A12; }
.ap-badge.high { background:#F8E1DC; color:#B5412F; }

.ap-list { list-style:none; padding:0; margin:.4rem 0 0; }
.ap-list li { font-size:.93rem; padding:.18rem 0 .18rem 1.5rem; position:relative; line-height:1.4; color:#2C362A; }
.ap-list li:before { position:absolute; left:0; top:.15rem; }
.ap-list.good li:before { content:"✔"; color:#2F6B3A; font-weight:800; }
.ap-list.warn li:before { content:"⚠"; color:#B7791F; }
.ap-sub { font-size:.82rem; font-weight:700; color:#66705F; text-transform:uppercase; letter-spacing:.05em; margin-top:.7rem; }

.ap-cal { display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:.8rem; }
.ap-cal .season { border-radius:16px; padding:1rem 1.1rem; }
.ap-cal .kharif { background:#E4F0E2; border:1px solid #CFE3CB; }
.ap-cal .rabi { background:#FBF0D6; border:1px solid #F1DFAF; }
.ap-cal h4 { margin:0 0 .4rem; }
.ap-chip { display:inline-block; background:#fff; border:1px solid #E6DFCC; border-radius:999px;
  padding:.2rem .7rem; margin:.15rem .25rem .15rem 0; font-size:.92rem; }

.ap-flow { display:flex; flex-wrap:wrap; gap:.4rem; align-items:center; margin:.4rem 0 1rem; }
.ap-flow .s { background:#fff; border:1px solid #E6DFCC; border-radius:12px; padding:.45rem .7rem; font-size:.9rem; }
.ap-flow .a { color:#E3A21A; font-weight:800; }

.ap-metrics { display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:.8rem; margin:.6rem 0 .8rem; }
.ap-metric { background:#fff; border:1px solid #E6DFCC; border-radius:16px; padding:.85rem 1rem; }
.ap-metric .l { font-size:.9rem; color:#66705F; }
.ap-metric .v { font-size:1.75rem; font-weight:800; color:#173D24; line-height:1.15; margin:.15rem 0 .25rem;
  overflow-wrap:anywhere; }
.ap-metric .v small { font-size:1rem; font-weight:600; color:#4A5446; }
.ap-metric .d { display:inline-block; font-size:.82rem; font-weight:600; border-radius:999px; padding:.08rem .55rem; }
.ap-metric .d.up { background:#E4F0E2; color:#2F6B3A; }
.ap-metric .d.down { background:#F8E1DC; color:#B5412F; }
.ap-metric .d.neutral { background:#F2ECDD; color:#4A5446; }
.ap-metric.accent { border:2px solid #E3A21A; background:linear-gradient(135deg,#FFFDF7,#FBF0D6); }
div[data-testid="stMetric"] { background:#fff; border:1px solid #E6DFCC; border-radius:16px; padding:.8rem 1rem; }
div[data-testid="stMetricValue"] { color:#173D24; font-weight:800; }
.stTabs [data-baseweb="tab"] { font-size:1rem; font-weight:600; }
.stButton > button[kind="primary"] { border-radius:12px; font-weight:700; padding:.55rem 1.1rem; }
div[data-testid="stExpander"] { border-radius:14px; background:#fff; }
@media (max-width: 640px) {
  .ap-hero { padding:1.5rem 1.3rem; } .ap-hero h1 { font-size:1.7rem; }
  .ap-top .big { margin-left:0; text-align:left; }
}
</style>
""".replace("FONT_STACK", FONT_STACK)


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def esc(x) -> str:
    return html.escape(str(x))


def _html(markup: str) -> None:
    # Collapse newlines so Markdown never turns indented HTML into a code block.
    st.markdown(" ".join(line.strip() for line in markup.splitlines()), unsafe_allow_html=True)


# ---------------- number formatting ----------------
def indian_group(n: float) -> str:
    """1234567 -> '12,34,567' (Indian digit grouping)."""
    neg = n < 0
    s = str(int(round(abs(n))))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return ("-" if neg else "") + s


def money(x: float, lang: str = "en", short: bool = True) -> str:
    sign = "-" if x < 0 else ""
    a = abs(x)
    if short and a >= 1e7:
        return f"{sign}₹{a / 1e7:.2f} {t('crore', lang)}"
    if short and a >= 1e5:
        return f"{sign}₹{a / 1e5:.2f} {t('lakh', lang)}"
    return f"{sign}₹{indian_group(a)}"


def num(x: float, digits: int = 1) -> str:
    return f"{x:,.{digits}f}"


# ---------------- components ----------------
def brand(lang: str) -> None:
    _html(f"""<div class="ap-brand"><div class="logo">🌾</div>
    <div><div class="name">{esc(t('app_name', lang))}</div>
    <div class="tag">{esc(t('tagline', lang))}</div></div></div>""")


def side_note(lang: str) -> None:
    _html(f'<div class="ap-side-note">ℹ️ {esc(t("sidebar_note", lang))}</div>')


def hero(title: str, sub: str, eyebrow: str = "") -> None:
    eb = f'<span class="eyebrow">{esc(eyebrow)}</span>' if eyebrow else ""
    _html(f'<div class="ap-hero">{eb}<h1>{esc(title)}</h1><p>{esc(sub)}</p></div>')


def page_title(icon: str, title: str, sub: str) -> None:
    _html(f'<div class="ap-page-title"><h2>{icon} {esc(title)}</h2><p>{esc(sub)}</p></div>')


def kpis(items: list[tuple[str, str]]) -> None:
    cells = "".join(f'<div class="ap-kpi"><div class="v">{esc(v)}</div><div class="l">{esc(l)}</div></div>'
                    for v, l in items)
    _html(f'<div class="ap-kpis">{cells}</div>')


def metric_cards(items: list[dict]) -> None:
    """items: dict(label, value, unit='', delta='', tone='neutral'|'up'|'down', accent=False)."""
    cells = []
    for it in items:
        unit = f' <small>{esc(it["unit"])}</small>' if it.get("unit") else ""
        delta = (f'<span class="d {it.get("tone", "neutral")}">{esc(it["delta"])}</span>'
                 if it.get("delta") else "")
        cls = "ap-metric accent" if it.get("accent") else "ap-metric"
        cells.append(f'<div class="{cls}"><div class="l">{esc(it["label"])}</div>'
                     f'<div class="v">{esc(it["value"])}{unit}</div>{delta}</div>')
    _html(f'<div class="ap-metrics">{"".join(cells)}</div>')


def step_card(n: int, title: str, body: str) -> None:
    _html(f"""<div class="ap-card"><div class="ap-step"><div class="n">{n}</div>
    <div><h4>{esc(title)}</h4><p>{esc(body)}</p></div></div></div>""")


def question(n: int, text: str) -> None:
    _html(f'<div class="ap-q"><div class="n">{n}</div><div class="tx">{esc(text)}</div></div>')


def note(text: str) -> None:
    _html(f'<div class="ap-note">{esc(text)}</div>')


def meter(label: str, value: float, color: str, suffix: str = "") -> str:
    v = max(0.0, min(100.0, float(value)))
    return (f'<div class="ap-meter"><div class="row"><span>{esc(label)}</span><b>{v:.0f}{suffix}</b></div>'
            f'<div class="bar"><div class="fill" style="width:{v:.1f}%;background:{color}"></div></div></div>')


def risk_badge(level: str, lang: str) -> str:
    return f'<span class="ap-badge {level}">{esc(t("risk", lang))}: {esc(t("risk_" + level, lang))}</span>'


def bullet_list(items: list[tuple[str, dict]], lang: str, kind: str) -> str:
    if not items:
        return ""
    lis = "".join(f"<li>{esc(t(k, lang, **p))}</li>" for k, p in items)
    return f'<ul class="ap-list {kind}">{lis}</ul>'


def top_pick_card(r, lang: str, area_label: str) -> None:
    emoji = CROP_EMOJI.get(r["Crop"], "🌱")
    unit_q = t("quintal", lang)
    stats = [
        (t("yield", lang), f'{num(r["Yield_t_ha"] * 10, 1)} {t("q_ha", lang)}',
         t("yield_range", lang, lo=num(r["Yield_low"] * 10, 1), hi=num(r["Yield_high"] * 10, 1))),
        (t("profit_ha", lang), money(r["Profit_ha"], lang), f'{t("roi", lang)} {r["ROI_pct"]:.0f}%'),
        (t("bad_year", lang), money(r["Bad_year_profit_ha"], lang), "/ ha"),
        (t("production", lang), f'{indian_group(r["Production_q_total"])} {unit_q}', area_label),
        (t("price", lang), f'{money(r["Price_q"], lang, short=False)}', f"/ {unit_q}"),
    ]
    stat_html = "".join(f'<div class="ap-stat"><div class="l">{esc(l)}</div><div class="v">{esc(v)}</div>'
                        f'<div class="s">{esc(s)}</div></div>' for l, v, s in stats)
    meters = (meter(t("score", lang), r["Score"], PALETTE["gold"])
              + meter(t("suitability", lang), r["Suitability"], PALETTE["green500"])
              + meter(t("safety", lang), 100 - r["Risk"], PALETTE["green700"]))
    _html(f"""<div class="ap-top"><div class="ribbon">★ {esc(t('top_pick', lang))}</div>
    <div class="head"><div class="emoji">{emoji}</div>
      <div><div class="crop">{esc(crop_name(r['Crop'], lang))}</div>{risk_badge(r['Risk_level'], lang)}</div>
      <div class="big"><div class="v">{esc(money(r['Profit_total'], lang))}</div>
      <div class="l">{esc(t('for_farm', lang, area=area_label))}</div></div></div>
    <div class="ap-stats">{stat_html}</div>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1.2rem">
      <div>{meters}</div>
      <div><div class="ap-sub">{esc(t('why', lang))}</div>{bullet_list(r['Reasons'], lang, 'good')}
      {('<div class="ap-sub">' + esc(t('watch_out', lang)) + '</div>' + bullet_list(r['Warnings'], lang, 'warn')) if r['Warnings'] else ''}
      </div></div></div>""")


def option_card(r, lang: str, area_label: str) -> None:
    emoji = CROP_EMOJI.get(r["Crop"], "🌱")
    warn = (f'<div class="ap-sub">{esc(t("watch_out", lang))}</div>{bullet_list(r["Warnings"], lang, "warn")}'
            if r["Warnings"] else "")
    _html(f"""<div class="ap-opt"><div class="head"><div class="emoji">{emoji}</div>
    <div><div class="rank">{esc(t('rank_n', lang, n=int(r['Rank'])))}</div>
    <div class="crop">{esc(crop_name(r['Crop'], lang))}</div></div>
    <div style="margin-left:auto">{risk_badge(r['Risk_level'], lang)}</div></div>
    <div class="money">{esc(money(r['Profit_total'], lang))}</div>
    <div class="rank">{esc(t('for_farm', lang, area=area_label))} · {esc(money(r['Profit_ha'], lang))} / ha</div>
    {meter(t('score', lang), r['Score'], PALETTE['gold'])}
    {meter(t('suitability', lang), r['Suitability'], PALETTE['green500'])}
    {meter(t('safety', lang), 100 - r['Risk'], PALETTE['green700'])}
    <div class="ap-sub">{esc(t('why', lang))}</div>{bullet_list(r['Reasons'][:3], lang, 'good')}{warn}</div>""")


def crop_calendar(lookups: dict, lang: str) -> None:
    from .i18n import season_name
    blocks = []
    for season, css in (("Kharif", "kharif"), ("Rabi", "rabi")):
        chips = "".join(f'<span class="ap-chip">{CROP_EMOJI.get(c, "🌱")} {esc(crop_name(c, lang))}</span>'
                        for c in lookups["season_crops"].get(season, []))
        blocks.append(f'<div class="season {css}"><h4>{"🌧️" if season == "Kharif" else "❄️"} '
                      f'{esc(season_name(season, lang))}</h4>{chips}</div>')
    _html(f'<div class="ap-cal">{"".join(blocks)}</div>')


def flow(steps: list[str]) -> None:
    parts = []
    for i, s in enumerate(steps):
        if i:
            parts.append('<span class="a">→</span>')
        parts.append(f'<span class="s">{esc(s)}</span>')
    _html(f'<div class="ap-flow">{"".join(parts)}</div>')


def plotly_layout(fig, height: int = 380, legend: bool = True):
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=40, b=10),
        font=dict(family=FONT_STACK.replace("'", ""), size=14, color=PALETTE["ink"]),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        showlegend=legend, legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        hoverlabel=dict(font_family=FONT_STACK.replace("'", "")),
    )
    fig.update_xaxes(gridcolor="#ECE5D3", zeroline=False)
    fig.update_yaxes(gridcolor="#ECE5D3", zeroline=False)
    return fig
