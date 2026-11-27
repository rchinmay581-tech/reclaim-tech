
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import core_engine as engine


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="ReClaim Tech | E-Waste Valuation",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# LIGHT THEME AND TEXT VISIBILITY
# ============================================================

st.markdown("""
<style>

@import url(
'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
);

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(
        135deg,
        #f8fafc 0%,
        #eef5f3 55%,
        #f8fafc 100%
    );
    color: #172b3a !important;
}

.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

header[data-testid="stHeader"] {
    background: rgba(248, 250, 252, 0.95);
}

/* Main text */

.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stMarkdown p,
.stMarkdown li,
.stCaption,
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] * {
    color: #172b3a !important;
}

.stApp h1,
.stApp h2,
.stApp h3 {
    font-weight: 800;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background: #e7f0f2;
    border-right: 1px solid #cbdde2;
}

[data-testid="stSidebar"] * {
    color: #172b3a !important;
}

/* Input fields */

.stSelectbox [data-baseweb="select"] > div,
.stMultiSelect [data-baseweb="select"] > div,
.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background: #ffffff !important;
    color: #172b3a !important;
    border-color: #b8cbd2 !important;
}

.stSelectbox [data-baseweb="select"] *,
.stMultiSelect [data-baseweb="select"] * {
    color: #172b3a !important;
}

/* Metrics */

[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid #d7e3e7;
    border-radius: 14px;
    padding: 16px;
    box-shadow: 0 3px 12px rgba(23, 43, 58, 0.05);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] * {
    color: #526575 !important;
}

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] * {
    color: #087f5b !important;
}

/* Containers */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff;
    border-radius: 14px;
}

/* Hero banner */

.hero {
    background: linear-gradient(
        110deg,
        #e5f6ef,
        #edf6ff,
        #fff8e8
    );
    border: 1px solid #b8ddce;
    border-radius: 22px;
    padding: 30px;
    margin-bottom: 24px;
    box-shadow: 0 6px 20px rgba(23, 43, 58, 0.06);
}

.hero-title {
    font-size: clamp(30px, 4vw, 44px);
    font-weight: 800;
    color: #075b46 !important;
}

.hero-subtitle {
    color: #315b50 !important;
    font-size: 16px;
}

/* Buttons */

.stButton button,
.stDownloadButton button,
.stLinkButton a {
    background: linear-gradient(
        90deg,
        #087f5b,
        #0aa879
    ) !important;
    color: #ffffff !important;
    border: 0 !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    min-height: 44px;
}

.stButton button *,
.stDownloadButton button *,
.stLinkButton a * {
    color: #ffffff !important;
}

.stButton button:hover,
.stDownloadButton button:hover,
.stLinkButton a:hover {
    background: #066b4d !important;
}

/* Alerts */

[data-testid="stAlert"] {
    background: #ffffff;
    border: 1px solid #d7e3e7;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: #172b3a !important;
}

/* Expanders */

div[data-testid="stExpander"] {
    background: #ffffff;
    border: 1px solid #d7e3e7;
    border-radius: 12px;
}

div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary * {
    color: #172b3a !important;
}

/* Tables */

[data-testid="stDataFrame"] {
    color: #172b3a;
}

/* Links */

a {
    color: #075985 !important;
}

</style>

<div class="hero">
    <div class="hero-title">♻️ ReClaim Tech</div>
    <div class="hero-subtitle">
        Smart E-Device Resale • Repair • Recycle • Urban Mining
    </div>
    <p>
        Electronic waste valuation and circular technology analysis
    </p>
</div>
""", unsafe_allow_html=True)


# ============================================================
# LOAD DEVICE CATALOGUE
# ============================================================

@st.cache_data(show_spinner=False)
def load_catalogue(csv_path: str, modified_time: float):
    return engine.load_catalog_from_csv(csv_path)


catalogue_path = (
    Path(__file__).resolve().parent / "devices_catalog.csv"
)

if catalogue_path.exists():

    try:

        catalog, flat_catalog, catalog_count = load_catalogue(
            str(catalogue_path),
            catalogue_path.stat().st_mtime
        )

        catalogue_status = (
            f"Loaded {catalog_count:,} device models from CSV."
        )

    except Exception as exc:

        st.error(
            f"Could not load devices_catalog.csv: {exc}"
        )

        catalog, flat_catalog, catalog_count = (
            engine.get_initial_catalog()
        )

        catalogue_status = (
            "Using the built-in demonstration catalogue."
        )

else:

    catalog, flat_catalog, catalog_count = (
        engine.get_initial_catalog()
    )

    catalogue_status = (
        "CSV catalogue not found; using demonstration catalogue."
    )


# ============================================================
# DEVICE SELECTION
# ============================================================

st.sidebar.header("⚙️ Device Selection")

st.sidebar.caption(catalogue_status)

categories = sorted(catalog)

category = st.sidebar.selectbox(
    "Device category",
    categories
)

brands = sorted(catalog[category])

brand = st.sidebar.selectbox(
    "Brand",
    brands
)

series_options = sorted(catalog[category][brand])

series = st.sidebar.selectbox(
    "Series",
    series_options
)

models = sorted(catalog[category][brand][series])

model_name = st.sidebar.selectbox(
    "Device model",
    models
)

device = catalog[category][brand][series][model_name]

st.sidebar.divider()

st.sidebar.markdown("### Device details")

st.sidebar.write(
    f"**Weight:** {device['unit_weight_g']:,.1f} g"
)

st.sidebar.write(
    f"**Catalogue size:** {catalog_count:,} models"
)


# ============================================================
# DEVICE CONDITION
# ============================================================

st.header("1. Device Assessment")

condition_factors = {
    "Like New": 1.00,
    "Good": 0.85,
    "Fair": 0.65,
    "Poor": 0.40,
    "Non-Functional": 0.18,
}

left, right = st.columns(2)

with left:

    condition = st.selectbox(
        "Device condition",
        list(condition_factors),
        index=1
    )

with right:

    quantity = st.number_input(
        "Number of devices",
        min_value=1,
        max_value=1000,
        value=1,
        step=1
    )


# ============================================================
# HARDWARE DAMAGE SELECTION
# ============================================================

defect_options = list(engine.HARDWARE_DAMAGES)

defects = st.multiselect(
    "Hardware defects (select all that apply)",
    defect_options,
    default=[],
    help="Leave blank if the device has no known hardware defect."
)


# ============================================================
# SAFETY ALERTS
# ============================================================

for alert in engine.get_safety_alerts(
    device.get("yields_g_per_kg", {})
):
    st.warning(alert)


if defects:

    damage_notes = engine.apply_damage_adjustments(
        device,
        defects,
        85.0
    )[3]

    for note in damage_notes:
        st.info(note)


# ============================================================
# RECOVERY SETTINGS
# ============================================================

st.header("2. Run Valuation")

st.caption(
    "Results are model-based estimates for demonstration and education. "
    "They are not verified marketplace quotations or guaranteed recycler payouts."
)

with st.expander("Advanced Recovery Assumptions"):

    col_a, col_b, col_c = st.columns(3)

    with col_a:

        recovery_efficiency = st.slider(
            "Recovery efficiency (%)",
            min_value=40,
            max_value=100,
            value=85
        )

    with col_b:

        processing_cost = st.number_input(
            "Processing cost (₹ per kg)",
            min_value=0.0,
            value=250.0,
            step=50.0
        )

    with col_c:

        epr_rate = st.number_input(
            "Illustrative EPR credit (₹ per kg)",
            min_value=0.0,
            value=0.0,
            step=10.0
        )


# ============================================================
# NEW: LIVE ELEMENT PRICE SYNCHRONIZATION
# ============================================================

st.markdown("### 🌍 Live Element Market Prices")

st.caption(
    "Synchronize available commodity prices from online market feeds. "
    "Prices are estimates converted to Indian Rupees per gram."
)

sync_column, status_column = st.columns([1, 2])

with sync_column:

    sync_prices = st.button(
        "🔄 SYNC LIVE ELEMENT PRICES",
        use_container_width=True
    )


if sync_prices:

    with st.spinner(
        "Connecting to live commodity market feeds..."
    ):

        try:

            previous_prices = st.session_state.get(
                "reclaimtech_market_prices",
                engine.FALLBACK_MARKET_PRICES_INR
            )

            (
                synced_prices,
                sync_is_live,
                sync_message
            ) = engine.fetch_live_commodity_prices(
                current_rates=previous_prices
            )

            st.session_state["reclaimtech_market_prices"] = (
                synced_prices
            )

            st.session_state["reclaimtech_market_is_live"] = (
                sync_is_live
            )

            st.session_state["reclaimtech_market_message"] = (
                sync_message
            )

            if sync_is_live:

                st.success(
                    "Live element prices synchronized successfully!"
                )

            else:

                st.warning(
                    "Live feed was not fully available. "
                    "Existing or fallback prices have been preserved."
                )

        except Exception as exc:

            st.error(
                f"Price synchronization failed: {exc}"
            )


with status_column:

    if "reclaimtech_market_prices" in st.session_state:

        st.info(
            st.session_state.get(
                "reclaimtech_market_message",
                "Element prices are available."
            )
        )

    else:

        st.info(
            "Click SYNC LIVE ELEMENT PRICES to refresh commodity rates."
        )


# ============================================================
# NEW: DISPLAY CURRENT ELEMENT PRICE RATES
# ============================================================

if "reclaimtech_market_prices" in st.session_state:

    with st.expander("View Current Element Market Rates"):

        current_price_data = pd.DataFrame({

            "Element": list(
                st.session_state["reclaimtech_market_prices"].keys()
            ),

            "Current Price (₹/g)": list(
                st.session_state["reclaimtech_market_prices"].values()
            )

        })

        st.dataframe(
            current_price_data,
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# ANALYSE BUTTON
# ============================================================

analyse = st.button(
    "♻️ ANALYSE MY DEVICE",
    use_container_width=True
)


# ============================================================
# PERFORM DEVICE ANALYSIS
# ============================================================

if analyse:

    try:

        (
            adjusted_device,
            damage_resale_multiplier,
            adjusted_efficiency,
            damage_notes
        ) = engine.apply_damage_adjustments(
            device,
            defects,
            recovery_efficiency
        )

        with st.spinner(
            "Calculating recovery and resale estimates..."
        ):

            # --------------------------------------------
            # USE SYNCHRONIZED OR FETCH CURRENT PRICES
            # --------------------------------------------

            if "reclaimtech_market_prices" in st.session_state:

                market_prices = st.session_state[
                    "reclaimtech_market_prices"
                ]

                is_live = st.session_state.get(
                    "reclaimtech_market_is_live",
                    False
                )

                market_message = st.session_state.get(
                    "reclaimtech_market_message",
                    "Using synchronized or stored element prices."
                )

            else:

                (
                    market_prices,
                    is_live,
                    market_message
                ) = engine.fetch_live_commodity_prices()

                st.session_state["reclaimtech_market_prices"] = (
                    market_prices
                )

                st.session_state["reclaimtech_market_is_live"] = (
                    is_live
                )

                st.session_state["reclaimtech_market_message"] = (
                    market_message
                )


            # --------------------------------------------
            # METAL RECOVERY CALCULATION
            # --------------------------------------------

            metal_table, recovery_summary = (
                engine.calculate_recovery(
                    model_info=adjusted_device,
                    mode="units",
                    batch_kg=0,
                    unit_count=int(quantity),
                    efficiency=adjusted_efficiency,
                    proc_cost_kg=processing_cost,
                    epr_rate_kg=epr_rate,
                    active_prices=market_prices
                )
            )


            # --------------------------------------------
            # DEVICE RESALE CALCULATION
            # --------------------------------------------

            effective_condition = (
                condition_factors[condition]
                * damage_resale_multiplier
            )

            resale_table = engine.evaluate_resell_platforms(
                device_type=category,
                scrap_net_profit=recovery_summary["net_profit"],
                est_units=int(quantity),
                effective_condition=effective_condition,
                brand=brand,
                model_name=model_name
            )

            if resale_table.empty:

                raise ValueError(
                    "No resale platforms matched the selected filters."
                )


            # --------------------------------------------
            # BEST RESALE OFFER
            # --------------------------------------------

            best_offer = float(
                resale_table.iloc[0]["Total Batch Resale (₹)"]
            )


            # --------------------------------------------
            # RESTORED DEVICE RESALE
            # --------------------------------------------

            restored_table = engine.evaluate_resell_platforms(
                device_type=category,
                scrap_net_profit=recovery_summary["net_profit"],
                est_units=int(quantity),
                effective_condition=condition_factors["Like New"],
                brand=brand,
                model_name=model_name
            )

            restored_offer = float(
                restored_table.iloc[0]["Total Batch Resale (₹)"]
            )


            # --------------------------------------------
            # REPAIR / RESELL / RECYCLE COMPARISON
            # --------------------------------------------

            (
                pathway_table,
                best_pathway,
                repair_cost
            ) = engine.simulate_repair_resell_recycle(
                selected_damages=defects,
                est_units=int(quantity),
                scrap_net_profit=recovery_summary["net_profit"],
                as_is_resale_total=best_offer,
                restored_resale_total=restored_offer
            )


            # --------------------------------------------
            # SAVE RESULTS
            # --------------------------------------------

            st.session_state["reclaimtech_result"] = {

                "metal_table": metal_table,

                "recovery": recovery_summary,

                "resale_table": resale_table,

                "best_offer": best_offer,

                "pathways": pathway_table,

                "best_pathway": best_pathway,

                "repair_cost": repair_cost,

                "market_message": market_message,

                "is_live": is_live,

                "market_prices": market_prices,

                "device_label": f"{brand} {model_name}",

                "condition": condition,

                "quantity": int(quantity)
            }

    except Exception as exc:

        st.error(
            f"Analysis could not be completed: {exc}"
        )


# ============================================================
# DISPLAY RESULTS
# ============================================================

result = st.session_state.get(
    "reclaimtech_result"
)


if result:

    st.divider()

    st.header("3. Valuation Results")

    st.info(
        f"Device: {result['device_label']}  |  "
        f"Condition: {result['condition']}  |  "
        f"Quantity: {result['quantity']}"
    )

    recovery = result["recovery"]


    # ========================================================
    # MAIN VALUATION METRICS
    # ========================================================

    metric_row_1 = st.columns(2)

    metric_row_1[0].metric(
        label="Estimated Best Resale",
        value=f"₹{result['best_offer']:,.2f}"
    )

    metric_row_1[1].metric(
        label="Metal Recovery Value",
        value=f"₹{recovery['total_gross']:,.2f}"
    )


    metric_row_2 = st.columns(2)

    metric_row_2[0].metric(
        label="Net Recycling Estimate",
        value=f"₹{recovery['net_profit']:,.2f}"
    )

    metric_row_2[1].metric(
        label="Estimated CO₂ Saved",
        value=f"{recovery['co2_saved_kg']:,.2f} kg"
    )


    # ========================================================
    # COMMODITY MARKET STATUS
    # ========================================================

    st.caption(
        result["market_message"]
    )

    if not result["is_live"]:

        st.warning(
            "Fallback/stored commodity rates were used "
            "where live feeds were unavailable."
        )


    # ========================================================
    # METAL RECOVERY BREAKDOWN
    # ========================================================

    st.subheader(
        "Metal Recovery Breakdown"
    )

    st.dataframe(
        result["metal_table"],
        use_container_width=True,
        hide_index=True
    )


    # ========================================================
    # NEW: ELEMENT RECOVERY BAR GRAPH AND PIE CHART
    # ========================================================

    st.divider()

    st.subheader(
        "📊 Element Recovery Value Analysis"
    )

    st.caption(
        "These charts show the estimated recovery value of each "
        "element based on recovered quantity and its current "
        "available market rate."
    )

    element_data = result["metal_table"].copy()

    element_data["Est. Value (₹)"] = pd.to_numeric(
        element_data["Est. Value (₹)"],
        errors="coerce"
    ).fillna(0)

    element_data = element_data[
        element_data["Est. Value (₹)"] > 0
    ].copy()

    if not element_data.empty:

        element_data = element_data.sort_values(
            "Est. Value (₹)",
            ascending=False
        )

        element_col_1, element_col_2 = st.columns(2)


        # --------------------------------------------
        # ELEMENT BAR GRAPH
        # --------------------------------------------

        with element_col_1:

            st.markdown("### Element-wise Bar Graph")

            element_bar = go.Figure()

            element_bar.add_trace(
                go.Bar(

                    x=element_data["Element"],

                    y=element_data["Est. Value (₹)"],

                    text=[
                        f"₹{value:,.2f}"
                        for value in element_data["Est. Value (₹)"]
                    ],

                    textposition="outside",

                    marker=dict(
                        color="#16a34a"
                    ),

                    hovertemplate=(
                        "Element: %{x}<br>"
                        "Estimated Value: ₹%{y:,.2f}"
                        "<extra></extra>"
                    )
                )
            )

            element_bar.update_layout(

                height=430,

                xaxis_title="Recovered Element",

                yaxis_title="Estimated Value (₹)",

                xaxis_tickangle=-45,

                margin=dict(
                    l=20,
                    r=20,
                    t=30,
                    b=100
                ),

                plot_bgcolor="white",

                paper_bgcolor="white"
            )

            st.plotly_chart(
                element_bar,
                use_container_width=True,
                config={
                    "displayModeBar": False
                },
                key="element_recovery_bar"
            )


        # --------------------------------------------
        # ELEMENT PIE CHART
        # --------------------------------------------

        with element_col_2:

            st.markdown("### Element-wise Pie Chart")

            element_pie = go.Figure()

            element_pie.add_trace(
                go.Pie(

                    labels=element_data["Element"],

                    values=element_data["Est. Value (₹)"],

                    hole=0.35,

                    textinfo="label+percent",

                    hovertemplate=(
                        "Element: %{label}<br>"
                        "Estimated Value: ₹%{value:,.2f}<br>"
                        "Share: %{percent}"
                        "<extra></extra>"
                    )
                )
            )

            element_pie.update_layout(

                height=430,

                margin=dict(
                    l=10,
                    r=10,
                    t=30,
                    b=20
                ),

                paper_bgcolor="white"
            )

            st.plotly_chart(
                element_pie,
                use_container_width=True,
                config={
                    "displayModeBar": False
                },
                key="element_recovery_pie"
            )

    else:

        st.info(
            "No positive element recovery values are available "
            "for the selected device."
        )


    # ========================================================
    # MARKETPLACE COMPARISON
    # ========================================================

    st.subheader(
        "Resale Marketplace Comparison"
    )

    st.caption(
        "The 25 marketplace prices and mini-graphs are "
        "model-generated illustrative estimates, not live "
        "offers or historical price feeds."
    )

    resale = result["resale_table"].copy()

    resale = resale.sort_values(
        "Total Batch Resale (₹)",
        ascending=False
    ).reset_index(drop=True)


    if resale.empty:

        st.warning(
            "No marketplace estimates are available for this device."
        )

    else:

        best_row = resale.iloc[0]

        average_price = float(
            resale["Est. Unit Payout (₹)"].mean()
        )

        platform_count = len(resale)


        # ====================================================
        # MARKETPLACE SUMMARY
        # ====================================================

        st.markdown("### Marketplace Summary")

        summary_columns = st.columns(3)

        summary_columns[0].metric(
            label="Best Marketplace",
            value=str(best_row["Reselling Website"])
        )

        summary_columns[1].metric(
            label="Average Selling Estimate",
            value=f"₹{average_price:,.2f}"
        )

        summary_columns[2].metric(
            label="Platforms Compared",
            value=str(platform_count)
        )


        # ====================================================
        # NEW: MARKETPLACE BAR GRAPH AND PIE CHART
        # ====================================================

        st.divider()

        st.subheader(
            "📈 25 Website Price Comparison Charts"
        )

        st.caption(
            "The bar graph compares estimated payout per device. "
            "The pie chart shows each website's share of the combined "
            "estimated payouts. These are model estimates, not actual "
            "market share or confirmed offers."
        )

        website_data = resale.copy()

        website_data["Est. Unit Payout (₹)"] = pd.to_numeric(
            website_data["Est. Unit Payout (₹)"],
            errors="coerce"
        ).fillna(0)

        website_data = website_data[
            website_data["Est. Unit Payout (₹)"] > 0
        ].copy()

        website_chart_1, website_chart_2 = st.columns(2)


        # --------------------------------------------
        # 25 WEBSITE BAR GRAPH
        # --------------------------------------------

        with website_chart_1:

            st.markdown("### Website-wise Bar Graph")

            website_colors = (
                website_data["Color"].tolist()
                if "Color" in website_data.columns
                else ["#16a34a"] * len(website_data)
            )

            website_bar = go.Figure()

            website_bar.add_trace(
                go.Bar(

                    x=website_data["Reselling Website"],

                    y=website_data["Est. Unit Payout (₹)"],

                    marker=dict(
                        color=website_colors
                    ),

                    text=[
                        f"₹{value:,.0f}"
                        for value in website_data["Est. Unit Payout (₹)"]
                    ],

                    textposition="outside",

                    hovertemplate=(
                        "Website: %{x}<br>"
                        "Estimated Payout: ₹%{y:,.2f}"
                        "<extra></extra>"
                    )
                )
            )

            website_bar.update_layout(

                height=500,

                xaxis_title="Reselling Website",

                yaxis_title="Estimated Unit Payout (₹)",

                xaxis_tickangle=-65,

                margin=dict(
                    l=20,
                    r=20,
                    t=30,
                    b=150
                ),

                plot_bgcolor="white",

                paper_bgcolor="white"
            )

            st.plotly_chart(
                website_bar,
                use_container_width=True,
                config={
                    "displayModeBar": False
                },
                key="website_price_bar"
            )


        # --------------------------------------------
        # 25 WEBSITE PIE CHART
        # --------------------------------------------

        with website_chart_2:

            st.markdown("### Website-wise Pie Chart")

            website_pie = go.Figure()

            website_pie.add_trace(
                go.Pie(

                    labels=website_data["Reselling Website"],

                    values=website_data["Est. Unit Payout (₹)"],

                    hole=0.35,

                    textinfo="percent",

                    hovertemplate=(
                        "Website: %{label}<br>"
                        "Estimated Payout: ₹%{value:,.2f}<br>"
                        "Share: %{percent}"
                        "<extra></extra>"
                    )
                )
            )

            website_pie.update_layout(

                height=500,

                margin=dict(
                    l=10,
                    r=10,
                    t=30,
                    b=20
                ),

                paper_bgcolor="white",

                legend=dict(
                    orientation="h",
                    yanchor="top",
                    y=-0.08,
                    xanchor="center",
                    x=0.5
                )
            )

            st.plotly_chart(
                website_pie,
                use_container_width=True,
                config={
                    "displayModeBar": False
                },
                key="website_price_pie"
            )


        # ====================================================
        # MARKETPLACE DISPLAY INFORMATION
        # ====================================================

        st.markdown("### All Selling Platforms")

        st.caption(
            "Green = price at or above the marketplace average. "
            "Red = price below the marketplace average. "
            "Each mini-graph shows a simulated price pattern."
        )


        # ====================================================
        # TWO MARKETPLACE CARDS PER ROW
        # ====================================================

        for row_start in range(
            0,
            platform_count,
            2
        ):

            card_columns = st.columns(2)

            current_rows = resale.iloc[
                row_start:row_start + 2
            ]

            for card_column, (row_index, platform_row) in zip(
                card_columns,
                current_rows.iterrows()
            ):

                website = str(
                    platform_row["Reselling Website"]
                )

                region = str(
                    platform_row["Region"]
                )

                unit_price = float(
                    platform_row["Est. Unit Payout (₹)"]
                )

                batch_price = float(
                    platform_row["Total Batch Resale (₹)"]
                )

                website_link = str(
                    platform_row["Website Link"]
                )

                history = platform_row.get(
                    "History",
                    []
                )


                # --------------------------------------------
                # PRICE COMPARISON
                # --------------------------------------------

                is_above_average = (
                    unit_price >= average_price
                )

                if is_above_average:

                    price_color = "#16a34a"

                    price_label = "ABOVE AVERAGE"

                    delta_color = "normal"

                    graph_fill = "rgba(34,197,94,0.12)"

                else:

                    price_color = "#dc2626"

                    price_label = "BELOW AVERAGE"

                    delta_color = "inverse"

                    graph_fill = "rgba(239,68,68,0.12)"


                # --------------------------------------------
                # MARKETPLACE CARD
                # --------------------------------------------

                with card_column:

                    with st.container(border=True):

                        st.subheader(
                            website
                        )

                        st.metric(
                            label="Estimated Selling Price",
                            value=f"₹{unit_price:,.2f}",
                            delta=price_label,
                            delta_color=delta_color
                        )

                        # ------------------------------------
                        # HIGH PAY / LOW PAY INDICATOR
                        # ------------------------------------

                        if is_above_average:

                            st.markdown(
                                """
                                <div style="
                                    color: #16a34a;
                                    font-size: 13px;
                                    font-weight: 800;
                                    margin-top: -12px;
                                    margin-bottom: 12px;
                                ">
                                    🟢 ↗ HIGH PAY
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                        else:

                            st.markdown(
                                """
                                <div style="
                                    color: #dc2626;
                                    font-size: 13px;
                                    font-weight: 800;
                                    margin-top: -12px;
                                    margin-bottom: 12px;
                                ">
                                    🔴 ↘ LOW PAY
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                        st.caption(
                            f"{region} | Per device | "
                            f"Batch total ₹{batch_price:,.2f}"
                        )

                        if website_link.startswith(
                            ("https://", "http://")
                        ):

                            st.link_button(
                                f"Visit {website}",
                                website_link,
                                use_container_width=True
                            )

                        else:

                            st.caption(
                                "Website link unavailable."
                            )


                        # ------------------------------------
                        # INDIVIDUAL PRICE GRAPH
                        # ------------------------------------

                        try:

                            values = [
                                float(value)
                                for value in history
                            ]

                        except (TypeError, ValueError):

                            values = []


                        if len(values) >= 2:

                            spark = go.Figure()

                            spark.add_trace(
                                go.Scatter(

                                    x=list(
                                        range(
                                            1,
                                            len(values) + 1
                                        )
                                    ),

                                    y=values,

                                    mode="lines",

                                    line=dict(
                                        color=price_color,
                                        width=2.5
                                    ),

                                    fill="tozeroy",

                                    fillcolor=graph_fill,

                                    hovertemplate=(
                                        "Modelled point %{x}<br>"
                                        "Estimated value ₹%{y:,.2f}"
                                        "<extra></extra>"
                                    )
                                )
                            )

                            spark.update_layout(

                                height=125,

                                margin=dict(
                                    l=5,
                                    r=5,
                                    t=5,
                                    b=5
                                ),

                                paper_bgcolor="rgba(0,0,0,0)",

                                plot_bgcolor="rgba(0,0,0,0)",

                                showlegend=False,

                                xaxis=dict(
                                    visible=False,
                                    fixedrange=True
                                ),

                                yaxis=dict(
                                    visible=False,
                                    fixedrange=True
                                ),

                                hovermode="x"
                            )

                            st.plotly_chart(

                                spark,

                                use_container_width=True,

                                config={
                                    "displayModeBar": False
                                },

                                key=f"market_spark_{row_index}"
                            )

                        else:

                            st.caption(
                                "Mini-graph unavailable for this platform."
                            )


    # ========================================================
    # REPAIR VS RESELL VS RECYCLE
    # ========================================================

    st.divider()

    st.subheader(
        "Repair vs Resell vs Recycle"
    )

    st.dataframe(
        result["pathways"],
        use_container_width=True,
        hide_index=True
    )

    st.success(
        f"Modelled highest-return pathway: "
        f"{result['best_pathway']}"
    )


    # ========================================================
    # DOWNLOAD METAL RECOVERY REPORT
    # ========================================================

    csv_data = (
        result["metal_table"]
        .to_csv(index=False)
        .encode("utf-8")
    )

    st.download_button(

        label="Download Metal Recovery Report (CSV)",

        data=csv_data,

        file_name="reclaimtech_recovery_report.csv",

        mime="text/csv",

        use_container_width=True
    )


    # ========================================================
    # DOWNLOAD MARKETPLACE COMPARISON
    # ========================================================

    marketplace_csv = (
        result["resale_table"]
        .drop(
            columns=["Color", "History"],
            errors="ignore"
        )
        .to_csv(index=False)
        .encode("utf-8")
    )

    st.download_button(

        label="Download 25-Platform Comparison (CSV)",

        data=marketplace_csv,

        file_name="reclaimtech_25_marketplaces.csv",

        mime="text/csv",

        use_container_width=True
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "ReClaim Tech is an educational valuation prototype. "
    "Metal yields, prices, resale multipliers, repair costs "
    "and environmental impacts are estimates. "
    "Confirm recycler authorization and obtain actual "
    "quotations before acting."
)
