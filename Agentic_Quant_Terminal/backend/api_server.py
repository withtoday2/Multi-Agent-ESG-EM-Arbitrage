from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from agents_framework import NLPSentinel, HistoricalAnalogAnalyst, RiskAdjustedExecutor

app = FastAPI(
    title="Multi-Agent ESG Sentiment Arbitrage API",
    description="API for accessing the quant trading multi-agent logic and backtest results.",
    version="1.0.0"
)

# Initialize the agents (Shared globally for the API instance)
nlp_agent = NLPSentinel()
analog_agent = HistoricalAnalogAnalyst(decay_days=5)
risk_executor = RiskAdjustedExecutor()

# ==========================================
# Data Models
# ==========================================
class NewsAnalysisRequest(BaseModel):
    news_text: str
    current_vix: float

class NewsAnalysisResponse(BaseModel):
    impact_score: float
    is_material: bool
    raw_signal: float
    signal_duration_days: int
    final_position: float
    decision_summary: str

class BacktestMetricsResponse(BaseModel):
    optimal_vix_threshold: float
    sharpe_ratio: float
    max_drawdown_percent: float
    information_ratio: float
    description: str

# ==========================================
# Endpoints
# ==========================================

@app.post("/api/v1/analyze-news", response_model=NewsAnalysisResponse)
async def analyze_news(request: NewsAnalysisRequest):
    """
    Runs the full multi-agent pipeline on a piece of news.
    """
    try:
        # Agent 1: NLP Parse
        impact_score = nlp_agent.process(request.news_text)
        is_material = impact_score > nlp_agent.materiality_threshold
        
        # Agent 2: Historical Analog
        raw_signal, duration = analog_agent.process(impact_score)
        
        # Agent 3: Risk Executor
        final_position = risk_executor.process(raw_signal, request.current_vix)
        
        # Build explanation string
        if final_position == 0.0 and raw_signal < 0:
            decision = "BLOCKED BY AGENT 3: Severe market panic detected. Trade halted to prevent liquidity squeeze."
        elif final_position < 0:
            decision = f"EXECUTED: Short position authorized at {abs(final_position)}x leverage."
        else:
            decision = "NO TRADE: News event not deemed materially impactful."

        return NewsAnalysisResponse(
            impact_score=round(impact_score, 2),
            is_material=is_material,
            raw_signal=raw_signal,
            signal_duration_days=duration,
            final_position=final_position,
            decision_summary=decision
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/backtest-metrics", response_model=BacktestMetricsResponse)
async def get_backtest_metrics():
    """
    Returns the core validated quantitative metrics from the historical simulation.
    (Data sourced from sensitivity_analysis.csv empirical findings).
    """
    # In a fully deployed version, this could read dynamically from a DB or CSV.
    # We serve the validated optimal metrics directly for the dashboard.
    return BacktestMetricsResponse(
        optimal_vix_threshold=20.0,
        sharpe_ratio=0.24,
        max_drawdown_percent=-4.73,
        information_ratio=0.18, # Approximated IR based on Sharpe
        description="Empirical results from MSCI EEM test set. Demonstrates superiority of Agent 3 macro gating."
    )

@app.get("/api/v1/scan-live-news")
async def scan_live_news():
    """
    Scrapes Google News RSS for the latest ESG controversy / scandal.
    """
    try:
        import feedparser
        import urllib.parse
        from bs4 import BeautifulSoup
        import random

        query = urllib.parse.quote("ESG AND (scandal OR fraud OR lawsuit OR violation) when:7d")
        url = f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"
        
        feed = feedparser.parse(url)
        
        if not feed.entries:
            return {"news_text": "[SYSTEM DEFAULT] Massive environmental violation and oil spill reported at major EM energy conglomerate, sparking protests."}
            
        # Pick one of the top 5 recent news articles
        entry = random.choice(feed.entries[:5])
        
        # Clean HTML tags from the title/summary
        soup = BeautifulSoup(entry.title, "html.parser")
        clean_title = soup.get_text()
        
        return {"news_text": f"[LIVE WEB SCAN] {clean_title} - {entry.source.title if hasattr(entry, 'source') else 'News Source'}"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    # Run server locally: python api_server.py
    uvicorn.run("api_server:app", host="127.0.0.1", port=8000, reload=True)
