# AI-Aware DevSecOps Kit (local-first)

A local-first toolkit to make **AI-assisted coding** safer and more governable **before** code reaches your remote Git provider.

> Goal: make the *secure path the easiest path*.

## What problems it targets
- Developers generate code using local agents (e.g., Claude Code, Cursor, etc.) and may **skip** pushing all changes to the corporate Git repo.
- Central scanning (SAST/Checkmarx, etc.) only covers what lands in GitHub.
- AI-generated code adds new risks: secrets, unsafe dependencies, license issues, and weak provenance (who/what generated this code?).

## What this kit provides
1. **Repo bootstrap**: installs opinionated Git hooks + pre-commit to reduce bypass.
2. **AI-origin metadata**: creates *minimal* provenance metadata (no prompt content by default).
3. **Policy-as-code gate**: evaluates local changes against a policy pack (OPA/Rego).
4. **Local scans**: secrets scan + optional SAST/SCA hooks.
5. **CI parity**: emits files (SBOM/attest stubs) that can be verified again in CI.

## Quick start
```bash
# 1) install
python -m pip install -e .

# 2) bootstrap your repo
cd /path/to/your/repo
aadevsecops init
bash .aadevsecops/install.sh

# 3) check readiness
aadevsecops doctor

# 4) stamp AI origin metadata (recommended)
aadevsecops stamp --tool "claude-code" --model "claude-3.5"
```

## License
Apache-2.0
