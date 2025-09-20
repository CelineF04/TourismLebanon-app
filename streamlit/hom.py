import pandas as pd
import plotly.express as px
import streamlit as st
import os

# --- Page setup ---
st.set_page_config(page_title="Tourism in Lebanon 2023", layout="wide")

st.title("Tourism in Lebanon 2023")
st.write("""
Explore tourism facilities across towns in Lebanon.  
Use the sidebar filters to focus on specific towns or to see only those with a minimum number of facilities.
""")

# --- Load data safely ---
@st.cache_data
def load_data(csv_path):
    try:
        df = pd.read_csv(csv_path)
        facility_cols = [
            "Total number of hotels",
            "Total number of restaurants",
            "Total number of cafes",
            "Total number of guest houses"
        ]
        df["Total_facilities"] = df[facility_cols].sum(axis=1)
        return df, facility_cols
    except Exception as e:
        st.error(f"Error loading CSV: {e}")
        return pd.DataFrame(), []

# Try default CSV first (same folder as app)
default_csv = "Tourism_Lebanon_2023.csv"
if os.path.exists(default_csv):
    df, facility_cols = load_data(default_csv)
else:
    st.warning("Default CSV not found. Please upload your CSV file.")
    uploaded_file = st.file_uploader("Upload Tourism_Lebanon_2023.csv", type=["csv"])
    if uploaded_file:
        df, facility_cols = load_data(uploaded_file)
    else:
        st.stop()  # Stop if no file provided

# --- Sidebar filters ---
st.sidebar.header("Filters")

# Town selection
towns = st.sidebar.multiselect(
    "Select towns to include (leave empty for all):",
    options=sorted(df["Town"].unique())
)
if towns:
    df = df[df["Town"].isin(towns)]
else:
    st.sidebar.write("Showing all towns")

# Minimum total facilities filter
min_facilities = st.sidebar.slider(
    "Minimum total facilities:",
    int(df["Total_facilities"].min()),
    int(df["Total_facilities"].max()),
    int(df["Total_facilities"].min())
)
df = df[df["Total_facilities"] >= min_facilities]

# Reset filters button
if st.sidebar.button("Reset filters"):
    df, facility_cols = load_data(default_csv if os.path.exists(default_csv) else uploaded_file)
    towns = []
    min_facilities = int(df["Total_facilities"].min())
    st.experimental_rerun()

# --- Scatter plot ---
st.subheader("Hotels vs Restaurants (Top 20 Towns)")
top20 = df.sort_values('Total_facilities', ascending=False).head(20)
fig_scatter = px.scatter(
    top20,
    x='Total number of hotels',
    y='Total number of restaurants',
    size='Total_facilities',
    color='Town',
    title='Hotels vs Restaurants in Selected Towns',
    hover_name='Town',
    size_max=30
)
st.plotly_chart(fig_scatter, use_container_width=True)

st.markdown("""
### Key Insights (Scatter Plot)
- Each bubble represents a town, with bubble size showing total facilities.  
- Some towns have high numbers of restaurants but few hotels; others have both high; some have both low.  
- This indicates towns adopt different tourism strategies: some food-focused, others more balanced.  
""")

# --- Stacked bar ---
st.subheader("Facility Composition of Top 10 Towns")
top10 = df.nlargest(10, "Total_facilities")
df_melt = top10.melt(
    id_vars="Town",
    value_vars=facility_cols,
    var_name="Facility Type",
    value_name="Count"
)
fig_bar = px.bar(
    df_melt,
    x="Town",
    y="Count",
    color="Facility Type",
    title="Top 10 Towns Facility Composition",
    barmode="stack"
)
st.plotly_chart(fig_bar, use_container_width=True)

st.markdown("""
### Key Insights (Stacked Bar)
- **Ghobairi** leads overall with the highest number of total facilities, while **Fraudis Ech-Chouf** has the lowest among the top 10 towns.  
- Specific towns excel in different facility types:  
  - **Mina** has the most guest houses.  
  - **Ehden** has the most hotels.  
  - **Zouk El Kharab** has the most restaurants.  
  - **Ghobairi** has the most cafes.  
- This indicates that some towns provide a balanced offering, while others specialize in certain services.  
""")
