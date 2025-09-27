# SEO Trends & Creative Generator Plugin (Template)

Purpose:
- Query search trend APIs to surface high-impact keywords/topics.
- Summarize opportunities via LLM provider (Anthropic Claude by default).
- Produce creative assets (images/video) by invoking user-configured artistic AI APIs.

Components:
- `manifest.yaml` – plugin capabilities and required API scopes.
- `trends.py` – template class `SEOTrendsGenerator` orchestrating trends + creative outputs.
- `clients.py` – placeholder HTTP clients for trends providers and artistic APIs.

Implementation Notes:
- Integrate with Google Trends, Semrush, Ahrefs, or custom SEO APIs through `TrendClient` implementation.
- Wire creative APIs (Midjourney proxies, Stability, Runway) via `CreativeClient` interface.
- Optional video generation toggled by config.
- Use Orchestra feedback loops to evaluate engagement metrics and iterate prompts/styles.

Security & Compliance:
- Ensure user API keys stored securely; support per-user provider selection.
- Respect content usage rights when aggregating trends or generating creatives.

Next Steps:
- Implement real clients and register plugin in marketplace manifest.
- Add automated tests with mocked responses to validate summarization + asset hooks.
