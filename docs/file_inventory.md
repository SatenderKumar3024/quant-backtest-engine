# Foundation inventory

| Path | Responsibility | Verification |
|---|---|---|
| README.md | Status, target architecture, quickstart | Documentation review |
| pyproject.toml | Build, entry point, dev checks | Prior offline install |
| .python-version | Target interpreter | 3.12 pending |
| .gitignore, .env.example | Exclusions and no secrets | Review |
| LICENSE, DATA_LICENSE.md, DISCLAIMER.md, CITATION.cff | Governance | Review; dependency license audit pending |
| ROADMAP.md, DEVELOPMENT_LOG.md | Acceptance gates and audit | Review |
| docs/architecture.md, docs/mathematical_foundation.md | Runtime and planned financial contracts | Static review, diagram rendering unverified |
| .github/workflows/ci.yml | Actual resolver bootstrap and quality checks | Remote execution pending |
| src/quant_backtest/__init__.py | Package version | Prior CLI test |
| src/quant_backtest/__main__.py | Module invocation | Prior CLI test |
| src/quant_backtest/cli.py | Diagnostics and version | Prior local tests |
| tests/unit/test_cli.py | Six smoke tests | Prior local run; remote pending |

No market data, simulation or advanced statistics implemented yet.
