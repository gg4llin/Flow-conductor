# Namespace & GitHub Repository Plan

## Namespace Recommendation
- **Primary Package Namespace:** `orchestra` (Python), `@orchestra` (TypeScript, npm scope).
- **Container Registry:** `ghcr.io/<org>/orchestra-*` (per service), mirror to local Hyper-V registry.
- **Plugin Marketplace Namespace:** `plugins.orchestra.<category>` for manifest IDs.

## GitHub Repository Setup
1. Create org/user repo `orchestra-engine` on GitHub.
2. Initialize with default branches:
   - `main` – stable releases.
   - `develop` – integration branch for daily changes.
3. Add protections:
   - Require PR reviews, passing CI (pytest, lint, type-check).
   - Enforce signed commits if desired.
4. Configure GitHub Actions workflows:
   - `ci.yml` – run `pip install -r requirements-dev.txt`, `PYTHONPATH=src:sdk/python pytest`, lint (ruff/mypy), TypeScript build/tests.
   - `docker.yml` – build/push service images to GHCR on tags.
5. Add environments:
   - `homelab` (requires manual approval).
   - `staging` (auto-deploy on tagged releases).
6. Use `CODEOWNERS` to map subsystem leads (conductor, workers, plugins, SDK).

## Initial Commit Checklist
- Ensure `.venv/` ignored via `.gitignore`.
- Commit existing scaffolds (`src/`, `sdk/`, `docs/`, `infra/`).
- Add MIT or Apache 2.0 license per business preference.
- Include `CONTRIBUTING.md` referencing rubric-driven process.

## Secret Management
- Use GitHub Environments + Actions secrets for API keys (MEXC, LLM providers).
- Mirror to Hyper-V secret stores using SOPS or Vault for local deployments.

After repo creation, push local work:
```bash
git init
 git remote add origin git@github.com:<org>/orchestra-engine.git
 git add .
 git commit -m "Initial scaffold"
 git push -u origin main
```

Document updates in `docs/decisions/` as architecture evolves.
