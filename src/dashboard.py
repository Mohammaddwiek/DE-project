import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

FEATURES_PATH = Path("data/features/countries_features.csv")
PREDICTIONS_PATH = Path("data/model/predictions.csv")
MODEL_PATH = Path("data/model/model.joblib")
METADATA_PATH = Path("data/raw/extraction_metadata.json")

REGIONS = ["Africa", "Americas", "Asia", "Europe", "Oceania", "Antarctic"]
SIZES = ["Small", "Medium", "Large", "Very Large"]
BLUE = "#257de0"
ORANGE = "#f47230"
RED = "#ec4647"
GRAY = "#c4c4c4"
TEXT = "#191919"
MUTED = "#666666"
SEQUENTIAL = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
DIVERGING = [[0, RED], [0.5, "#efefef"], [1, BLUE]]

MAP_METRICS = {
    "Population": ("population", True),
    "People per km²": ("density_per_km2", True),
    "Area (km²)": ("area_km2", True),
    "Official languages": ("language_count", False),
    "Land borders": ("border_count", False),
    "Distance from equator (°)": ("distance_from_equator", False),
    "Model error (predicted ÷ real)": ("error_ratio", True),
}

TOP_METRICS = {
    "Population": "population",
    "People per km²": "density_per_km2",
    "Area (km²)": "area_km2",
    "Official languages": "language_count",
    "Land borders": "border_count",
    "Share of region's population (%)": "region_population_share",
}

YES_NO_FEATURES = {
    "Has a land border": "has_land_border",
    "Multilingual": "is_multilingual",
}

ETHICS = (
    "Country data looks neutral, but it is full of political choices. REST Countries lists 254 "
    "\"countries and territories\", and four of them (Abkhazia, Northern Cyprus, Somaliland and "
    "South Ossetia) have no ISO code because most governments do not recognise them. Our map joins on "
    "ISO codes, so these four places simply disappear from it. Kosovo has no official ISO code either and "
    "is stored under the placeholder \"UNK\". The region labels are political too: Cyprus is placed in Europe "
    "while Turkey, Georgia and Armenia are in Asia, and all of Russia, including Siberia, counts as "
    "Europe. Region is an input to our model, so these choices directly change its predictions, and "
    "the map draws borders that are disputed in places such as Western Sahara and Kashmir. Finally, the "
    "numbers are a snapshot: the API was read on 9 November 2026, and its population figures come from "
    "different years and sources, so they should not be read as one exact census. The data describes "
    "whole countries, not people, so there is no personal privacy risk, but the way places are named, "
    "grouped and left out is a choice that decides whose data is visible."
)


@st.cache_data
def load_data():
    features = pd.read_csv(FEATURES_PATH, keep_default_na=False, na_values=[""])
    predictions = pd.read_csv(PREDICTIONS_PATH, keep_default_na=False, na_values=[""])
    df = features.merge(predictions[["name", "predicted_population", "split"]],
                        on="name", how="left", validate="one_to_one")
    df["error_ratio"] = df["predicted_population"] / df["population"]
    with open(METADATA_PATH, encoding="utf-8") as f:
        metadata = json.load(f)
    return df, metadata


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


def short_number(n):
    if n >= 1e9:
        return f"{n / 1e9:.1f}B"
    if n >= 1e6:
        return f"{n / 1e6:.1f}M"
    if n >= 1e3:
        return f"{n / 1e3:.0f}k"
    if n >= 1:
        return f"{n:.0f}"
    return f"{n:g}"


def style(fig, height=420):
    fig.update_layout(height=height, template="plotly_white", font_color=TEXT,
                      margin=dict(l=10, r=10, t=40, b=10), hoverlabel=dict(bgcolor="white"))
    fig.update_xaxes(gridcolor="#ececec", zeroline=False)
    fig.update_yaxes(gridcolor="#ececec", zeroline=False)
    return fig


def predict_population(model, area, latitude, languages, borders, region):
    row = pd.DataFrame([{
        "log_area": np.log10(area),
        "distance_from_equator": abs(latitude),
        "is_multilingual": languages > 1,
        "border_count": borders,
        "region": region,
    }])
    X = pd.get_dummies(row, columns=["region"]).reindex(columns=model.feature_names_in_, fill_value=False)
    return 10 ** model.predict(X)[0]


def sidebar_filters(df):
    st.sidebar.header("Filters")
    regions = st.sidebar.multiselect("Region", REGIONS, default=REGIONS)
    sizes = st.sidebar.multiselect("Population size", SIZES, default=SIZES)
    min_area = st.sidebar.select_slider("Smallest area (km²)", options=[0, 100, 1_000, 10_000, 100_000, 1_000_000],
                                        value=0, format_func=short_number)
    shown = df[df["region"].isin(regions) & df["population_size"].isin(sizes) & (df["area_km2"] >= min_area)]
    st.sidebar.caption(f"Showing {len(shown)} of {len(df)} countries and territories.")
    st.sidebar.caption("Filters apply to the Overview, Charts and Model tabs.")
    return shown


def world_map(df, label):
    column, use_log = MAP_METRICS[label]
    data = df[df["alpha_3"].notna() & df[column].notna()].copy()
    if use_log:
        data = data[data[column] > 0]
        data["color"] = np.log10(data[column])
    else:
        data["color"] = data[column]
    data["value"] = data[column].map(short_number)
    if column == "error_ratio":
        data["value"] = data[column].map(lambda r: f"{r:.2f}× the real population")

    is_error = column == "error_ratio"
    fig = px.choropleth(data, locations="alpha_3", color="color", hover_name="name",
                        hover_data={"alpha_3": False, "color": False, "value": True, "region": True},
                        labels={"value": label, "region": "Region"},
                        color_continuous_scale=DIVERGING if is_error else SEQUENTIAL,
                        color_continuous_midpoint=0 if is_error else None)
    if use_log:
        low, high = int(np.floor(data["color"].min())), int(np.ceil(data["color"].max()))
        if is_error:
            ticks = [t for t in [-1, 0, 1] if low <= t <= high]
            text = {-1: "10× too low", 0: "correct", 1: "10× too high"}
            fig.update_coloraxes(colorbar=dict(title="", tickvals=ticks, ticktext=[text[t] for t in ticks]))
        else:
            ticks = list(range(low, high + 1))
            fig.update_coloraxes(colorbar=dict(title="", tickvals=ticks,
                                               ticktext=[short_number(10 ** t) for t in ticks]))
    else:
        fig.update_coloraxes(colorbar=dict(title=""))
    fig.update_geos(showframe=False, showcoastlines=False, showcountries=True, countrycolor="white",
                    showland=True, landcolor="#e8e8e8", projection_type="natural earth")
    style(fig, 460)
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    return fig, len(df) - len(data)


def overview_tab(df):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Countries and territories", len(df))
    c2.metric("Total population", short_number(df["population"].sum()))
    c3.metric("Median population", short_number(df["population"].median()) if len(df) else "–")
    c4.metric("Multilingual", f"{df['is_multilingual'].mean() * 100:.0f}%" if len(df) else "–")
    if df.empty:
        st.info("No countries match the filters. Widen them in the sidebar.")
        return

    label = st.selectbox("Colour the map by", list(MAP_METRICS))
    fig, hidden = world_map(df, label)
    st.plotly_chart(fig, width="stretch")
    st.caption(f"{hidden} of the selected places are not on the map: places without an ISO code "
               "(Abkhazia, Northern Cyprus, Somaliland, South Ossetia), places with no value for this "
               "measure, or zero values on a log scale. They are still in the table below.")

    st.subheader("Country table")
    search = st.text_input("Search by country name")
    table = df[df["name"].str.contains(search, case=False, regex=False)] if search else df
    columns = ["name", "region", "subregion", "population", "population_size", "area_km2", "density_per_km2",
               "language_count", "border_count", "distance_from_equator", "is_multilingual",
               "has_land_border", "region_population_share", "predicted_population"]
    st.dataframe(
        table[columns].sort_values("population", ascending=False),
        hide_index=True,
        width="stretch",
        column_config={
            "name": "Name", "region": "Region", "subregion": "Subregion",
            "population": st.column_config.NumberColumn("Population", format="localized"),
            "population_size": "Size",
            "area_km2": st.column_config.NumberColumn("Area (km²)", format="localized"),
            "density_per_km2": st.column_config.NumberColumn("People per km²", format="%.1f"),
            "language_count": "Languages", "border_count": "Borders",
            "distance_from_equator": st.column_config.NumberColumn("From equator (°)", format="%.1f"),
            "is_multilingual": "Multilingual", "has_land_border": "Land border",
            "region_population_share": st.column_config.NumberColumn("Share of region (%)", format="%.2f"),
            "predicted_population": st.column_config.NumberColumn("Predicted population", format="localized"),
        },
    )
    st.download_button("Download these rows as CSV", table[columns].to_csv(index=False).encode("utf-8"),
                       "countries_filtered.csv", "text/csv")


def area_population_chart(df):
    st.subheader("1. Area vs population")
    highlight = st.selectbox("Highlight a region", ["None"] + [r for r in REGIONS if r in set(df["region"])])
    data = df[df["population"] > 0].copy()
    data["group"] = np.where(data["region"] == highlight, highlight, "Other regions")
    if highlight == "None":
        data["group"] = "All places"
    data = data.sort_values("group", key=lambda s: s != "Other regions")
    fig = px.scatter(data, x="area_km2", y="population", log_x=True, log_y=True, color="group",
                     color_discrete_map={highlight: BLUE, "Other regions": GRAY, "All places": BLUE},
                     hover_name="name", hover_data={"group": False, "region": True,
                                                    "area_km2": ":,.0f", "population": ":,"},
                     labels={"area_km2": "Area in km² (log scale)", "population": "Population (log scale)",
                             "group": "", "region": "Region"})
    fig.update_traces(marker=dict(size=9, line=dict(width=1, color="white")))
    fig.update_layout(showlegend=highlight != "None", legend=dict(orientation="h", y=1.08))
    st.plotly_chart(style(fig), width="stretch")
    st.caption("Bigger countries tend to have more people. Places far below the trend are large but "
               "almost empty, such as Antarctica, Greenland and the Falkland Islands.")


def region_box_chart(df):
    st.subheader("2. Population by region")
    data = df[df["population"] > 0]
    order = data.groupby("region")["population"].median().sort_values().index.tolist()
    fig = px.box(data, x="population", y="region", log_x=True, points="all", hover_name="name",
                 category_orders={"region": order}, color_discrete_sequence=[BLUE],
                 labels={"population": "Population (log scale)", "region": ""})
    fig.update_traces(marker=dict(size=7, opacity=0.6), jitter=0.4, boxmean=False)
    st.plotly_chart(style(fig), width="stretch")
    st.caption("Each dot is one place, and the box shows the middle half. Asia and Africa have the "
               "largest typical countries; Oceania and the Americas include many small islands.")


def top_ten_chart(df):
    st.subheader("3. Top 10")
    label = st.selectbox("Rank by", list(TOP_METRICS))
    column = TOP_METRICS[label]
    data = df[df["region"] != "Antarctic"] if column == "region_population_share" else df
    top = data.nlargest(10, column).sort_values(column)
    fig = px.bar(top, x=column, y="name", orientation="h", hover_name="name",
                 hover_data={"name": False, "region": True, column: ":,.2f"},
                 color_discrete_sequence=[BLUE], labels={column: label, "name": "", "region": "Region"},
                 text=top[column].map(short_number))
    fig.update_traces(textposition="outside", textfont_color=TEXT, cliponaxis=False)
    st.plotly_chart(style(fig), width="stretch")
    if column == "region_population_share":
        st.caption("The Antarctic region is left out here: it has only about 1,700 people in total.")


def yes_no_chart(df):
    st.subheader("4. Median population: yes or no")
    rows = []
    for label, column in YES_NO_FEATURES.items():
        for value, name in [(True, "Yes"), (False, "No")]:
            group = df[df[column] == value]
            rows.append({"feature": label, "answer": name, "median": group["population"].median(),
                         "count": len(group)})
    data = pd.DataFrame(rows).dropna()
    fig = px.bar(data, x="feature", y="median", color="answer", barmode="group", log_y=True,
                 color_discrete_map={"Yes": BLUE, "No": ORANGE}, hover_data={"count": True},
                 text=data["median"].map(short_number),
                 labels={"median": "Median population (log scale)", "feature": "", "answer": "",
                         "count": "Countries"})
    fig.update_traces(textposition="outside", textfont_color=TEXT, cliponaxis=False)
    fig.update_layout(legend=dict(orientation="h", y=1.08), bargap=0.3, bargroupgap=0.08)
    st.plotly_chart(style(fig), width="stretch")
    st.caption("A land border makes a big difference: most places without one are small islands. "
               "Being multilingual makes almost none.")


def charts_tab(df):
    if df.empty:
        st.info("No countries match the filters. Widen them in the sidebar.")
        return
    left, right = st.columns(2)
    with left:
        area_population_chart(df)
    with right:
        region_box_chart(df)
    left, right = st.columns(2)
    with left:
        top_ten_chart(df)
    with right:
        yes_no_chart(df)


def model_scores(all_rows):
    test = all_rows[all_rows["split"] == "test"]
    actual = np.log10(test["population"])
    predicted = np.log10(test["predicted_population"])
    r2 = 1 - ((actual - predicted) ** 2).sum() / ((actual - actual.mean()) ** 2).sum()
    mae = (actual - predicted).abs().mean()
    within_2x = test["error_ratio"].between(0.5, 2).mean() * 100
    return r2, mae, within_2x, len(test)


def actual_predicted_chart(df, picked):
    data = df[df["predicted_population"].notna()].copy()
    data["split"] = data["split"].map({"train": "Train", "test": "Test"})
    fig = px.scatter(data, x="population", y="predicted_population", log_x=True, log_y=True, color="split",
                     color_discrete_map={"Train": BLUE, "Test": ORANGE}, category_orders={"split": ["Train", "Test"]},
                     hover_name="name", hover_data={"population": ":,", "predicted_population": ":,.0f",
                                                    "split": True},
                     labels={"population": "Real population (log scale)",
                             "predicted_population": "Predicted population (log scale)", "split": ""})
    fig.update_traces(marker=dict(size=9, line=dict(width=1, color="white")))
    low, high = 10, 2e9
    fig.add_trace(go.Scatter(x=[low, high], y=[low, high], mode="lines", name="Perfect prediction",
                             line=dict(color=MUTED, dash="dash", width=2), hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=[low, high], y=[low * 2, high * 2], mode="lines", name="2× off",
                             line=dict(color=GRAY, dash="dot", width=2), hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=[low, high], y=[low / 2, high / 2], mode="lines", showlegend=False,
                             line=dict(color=GRAY, dash="dot", width=2), hoverinfo="skip"))
    row = data[data["name"] == picked]
    if not row.empty:
        fig.add_trace(go.Scatter(x=row["population"], y=row["predicted_population"], mode="markers+text",
                                 text=row["name"], textposition="top center", name=picked,
                                 marker=dict(size=16, color="rgba(0,0,0,0)", line=dict(width=3, color=TEXT)),
                                 textfont=dict(color=TEXT), hoverinfo="skip", showlegend=False))
    fig.update_layout(legend=dict(orientation="h", y=1.08))
    return style(fig, 480)


def coefficient_chart(model):
    data = pd.DataFrame({"input": model.feature_names_in_, "coefficient": model.coef_})
    data["direction"] = np.where(data["coefficient"] >= 0, "More people", "Fewer people")
    data["times"] = (10 ** data["coefficient"]).map(lambda t: f"×{t:.2f}")
    data = data.sort_values("coefficient")
    fig = px.bar(data, x="coefficient", y="input", orientation="h", color="direction",
                 color_discrete_map={"More people": BLUE, "Fewer people": RED},
                 hover_data={"times": True, "direction": False},
                 labels={"coefficient": "Coefficient (change in log10 population)", "input": "",
                         "times": "Population multiplied by", "direction": ""},
                 text=data["coefficient"].map(lambda c: f"{c:+.3f}"))
    fig.update_traces(textposition="outside", textfont_color=TEXT, cliponaxis=False)
    fig.update_layout(legend=dict(orientation="h", y=1.1))
    fig.update_xaxes(range=[data["coefficient"].min() - 0.8, data["coefficient"].max() + 0.6])
    return style(fig, 420)


def pick_country(df, model):
    st.subheader("Pick a country")
    names = sorted(df["name"])
    picked = st.selectbox("Country", names, index=names.index("Jordan") if "Jordan" in names else 0)
    row = df[df["name"] == picked].iloc[0]
    if pd.isna(row["predicted_population"]):
        st.info(f"{picked} is uninhabited (population 0), so it was left out of the model.")
        return picked
    c1, c2, c3 = st.columns(3)
    c1.metric("Real population", f"{row['population']:,.0f}")
    c2.metric("Predicted population", f"{row['predicted_population']:,.0f}")
    ratio = row["error_ratio"]
    c3.metric("Predicted ÷ real", f"{ratio:.2f}×")
    seen = "was in the **test** set: the model never saw it" if row["split"] == "test" else \
        "was in the **training** set: the model learned from it"
    st.caption(f"{picked} {seen}. Region: {row['region']}, area {row['area_km2']:,.0f} km², "
               f"{row['border_count']} land borders, {row['language_count']} official language(s).")
    return picked


def own_values_form(model, mae):
    st.subheader("Try your own country")
    st.caption("Describe an imaginary country and the model estimates how many people would live there.")
    with st.form("own_values"):
        c1, c2, c3 = st.columns(3)
        area = c1.number_input("Area (km²)", min_value=1.0, max_value=20_000_000.0, value=89_342.0, step=1_000.0)
        latitude = c2.number_input("Latitude (°)", min_value=-90.0, max_value=90.0, value=31.0, step=1.0)
        region = c3.selectbox("Region", REGIONS[:-1])
        c4, c5 = st.columns(2)
        borders = c4.number_input("Land borders", min_value=0, max_value=20, value=5, step=1)
        languages = c5.number_input("Official languages", min_value=0, max_value=20, value=1, step=1)
        submitted = st.form_submit_button("Estimate population")
    if submitted:
        estimate = predict_population(model, area, latitude, languages, borders, region)
        factor = 10 ** mae
        st.success(f"Estimated population: **{estimate:,.0f}** people")
        st.caption(f"The model typically misses by a factor of about {factor:.1f}, so a realistic range is "
                   f"{short_number(estimate / factor)} to {short_number(estimate * factor)}.")


def model_tab(df, all_rows, model):
    r2, mae, within_2x, n_test = model_scores(all_rows)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("R² on test set", f"{r2:.2f}", help="Share of the differences in log population the model explains")
    c2.metric("Typical miss", f"×{10 ** mae:.1f}", help="10 to the power of the mean absolute error (log10)")
    c3.metric("Within 2× of real", f"{within_2x:.0f}%")
    c4.metric("Test countries", n_test, help="20% of the data, never seen during training")
    st.caption("Linear regression on log10(population) with log area, distance from the equator, "
               "multilingual, number of land borders and region. Scores use the test set only.")

    picked = pick_country(all_rows, model)
    st.subheader("Real vs predicted population")
    if df["predicted_population"].notna().any():
        st.plotly_chart(actual_predicted_chart(df, picked), width="stretch")
        st.caption("Points on the dashed line are perfect predictions; between the dotted lines the model "
                   "is within a factor of 2. The chosen country is circled when it passes the filters.")
    else:
        st.info("No countries match the filters.")

    left, right = st.columns(2)
    with left:
        st.subheader("What the model learned")
        st.plotly_chart(coefficient_chart(model), width="stretch")
        st.caption("A coefficient of 0.3 means about 2× more people. For region, only the differences "
                   "between regions mean something.")
    with right:
        own_values_form(model, mae)


def data_tab(df, metadata):
    st.subheader("Data sources")
    st.markdown(
        f"- **REST Countries API v5**: {metadata['country_count']} countries and territories, "
        f"read on {metadata['extracted_at_utc'][:10]}.\n"
        "- Pipeline: extract → flatten → profile → clean → features → model → this dashboard.\n"
        "- The 2 uninhabited islands (Bouvet Island, Heard Island) are not in the model, because "
        "log10(0) does not exist."
    )
    st.subheader("Engineered features")
    st.table(pd.DataFrame({
        "Feature": ["log_area", "distance_from_equator", "is_multilingual", "has_land_border",
                    "population_size", "region_population_share"],
        "Meaning": ["log10 of the area in km²", "Absolute latitude: 0 = equator, 90 = pole",
                    "More than one official language", "At least one land neighbour",
                    "Small (<1M), Medium (1–10M), Large (10–100M), Very Large (>100M)",
                    "Percent of its region's population"],
    }))
    st.subheader("Data ethics")
    st.write(ETHICS)


if __name__ == "__main__":
    st.set_page_config(page_title="Countries of the World", page_icon="🌍", layout="wide")
    df, metadata = load_data()
    model = load_model()

    st.title("Countries of the World")
    st.caption("Explore 254 countries and territories from the REST Countries API, and see how well "
               "geography predicts population.")
    shown = sidebar_filters(df)

    overview, charts, model_view, data = st.tabs(["Overview", "Charts", "Model", "Data & ethics"])
    with overview:
        overview_tab(shown)
    with charts:
        charts_tab(shown)
    with model_view:
        model_tab(shown, df, model)
    with data:
        data_tab(df, metadata)
