import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
from datetime import datetime, timedelta
import numpy as np
import json
import yaml

# पेज कॉन्फिग
st.set_page_config(page_title="ETF Scanner Dashboard", page_icon="📈", layout="wide")

# साइडबार
st.sidebar.title("🎯 ETF Scanner Control Panel")
st.sidebar.markdown("---")

# रिफ्रेश बटन
if st.sidebar.button("🔄 Refresh Data & Scan"):
    import subprocess

    with st.spinner("Running Scanner..."):
        subprocess.run(["python", "src/scanner.py"], cwd="C:/Users/pawan/etf_scanner")
    st.success("Scan completed!")

# मुख्य डैशबोर्ड
st.title("📊 ETF Scanner Dashboard")
st.markdown("---")

# टैब्स
tab1, tab2, tab3, tab4 = st.tabs(
    [
        "📈 Live Scanner",
        "📊 Backtest Results",
        "🎯 Strategy Performance",
        "⚠️ Trap Alerts",
    ]
)

with tab1:
    st.header("Live Scanner Results")

    # लेटेस्ट रिजल्ट्स लोड
    latest_file = "C:/Users/pawan/etf_scanner/data/today/latest_scan.csv"

    if os.path.exists(latest_file):
        df = pd.read_csv(latest_file)

        # फिल्टर
        col1, col2, col3 = st.columns(3)
        with col1:
            min_confidence = st.slider("Min Confidence %", 0, 100, 60)
        with col2:
            selected_strategy = st.selectbox(
                "Strategy", ["All"] + sorted(df["strategy"].unique().tolist())
            )
        with col3:
            selected_action = st.selectbox("Action", ["All", "BUY", "SELL"])

        # फिल्टर अप्लाई
        filtered_df = df[df["confidence"] >= min_confidence].copy()
        if selected_strategy != "All":
            filtered_df = filtered_df[filtered_df["strategy"] == selected_strategy]
        if selected_action != "All":
            filtered_df = filtered_df[filtered_df["action"] == selected_action]

        # डिस्प्ले
        st.dataframe(
            filtered_df.style.background_gradient(subset=["confidence"], cmap="RdYlGn"),
            use_container_width=True,
            height=400,
        )

        # मेट्रिक्स
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Signals", len(filtered_df))
        with col2:
            st.metric("Avg Confidence", f"{filtered_df['confidence'].mean():.1f}%")
        with col3:
            st.metric("Buy Signals", len(filtered_df[filtered_df["action"] == "BUY"]))
        with col4:
            st.metric("Sell Signals", len(filtered_df[filtered_df["action"] == "SELL"]))

        # चार्ट
        if not filtered_df.empty:
            fig = make_subplots(
                rows=1,
                cols=2,
                subplot_titles=("Signals by ETF", "Confidence Distribution"),
            )

            # बार चार्ट
            etf_counts = filtered_df["symbol"].value_counts()
            fig.add_trace(
                go.Bar(x=etf_counts.index, y=etf_counts.values, name="Signals"),
                row=1,
                col=1,
            )

            # हिस्टोग्राम
            fig.add_trace(
                go.Histogram(x=filtered_df["confidence"], nbinsx=20, name="Confidence"),
                row=1,
                col=2,
            )

            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No scan results found. Run the scanner first.")

with tab2:
    st.header("Backtest Results")

    # बैकटेस्ट रिजल्ट्स डायरेक्टरी
    backtest_dir = "C:/Users/pawan/etf_scanner/data/backtest_results"

    if os.path.exists(backtest_dir) and len(os.listdir(backtest_dir)) > 0:
        backtest_files = [f for f in os.listdir(backtest_dir) if f.endswith(".csv")]
        if backtest_files:
            latest_backtest = sorted(backtest_files)[-1]
            df_backtest = pd.read_csv(os.path.join(backtest_dir, latest_backtest))

            # परफॉर्मेंस मेट्रिक्स
            st.subheader("📊 Performance Metrics")

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                win_rate = (
                    df_backtest["result"].value_counts(normalize=True).get("WIN", 0)
                    * 100
                    if "result" in df_backtest.columns
                    else 0
                )
                st.metric("Win Rate", f"{win_rate:.1f}%")

            with col2:
                avg_profit = (
                    df_backtest["pct_return"].mean()
                    if "pct_return" in df_backtest.columns
                    else 0
                )
                st.metric("Avg Return", f"{avg_profit:.2f}%")

            with col3:
                total_trades = len(df_backtest)
                st.metric("Total Trades", total_trades)

            with col4:
                sharpe = (
                    df_backtest["pct_return"].mean()
                    / df_backtest["pct_return"].std()
                    * np.sqrt(252)
                    if len(df_backtest) > 1
                    and "pct_return" in df_backtest.columns
                    and df_backtest["pct_return"].std() > 0
                    else 0
                )
                st.metric("Sharpe Ratio", f"{sharpe:.2f}")

            # P&L चार्ट
            if "pct_return" in df_backtest.columns:
                df_backtest["cumulative_return"] = (
                    1 + df_backtest["pct_return"] / 100
                ).cumprod() * 100

                fig = go.Figure()
                fig.add_trace(
                    go.Scatter(
                        x=range(len(df_backtest)),
                        y=df_backtest["cumulative_return"],
                        mode="lines",
                        name="Cumulative Return",
                        line=dict(color="green", width=2),
                    )
                )

                fig.update_layout(
                    title="Cumulative Returns",
                    xaxis_title="Trade Number",
                    yaxis_title="Return (%)",
                    height=400,
                )

                st.plotly_chart(fig, use_container_width=True)

            st.dataframe(df_backtest, use_container_width=True, height=300)
        else:
            st.info("No backtest results found.")
    else:
        st.info("Backtest directory not found.")

with tab3:
    st.header("Strategy Performance")

    # स्ट्रैटेजी JSON लोड करें (सुरक्षित तरीके से)
    strategies_file = "C:/Users/pawan/etf_scanner/config/strategies.json"
    if os.path.exists(strategies_file):
        try:
            with open(strategies_file, "r") as f:
                strategies = json.load(f)

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Intraday Strategies**")
                if "intraday_strategies" in strategies:
                    for name, details in strategies["intraday_strategies"].items():
                        with st.expander(f"📈 {name.replace('_', ' ').title()}"):
                            st.write(f"Timeframe: {details.get('timeframe', 'N/A')}")
                            st.write(
                                f"Indicators: {', '.join(details.get('indicators', []))}"
                            )
                            st.write(f"Entry: {details.get('entry_condition', 'N/A')}")
                            st.write(f"Exit: {details.get('exit_condition', 'N/A')}")

            with col2:
                st.write("**Swing Strategies**")
                if "swing_strategies" in strategies:
                    for name, details in strategies["swing_strategies"].items():
                        with st.expander(f"📊 {name.replace('_', ' ').title()}"):
                            st.write(f"Timeframe: {details.get('timeframe', 'N/A')}")
                            st.write(
                                f"Indicators: {', '.join(details.get('indicators', []))}"
                            )
                            st.write(f"Entry: {details.get('entry_condition', 'N/A')}")
                            st.write(f"Exit: {details.get('exit_condition', 'N/A')}")
        except:
            st.warning("Strategy config file not readable.")
    else:
        st.info("Strategy config file not found.")

with tab4:
    st.header("⚠️ Trap Alerts")

    latest_file = "C:/Users/pawan/etf_scanner/data/today/latest_scan.csv"

    if os.path.exists(latest_file):
        df = pd.read_csv(latest_file)

        # Trap अलर्ट्स चेक करें (सुरक्षित तरीके से)
        trap_alerts = pd.DataFrame()
        if "trap_alert" in df.columns:
            trap_alerts = df[df["trap_alert"].str.contains("TRAP", na=False)]

        if not trap_alerts.empty:
            st.warning(f"🚨 Found {len(trap_alerts)} Potential Traps!")

            for _, alert in trap_alerts.iterrows():
                with st.expander(
                    f"🚨 {alert.get('symbol', 'Unknown')} - {alert.get('trap_alert', 'N/A')}"
                ):
                    st.error(f"**Strategy:** {alert.get('strategy', 'N/A')}")
                    st.error(f"**Confidence:** {alert.get('confidence', 0)}%")
                    st.error(f"**Reasons:** {alert.get('reasons', 'N/A')}")
        else:
            st.success("✅ No trap alerts found. All ETFs look safe.")

        # NSE vs BSE प्राइस कम्पेरिजन (placeholder)
        st.subheader("📊 Exchange Price Comparison")
        st.info("Price comparison data will be available after market data fetch.")
    else:
        st.info("Run scanner first to check for traps.")

# फुटर
st.markdown("---")
st.markdown(
    "**📌 Note:** This is an automated scanner. Always verify signals before trading."
)
st.markdown(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# Auto-refresh
st.sidebar.markdown("---")
auto_refresh = st.sidebar.checkbox("🔄 Auto-refresh (60 seconds)", value=False)

if auto_refresh:
    import time

    time.sleep(60)
    st.rerun()
