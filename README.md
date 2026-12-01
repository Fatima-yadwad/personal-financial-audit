# Personal Financial Audit — Live Simulation

A light-theme Streamlit dashboard for the Economics project. The control panel is on the **left** and all interactive graphs are on the **right**.

## Features
- Edit six months of income and expenses.
- Edit six-month income source and expense category totals.
- View monthly income and expenditure bar charts.
- View income-source and expense-category pie charts.
- View monthly savings and income-versus-expenses graphs.
- Calculate a financial health score out of 100.
- Adjust budgeting and emergency-fund assumptions.
- Simulate a reduction in selected discretionary expenses.
- Download the audit table as CSV.

## Run locally
Open a terminal in this folder and run:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Do **not** run this application using `python app.py`. Streamlit apps must be started with `streamlit run app.py`.

## Deploy on Streamlit Community Cloud
1. Create a GitHub repository, for example `personal-financial-audit-live`.
2. Upload `app.py` and `requirements.txt` to the repository root.
3. Open https://share.streamlit.io/ and sign in using GitHub.
4. Select **Create app**, choose your repository, branch and `app.py`.
5. Select **Deploy**. Streamlit will provide a public URL.
6. Add that real URL and a QR code to the final slide of the PowerPoint.

## Scoring assumptions
- Savings rate: 1 point per percentage point, capped at 30.
- Expense management: 25 × (100 − expense-to-income ratio) ÷ 30, bounded from 0 to 25.
- Budget discipline: 20 × months within budget ÷ 6.
- Emergency fund: 5 points per month of essential-expense coverage, capped at 15.
- Income stability: 10 × (1 − income coefficient of variation ÷ 0.5), bounded from 0 to 10.

Budget adherence and emergency-fund coverage are explicit user assumptions. The score is an educational indicator, not a formal financial or credit rating. The income-source and expense-category pies use the category totals entered in the sidebar; the app displays a notice if those totals differ from the six-month monthly totals.
