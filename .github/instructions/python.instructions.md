---
applyTo: "**/*.py"
---
Use Python 3.12, type annotations, small testable modules, and explicit Pydantic boundary models. Keep domain logic cloud-SDK independent. Format/lint with Ruff, type-check with mypy, and test with pytest. Bound network timeouts/retries/concurrency. Never log prompts, document contents, secrets, or authorization headers.