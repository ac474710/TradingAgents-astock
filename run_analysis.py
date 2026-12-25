import os, datetime
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG
config = DEFAULT_CONFIG.copy()
config.update({
    "llm_provider": "openai",
    "backend_url": os.environ.get("LLM_BASE_URL", "https://inferaft.com/v1"),
    "deep_think_llm": os.environ.get("LLM_MODEL", "deepseek-v4.1-flash"),
    "quick_think_llm": os.environ.get("LLM_MODEL", "deepseek-v4.1-flash"),
    "max_debate_rounds": 1,
    "llm_max_retries": 6,
    "llm_retry_delay": 15,
    "max_risk_discuss_rounds": 1,
    "max_recur_limit": 200,
    "max_tokens": 16000,
    "output_language": "Chinese",
    "role_llms": {
        "bear": {"provider": "glm", "model": "glm-4.7-flash"},
        "research_manager": {"provider": "openai_compatible", "model": "gpt-6-1-sol", "backend_url": "https://coarena.ai/api/v1", "api_key": os.environ.get("COARENA_API_KEY")},
        "risk_conservative": {"provider": "openai_compatible", "model": "gemini-3.8-flash", "backend_url": "https://generativelanguage.googleapis.com/v1beta/openai/", "api_key": os.environ.get("GOOGLE_API_KEY")},
        "portfolio_manager": {"provider": "openai_compatible", "model": "gpt-6-luna", "backend_url": "https://coarena.ai/api/v1", "api_key": os.environ.get("COARENA_API_KEY")},
    },
})
stocks = [s.strip() for s in os.environ.get("STOCKS", "000568,000538").split(",") if s.strip()]
date = os.environ.get("TRADE_DATE") or datetime.date.today().isoformat()
ta = TradingAgentsGraph(debug=False, config=config)
ta.propagator.max_recur_limit = 200
os.makedirs("reports", exist_ok=True)
for stock in stocks:
    print(f"=== {stock} {date} ===", flush=True)
    state, decision = ta.propagate(stock, date)
    with open(f"reports/{stock}-{date}.md", "w", encoding="utf-8") as f:
        f.write(f"# {stock} {date}\n\n## 决策\n{decision}\n\n")
        for k, v in state.items():
            if isinstance(v, str) and len(v) > 50:
                f.write(f"\n## {k}\n{v}\n")
    print(decision, flush=True)
