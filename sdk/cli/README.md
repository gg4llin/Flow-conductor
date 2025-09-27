# CLI Toolkit

The initial CLI provides prompt compilation and local mission simulation using the conductor's prompt engine and simulator scaffolds.

```bash
python -m sdk.cli.orchestra_cli prompt user123 "Create crypto strategy for MEXC" \
  --constraints '{"risk": "medium"}' --plugins '["mexc_tracker"]'

python -m sdk.cli.orchestra_cli simulate user123 "Explore SEO trends" \
  --constraints '{"region": "US"}' --plugins '["seo_trends"]' \
  --rubric '{"Learning Velocity": 3.0}'
```

Future enhancements will add scaffolding and promotion flows (`init`, `sandbox:test`, `promote`, `observe`).
