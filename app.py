import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Personal Financial Audit",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Light, clean dashboard styling ----------
st.markdown("""
<style>
    .stApp { background: #F5F8FC; color: #172B4D; }
    [data-testid="stSidebar"] { background: #FFFFFF; border-right: 1px solid #E3EAF2; }
    [data-testid="stSidebar"] > div { padding-top: 1.2rem; }
    .main .block-container { padding-top: 1.6rem; padding-bottom: 2rem; max-width: 1500px; }
    .hero {
        background: linear-gradient(110deg, #FFFFFF 0%, #EAF5F7 100%);
        border: 1px solid #E0EAF0; border-radius: 16px;
        padding: 22px 26px; margin-bottom: 18px;
    }
    .hero h1 { color: #142B45; font-size: 2rem; margin: 0 0 6px 0; }
    .hero p { color: #60758A; margin: 0; font-size: 0.98rem; }
    .metric-card {
        background: white; border: 1px solid #E2EAF1; border-radius: 13px;
        padding: 15px 17px; min-height: 104px;
    }
    .metric-label { color: #718399; font-size: .82rem; font-weight: 600; }
    .metric-value { color: #142B45; font-size: 1.55rem; font-weight: 750; margin-top: 5px; }
    .section-head { color: #142B45; font-size: 1.18rem; font-weight: 700; margin: 12px 0 8px 0; }
    .small-note { color: #718399; font-size: .8rem; }
    div[data-testid="stPlotlyChart"] { background: #FFFFFF; border: 1px solid #E5ECF2; border-radius: 12px; padding: 6px; }
</style>
""", unsafe_allow_html=True)

DEFAULT_MONTHS = ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
DEFAULT_INCOME = [15000, 16000, 15500, 18000, 17000, 20000]
DEFAULT_EXPENSES = [12000, 12500, 13000, 13500, 13000, 14000]
DEFAULT_INCOME_SOURCES = {
    "Family allowance": 72000,
    "Part-time work": 12000,
    "Internship": 13000,
    "Other": 4500,
}
DEFAULT_EXPENSE_CATEGORIES = {
    "Accommodation": 24000,
    "Food": 18000,
    "Education": 9000,
    "Transport": 7500,
    "Shopping": 7000,
    "Entertainment": 6000,
    "Miscellaneous": 6500,
}

def money(value):
    return f"₹{value:,.0f}"

# ---------- Left control panel ----------
with st.sidebar:
    st.title("⚙️ Control Panel")
    st.caption("Change the values to update every graph and result.")

    st.subheader("Audit period")
    months = st.text_input(
        "Month labels (comma-separated)",
        value="July, August, September, October, November, December"
    ).split(",")
    months = [m.strip() for m in months if m.strip()]
    if len(months) != 6:
        st.warning("Please enter exactly six month labels. Default labels will be used.")
        months = ["July", "August", "September", "October", "November", "December"]

    st.subheader("Monthly income and expenses")
    with st.expander("Edit monthly figures", expanded=True):
        rows = []
        for i, month in enumerate(months):
            default_i = DEFAULT_INCOME[i] if i < 6 else 0
            default_e = DEFAULT_EXPENSES[i] if i < 6 else 0
            c1, c2 = st.columns(2)
            inc = c1.number_input(f"{month} income ₹", min_value=0, step=500, value=int(default_i), key=f"inc_{i}")
            exp = c2.number_input(f"{month} expense ₹", min_value=0, step=500, value=int(default_e), key=f"exp_{i}")
            rows.append((month, inc, exp))

    st.subheader("Income sources")
    st.caption("Six-month totals. Adjust to match the monthly income total.")
    income_sources = {}
    for i, (name, val) in enumerate(DEFAULT_INCOME_SOURCES.items()):
        income_sources[name] = st.number_input(name + " (₹)", min_value=0, step=500, value=val, key=f"source_{i}")

    st.subheader("Expense categories")
    st.caption("Six-month totals. Adjust to match the monthly expense total.")
    expense_categories = {}
    for i, (name, val) in enumerate(DEFAULT_EXPENSE_CATEGORIES.items()):
        expense_categories[name] = st.number_input(name + " (₹)", min_value=0, step=500, value=val, key=f"category_{i}")

    st.subheader("Financial score assumptions")
    budget_months = st.slider("Months within planned budget", 0, 6, 4)
    emergency_months = st.number_input(
        "Emergency fund coverage (months)",
        min_value=0.0, max_value=12.0, value=0.8, step=0.1
    )
    st.subheader("Improvement simulation")
    discretionary_share = st.slider("Discretionary share of expenses (%)", 0, 70, 25)
    cut_pct = st.slider("Reduce selected spending by (%)", 0, 50, 20)

df = pd.DataFrame(rows, columns=["Month", "Income (₹)", "Expenses (₹)"])
df["Savings (₹)"] = df["Income (₹)"] - df["Expenses (₹)"]
df["Savings rate (%)"] = (
    df["Savings (₹)"] / df["Income (₹)"].replace(0, pd.NA) * 100
).fillna(0)

total_income = float(df["Income (₹)"].sum())
total_expenses = float(df["Expenses (₹)"].sum())
total_savings = total_income - total_expenses
savings_rate = total_savings / total_income * 100 if total_income else 0
expense_ratio = total_expenses / total_income * 100 if total_income else 100
avg_income = df["Income (₹)"].mean()
income_cv = df["Income (₹)"].std(ddof=0) / avg_income if avg_income else 1

# Score rules are visible and consistent with the project model.
savings_points = max(0, min(30, savings_rate))
expense_points = max(0, min(25, (100 - expense_ratio) / 30 * 25))
budget_points = budget_months / 6 * 20
emergency_points = min(15, emergency_months / 3 * 15)
stability_points = max(0, min(10, (1 - income_cv / 0.5) * 10))
score = savings_points + expense_points + budget_points + emergency_points + stability_points

# ---------- Main dashboard ----------
st.markdown("""
<div class="hero">
  <h1>Personal Financial Audit</h1>
  <p>Income • Expenses • Savings • Financial Health Score | Six-month interactive economics simulation</p>
</div>
""", unsafe_allow_html=True)

if total_income == 0:
    st.warning("Enter a positive income amount to calculate savings rate and financial health.")
if total_expenses > sum(income_sources.values()) * 0 + total_income and total_income > 0:
    pass

# Data consistency notices
source_total = sum(income_sources.values())
category_total = sum(expense_categories.values())
if abs(source_total - total_income) > 1:
    st.info(f"Income source total ({money(source_total)}) differs from monthly income total ({money(total_income)}). The source pie chart uses the source values entered.")
if abs(category_total - total_expenses) > 1:
    st.info(f"Expense category total ({money(category_total)}) differs from monthly expense total ({money(total_expenses)}). The category pie chart uses the category values entered.")

k1, k2, k3, k4 = st.columns(4)
metrics = [
    ("Total income", money(total_income)),
    ("Total expenses", money(total_expenses)),
    ("Total savings", money(total_savings)),
    ("Savings rate", f"{savings_rate:.1f}%"),
]
for col, (label, value) in zip([k1,k2,k3,k4], metrics):
    with col:
        st.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>', unsafe_allow_html=True)

st.markdown('<div class="section-head">Monthly income and expense trends</div>', unsafe_allow_html=True)
left, right = st.columns(2)
with left:
    fig = px.bar(df, x="Month", y="Income (₹)", title="Monthly income", text_auto=",.0f")
    fig.update_traces(marker_color="#1B9AAA", textposition="outside")
    fig.update_layout(yaxis_title="Income (₹)", xaxis_title="", plot_bgcolor="white", paper_bgcolor="white",
                      font_color="#243B53", margin=dict(l=15,r=15,t=55,b=15))
    st.plotly_chart(fig, width="stretch")
with right:
    fig = px.bar(df, x="Month", y="Expenses (₹)", title="Monthly expenditure", text_auto=",.0f")
    fig.update_traces(marker_color="#E6A23C", textposition="outside")
    fig.update_layout(yaxis_title="Expenses (₹)", xaxis_title="", plot_bgcolor="white", paper_bgcolor="white",
                      font_color="#243B53", margin=dict(l=15,r=15,t=55,b=15))
    st.plotly_chart(fig, width="stretch")

st.markdown('<div class="section-head">Income and expense composition</div>', unsafe_allow_html=True)
left, right = st.columns(2)
with left:
    source_df = pd.DataFrame({"Source": list(income_sources.keys()), "Amount (₹)": list(income_sources.values())})
    fig = px.pie(source_df, names="Source", values="Amount (₹)", hole=.48, title="Income sources | Six-month total",
                 color_discrete_sequence=["#142B45","#1B9AAA","#2E8B68","#E6A23C"])
    fig.update_layout(paper_bgcolor="white", font_color="#243B53", margin=dict(l=10,r=10,t=55,b=10))
    st.plotly_chart(fig, width="stretch")
with right:
    expense_df = pd.DataFrame({"Category": list(expense_categories.keys()), "Amount (₹)": list(expense_categories.values())})
    fig = px.pie(expense_df, names="Category", values="Amount (₹)", hole=.48, title="Expense mix | Six-month total",
                 color_discrete_sequence=["#142B45","#1B9AAA","#2E8B68","#E6A23C","#8BA4B8","#B8C9D6","#D6A15D"])
    fig.update_layout(paper_bgcolor="white", font_color="#243B53", margin=dict(l=10,r=10,t=55,b=10))
    st.plotly_chart(fig, width="stretch")

st.markdown('<div class="section-head">Savings pattern and comparison</div>', unsafe_allow_html=True)
left, right = st.columns(2)
with left:
    fig = px.line(df, x="Month", y="Savings (₹)", markers=True, title="Monthly savings trend")
    fig.update_traces(line_color="#2E8B68", line_width=3, marker_size=9)
    fig.update_layout(yaxis_title="Savings (₹)", xaxis_title="", plot_bgcolor="white", paper_bgcolor="white",
                      font_color="#243B53", margin=dict(l=15,r=15,t=55,b=15))
    st.plotly_chart(fig, width="stretch")
with right:
    compare_df = df.melt(id_vars="Month", value_vars=["Income (₹)", "Expenses (₹)"],
                         var_name="Type", value_name="Amount (₹)")
    fig = px.bar(compare_df, x="Month", y="Amount (₹)", color="Type", barmode="group",
                 title="Income versus expenses",
                 color_discrete_map={"Income (₹)":"#1B9AAA","Expenses (₹)":"#E6A23C"})
    fig.update_layout(yaxis_title="Amount (₹)", xaxis_title="", plot_bgcolor="white", paper_bgcolor="white",
                      font_color="#243B53", margin=dict(l=15,r=15,t=55,b=15))
    st.plotly_chart(fig, width="stretch")

st.markdown('<div class="section-head">Personal financial health score</div>', unsafe_allow_html=True)
score_df = pd.DataFrame({
    "Component": ["Savings rate", "Expense management", "Budget discipline", "Emergency fund", "Income stability"],
    "Points earned": [savings_points, expense_points, budget_points, emergency_points, stability_points],
    "Maximum points": [30, 25, 20, 15, 10],
})
left, right = st.columns([1.35, 1])
with left:
    fig = px.bar(score_df, x="Points earned", y="Component", orientation="h",
                 title="Financial health score breakdown",
                 text=score_df["Points earned"].map(lambda x: f"{x:.1f}"))
    fig.update_traces(marker_color="#1B9AAA", textposition="outside")
    fig.update_layout(xaxis_title="Points earned", yaxis_title="", xaxis_range=[0, 33],
                      plot_bgcolor="white", paper_bgcolor="white", font_color="#243B53",
                      margin=dict(l=15,r=35,t=55,b=15))
    st.plotly_chart(fig, width="stretch")
with right:
    rating = "Strong" if score >= 80 else "Good, with improvement areas" if score >= 65 else "Needs attention" if score >= 45 else "High priority for improvement"
    gauge = go.Figure(go.Indicator(
        mode="gauge+number", value=score, number={"suffix": " / 100", "font":{"size":30,"color":"#142B45"}},
        title={"text":"Overall financial health score"},
        gauge={"axis":{"range":[0,100]}, "bar":{"color":"#1B9AAA"},
               "steps":[{"range":[0,45],"color":"#FCE8E6"},{"range":[45,65],"color":"#FFF2D6"},
                        {"range":[65,80],"color":"#DDF2ED"},{"range":[80,100],"color":"#CBE8DD"}]}
    ))
    gauge.update_layout(height=290, paper_bgcolor="white", font_color="#243B53",
                        margin=dict(l=20,r=20,t=65,b=15))
    st.plotly_chart(gauge, width="stretch")
    st.markdown(f"**Assessment:** {rating}")

with st.expander("See scoring method"):
    st.write("Savings rate: 1 point per percentage point, capped at 30.")
    st.write("Expense management: 25 × (100 − expense-to-income ratio) ÷ 30, bounded from 0 to 25.")
    st.write("Budget discipline: 20 × months within budget ÷ 6.")
    st.write("Emergency fund: 5 points per month of essential-expense coverage, capped at 15.")
    st.write("Income stability: 10 × (1 − income coefficient of variation ÷ 0.5), bounded from 0 to 10.")
    st.caption("Budget adherence and emergency-fund coverage are user-entered assumptions. This is an educational indicator, not a formal financial rating.")

st.markdown('<div class="section-head">Before-and-after improvement simulation</div>', unsafe_allow_html=True)
reduction = total_expenses * (discretionary_share / 100) * (cut_pct / 100)
projected_expenses = total_expenses - reduction
projected_savings = total_income - projected_expenses
projected_rate = projected_savings / total_income * 100 if total_income else 0
scenario = pd.DataFrame({
    "Scenario": ["Current", "After spending reduction"],
    "Savings (₹)": [total_savings, projected_savings],
})
fig = px.bar(scenario, x="Scenario", y="Savings (₹)", text_auto=",.0f",
             title="Current versus projected six-month savings",
             color="Scenario", color_discrete_sequence=["#1B9AAA","#2E8B68"])
fig.update_layout(showlegend=False, yaxis_title="Savings (₹)", xaxis_title="",
                  plot_bgcolor="white", paper_bgcolor="white", font_color="#243B53",
                  margin=dict(l=15,r=15,t=55,b=15))
st.plotly_chart(fig, width="stretch")
m1, m2, m3 = st.columns(3)
m1.metric("Potential expense reduction", money(reduction))
m2.metric("Projected savings", money(projected_savings))
m3.metric("Projected savings rate", f"{projected_rate:.1f}%")

st.markdown('<div class="section-head">Financial audit data</div>', unsafe_allow_html=True)
st.dataframe(df, width="stretch", hide_index=True)
csv = df.to_csv(index=False).encode("utf-8")
st.download_button("⬇️ Download financial audit CSV", data=csv,
                   file_name="personal_financial_audit.csv", mime="text/csv")

st.markdown("---")
st.caption("Educational simulation using hypothetical sample data. Edit the left control panel to explore how income and spending decisions affect savings and financial health.")
