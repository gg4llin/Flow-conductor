# MEXC Crypto Strategy Plugin (Template)

Purpose:
- Fetch market data from the MEXC exchange (user-supplied API key).
- Derive momentum/volatility signals and propose allocation plans.
- Summarize strategy insights via configured LLM provider (e.g., OpenAI).

Key Components:
- `manifest.yaml` – declares plugin capabilities and required permissions.
- `strategy.py` – template class `CryptoStrategyBuilder` consuming exchange client + provider registry.
- `mexc_client.py` – optional REST client wrapper for pulling candles and balances from MEXC.

Implementation Notes:
- Exchange client should implement `fetch_klines` and `account_balance` using MEXC REST/WebSocket APIs.
- Strategy config expects symbols, interval, risk tolerance, and budget.
- Allocate budgets proportional to positive momentum signals; adjust logic as needed.
- Integrate with Orchestra mission by referencing plugin in prompt payload (see PromptEngine).

Security:
- Retrieve API keys from secrets manager (Vault, AWS Secrets Manager).
- Use sandboxed environment for backtesting before real trading.

Next Steps:
- Implement real MEXC client and attach to worker runtime.
- Add evaluation tasks to validate strategy performance prior to promotion.
