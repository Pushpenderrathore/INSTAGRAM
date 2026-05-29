# Instagram Automation — CI/CD Pipeline

A fully automated Instagram follow/unfollow pipeline built with **Python** and **GitHub Actions**. Demonstrates real-world CI/CD concepts including scheduled workflows, secret management, artifact uploads, and environment-driven configuration.

---

## Architecture Overview

```
GitHub Repository
│
├── .github/workflows/
│   └── instagram-automation.yml   ← CI/CD pipeline definition
│
├── instagram_automation.py        ← Core automation logic
├── requirements.txt               ← Python dependencies
└── session.json                   ← Reusable auth session (git-ignored)
```

### Pipeline Flow

```
Push / Schedule trigger
        │
        ▼
┌───────────────────┐
│  Checkout Code    │
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│  Set up Python    │  (v3.10, pip cache)
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│ Install Deps      │  pip install -r requirements.txt
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│ Validate Secrets  │  Fail fast if creds missing
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│   Dry Run Test    │  Verify connectivity without side effects
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│ Run Automation    │  Follow 50 · Unfollow non-followers
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│  Upload Log       │  automation.log retained 7 days
└───────────────────┘
```

---

## Features

| Feature | Details |
|---|---|
| **Scheduled runs** | Cron trigger — every day at midnight UTC |
| **Manual trigger** | `workflow_dispatch` — one click in GitHub UI |
| **Secret management** | Credentials stored in GitHub Secrets, never in code |
| **Session reuse** | Saves auth session to avoid repeated logins |
| **Dry-run mode** | `--dry-run` flag for safe testing in CI |
| **Random delays** | Human-like delays between actions (configurable) |
| **Artifact logging** | Run logs uploaded and retained for 7 days |
| **Fail-fast validation** | Pipeline exits early if secrets are missing |

---

## Setup

### 1. Fork / Clone this repository

```bash
git clone https://github.com/<your-username>/instagram-automation.git
cd instagram-automation
```

### 2. Add GitHub Secrets

Go to **Settings → Secrets and variables → Actions → New repository secret** and add:

| Secret Name | Value |
|---|---|
| `INSTAGRAM_USERNAME` | Your Instagram username |
| `INSTAGRAM_PASSWORD` | Your Instagram password |

### 3. Configure (optional)

Edit these variables in the workflow file to adjust behaviour:

| Variable | Default | Description |
|---|---|---|
| `FOLLOW_COUNT` | `50` | Users to follow per run |
| `UNFOLLOW_DELAY_MIN` | `1` | Minimum delay (seconds) between unfollows |
| `UNFOLLOW_DELAY_MAX` | `5` | Maximum delay (seconds) between unfollows |

### 4. Push to `main`

The workflow triggers automatically on every push to `main`.

---

## Running Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Set credentials
export INSTAGRAM_USERNAME="your_username"
export INSTAGRAM_PASSWORD="your_password"

# Dry run (no real actions)
python instagram_automation.py --dry-run

# Full run
python instagram_automation.py
```

---

## Key CI/CD Concepts Demonstrated

1. **Continuous Integration** — Every push to `main` triggers the pipeline, validating that the code runs cleanly.
2. **Continuous Delivery** — The schedule trigger delivers the automation to production (Instagram) every 24 hours without manual steps.
3. **Secret Management** — Credentials are injected at runtime via GitHub Secrets; they never appear in source code or logs.
4. **Artifact Management** — Logs are uploaded as build artifacts for post-run debugging and auditing.
5. **Environment Variables** — All tuneable parameters are externalised from code into the environment.
6. **Idempotent steps** — Session reuse ensures the pipeline can be re-run safely without triggering Instagram's login rate limits.

---

## Disclaimer

This project is created for **educational purposes** to demonstrate CI/CD pipeline design with GitHub Actions. Automated interaction with Instagram may violate their [Terms of Service](https://help.instagram.com/581066165581870). Use responsibly.

<!-- docs touch -->
