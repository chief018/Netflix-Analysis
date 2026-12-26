AUTHOR = "Mohamed Saajidh M."
from html import escape
import base64
import json
import math
import textwrap
from pathlib import Path
import pandas as pd
import streamlit as st
from analysis_utils import REQUIRED, load_data, split_values
ROOT = Path(__file__).resolve().parent
RED = "#e50914"
ASSETS = ROOT / "assets"
st.set_page_config(page_title="FRAME INDEX | Netflix Analytics", layout="wide", initial_sidebar_state="collapsed")
CSS = """<style>
:root{--u:min(calc(100vw / 1672), calc(100vh / 941))}
.stApp{background:#000;color:#fff;font-family:Inter,Helvetica,Arial,sans-serif}
header[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stDecoration"]{display:none!important}
.block-container{max-width:none!important;padding:calc(145*var(--u)) calc(30*var(--u)) 2rem calc(245*var(--u))!important}
.abs{position:fixed;left:0;top:0;width:calc(1672*var(--u));height:calc(941*var(--u));pointer-events:none;z-index:5}
.mask{position:fixed;left:0;top:0;right:0;height:calc(130*var(--u));background:#000;z-index:3}
[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],[data-testid="stExpandSidebarButton"]{display:none!important}
.side-bg{position:fixed;left:0;top:0;bottom:0;width:calc(222*var(--u));background:#000;z-index:2}
.pic{position:fixed;display:block;mix-blend-mode:lighten;z-index:4;pointer-events:none}
[class*="st-key-nav_"],[class*="st-key-f_"],.st-key-report{position:fixed!important;z-index:10;margin:0!important}
[class*="st-key-nav_"]{left:0;width:calc(221*var(--u))!important}
[class*="st-key-nav_"] button{width:100%;height:calc(50*var(--u));min-height:0;justify-content:flex-start;padding:0 0 0 calc(37*var(--u))!important;background:transparent;border:0!important;border-left:calc(4*var(--u)) solid transparent!important;border-radius:0;box-shadow:none!important;color:#fff}
[class*="st-key-nav_"] button>div{justify-content:flex-start}
[class*="st-key-nav_"] button p{font-size:calc(16*var(--u))!important;white-space:nowrap}
[class*="st-key-nav_"] button[data-testid="stBaseButton-primary"]{background:linear-gradient(90deg,#4a0609,#170203)!important;border-left:calc(14*var(--u)) solid #e50914!important;padding-left:calc(27*var(--u))!important}
[class*="st-key-nav_"] button[data-testid="stBaseButton-primary"] p{font-weight:600}
[class*="st-key-f_"]{top:calc(38*var(--u));width:calc(150*var(--u))!important}
[class*="st-key-f_"] label{min-height:0!important;margin:0 0 calc(4*var(--u))!important}
[class*="st-key-f_"] label p{font-size:calc(15*var(--u))!important;color:#fff}
[class*="st-key-f_"] [data-baseweb="select"]>div,[class*="st-key-f_"] [data-testid="stSelectbox"] div{background:transparent!important;border-color:transparent!important;box-shadow:none!important;color:#fff;font-size:calc(15*var(--u))}
[class*="st-key-f_"] [data-baseweb="select"]>div{min-height:0;height:calc(28*var(--u));padding:0}
[class*="st-key-f_"] [data-baseweb="select"]>div>div{padding-left:0}
[class*="st-key-f_"] input{background:transparent!important;color:#fff!important;font-size:calc(15*var(--u))!important;padding-left:0!important}
[data-baseweb="popover"] ul,[role="listbox"]{background:#111!important}
.st-key-report{left:calc(1405*var(--u));top:calc(746*var(--u));width:auto!important}
.st-key-report button{background:transparent;border:0;padding:0;min-height:0}
.st-key-report button p{color:#e50914;font-size:calc(15*var(--u))!important}
.sectiontitle{font-size:1.15rem;font-weight:700;margin:.35rem 0 .85rem}
.row{display:grid;grid-template-columns:160px 1fr 55px;gap:.6rem;align-items:center;font-size:.85rem;margin-bottom:.65rem}.row i{display:block;height:17px;background:#e50914}
.svgchart svg{width:100%;height:auto}.insight:before{content:"• ";color:#e50914}
</style>"""
st.markdown(CSS, unsafe_allow_html=True)
def country_table(frame):
    values = split_values(frame["country"])
    values = values[values.ne("") & values.str.casefold().ne("not given")]
    return values.value_counts().rename_axis("Country").reset_index(name="Title associations")
def category_table(frame):
    values = frame[["type", "listed_in"]].copy()
    values["Category"] = values["listed_in"].str.split(", ")
    values = values.explode("Category")
    values = values[values["Category"].notna() & values["Category"].ne("")]
    return values.groupby(["Category", "type"]).size().rename("Title associations").reset_index()
def bar_rows(pairs, total):
    top = max([count for _, count in pairs], default=1)
    return "".join(f'<div class="row"><span>{escape(str(name))}</span><div><i style="width:{count / top * 100:.1f}%"></i></div><b>{count / total:.1%}</b></div>' for name, count in pairs)
def horizontal_bars(frame, label, value, limit=7):
    pairs = list(zip(frame[label].head(limit), frame[value].head(limit)))
    st.markdown(bar_rows(pairs, max(1, int(frame[value].sum()))) if pairs else "No rows match these filters.", unsafe_allow_html=True)
def growth_svg(frame):
    series = frame["date_added"].dropna().dt.year.value_counts().sort_index().cumsum()
    if series.empty:
        return "No trend data for these filters."
    top = int(series.max())
    span = max(1, series.index[-1] - series.index[0])
    points = [(40 + (year - series.index[0]) / span * 450, 150 - count / top * 135) for year, count in series.items()]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    grid = "".join(f'<path d="M40 {150 - f * 135:.0f}H490" stroke="#333"/><text x="0" y="{154 - f * 135:.0f}" fill="#ddd" font-size="11">{top * f:,.0f}</text>' for f in (0, .5, 1))
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#e50914"/>' for x, y in points)
    years = "".join(f'<text x="{x}" y="170" fill="#ddd" font-size="11" text-anchor="middle">{year}</text>' for x, year in ((40, series.index[0]), (480, series.index[-1])))
    return f'<svg viewBox="0 0 500 175">{grid}<polygon points="40,150 {line} {points[-1][0]:.1f},150" fill="#e50914" opacity=".25"/><polyline points="{line}" fill="none" stroke="#e50914" stroke-width="3"/>{dots}{years}</svg>'
def map_svg(countries):
    alias = {"United States": "United States of America", "Czech Republic": "Czechia", "Dominican Republic": "Dominican Rep."}
    found = {alias.get(name, name) for name in countries}
    shapes = json.loads((ASSETS / "world.json").read_text())
    return '<svg viewBox="0 0 720 280">' + "".join(f'<path d="{d}" fill="{RED if name in found else "#4a4a4a"}" stroke="#000" stroke-width=".6"/>' for name, d in shapes.items()) + "</svg>"
def image_uri(name):
    return "data:image/png;base64," + base64.b64encode((ASSETS / name).read_bytes()).decode("ascii")
def line_svg(frame):
    if frame.empty:
        return '<p style="color:#aaa">No trend data for these filters.</p>'
    series = frame.sort_index()
    width, height, left, right, top, bottom = 760, 235, 42, 12, 16, 32
    values = series.to_numpy(dtype=float)
    maximum = max(1.0, float(values.max()))
    x_count = max(1, len(series.index) - 1)
    plot_width = width - left - right
    plot_height = height - top - bottom
    palette = [RED, "#777777"]
    paths = []
    for col_index, column in enumerate(series.columns):
        points = []
        for index, value in enumerate(series[column].fillna(0)):
            x = left + index / x_count * plot_width
            y = top + plot_height - float(value) / maximum * plot_height
            points.append(f"{x:.1f},{y:.1f}")
        paths.append(f'<polyline fill="none" stroke="{palette[col_index % len(palette)]}" stroke-width="3" points="{" ".join(points)}"/>')
    labels = [str(series.index[0]), str(series.index[len(series.index) // 2]), str(series.index[-1])]
    positions = [left, left + plot_width / 2, left + plot_width]
    ticks = "".join(f'<text x="{x:.1f}" y="{height - 5}" fill="#ddd" font-size="12" text-anchor="middle">{escape(label)}</text>' for x, label in zip(positions, labels))
    return f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Titles over time">{"".join(paths)}{ticks}</svg>'
def text(x, y, value, size=14, weight=400, anchor="start", fill="#fff"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}">{escape(str(value))}</text>'
def box(x, y, width, height, fill=RED):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="{height:.1f}" fill="{fill}"/>'
def overview_svg(frame):
    if frame.empty:
        return text(245, 480, "No titles match these filters. Set a filter back to All.", 18)
    total = len(frame)
    share = (frame["type"] == "Movie").sum() / total * 100
    markets = country_table(frame)
    top_markets = list(zip(markets["Country"], markets["Title associations"]))[:5]
    ratings = list(frame["rating"].replace("", "Missing").value_counts().head(5).items())
    genres = split_values(frame["listed_in"])
    genres = list(genres[genres.ne("")].value_counts().head(5).items())
    out = [text(x, y, label, 19, 700) for label, x, y in (("Content Distribution", 245, 478), ("Top Content Markets", 614, 479), ("Audience Ratings", 1009, 479), ("Content Growth Over Time", 245, 737), ("Global Coverage", 742, 737), ("Category Performance", 1108, 737), ("Key Insights", 1416, 479))]
    # donut
    out.append('<circle cx="354" cy="585" r="66" fill="none" stroke="#5c5c5c" stroke-width="23"/>')
    out.append(f'<circle cx="354" cy="585" r="66" fill="none" stroke="{RED}" stroke-width="23" pathLength="100" stroke-dasharray="{share:.2f} 100" transform="rotate(-90 354 585)"/>')
    out += [text(354, 589, f"{share:.1f}%", 24, 700, "middle"), text(354, 608, "Movies", 13, anchor="middle")]
    for y, color, label, value in ((551, RED, "Movies", share), (603, "#666", "TV Shows", 100 - share)):
        out += [f'<circle cx="477" cy="{y}" r="7" fill="{color}"/>', text(494, y + 5, label), text(494, y + 23, f"({value:.1f}%)")]
    # markets
    out.append(box(727, 503, 1, 166, "#777"))
    peak = max((count for _, count in top_markets), default=1)
    for i, (name, count) in enumerate(top_markets):
        y, width = 507 + i * 34.3, count / peak * 180
        out += [text(615, y + 15, name), box(728, y, width, 21), text(738 + width, y + 15, f"{count / total:.1%}")]
    # ratings
    out.append(box(1012, 648, 350, 1, "#999"))
    peak = max(count for _, count in ratings)
    for i, (name, count) in enumerate(ratings):
        x, height = 1028 + i * 69.8, count / peak * 111
        out += [box(x, 648 - height, 40, height), text(x + 20, 640 - height, f"{count / total:.1%}", anchor="middle"), text(x + 20, 670, name, anchor="middle")]
    # insights
    out.append(box(1401, 462, 6, 21))
    notes = [f"Movies make up {share:.1f}% of titles in this selection."]
    if top_markets:
        notes.append(f"{top_markets[0][0]} is the largest content market, listed on {top_markets[0][1] / total:.1%} of titles.")
    if genres:
        notes.append(f"{genres[0][0]} is the top category, appearing on {genres[0][1] / total:.1%} of titles.")
    y = 515
    for note in notes:
        out.append(f'<circle cx="1405" cy="{y - 5}" r="3.5" fill="{RED}"/>')
        for line in textwrap.wrap(note, 29):
            out.append(text(1426, y, line, 14.5))
            y += 19.5
        y += 17
    out.append(box(1403, 735, 234, 1, "#555"))
    # growth (cumulative titles by year added)
    added = frame["date_added"].dropna().dt.year.value_counts()
    if not added.empty:
        first, last = min(2000, int(added.index.min())), max(2021, int(added.index.max()))
        series = added.reindex(range(first, last + 1), fill_value=0).cumsum()
        rough = max(series.max() / 5, 1)
        base = 10 ** math.floor(math.log10(rough))
        step = next(m * base for m in (1, 2, 5, 10) if m * base >= rough)
        top = step * math.ceil(series.max() / step)
        px = lambda year: 278 + (year - first) / (last - first) * 412
        py = lambda value: 879 - value / top * 111
        for i in range(int(round(top / step)) + 1):
            value = i * step
            label = f"{value / 1000:g}K" if top >= 1000 else f"{value:g}"
            out += [box(278, py(value), 412, 1, "#2c2c2c"), text(245, py(value) + 5, label, 13)]
        for year in (2000, 2005, 2010, 2015, 2021):
            out += [box(px(year), 768, 1, 111, "#2c2c2c"), text(px(year), 904, year, 13, anchor="middle")]
        line = " ".join(f"{px(year):.1f},{py(value):.1f}" for year, value in series.items())
        out.append(f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{RED}" stop-opacity=".55"/><stop offset="1" stop-color="{RED}" stop-opacity=".08"/></linearGradient></defs><polygon points="278,879 {line} 690,879" fill="url(#g)"/><polyline points="{line}" fill="none" stroke="{RED}" stroke-width="3.5"/>')
        out += [f'<circle cx="{px(year):.1f}" cy="{py(series[year]):.1f}" r="4.5" fill="{RED}"/>' for year in (2000, 2003, 2005, 2008, 2010, 2013, 2015, 2018, 2021)]
    # map
    out.append(map_svg(markets["Country"]).replace("<svg ", '<svg x="742" y="755" width="328" height="155" preserveAspectRatio="none" ', 1))
    # categories
    peak = max((count for _, count in genres), default=1)
    for i, (name, count) in enumerate(genres):
        y, width = 760 + i * 26.5, count / peak * 112
        name = name.replace("International", "Intl.")
        label = name if len(name) <= 15 else name[:14] + "…"
        out += [text(1108, y + 14, label, 13.5), box(1205, y, width, 18), text(1213 + width, y + 14, f"{count / total:.1%}", 13.5)]
    return "".join(out)
def go(name):
    st.session_state.dashboard_page = name
def u(value):
    return f"calc({value}*var(--u))"
st.markdown(f'<div class="side-bg"></div><div class="mask"></div>'
    f'<img class="pic" src="{image_uri("logo.png")}" style="left:{u(35)};top:{u(30)};width:{u(70)};filter:contrast(1.3)">'
    f'<img class="pic" src="{image_uri("sidebar.png")}" style="left:0;top:{u(551)};width:{u(220)};height:{u(390)}">'
    f'<svg class="abs" viewBox="0 0 1672 941" fill="#fff" style="z-index:6">'
    '<text x="41" y="135" font-size="22" font-weight="700">Netflix</text><text x="41" y="158" font-size="14.5">Insight Studio</text>'
    '<text x="237" y="64" font-size="40" font-weight="700" textLength="400" lengthAdjust="spacingAndGlyphs">Netflix Insight Studio</text>'
    '<text x="238" y="98" font-size="21.5" fill="#bbb" textLength="262">Explore. Analyze. Discover.</text></svg>', unsafe_allow_html=True)
st.session_state.setdefault("dashboard_page", "Overview")
page = st.session_state.dashboard_page
nav_css = ""
for number, option in enumerate(["Overview", "Global Markets", "Audience Insights", "Growth & Trends", "Category Performance", "Executive Report"]):
    nav_css += f".st-key-nav_{number}{{top:{u(210 + number * 50)}}}"
    st.button(option, key=f"nav_{number}", type="primary" if page == option else "secondary", on_click=go, args=(option,))
for name, x in zip(("type", "country", "rating", "year", "category"), (781, 976, 1169, 1342, 1521)):
    nav_css += f".st-key-f_{name}{{left:{u(x)}}}"
st.markdown(f"<style>{nav_css}</style>", unsafe_allow_html=True)
uploaded = None
if page == "Executive Report":
    uploaded = st.file_uploader("Load another catalogue CSV", type=["csv"])
try:
    if uploaded:
        data = pd.read_csv(uploaded, dtype={"show_id": "string"})
        data.columns = data.columns.str.strip().str.lower()
        missing = REQUIRED - set(data.columns)
        if missing:
            st.error("Required fields missing: " + ", ".join(sorted(missing)))
            st.stop()
        data["release_year"] = pd.to_numeric(data["release_year"], errors="coerce").astype("Int64")
        data["date_added"] = pd.to_datetime(data["date_added"], errors="coerce")
        for col in ["type", "country", "rating", "listed_in"]:
            data[col] = data[col].fillna("").astype(str).str.strip()
    else:
        data = load_data()
except (FileNotFoundError, ValueError, pd.errors.ParserError) as error:
    st.error(str(error))
    st.info("Add a compatible Netflix catalogue CSV to the Dataset folder or upload one in the sidebar.")
    st.stop()
type_options = ["All"] + sorted(value for value in data["type"].dropna().unique() if value)
country_options = sorted(country_table(data)["Country"].tolist())
rating_options = ["All"] + sorted(value for value in data["rating"].dropna().unique() if value)
year_options = sorted(int(value) for value in data["release_year"].dropna().unique())
category_options = sorted(value for value in set(split_values(data["listed_in"])) if value and value.casefold() != "nan")
with st.container(key="f_type"):
    type_filter = st.selectbox("Content Type", type_options)
with st.container(key="f_country"):
    country_filter = st.selectbox("Country", ["All"] + country_options)
with st.container(key="f_rating"):
    rating_filter = st.selectbox("Rating", rating_options)
with st.container(key="f_year"):
    year_filter = st.selectbox("Release Year", ["All"] + year_options)
with st.container(key="f_category"):
    category_filter = st.selectbox("Category", ["All"] + category_options)
filtered = data.copy()
if type_filter != "All":
    filtered = filtered[filtered["type"] == type_filter]
if country_filter != "All":
    filtered = filtered[filtered["country"].fillna("").apply(lambda value: country_filter in [item.strip() for item in value.split(",")])]
if rating_filter != "All":
    filtered = filtered[filtered["rating"] == rating_filter]
if year_filter != "All":
    filtered = filtered[filtered["release_year"] == year_filter]
if category_filter != "All":
    filtered = filtered[filtered["listed_in"].fillna("").apply(lambda value: category_filter in [item.strip() for item in value.split(",")])]
movie_count = int((filtered["type"] == "Movie").sum())
show_count = int((filtered["type"] == "TV Show").sum())
if page == "Overview":
    st.markdown(f'<img class="pic" src="{image_uri("hero.png")}" alt="Global Entertainment. Powered by Data." style="left:{u(234)};top:{u(131)};width:{u(1438)};height:{u(180)}">', unsafe_allow_html=True)
    st.markdown(f'<svg class="abs" viewBox="0 0 1672 941" fill="#fff">{overview_svg(filtered)}</svg>', unsafe_allow_html=True)
    if not filtered.empty:
        st.button("View Full Report →", key="report", on_click=go, args=("Executive Report",))
elif page == "Global Markets":
    st.markdown('<div class="sectiontitle">Global Markets | Country-wise catalogue representation</div>', unsafe_allow_html=True)
    markets = country_table(filtered)
    horizontal_bars(markets, "Country", "Title associations", 15)
    st.dataframe(markets, hide_index=True, use_container_width=True)
    st.caption("A title may be listed in multiple countries. These counts describe catalogue availability, not demand or profitability.")
elif page == "Audience Insights":
    st.markdown('<div class="sectiontitle">Audience Insights | Recorded content ratings</div>', unsafe_allow_html=True)
    rating_data = filtered.assign(Rating=filtered["rating"].replace("", "Missing")).groupby(["Rating", "type"]).size().rename("Titles").reset_index()
    ratings = rating_data.groupby("Rating")["Titles"].sum().sort_values(ascending=False).rename_axis("Rating").reset_index()
    horizontal_bars(ratings, "Rating", "Titles", 12)
    st.dataframe(rating_data, hide_index=True, use_container_width=True)
    st.caption("Rating labels describe content and do not identify the actual demographics of viewers.")
elif page == "Growth & Trends":
    st.markdown('<div class="sectiontitle">Growth & Trends | Separate original release and addition dates</div>', unsafe_allow_html=True)
    release = filtered.dropna(subset=["release_year"]).groupby(["release_year", "type"]).size().rename("Titles").reset_index()
    added = filtered.dropna(subset=["date_added"]).assign(Added_year=lambda frame: frame["date_added"].dt.year).groupby(["Added_year", "type"]).size().rename("Titles").reset_index()
    release_pivot = release.pivot(index="release_year", columns="type", values="Titles").fillna(0)
    added_pivot = added.pivot(index="Added_year", columns="type", values="Titles").fillna(0)
    first, second = st.columns(2, gap="large")
    with first:
        st.markdown('<div class="sectiontitle">Original Release Year</div>', unsafe_allow_html=True)
        st.markdown('<div class="svgchart">' + line_svg(release_pivot) + '</div>', unsafe_allow_html=True)
    with second:
        st.markdown('<div class="sectiontitle">Year Added to Catalogue</div>', unsafe_allow_html=True)
        st.markdown('<div class="svgchart">' + line_svg(added_pivot) + '</div>', unsafe_allow_html=True)
    st.caption("Release year is the original release date; date added is when the catalogue records Netflix availability.")
elif page == "Category Performance":
    st.markdown('<div class="sectiontitle">Category Performance | Title-category associations</div>', unsafe_allow_html=True)
    categories = category_table(filtered)
    ranking = categories.groupby("Category")["Title associations"].sum().sort_values(ascending=False).rename_axis("Category").reset_index()
    horizontal_bars(ranking, "Category", "Title associations", 15)
    st.dataframe(categories.sort_values("Title associations", ascending=False), hide_index=True, use_container_width=True)
    st.caption("Titles can belong to multiple categories. Category representation is not streaming popularity or commercial performance.")
else:
    st.markdown('<div class="sectiontitle">Executive Report | Consolidated findings from all six tasks</div>', unsafe_allow_html=True)
    if len(filtered):
        markets = country_table(filtered)
        categories = category_table(filtered).groupby("Category")["Title associations"].sum().sort_values(ascending=False)
        ratings = filtered["rating"].replace("", "Missing").value_counts()
        st.markdown(f'<p class="insight">Task 1 · Movies: {movie_count:,} ({movie_count / len(filtered):.1%}); TV Shows: {show_count:,} ({show_count / len(filtered):.1%}).</p>', unsafe_allow_html=True)
        if not markets.empty:
            st.markdown(f'<p class="insight">Task 2 · {escape(markets.iloc[0]["Country"])} leads with {int(markets.iloc[0]["Title associations"]):,} country-title associations.</p>', unsafe_allow_html=True)
        st.markdown(f'<p class="insight">Task 3 · {escape(str(ratings.index[0]))} is the most common recorded rating label ({int(ratings.iloc[0]):,}).</p>', unsafe_allow_html=True)
        st.markdown('<p class="insight">Task 4 · Release-year and date-added trends are reported separately.</p>', unsafe_allow_html=True)
        if not categories.empty:
            st.markdown(f'<p class="insight">Task 5 · {escape(str(categories.index[0]))} leads category associations ({int(categories.iloc[0]):,}).</p>', unsafe_allow_html=True)
    st.markdown("**Planning guidance:** use catalogue concentrations to form research questions. Validate expansion and content planning hypotheses with viewing, audience, rights, and cost data.")
    st.markdown("**Measure limits:** country and category totals count associations. Ratings are not viewer demographics. The data has no revenue, viewing, subscriber, or profitability measures.")
    st.download_button("Download filtered records as CSV", filtered.to_csv(index=False).encode("utf-8"), "filtered_catalogue.csv", "text/csv")
    st.caption("Use `python Task_6/Task_6.py` to regenerate the full PDF report from the default Dataset folder.")
