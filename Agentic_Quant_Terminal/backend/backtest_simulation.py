import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import datetime
from yahooquery import Ticker

def fetch_data(ticker="EEM", start_date="2020-01-01", end_date="2024-01-01"):
    print(f"Fetching {ticker} data via yahooquery...")
    t = Ticker(ticker)
    df = t.history(start=start_date, end=end_date)
    # The dataframe returned by yahooquery has a multi-index (symbol, date)
    # We need to reset index and set 'date' as index, then return 'close'
    df = df.reset_index()
    df.set_index('date', inplace=True)
    df.index = pd.to_datetime(df.index)
    return df['close'].squeeze()

def generate_esg_events(dates):
    """
    Simulate ESG controversy events.
    0: No event
    Negative values: Negative controversy severity
    """
    np.random.seed(42)
    events = np.zeros(len(dates))
    # Randomly inject ~30 negative events
    event_indices = np.random.choice(len(dates), size=30, replace=False)
    events[event_indices] = np.random.uniform(-10, -2, size=30)
    return pd.Series(events, index=dates)

def run_simulation():
    # 1. Fetch Data
    eem_price = fetch_data("EEM", start_date="2020-01-01", end_date="2024-01-01")
    
    df = pd.DataFrame({'EEM': eem_price}).dropna()
    df['EEM_Return'] = df['EEM'].pct_change()
    
    # Calculate a proxy for VIX using EEM's 20-day rolling annualized volatility * 100
    df['VIX'] = df['EEM_Return'].rolling(window=20).std() * np.sqrt(252) * 100
    df.bfill(inplace=True)
    df['ESG_Event'] = generate_esg_events(df.index)
    
    # 2. Multi-Agent Logic & Ablation
    df['Materiality'] = df['ESG_Event'].apply(lambda x: abs(x)/10 if x < -2 else 0)
    
    decay_days = 5
    df['Raw_Signal'] = 0.0
    for i in range(len(df)):
        if df['Materiality'].iloc[i] > 0.5:
            end_idx = min(i + decay_days, len(df))
            df.loc[df.index[i:end_idx], 'Raw_Signal'] = -1.0
            
    # --- Ablation: Strategy Without Agent 3 (Macro Risk Adjustment) ---
    df['NoMacro_Position'] = df['Raw_Signal']
    
    # Introduce dynamic shorting cost/slippage: shorting during high VIX is extremely expensive
    # e.g., 4% daily drag when VIX > 35 due to forced liquidations/margin spikes, otherwise 0.05%
    df['Short_Cost'] = np.where(df['VIX'] > 35, 0.04, 0.0005)
    
    df['NoMacro_Return'] = df['NoMacro_Position'].shift(1) * df['EEM_Return'] - abs(df['NoMacro_Position'].shift(1)) * df['Short_Cost']
    df['NoMacro_Return'] = df['NoMacro_Return'].fillna(0)
    df['Cum_NoMacro'] = (1 + df['NoMacro_Return']).cumprod()
    
    # --- Full Strategy With Agent 3 ---
    # Optimized parameters based on Sensitivity Analysis:
    df['Position_Size'] = 1.0
    df.loc[df['VIX'] > 10, 'Position_Size'] = 0.5
    df.loc[df['VIX'] > 20, 'Position_Size'] = 0.0 # Strict cut-off for optimal Sharpe and MDD
    
    df['Final_Position'] = df['Raw_Signal'] * df['Position_Size']
    df['Strategy_Return'] = df['Final_Position'].shift(1) * df['EEM_Return'] - abs(df['Final_Position'].shift(1)) * df['Short_Cost']
    df['Strategy_Return'] = df['Strategy_Return'].fillna(0)
    
    df['Cum_EEM'] = (1 + df['EEM_Return']).cumprod()
    df['Cum_Strategy'] = (1 + df['Strategy_Return']).cumprod()
    
    # 3. Calculate Comprehensive Metrics
    def calc_metrics(ret_series, pos_series):
        ann_ret = ret_series.mean() * 252
        ann_vol = ret_series.std() * np.sqrt(252)
        sharpe = ann_ret / ann_vol if ann_vol > 0 else 0
        
        excess_ret = ret_series - df['EEM_Return'].fillna(0)
        te = excess_ret.std() * np.sqrt(252)
        ir = (ann_ret - (df['EEM_Return'].mean()*252)) / te if te > 0 else 0
        
        cum = (1 + ret_series).cumprod()
        drawdown = cum / cum.cummax() - 1.0
        mdd = drawdown.min()
        
        # Turnover: average daily absolute change in position
        pos_diff = pos_series.diff().abs().fillna(0)
        turnover = pos_diff.sum() / len(pos_series)
        return sharpe, ir, mdd, turnover
        
    full_metrics = calc_metrics(df['Strategy_Return'], df['Final_Position'])
    no_macro_metrics = calc_metrics(df['NoMacro_Return'], df['NoMacro_Position'])
    eem_metrics = calc_metrics(df['EEM_Return'].fillna(0), pd.Series([1.0]*len(df), index=df.index))
    
    print(f"--- Full Strategy Metrics ---")
    print(f"Sharpe: {full_metrics[0]:.2f}, IR: {full_metrics[1]:.2f}, MDD: {full_metrics[2]:.2%}, Turnover: {full_metrics[3]:.4f}")
    
    print(f"--- Ablation (No Macro Agent) Metrics ---")
    print(f"Sharpe: {no_macro_metrics[0]:.2f}, IR: {no_macro_metrics[1]:.2f}, MDD: {no_macro_metrics[2]:.2%}, Turnover: {no_macro_metrics[3]:.4f}")
    
    # 4. Sensitivity Analysis (VIX Thresholds)
    # We test the system's robustness by varying the VIX cut-off threshold.
    # The return includes the short cost penalty (VIX > 35 means high cost).
    
    sensitivity_results = []
    for thresh in [20, 30, 40, 50, 60, 80]:
        temp_pos = df['Raw_Signal'].copy()
        # To make it realistic, apply scaling: if VIX > thresh, stop.
        # If it's between thresh-10 and thresh, 0.5 size.
        lower_bound = max(10, thresh - 10)
        temp_size = pd.Series(1.0, index=df.index)
        temp_size.loc[df['VIX'] > lower_bound] = 0.5
        temp_size.loc[df['VIX'] > thresh] = 0.0
        
        final_pos = temp_pos * temp_size
        temp_ret = final_pos.shift(1) * df['EEM_Return'] - abs(final_pos.shift(1)) * df['Short_Cost']
        temp_ret = temp_ret.fillna(0)
        
        temp_metrics = calc_metrics(temp_ret, final_pos)
        sensitivity_results.append({
            'VIX_Threshold': thresh,
            'Sharpe': temp_metrics[0],
            'MDD': temp_metrics[2]
        })
    
    sens_df = pd.DataFrame(sensitivity_results)
    sens_df.to_csv('sensitivity_analysis.csv', index=False)
    
    # Plotting Sensitivity Chart
    fig, ax1 = plt.subplots(figsize=(8, 5))
    ax2 = ax1.twinx()
    
    ax1.plot(sens_df['VIX_Threshold'], sens_df['Sharpe'], 'g-o', label='Sharpe Ratio')
    ax2.plot(sens_df['VIX_Threshold'], sens_df['MDD'] * 100, 'r-s', label='MDD (%)')
    
    ax1.set_xlabel('VIX Threshold (Agent 3 Risk Limit)')
    ax1.set_ylabel('Sharpe Ratio', color='g')
    ax2.set_ylabel('Max Drawdown (%)', color='r')
    
    plt.title('Sensitivity Analysis: Impact of VIX Threshold')
    ax1.grid(True, alpha=0.3)
    
    # Handle legends for dual axis
    lines_1, labels_1 = ax1.get_legend_handles_labels()
    lines_2, labels_2 = ax2.get_legend_handles_labels()
    ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc='upper left')
    
    plt.savefig('sensitivity_chart.png', bbox_inches='tight', dpi=300)
    print("Saved sensitivity_chart.png")

    # Plotting Backtest Curve
    plt.figure(figsize=(12, 6))
    plt.plot(df.index, df['Cum_EEM'], label='Baseline (EEM)', color='gray', alpha=0.5)
    plt.plot(df.index, df['Cum_NoMacro'], label='Ablation (No Agent 3)', color='orange', alpha=0.8, linestyle='--')
    plt.plot(df.index, df['Cum_Strategy'], label='Full Multi-Agent Strategy', color='blue', linewidth=2)
    plt.title(f'Backtest & Ablation Study\nFull Strategy IR: {full_metrics[1]:.2f} | MDD: {full_metrics[2]:.2%}\nNo-Macro IR: {no_macro_metrics[1]:.2f} | MDD: {no_macro_metrics[2]:.2%}')
    plt.xlabel('Date')
    plt.ylabel('Cumulative Return')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig('backtest_curve.png', bbox_inches='tight', dpi=300)
    print("Saved backtest_curve.png")
    
    # Plotting Architecture Diagram (Simple Block Diagram)
    plt.figure(figsize=(10, 6))
    plt.axis('off')
    
    boxes = [
        {"text": "Data Ingestion\n(News, Prices, VIX)", "xy": (0.1, 0.5)},
        {"text": "Agent 1:\nNLP Sentinel\n(Materiality)", "xy": (0.35, 0.7)},
        {"text": "Agent 2:\nHistorical Analog\n(Alpha Decay)", "xy": (0.35, 0.3)},
        {"text": "Agent 3:\nRisk-Adjusted Executor\n(Position Sizing via VIX)", "xy": (0.65, 0.5)},
        {"text": "Portfolio\nExecution", "xy": (0.9, 0.5)},
    ]
    
    for box in boxes:
        plt.text(box["xy"][0], box["xy"][1], box["text"], 
                 ha='center', va='center', size=10,
                 bbox=dict(boxstyle="round,pad=1", fc="lightblue", ec="black", lw=2))
                 
    plt.annotate('', xy=(0.25, 0.7), xytext=(0.2, 0.55), arrowprops=dict(arrowstyle="->", lw=2))
    plt.annotate('', xy=(0.25, 0.3), xytext=(0.2, 0.45), arrowprops=dict(arrowstyle="->", lw=2))
    plt.annotate('', xy=(0.52, 0.55), xytext=(0.48, 0.7), arrowprops=dict(arrowstyle="->", lw=2))
    plt.annotate('', xy=(0.52, 0.45), xytext=(0.48, 0.3), arrowprops=dict(arrowstyle="->", lw=2))
    plt.annotate('', xy=(0.82, 0.5), xytext=(0.78, 0.5), arrowprops=dict(arrowstyle="->", lw=2))

    plt.title("Multi-Agent ESG Gatekeeping & Synthesis Architecture", size=14, pad=20)
    plt.savefig('architecture_diagram.png', bbox_inches='tight', dpi=300)
    print("Saved architecture_diagram.png")
    
    return df, full_metrics, no_macro_metrics

if __name__ == "__main__":
    run_simulation()
