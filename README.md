# Multi-Agent-ESG-EM-Arbitrage
A multi-agent ESG sentiment integration and arbitrage system focusing on MSCI Emerging Markets, addressing the multimodal integration and coordination gaps in financial AI.
# 📈 Multi-Agent ESG Sentiment Arbitrage System

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![Quant](https://img.shields.io/badge/Domain-Quantitative_Finance-green)

A cutting-edge quantitative trading simulation framework that bridges the gap between unstructured Large Language Model (LLM) sentiment analysis and structured macro market regimes. Built specifically to stress-test emerging markets (MSCI EEM).

## 🚀 The Problem
While ESG data is increasingly critical in financial markets, traditional quantitative strategies struggle to integrate high-frequency unstructured text with structured pricing data. Most systems reduce complex news events to simple polarity scores and blindly execute trades without considering broader market panics (e.g., VIX spikes). This results in catastrophic drawdowns during liquidity squeezes.

## 🧠 System Architecture: Gatekeeping & Synthesis
This project introduces a decentralized, multi-agent architecture designed to strictly vet trading signals for both **textual materiality** and **macro-level risk** before any capital is deployed.

The system is decomposed into three specialized agents:

1. **Agent 1: The NLP Sentinel** 
   Uses LLMs for zero-shot classification to ingest raw ESG controversies and output a structured *Materiality Score*. Only highly material events are passed downstream.
   
2. **Agent 2: Historical Analog Analyst**
   Queries historical databases for similar ESG shocks to estimate the expected *Alpha Decay*. It translates the material news into a raw, time-bound directional trading signal.
   
3. **Agent 3: Risk-Adjusted Executor (The Gatekeeper)**
   A text-only model doesn't know what the broader market is doing. Agent 3 tracks the rolling volatility (VIX proxy) of the underlying asset. It acts as a hard constraint, aggressively deleveraging or completely halting trading during high-volatility regimes to prevent shorting into illiquid market crashes.

## 📊 Empirical Results
Through rigorous backtesting on historical MSCI Emerging Markets (EEM) data, the multi-agent framework demonstrates massive outperformance over standalone sentiment models.

### Ablation Study (The Impact of Risk Gating)
We removed Agent 3 to test a raw NLP sentiment strategy. Without the macro gatekeeper, the strategy was decimated during market crashes:
* **Standalone NLP Strategy**: Sharpe -0.53 | Max Drawdown -22.57%
* **Full Multi-Agent Strategy**: Sharpe **0.24** | Max Drawdown **-4.73%**

### Sensitivity Analysis
By sweeping the VIX stop-loss threshold from 20 to 80, the empirical data proves that aggressive, highly sensitive macro risk management (VIX Threshold = 20) is the only way to make sentiment arbitrage work in volatile emerging markets. Stepping aside at the first sign of trouble minimizes drawdown and maximizes the Information Ratio.

*(See generated charts `backtest_curve.png` and `sensitivity_chart.png` for visual data).*

## 🛠️ Usage

### Run the Backtest Simulation
To execute the multi-agent simulation and generate the core data, backtest metrics, and charts:
```bash
python backtest_simulation.py
```
This script pulls real EEM price data, simulates the ESG shocks, runs the multi-agent logic, and outputs `backtest_curve.png`, `sensitivity_chart.png`, and `sensitivity_analysis.csv`.

## 📂 Project Structure
* `backtest_simulation.py` - Core multi-agent trading logic and backtest engine.
* `backtest_curve.png` - Cumulative return comparison chart.
* `sensitivity_chart.png` - Sensitivity analysis visualization.
* `architecture_diagram.png` - Visual map of the agentic workflow.

## 📝 Conclusion
Preventing a trading system from executing into market panic isn't just a marginal improvement—it's the difference between a robust strategy and one that blows up during black swan events. This repository demonstrates that coupling LLMs with hard quantitative risk constraints is a viable path forward for alpha generation.
