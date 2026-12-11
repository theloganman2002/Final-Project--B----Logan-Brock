import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Summit & Stream Dashboard", layout="wide")
st.title("Summit & Stream Outfitters - Sales Dashboard")
st.caption("Use the filters on the left. Every chart, KPI and the table update together.")

# ------------------------------------------------------------------ 1. DATA
# This code block is for caching the data load, 
# grabbing the Excel file from the data folder, 
# and reading all four sheets into separate DataFrames.
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "DataViz_Midterm_Synthetic_Dataset.xlsx"

@st.cache_data                      # read the Excel file ONCE, not on every click
def load_data():
    sheets = pd.read_excel(
        DATA_FILE,
        sheet_name=["Transactions", "Customers", "State_Data", "Events"],
        dtype={"FIPS": str},        # keep the leading zero in state codes
    )
    return (sheets["Transactions"], sheets["Customers"],
            sheets["State_Data"], sheets["Events"])

tx, customers, states, events = load_data()

# ------------------------------------------------------------------ 2. SLICERS (sidebar)
# This code block creates four multi-select slicers 
# in the sidebar for Year, Region, Category, and Channel.
st.sidebar.header("Filters")

def slicer(label, series, key):
    """Multi-select that starts with everything selected."""
    options = sorted(series.dropna().unique().tolist())
    return st.sidebar.multiselect(label, options, default=options, key=key)

years      = slicer("Year", tx["Year"], "f_year")
regions    = slicer("Region", tx["Region"], "f_region")
categories = slicer("Category", tx["Category"], "f_category")
subcategories = slicer("Subcategory", tx["Subcategory"], "f_subcategory")
channels   = slicer("Channel", tx["Channel"], "f_channel")

# Added a filter map function to return a dictionary of the current filter selections.
# (other than the customer segment filter, which is handled separately)
def filter_map():
    """Returns a dict of the current filter selections."""
    return {
        "f_year": "Year",
        "f_region": "Region",
        "f_category": "Category",
        "f_subcategory": "Subcategory",
        "f_channel": "Channel",
    }

def reset_filters():
    # Added the customer segment filter to the reset function.
    for k, column in filter_map().items():
        # explicitly setting widget state to all available options:
        st.session_state[k] = sorted(tx[column].dropna().unique().tolist())
      # reset customer segment filter:
    st.session_state["f_segment"] = sorted(customers["Segment"].dropna().unique().tolist())

# ------------------------------------------------------------------ 3. FILTER
# This code block builds a mask (filter) for the four slicers 
# and applies it to a new DataFrame.
mask = (
    tx["Year"].isin(years)
    & tx["Region"].isin(regions)
    & tx["Category"].isin(categories)
    & tx["Channel"].isin(channels)
    & tx["Subcategory"].isin(subcategories)
)
df = tx[mask]                       # every chart and the table use df

# Moved the customer segment filter to be drawn after the other filters,
seg_options = sorted(customers["Segment"].unique().tolist())
segments = st.sidebar.multiselect("Customer segment", seg_options,
                                  default=seg_options, key="f_segment")
 
cust = customers[customers["Region"].isin(regions) & customers["Segment"].isin(segments)]

# Moved the reset button to be drawn after the customer segment filter, 
# indicating that it resets all filters, including the new customer segment filter.
# Moved the reset button again, this time to be drown before the "No data" warning, 
# so that the user can reset filters even when no data is returned.
st.sidebar.button("Reset filters", on_click=reset_filters)

if df.empty:                        # handle "nothing selected" gracefully
    st.warning("No data for this combination of filters. Widen your selection.")
    st.stop()

# ------------------------------------------------------------------ 4. KPI CARDS
# This code block computes five KPIs from the DataFrame
# and displays them in a row.
revenue = df["Revenue"].sum()
profit = df["Profit"].sum()
margin = profit / revenue if revenue else 0
orders = len(df)
return_rate = (df["Returned"] == "Yes").mean()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Revenue", f"${revenue:,.0f}")
k2.metric("Profit", f"${profit:,.0f}")
k3.metric("Profit margin", f"{margin:.1%}")
k4.metric("Orders", f"{orders:,}")
k5.metric("Return rate", f"{return_rate:.1%}")

# ------------------------------------------------------------------ 5. CHARTS
# This code block is for styling the charts 
# and creating the weekly trend and stacked column charts.

# colour-blind-safe palette (Okabe-Ito)
PALETTE = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00"]

def style(fig, title):
    fig.update_layout(
        title=dict(text=title, x=0, font=dict(size=16)),
        template="simple_white", font=dict(size=13),
        margin=dict(l=10, r=10, t=60, b=10),
        legend=dict(orientation="h", y=1.12, title_text=""),
    )
    return fig

# weekly revenue is easier to read than 1,000+ noisy daily points
weekly = (df.set_index("Date")["Revenue"].resample("W").sum().reset_index())
fig_trend = px.line(weekly, x="Date", y="Revenue", color_discrete_sequence=[PALETTE[0]])
fig_trend.update_yaxes(title="Weekly revenue ($)", tickformat="$,.0f")
fig_trend.update_xaxes(title="")

# shade promotion / disruption windows from the Events sheet
ev = events.copy()
ev["Start"] = pd.to_datetime(ev["Start"])
ev["End"] = pd.to_datetime(ev["End"])
ev = ev[ev["Start"].dt.year.isin(years)]
for _, e in ev.iterrows():
    fig_trend.add_vrect(x0=e["Start"], x1=e["End"] + pd.Timedelta(days=1),
                        fillcolor="#999999", opacity=0.15, line_width=0)

style(fig_trend, "Weekly revenue (shaded = promotions / outage)")

df = df.assign(YearQuarter=df["Year"].astype(str) + "-" + df["Quarter"])
mix = df.groupby(["YearQuarter", "Category"], as_index=False)["Revenue"].sum()

fig_mix = px.bar(
    mix, x="YearQuarter", y="Revenue", color="Category", barmode="stack",
    category_orders={"Category": ["Apparel", "Footwear", "Equipment",
                                  "Accessories", "Nutrition"]},
    color_discrete_sequence=PALETTE,
)
fig_mix.update_yaxes(title="Revenue ($)", tickformat="$,.0f")
fig_mix.update_xaxes(title="")
style(fig_mix, "Quarterly revenue by category")
# Using overrides to adjust the chart legend to lower visual clutter:
fig_mix.update_layout(legend_title_text="Categories")
fig_mix.update_layout(legend=
                      dict(orientation="v", x=-0.5, y=-0.2, yanchor="bottom")
                      )

# ------------------------------------------------------------------ TODO (7/10): BAR CHART
# This code block creates a sorted horizontal bar chart
# of profit margin by subcategory.
sub = df.groupby("Subcategory").agg(Revenue=("Revenue", "sum"), Profit=("Profit", "sum"))
sub["Margin"] = sub["Profit"] / sub["Revenue"]
sub = sub.sort_values("Margin").reset_index()          # sorted, not alphabetical
overall = df["Profit"].sum() / df["Revenue"].sum()
 
fig_bar = px.bar(sub, x="Margin", y="Subcategory", orientation="h",
                 color_discrete_sequence=[PALETTE[0]],
                 text=sub["Margin"].map("{:.0%}".format))
# Adjusted the color, thickness, and annotation 
# of the dashed line for better adherence to Gestalt principles and visual clarity.
fig_bar.add_vline(
    x=overall, line_dash="dash", 
    line_color=PALETTE[1], 
    annotation_text="Overall Average",
    annotation_position="bottom right",
    line_width=2
)   # overall average
fig_bar.update_xaxes(title="Profit margin", tickformat=".0%", rangemode="tozero")
fig_bar.update_yaxes(title="")
# Adjusted the title since 'overall average' is now annotated on the chart.
style(fig_bar, "Profit margin by subcategory (sorted)")

# ------------------------------------------------------------------ TODO (8/11): SCATTER
# Customers is a separate table: only Region (and Segment) can filter it.
# This code block creates a scatterplot of 
# lifetime spend vs. annual income by customer segment.

fig_scatter = px.scatter(
    cust, x="Annual_Income_K", y="Total_Spend", color="Segment",
    opacity=0.45, log_x=True, log_y=True, 
    # Changed the color sequence to improve contrast and visual distinction between segments.
    color_discrete_sequence=[PALETTE[3], PALETTE[0], PALETTE[5]],
    hover_data=["CustomerID", "Orders"],
)
fig_scatter.update_xaxes(title="Annual income ($ thousands, log scale)")
fig_scatter.update_yaxes(title="Total spend ($, log scale)")
style(fig_scatter, "Income vs. lifetime spend by segment")
# Using overrides to adjust the chart legend to lower visual clutter:
fig_scatter.update_layout(legend=
                      dict(orientation="h", x=0.5, y=1.12, yanchor="top")
                      )

# ------------------------------------------------------------------ TODO (9/12): CHOROPLETH MAP
# This code block creates a choropleth map 
# of revenue per 1,000 residents by state.
by_state = (
    df.groupby("State", as_index=False)["Revenue"].sum()
      .rename(columns={"State": "Abbrev"})
      .merge(states[["Abbrev", "State", "Population_2023_M"]], on="Abbrev")
)
pop_k = by_state["Population_2023_M"] * 1000          # population in thousands
by_state["Revenue per 1,000 residents"] = by_state["Revenue"] / pop_k

fig_map = px.choropleth(
    by_state, locations="Abbrev", locationmode="USA-states", scope="usa",
    color="Revenue per 1,000 residents", hover_name="State",
    color_continuous_scale="Blues",
)
fig_map.update_layout(margin=dict(l=0, r=0, t=50, b=0))
style(fig_map, "Revenue per 1,000 residents (rates, not totals)")

# ------------------------------------------------------------------ 6. LAYOUT
# This code block creates three tabs for the charts:
# Overview, Customers, and Data table.
# It also wires in all of the charts and displays the master 
# table as well as a download button in the Data tab.
tab_overview, tab_customers, tab_data = st.tabs(["Overview", "Customers", "Data table"])

with tab_overview:
    # Changed the layout to grid-style for more 
    # control over the chart sizes and arrangement.
    # Also, the grid borders help to visually separate the charts.
    grid = st.grid(2, wrap=False, gap="xsmall", border=True)
    with grid.cell(column_span=1):
        st.plotly_chart(fig_bar, use_container_width=True)
    with grid.cell(column_span=1):
        st.plotly_chart(fig_mix, use_container_width=True)
    with grid.cell(column_span="all"):
        st.plotly_chart(fig_trend, use_container_width=True)
    with grid.cell(column_span="all"):
        st.plotly_chart(fig_map, use_container_width=True)

    # First grid attempt was too rigid, inefficient, 
    # and didn't achieve the desired layout:
    #grid_1 = st.grid(2, wrap=False, gap="xsmall", border=True)
    #grid_1.plotly_chart(fig_bar, use_container_width=False, width=400, height=400)
    #grid_2 = st.grid(1, wrap=False, gap="xsmall", border=True, vertical_alignment="center")
    #grid_2.plotly_chart(fig_trend, use_container_width=True, height=400)
    #grid_3 = st.grid(1, wrap=False, gap="xsmall", border=True)
    #grid_3.plotly_chart(fig_map, use_container_width=True, height=400)

with tab_customers:
    # Wired in scatter chart (income vs. lifetime spend) 
    # along with it's segment slicer.
    # Added grid layout to the Customers tab for visual consistency.
    # (with the Overview tab)
    grid = st.grid(1, wrap=False, gap="xsmall", border=True)
    with grid.cell(column_span="all"):
        st.plotly_chart(fig_scatter)
        # Moved the caption to the Customers tab to clarify that the chart responds 
        # only to Region and Segment filters.
        #   Moved the caption inside the grid cell to ensure it is 
        #   visually associated with the scatter chart.
        st.caption("Note: this chart responds to Region and Segment only "
                "(the Customers table has no Category or Channel).")

# ------------------------------------------------------------------ 10. MASTER TABLE w/ DOWNLOAD
with tab_data:
    all_cols = list(df.columns)
    shown = st.multiselect("Columns to show", all_cols, default=all_cols, key="f_cols")

    table = df[shown].sort_values("Date", ascending=False) if "Date" in shown else df[shown]
    st.write(f"{len(table):,} rows match the current filters")
    st.dataframe(table, hide_index=True)

    st.download_button(
        "Download filtered data (CSV)",
        data=table.to_csv(index=False).encode("utf-8"),
        file_name="filtered_transactions.csv",
        mime="text/csv",
    )
