import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Sales Dashboard", layout="wide")

REGIONS = ["North America", "Europe", "Asia"]
CATEGORIES = ["Electronics", "Home Appliances", "Clothing", "Books", "Beauty Products", "Sports"]


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load online_sales_data.csv, or fall back to built-in sample data."""
    try:
        df = pd.read_csv("online_sales_data.csv")
        needed = {"Region", "Product Category", "Total Revenue"}
        if not needed.issubset(df.columns):
            raise ValueError("CSV is missing required columns")
        df["Total Revenue"] = pd.to_numeric(df["Total Revenue"], errors="coerce")
        return df.dropna(subset=["Total Revenue"])
    except (FileNotFoundError, ValueError, pd.errors.EmptyDataError):
        rows = []
        base = [1200, 950, 600, 300, 450, 700]
        mult = {"North America": 1.4, "Europe": 1.1, "Asia": 1.25}
        for r in REGIONS:
            for c, b in zip(CATEGORIES, base):
                for k in range(1, 4):
                    rows.append({"Region": r, "Product Category": c,
                                 "Total Revenue": round(b * mult[r] * (0.8 + 0.2 * k), 2)})
        return pd.DataFrame(rows)


def money(x: float) -> str:
    return f"${x:,.2f}"


df = load_data()

# ---------- Header ----------
st.title("📊 Sales Dashboard")
st.caption("Interactive overview of revenue by product category and region")
st.divider()

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
all_regions = sorted(df["Region"].unique())
all_cats = sorted(df["Product Category"].unique())
sel_regions = st.sidebar.multiselect("Region", all_regions, default=all_regions)
sel_cats = st.sidebar.multiselect("Product Category", all_cats, default=all_cats)

st.markdown(
    f"**Selected regions:** {', '.join(sel_regions) if sel_regions else 'None'}  \n"
    f"**Selected categories:** {', '.join(sel_cats) if sel_cats else 'None'}"
)

filtered = df[df["Region"].isin(sel_regions) & df["Product Category"].isin(sel_cats)]
empty = filtered.empty

# ---------- KPIs ----------
total = 0.0 if empty else float(filtered["Total Revenue"].sum())
avg = 0.0 if empty else float(filtered["Total Revenue"].mean())
c1, c2 = st.columns(2)
c1.metric("Total Revenue", money(total))
c2.metric("Average Revenue", money(avg))

if empty:
    st.info("No data matches the current filters. Select at least one Region and one Product Category.")

# ---------- Tabs ----------
tab1, tab2 = st.tabs(["Sales by Product", "Sales by Region"])

with tab1:
    if empty:
        st.info("Nothing to chart yet. Adjust the filters in the sidebar.")
    else:
        by_cat = filtered.groupby("Product Category", as_index=False)["Total Revenue"].sum()
        by_cat["Label"] = by_cat["Total Revenue"].map(money)
        fig = px.bar(by_cat, x="Product Category", y="Total Revenue", color="Product Category",
                     text="Label", title="Total Revenue by Product Category")
        fig.update_traces(textposition="outside")
        fig.update_layout(showlegend=False, yaxis_tickprefix="$", yaxis_tickformat=",")
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    if empty:
        st.info("Nothing to chart yet. Adjust the filters in the sidebar.")
    else:
        by_reg = filtered.groupby("Region", as_index=False)["Total Revenue"].sum()
        fig = px.pie(by_reg, names="Region", values="Total Revenue",
                     title="Total Revenue by Region", hole=0.35)
        fig.update_traces(textinfo="percent+label")
        st.plotly_chart(fig, use_container_width=True)
