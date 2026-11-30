"""AgriPredict — bilingual (English / हिंदी) crop recommendation & yield prediction app.

Run:  streamlit run app.py
"""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from agripredict import config as C
from agripredict.data import projected_price
from agripredict.i18n import (LANGS, crop_name, crop_short, district_name, feature_name,
                              model_name, season_name, t)
from agripredict.modeling import load_or_train, make_input, predict_yield, train_all, training_area
from agripredict.recommend import RecInput, recommend, sensitivity
from agripredict import ui

st.set_page_config(page_title="AgriPredict · Crop Advisor", page_icon="🌾", layout="wide",
                   initial_sidebar_state="expanded")
ui.inject_css()

PAGES = {
    "home": ("🏠", "nav_home"),
    "recommend": ("🌱", "nav_recommend"),
    "yield": ("📈", "nav_yield"),
    "insights": ("🗺️", "nav_insights"),
    "models": ("🤖", "nav_models"),
    "about": ("ℹ️", "nav_about"),
}
PLOT_CFG = {"displayModeBar": False}

SS = st.session_state
SS.setdefault("lang", "en")
SS.setdefault("v::page", "home")


@st.cache_resource(show_spinner=False)
def get_bundle() -> dict:
    return load_or_train()


def go_to(page: str) -> None:
    SS["v::page"] = page
    SS[f"w::page::{SS['lang']}"] = page


def keep(widget, name: str, default, *args, options=None, **kwargs):
    """Render a widget whose value survives language switches and page changes.

    The real value lives in SS["v::<name>"]. The widget itself gets a per-language key,
    so its labels are always redrawn in the current language, and it is re-seeded from
    the stored value whenever it is (re)created.
    """
    canon, wkey = f"v::{name}", f"w::{name}::{SS['lang']}"
    if options is not None:
        options = list(options)
        if isinstance(default, list):  # multiselect
            def valid(v):
                return isinstance(v, list) and all(x in options for x in v)
            fallback = [x for x in default if x in options]
        else:
            def valid(v):
                return v in options
            fallback = default if default in options else options[0]
        if not valid(SS.get(canon)):
            SS[canon] = fallback
        if wkey in SS and not valid(SS[wkey]):
            SS[wkey] = SS[canon]
    elif canon not in SS:
        SS[canon] = default
    if wkey not in SS:
        SS[wkey] = SS[canon]
    value = widget(*args, options, key=wkey, **kwargs) if options is not None else widget(*args, key=wkey, **kwargs)
    SS[canon] = value
    return value


# ------------------------------------------------------------------ sidebar
lang = SS.lang
with st.sidebar:
    ui.brand(lang)
    st.radio("🌐 Language / भाषा", list(LANGS), format_func=LANGS.get, horizontal=True, key="lang")
    lang = SS.lang
    st.divider()
    page = keep(st.radio, "page", "home", t("menu", lang), options=PAGES,
                format_func=lambda p: f"{PAGES[p][0]}  {t(PAGES[p][1], lang)}")
    ui.side_note(lang)

if not C.BUNDLE_PATH.exists():
    with st.spinner(t("first_run", lang)):
        bundle = get_bundle()
else:
    bundle = get_bundle()
LK = bundle["lookups"]
BEST = bundle["best_model"]
DF = bundle["dataset"]


# ------------------------------------------------------------------ helpers
def area_inputs(prefix: str) -> tuple[float, str]:
    """Land size + unit; returns (hectares, readable label)."""
    c1, c2 = st.columns([1.4, 1])
    with c1:
        value = keep(st.number_input, f"{prefix}_area", 2.0, t("farm_area", lang),
                     min_value=0.1, max_value=100000.0, step=0.5)
    with c2:
        unit = keep(st.selectbox, f"{prefix}_unit", "acre", t("area_unit", lang), options=["acre", "ha"],
                    format_func=lambda u: t("unit_acre" if u == "acre" else "unit_ha", lang))
    ha = value * C.ACRE_TO_HECTARE if unit == "acre" else value
    return ha, area_text(value, unit)


def area_text(value: float, unit: str) -> str:
    word = t("unit_acre" if unit == "acre" else "unit_ha", lang)
    if lang == "en" and abs(value - 1) > 1e-9:
        word += "s"
    return f"{value:g} {word}"


def default_season() -> str:
    """Kharif during June–October, otherwise Rabi."""
    return "Kharif" if 6 <= date.today().month <= 10 else "Rabi"


def year_input(key: str) -> int:
    default = min(max(date.today().year, LK["year_max"] + 1), LK["year_max"] + 3)
    return int(keep(st.number_input, key, default, t("year", lang),
                    min_value=LK["year_min"], max_value=LK["year_max"] + 3, step=1))


def weather_inputs(prefix: str, district: str, season: str) -> dict:
    """Typical district weather by default; optional custom forecast sliders."""
    normals = LK["weather_normals"][f"{district}|{season}"]
    mode = keep(st.radio, f"{prefix}_wmode", "typical", t("weather_mode", lang), options=["typical", "custom"],
                horizontal=True, label_visibility="collapsed", format_func=lambda m: t("weather_" + m, lang))
    if mode == "typical":
        ui.note(f"📍 {t('weather_typical_note', lang, season=season_name(season, lang, True), district=district_name(district, lang))}: "
                f"🌧️ {normals['Rainfall_mm']:.0f} mm · 🌡️ {normals['Avg_Temperature_C']:.1f} °C · "
                f"💧 {normals['Humidity_percent']:.0f}%")
        return dict(normals)
    rng = LK["weather_ranges"][season]
    sk = f"{prefix}_{district}_{season}"   # new defaults whenever district/season changes

    def slider(col, label, step, fmt):
        lo, hi = rng[col]
        pad = (hi - lo) * 0.35
        return keep(st.slider, f"{sk}_{col}", float(round(normals[col], 1)), label,
                    float(max(0.0, lo - pad)), float(hi + pad), step=step, format=fmt)

    return {
        "Rainfall_mm": slider("Rainfall_mm", t("rainfall", lang), 5.0, "%.0f"),
        "Avg_Temperature_C": slider("Avg_Temperature_C", t("temperature", lang), 0.1, "%.1f"),
        "Humidity_percent": slider("Humidity_percent", t("humidity", lang), 0.5, "%.0f"),
    }


def model_select(key: str) -> str:
    names = [m for m in bundle["models"] if m != "Crop-average baseline"]
    return keep(st.selectbox, key, BEST, t("model", lang), options=names,
                format_func=lambda m: model_name(m, lang) + (f"  ★ {t('best_tag', lang)}" if m == BEST else ""))


# ------------------------------------------------------------------ pages
def page_home() -> None:
    ui.hero(t("hero_title", lang), t("hero_sub", lang), eyebrow="🌾 " + t("tagline", lang))
    c1, c2, _ = st.columns([1, 1, 2])
    c1.button("🌱 " + t("cta_recommend", lang), type="primary", width="stretch",
              on_click=go_to, args=("recommend",))
    c2.button("📈 " + t("cta_yield", lang), width="stretch", on_click=go_to, args=("yield",))

    cv = {r["Model"]: r for r in bundle["cv_metrics"]}
    rep = bundle["cleaning_report"]
    ui.kpis([
        (str(rep["districts"]), t("kpi_districts", lang)),
        (str(rep["crops"]), t("kpi_crops", lang)),
        (f"{rep['years'][0]}–{rep['years'][1]}", t("kpi_years", lang)),
        (str(rep["final_rows"]), t("kpi_records", lang)),
        (f"±{cv[BEST]['MAPE']:.1f}%", t("kpi_error", lang)),
    ])

    st.subheader(t("how_title", lang))
    cols = st.columns(3)
    for i, col in enumerate(cols, start=1):
        with col:
            ui.step_card(i, t(f"how{i}_t", lang), t(f"how{i}_b", lang))

    st.write("")
    a, b = st.columns([1.1, 1], gap="large")
    with a:
        st.subheader(t("calendar_title", lang))
        ui.crop_calendar(LK, lang)
    with b:
        st.subheader(t("new_title", lang))
        st.markdown("\n".join(f"- {item}" for item in t("new_items", lang).split("|")))


def page_recommend() -> None:
    ui.page_title("🌱", t("rec_title", lang), t("rec_sub", lang))
    left, right = st.columns([1, 2], gap="large")

    with left:
        with st.container(border=True):
            ui.question(1, t("q1", lang))
            district = keep(st.selectbox, "r_district", "Lucknow", t("district", lang), options=LK["districts"],
                            format_func=lambda d: district_name(d, lang))
            season = keep(st.radio, "r_season", default_season(), t("season", lang), options=LK["seasons"],
                          horizontal=True, format_func=lambda s: season_name(s, lang, short=True))
            area_ha, area_label = area_inputs("r")
            year = year_input("r_year")

            ui.question(2, t("q2", lang))
            weather = weather_inputs("r", district, season)

            ui.question(3, t("q3", lang))
            priority = keep(st.radio, "r_priority", "balanced", t("q3", lang), options=C.PRIORITY_WEIGHTS,
                            label_visibility="collapsed", format_func=lambda p: t("prio_" + p, lang))
            st.caption(t("prio_help", lang))

            crops = LK["season_crops"][season]
            with st.expander("⚙️ " + t("advanced", lang)):
                st.caption(t("advanced_note", lang))
                ekey = f"v::edit::{district}_{season}_{year}"
                saved = SS.get(ekey) or {
                    "price": [round(projected_price(LK, district, c, year)) for c in crops],
                    "cost": [C.DEFAULT_COST_PER_HA[c] for c in crops]}
                base = pd.DataFrame({"crop": [crop_name(c, lang) for c in crops], **saved})
                edited = st.data_editor(
                    base, hide_index=True, width="stretch", key=f"w::edit::{district}_{season}_{year}::{lang}",
                    disabled=["crop"],
                    column_config={
                        "crop": st.column_config.TextColumn(t("col_crop", lang)),
                        "price": st.column_config.NumberColumn(t("col_price", lang), min_value=0, step=50, format="%d"),
                        "cost": st.column_config.NumberColumn(t("col_cost", lang), min_value=0, step=1000, format="%d"),
                    })
                SS[ekey] = {"price": edited["price"].tolist(), "cost": edited["cost"].tolist()}
                model = model_select("r_model")

    price_over = {c: float(p) for c, p in zip(crops, edited["price"]) if pd.notna(p) and p > 0}
    cost_over = {c: float(v) for c, v in zip(crops, edited["cost"]) if pd.notna(v) and v >= 0}
    res = recommend(bundle, RecInput(
        district=district, season=season, year=year,
        rainfall=weather["Rainfall_mm"], temperature=weather["Avg_Temperature_C"],
        humidity=weather["Humidity_percent"], farm_area_ha=area_ha, priority=priority,
        model_name=model, price_override=price_over, cost_override=cost_over))

    with right:
        if res.empty:
            st.warning(t("no_crops", lang))
            return
        st.subheader(f"{t('results', lang)} · {district_name(district, lang)}, {season_name(season, lang, True)} {year}")
        ui.top_pick_card(res.iloc[0], lang, area_label)

        others = res.iloc[1:]
        if len(others):
            cols = st.columns(len(others))
            for col, (_, r) in zip(cols, others.iterrows()):
                with col:
                    ui.option_card(r, lang, area_label)

        st.write("")
        st.subheader(t("compare", lang))
        tab1, tab2, tab3 = st.tabs(["💰 " + t("chart_money", lang), "🎯 " + t("chart_balance", lang),
                                    "📋 " + t("details_table", lang)])
        names = [crop_short(c, lang) for c in res["Crop"]]
        with tab1:
            fig = go.Figure()
            fig.add_bar(name=t("revenue", lang), x=names, y=res["Revenue_ha"], marker_color=ui.PALETTE["green500"])
            fig.add_bar(name=t("cost", lang), x=names, y=res["Cost_ha"], marker_color=ui.PALETTE["soil"])
            fig.add_bar(name=t("profit", lang), x=names, y=res["Profit_ha"], marker_color=ui.PALETTE["gold"],
                        error_y=dict(type="data", symmetric=False,
                                     array=np.zeros(len(res)),
                                     arrayminus=(res["Profit_ha"] - res["Bad_year_profit_ha"]).clip(lower=0),
                                     color=ui.PALETTE["ink"], thickness=1.2))
            fig.update_layout(barmode="group", yaxis_title="₹ / ha", yaxis_tickformat=",")
            st.plotly_chart(ui.plotly_layout(fig), width="stretch", config=PLOT_CFG)
            st.caption("▼ " + t("bad_year", lang))
        with tab2:
            pmax = max(res["Profit_ha"].max(), 1)
            rmax = max(res["ROI_pct"].max(), 1)
            axes = [t("profit_strength", lang), t("roi", lang), t("suitability", lang), t("safety", lang)]
            fig = go.Figure()
            for _, r in res.iterrows():
                vals = [max(r["Profit_ha"], 0) / pmax * 100, max(r["ROI_pct"], 0) / rmax * 100,
                        r["Suitability"], 100 - r["Risk"]]
                fig.add_trace(go.Scatterpolar(r=vals + vals[:1], theta=axes + axes[:1], fill="toself",
                                              name=crop_short(r["Crop"], lang), opacity=0.55,
                                              line_color=C.CROP_COLORS.get(r["Crop"])))
            fig = ui.plotly_layout(fig, 460)
            fig.update_layout(polar=dict(radialaxis=dict(range=[0, 100], showticklabels=False, gridcolor="#E6DFCC"),
                                         angularaxis=dict(gridcolor="#E6DFCC"), bgcolor="rgba(0,0,0,0)"),
                              legend=dict(orientation="h", yanchor="top", y=-0.08, x=0.5, xanchor="center"),
                              margin=dict(l=40, r=40, t=40, b=60))
            st.plotly_chart(fig, width="stretch", config=PLOT_CFG)
        with tab3:
            table = pd.DataFrame({
                "#": res["Rank"],
                t("crop", lang): [crop_name(c, lang) for c in res["Crop"]],
                t("score", lang): res["Score"].round(0),
                f"{t('yield', lang)} ({t('q_ha', lang)})": (res["Yield_t_ha"] * 10).round(1),
                t("range_80", lang): [f"{lo * 10:.1f}–{hi * 10:.1f}" for lo, hi in zip(res["Yield_low"], res["Yield_high"])],
                f"{t('price', lang)} (₹/q)": res["Price_q"].round(0),
                f"{t('revenue', lang)} (₹/ha)": res["Revenue_ha"].round(0),
                f"{t('cost', lang)} (₹/ha)": res["Cost_ha"].round(0),
                f"{t('profit', lang)} (₹/ha)": res["Profit_ha"].round(0),
                f"{t('bad_year', lang)} (₹/ha)": res["Bad_year_profit_ha"].round(0),
                f"{t('profit', lang)} ({area_label})": res["Profit_total"].round(0),
                t("suitability", lang): res["Suitability"].round(0),
                t("risk", lang): [t("risk_" + lv, lang) for lv in res["Risk_level"]],
            })
            st.dataframe(table, hide_index=True, width="stretch")
            st.download_button("⬇️ " + t("download", lang), table.to_csv(index=False).encode("utf-8-sig"),
                               file_name=f"agripredict_{district}_{season}_{year}.csv", mime="text/csv")
        st.caption(t("rec_disclaimer", lang, model=model_name(model, lang)))


def page_yield() -> None:
    ui.page_title("📈", t("yld_title", lang), t("yld_sub", lang))
    with st.container(border=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            district = keep(st.selectbox, "y_district", "Lucknow", t("district", lang), options=LK["districts"],
                            format_func=lambda d: district_name(d, lang))
        with c2:
            crop = keep(st.selectbox, "y_crop", "Wheat", t("crop", lang), options=LK["crops"],
                        format_func=lambda c: f"{C.CROP_EMOJI.get(c, '')} {crop_name(c, lang)}")
        with c3:
            year = year_input("y_year")
        season = LK["crop_season"][crop]
        c4, c5 = st.columns([1, 1], gap="large")
        with c4:
            st.caption("🗓️ " + t("season_auto", lang, season=season_name(season, lang)))
            weather = weather_inputs("y", district, season)
        with c5:
            area_ha, area_label = area_inputs("y")
            p1, p2 = st.columns(2)
            with p1:
                price = keep(st.number_input, f"y_price_{district}_{crop}_{year}",
                             float(round(projected_price(LK, district, crop, year))), t("price_input", lang),
                             min_value=0.0, step=50.0, format="%.0f")
            with p2:
                cost = keep(st.number_input, f"y_cost_{crop}", float(C.DEFAULT_COST_PER_HA[crop]),
                            t("cost_input", lang), min_value=0.0, step=1000.0, format="%.0f")
            model = model_select("y_model")

    frame = make_input(district, crop, weather["Rainfall_mm"], weather["Avg_Temperature_C"],
                       weather["Humidity_percent"], training_area(bundle), year)
    p = predict_yield(bundle, model, frame).iloc[0]
    hist = LK["yield_stats"].get(f"{district}|{crop}", {}).get("mean", LK["crop_yield_mean"][crop])
    harvest_q = p["pred"] * 10 * area_ha
    revenue = harvest_q * price
    profit = revenue - cost * area_ha

    vs = 100 * (p["pred"] / hist - 1)
    ui.metric_cards([
        dict(label=t("est_yield", lang), value=f"{p['pred'] * 10:.1f}", unit=t("q_ha", lang),
             delta=t("vs_avg", lang, pct=vs), tone="up" if vs >= 0 else "down"),
        dict(label=t("total_harvest", lang), value=ui.indian_group(harvest_q), unit=t("quintal", lang),
             delta=area_label),
        dict(label=t("gross_revenue", lang), value=ui.money(revenue, lang),
             delta=f"{ui.money(price, lang, short=False)} / {t('quintal', lang)}"),
        dict(label=t("net_profit", lang), value=ui.money(profit, lang), accent=True,
             delta=f"{t('roi', lang)} {100 * profit / max(cost * area_ha, 1):.0f}%",
             tone="up" if profit >= 0 else "down"),
    ])
    ui.note(f"📏 {t('range_80', lang)}: {p['low'] * 10:.1f} – {p['high'] * 10:.1f} {t('q_ha', lang)}  ·  "
            f"{ui.money(p['low'] * 10 * area_ha * price - cost * area_ha, lang)} – "
            f"{ui.money(p['high'] * 10 * area_ha * price - cost * area_ha, lang)} {t('profit', lang).lower()}")

    a, b = st.columns(2, gap="large")
    with a:
        st.subheader("🔮 " + t("whatif", lang))
        var = keep(st.radio, "y_whatif", "Rainfall_mm", t("whatif_var", lang), options=C.WEATHER_COLS,
                   horizontal=True, format_func=lambda f: feature_name(f, lang))
        lo, hi = LK["weather_ranges"][season][var]
        pad = (hi - lo) * 0.35
        sens = sensitivity(bundle, model, district, crop, year, weather, var, max(0, lo - pad), hi + pad)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=np.r_[sens["x"], sens["x"][::-1]], y=np.r_[sens["high"], sens["low"][::-1]] * 10,
                                 fill="toself", fillcolor="rgba(76,154,91,.18)", line=dict(width=0),
                                 hoverinfo="skip", showlegend=False))
        fig.add_trace(go.Scatter(x=sens["x"], y=sens["pred"] * 10, mode="lines",
                                 line=dict(color=ui.PALETTE["green700"], width=3), showlegend=False,
                                 hovertemplate="%{x:.1f} → %{y:.1f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=[weather[var]], y=[p["pred"] * 10], mode="markers",
                                 marker=dict(size=14, color=ui.PALETTE["gold"], line=dict(width=2, color="#fff")),
                                 showlegend=False, hovertemplate="%{x:.1f} → %{y:.1f}<extra></extra>"))
        fig.update_layout(xaxis_title=feature_name(var, lang), yaxis_title=t("q_ha", lang))
        st.plotly_chart(ui.plotly_layout(fig, 360, legend=False), width="stretch", config=PLOT_CFG)
        st.caption(t("whatif_note", lang))
    with b:
        st.subheader("📜 " + t("history", lang, district=district_name(district, lang)))
        h = DF[(DF["District"] == district) & (DF["Crop"] == crop)].sort_values("Year")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=h["Year"], y=h[C.TARGET] * 10, mode="lines+markers", name=crop_short(crop, lang),
                                 line=dict(color=C.CROP_COLORS.get(crop), width=3)))
        fig.add_trace(go.Scatter(x=[year], y=[p["pred"] * 10], mode="markers", name=t("your_forecast", lang),
                                 marker=dict(size=14, color=ui.PALETTE["gold"], symbol="diamond"),
                                 error_y=dict(type="data", symmetric=False, array=[(p["high"] - p["pred"]) * 10],
                                              arrayminus=[(p["pred"] - p["low"]) * 10], color=ui.PALETTE["gold"])))
        fig.update_layout(yaxis_title=t("q_ha", lang), xaxis=dict(dtick=1))
        st.plotly_chart(ui.plotly_layout(fig, 400), width="stretch", config=PLOT_CFG)


def page_insights() -> None:
    ui.page_title("🗺️", t("ins_title", lang), t("ins_sub", lang))
    c1, c2 = st.columns([1, 1])
    with c1:
        crop = keep(st.selectbox, "i_crop", "Wheat", t("crop", lang), options=LK["crops"],
                    format_func=lambda c: f"{C.CROP_EMOJI.get(c, '')} {crop_name(c, lang)}")
    with c2:
        metric = keep(st.radio, "i_metric", "m_yield", t("map_metric", lang), options=["m_yield", "m_price", "m_revenue"],
                      horizontal=True, format_func=lambda m: t(m, lang))
    col = {"m_yield": C.TARGET, "m_price": "Price_per_Quintal", "m_revenue": "Revenue_per_ha"}[metric]
    sub = DF[DF["Crop"] == crop]
    agg = sub.groupby("District")[col].mean().reset_index()
    agg["name"] = [district_name(d, lang) for d in agg["District"]]
    agg["lat"] = [C.DISTRICT_COORDS[d][0] for d in agg["District"]]
    agg["lon"] = [C.DISTRICT_COORDS[d][1] for d in agg["District"]]
    unit = {"m_yield": "t/ha", "m_price": "₹/q", "m_revenue": "₹/ha"}[metric]

    tab_map, tab_trend, tab_weather = st.tabs(["🗺️ " + t("map_title", lang), "📈 " + t("trend_yield", lang),
                                               "🌦️ " + t("weather_by_district", lang)])
    with tab_map:
        a, b = st.columns([1.5, 1], gap="large")
        with a:
            offline = keep(st.toggle, "i_offline_map", False, t("offline_map", lang))
            scale = ["#F2ECDD", "#E3A21A", "#2F6B3A"]
            if offline:
                fig = px.scatter(agg, x="lon", y="lat", size=col, color=col, text="name", size_max=46,
                                 color_continuous_scale=scale, hover_name="name",
                                 hover_data={col: ":,.2f", "lat": False, "lon": False, "name": False},
                                 labels={col: unit})
                fig.update_traces(textposition="top center")
                fig.update_xaxes(visible=False, range=[77.2, 84])
                fig.update_yaxes(visible=False, range=[24.9, 29.4], scaleanchor="x")
                fig = ui.plotly_layout(fig, 470, legend=False)
            else:
                kwargs = dict(lat="lat", lon="lon", size=col, color=col, hover_name="name", size_max=38, zoom=5.4,
                              color_continuous_scale=scale, center={"lat": 27.0, "lon": 80.6},
                              hover_data={col: ":,.2f", "lat": False, "lon": False}, labels={col: unit})
                try:
                    fig = px.scatter_map(agg, map_style="carto-positron", **kwargs)
                except (AttributeError, TypeError):  # plotly < 5.24
                    fig = px.scatter_mapbox(agg, mapbox_style="carto-positron", **kwargs)
                fig.update_layout(height=470, margin=dict(l=0, r=0, t=0, b=0))
            st.plotly_chart(fig, width="stretch", config=PLOT_CFG)
        with b:
            st.markdown(f"**{t('rank_districts', lang)}**")
            ranked = agg.sort_values(col)
            fig = px.bar(ranked, x=col, y="name", orientation="h", color=col,
                         color_continuous_scale=["#F2ECDD", "#E3A21A", "#2F6B3A"], labels={col: unit, "name": ""})
            fig.update_coloraxes(showscale=False)
            st.plotly_chart(ui.plotly_layout(fig, 450, legend=False), width="stretch", config=PLOT_CFG)
    with tab_trend:
        default = sub.groupby("District")[C.TARGET].mean().nlargest(3).index.tolist()
        picks = keep(st.multiselect, f"i_districts_{crop}", default, t("district", lang), options=LK["districts"],
                     format_func=lambda d: district_name(d, lang))
        state_avg = sub.groupby("Year")[[C.TARGET, "Price_per_Quintal"]].mean().reset_index()
        a, b = st.columns(2, gap="large")
        for container, ycol, title, yunit in ((a, C.TARGET, "trend_yield", "t/ha"),
                                              (b, "Price_per_Quintal", "trend_price", "₹/quintal")):
            with container:
                st.markdown(f"**{t(title, lang)}**")
                fig = go.Figure()
                for d in picks:
                    s = sub[sub["District"] == d].sort_values("Year")
                    fig.add_trace(go.Scatter(x=s["Year"], y=s[ycol], mode="lines+markers", name=district_name(d, lang)))
                fig.add_trace(go.Scatter(x=state_avg["Year"], y=state_avg[ycol], mode="lines",
                                         name=t("all_districts", lang), line=dict(dash="dash", color="#66705F", width=3)))
                fig.update_layout(yaxis_title=yunit, xaxis=dict(dtick=1))
                st.plotly_chart(ui.plotly_layout(fig, 380), width="stretch", config=PLOT_CFG)
    with tab_weather:
        w = DF.drop_duplicates(["District", "Year", "Season"]).groupby(["District", "Season"])[C.WEATHER_COLS].mean().reset_index()
        w["name"] = [district_name(d, lang) for d in w["District"]]
        w["season_l"] = [season_name(s, lang, True) for s in w["Season"]]
        var = keep(st.radio, "i_wvar", "Rainfall_mm", t("whatif_var", lang), options=C.WEATHER_COLS,
                   horizontal=True, format_func=lambda f: feature_name(f, lang))
        fig = px.bar(w.sort_values(var), x="name", y=var, color="season_l", barmode="group",
                     color_discrete_sequence=[ui.PALETTE["green500"], ui.PALETTE["gold"]],
                     labels={"name": "", var: feature_name(var, lang), "season_l": t("season", lang)})
        st.plotly_chart(ui.plotly_layout(fig, 400), width="stretch", config=PLOT_CFG)
    st.download_button("⬇️ " + t("download_data", lang), DF.to_csv(index=False).encode("utf-8-sig"),
                       file_name="agripredict_clean_data.csv", mime="text/csv")


def page_models() -> None:
    ui.page_title("🤖", t("mdl_title", lang), t("mdl_sub", lang))
    cv = pd.DataFrame(bundle["cv_metrics"])
    ho = pd.DataFrame(bundle["holdout_metrics"])
    best_cv = cv.set_index("Model").loc[BEST]
    best_ho = ho.set_index("Model").loc[BEST]
    base_cv = cv.set_index("Model").loc["Crop-average baseline"]

    d_cv = best_cv["MAPE"] - base_cv["MAPE"]
    d_ho = best_ho["MAPE"] - ho.set_index("Model").loc["Crop-average baseline", "MAPE"]
    ui.metric_cards([
        dict(label=t("best_model", lang), value=model_name(BEST, lang).split(" (")[0], accent=True),
        dict(label=t("cv_mape", lang) + " (MAPE)", value=f"{best_cv['MAPE']:.2f}%",
             delta=t("vs_baseline", lang, d=d_cv), tone="up" if d_cv < 0 else "down"),
        dict(label=t("holdout_mape", lang) + " (MAPE)", value=f"{best_ho['MAPE']:.2f}%",
             delta=t("vs_baseline", lang, d=d_ho), tone="up" if d_ho < 0 else "down"),
        dict(label=t("within_crop_r2", lang), value=f"{best_ho['R2_within_crop']:.2f}"),
    ])
    st.info(t("honest_note", lang))

    def fmt(df: pd.DataFrame, with_std: bool) -> pd.DataFrame:
        out = pd.DataFrame({t("model", lang): [model_name(m, lang) + (" ★" if m == BEST else "") for m in df["Model"]]})
        for k, label, d in (("MAE", "MAE (t/ha)", 3), ("RMSE", "RMSE (t/ha)", 3), ("R2", "R²", 4),
                            ("R2_within_crop", "R² within crop", 3), ("MAPE", "MAPE %", 2)):
            out[label] = [f"{v:.{d}f}" + (f" ± {s:.{d}f}" if with_std else "")
                          for v, s in zip(df[k], df.get(f"{k}_std", df[k] * 0))]
        return out

    tab1, tab2, tab3, tab4 = st.tabs(["📊 " + t("mape_chart", lang), "🎯 " + t("pva", lang),
                                      "🧭 " + t("importance", lang), "🌾 " + t("error_by_crop", lang)])
    with tab1:
        st.markdown(f"**{t('cv_title', lang)}**")
        st.dataframe(fmt(cv, True), hide_index=True, width="stretch")
        st.markdown(f"**{t('holdout_title', lang)}**")
        st.dataframe(fmt(ho, False), hide_index=True, width="stretch")
        both = pd.concat([cv.assign(test="CV"), ho.assign(test="2024")])
        both["name"] = [model_name(m, lang).split(" (")[0] for m in both["Model"]]
        fig = px.bar(both, x="name", y="MAPE", color="test", barmode="group", text_auto=".2f",
                     color_discrete_sequence=[ui.PALETTE["green500"], ui.PALETTE["gold"]],
                     labels={"name": "", "MAPE": "MAPE %", "test": ""})
        st.plotly_chart(ui.plotly_layout(fig, 380), width="stretch", config=PLOT_CFG)
        with st.expander("❓ MAE · RMSE · R² · MAPE"):
            st.markdown(t("metric_help", lang))
    with tab2:
        oof = bundle["oof"]
        oof = oof.assign(crop_l=[crop_short(c, lang) for c in oof["Crop"]])
        fig = px.scatter(oof, x=C.TARGET, y=BEST, color="crop_l", log_x=True, log_y=True, opacity=0.75,
                         color_discrete_map={crop_short(c, lang): col for c, col in C.CROP_COLORS.items()},
                         labels={C.TARGET: t("actual", lang), BEST: t("predicted", lang), "crop_l": ""})
        lo, hi = oof[C.TARGET].min() * 0.9, oof[C.TARGET].max() * 1.1
        fig.add_trace(go.Scatter(x=[lo, hi], y=[lo, hi], mode="lines", line=dict(dash="dash", color="#66705F"),
                                 showlegend=False, hoverinfo="skip"))
        ticks = [1, 1.5, 2, 3, 4, 5, 10, 15, 20, 25]
        fig.update_xaxes(tickvals=ticks, ticktext=[f"{v:g}" for v in ticks], minor=dict(showgrid=False))
        fig.update_yaxes(tickvals=ticks, ticktext=[f"{v:g}" for v in ticks], minor=dict(showgrid=False))
        st.plotly_chart(ui.plotly_layout(fig, 460), width="stretch", config=PLOT_CFG)
    with tab3:
        imp = pd.DataFrame(bundle["importance"])
        imp["name"] = [feature_name(f, lang) for f in imp["Feature"]]
        imp = imp.sort_values("Importance")
        use_log = keep(st.toggle, "m_imp_log", True, t("log_scale", lang))
        fig = px.bar(imp, x=imp["Importance"].clip(lower=1e-5), y="name", orientation="h", log_x=use_log,
                     error_x=imp["Std"], color_discrete_sequence=[ui.PALETTE["green700"]],
                     labels={"x": "Δ MAPE", "name": ""})
        st.plotly_chart(ui.plotly_layout(fig, 380, legend=False), width="stretch", config=PLOT_CFG)
        st.caption(t("importance_note", lang))
    with tab4:
        oof = bundle["oof"]
        err = (oof.assign(e=np.abs(oof[BEST] - oof[C.TARGET]) / oof[C.TARGET] * 100,
                          b=np.abs(oof["Crop-average baseline"] - oof[C.TARGET]) / oof[C.TARGET] * 100)
               .groupby("Crop")[["e", "b"]].mean().reset_index())
        err["crop_l"] = [crop_short(c, lang) for c in err["Crop"]]
        fig = go.Figure()
        fig.add_bar(name=model_name(BEST, lang).split(" (")[0], x=err["crop_l"], y=err["e"], marker_color=ui.PALETTE["green700"])
        fig.add_bar(name=model_name("Crop-average baseline", lang), x=err["crop_l"], y=err["b"], marker_color="#C9C2AE")
        fig.update_layout(barmode="group", yaxis_title="MAPE %")
        st.plotly_chart(ui.plotly_layout(fig, 380), width="stretch", config=PLOT_CFG)

    meta = bundle["meta"]
    st.caption(t("trained_at", lang, when=meta["trained_at"], ver=meta["sklearn_version"], secs=meta["train_seconds"]))
    if st.button("🔄 " + t("retrain", lang)):
        with st.spinner(t("first_run", lang)):
            train_all(verbose=False)
            get_bundle.clear()
        st.success(t("retrained", lang))
        st.rerun()


def page_about() -> None:
    ui.page_title("ℹ️", t("about_title", lang), "")
    st.markdown(t("about_body", lang))
    st.subheader("⚙️ " + t("pipeline_title", lang))
    ui.flow(t("pipeline_steps", lang).split("|"))

    a, b = st.columns([1, 1], gap="large")
    with a:
        st.subheader("🧮 " + t("scoring_title", lang))
        st.markdown(t("scoring_body", lang))
        st.subheader("⚠️ " + t("limits_title", lang))
        st.markdown("\n".join(f"- {x}" for x in t("limits_body", lang).split("|")))
    with b:
        st.subheader("🧹 " + t("cleaning_title", lang))
        rep = bundle["cleaning_report"]
        log = pd.DataFrame([
            (t("cl_dupes", lang), sum(rep["duplicates_removed"].values())),
            (t("cl_missing", lang), rep["missing_yield_dropped"]),
            (t("cl_outliers", lang), rep["outliers_dropped"]),
            (t("cl_weather", lang), rep["weather_imputed"]),
            (t("cl_price", lang), rep["price_imputed"]),
            (t("cl_final", lang), rep["final_rows"]),
        ], columns=["", "#"])
        st.dataframe(log, hide_index=True, width="stretch")
        st.subheader("🛠️ " + t("tech_title", lang))
        st.markdown("Python · pandas · NumPy · scikit-learn · Streamlit · Plotly")


{"home": page_home, "recommend": page_recommend, "yield": page_yield,
 "insights": page_insights, "models": page_models, "about": page_about}[page]()
