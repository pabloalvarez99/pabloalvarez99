# Pablo Figueroa Álvarez

**AI Engineer** · AI & Infrastructure Engineer at SAFEDIPRO (Safety Circle) · Full-Stack TypeScript · DevOps & Platform (secondary)

Coquimbo, Chile · [Website](https://pablofigueroa.vercel.app/) · [CV (PDF)](https://pablofigueroa.vercel.app/cv/Pablo-Figueroa-Alvarez-CV.pdf) · [LinkedIn](https://www.linkedin.com/in/pablo-figueroa-alvarez) · [pablobfa1999@gmail.com](mailto:pablobfa1999@gmail.com) · [Español](https://pablofigueroa.vercel.app/es/)

I build production LLM agents, tool-calling systems and the multi-agent workflows behind them. I have been **developing with AI since 2021 (5+ years)** and building **TypeScript full-stack** applications for **2+ years**, first as a freelance software and AI engineer and now at **SAFEDIPRO (Safety Circle)**.

Open to **AI Engineer** roles (and AI Infrastructure or Full-Stack AI secondarily) — remote worldwide, or hybrid/on-site in Santiago, Chile.

## SAFEDIPRO (Safety Circle)

| Area | What I build and run |
| --- | --- |
| **AI agents & evals** | LLM agents with tool use on the Anthropic SDK. Per-role tool permissions, restricted PostgreSQL role with per-tenant Row-Level Security, and a redaction layer before data reaches the model provider. Evals run in CI, with staged rollouts (`off`, `shadow`, `on`). |
| **MCP & agent tools** | A Go CLI and MCP server generating 100+ agent tools from an OpenAPI 3.1 contract. CI fails if code drifts from the contract. |
| **Infrastructure (secondary)** | Hetzner Cloud, Linux, Docker Compose, PostgreSQL/PostGIS, Redis, Caddy/nginx, private networks with Tailscale, and GitHub Actions on self-hosted runners. Verified backups and automatic rollback. |
| **Mobile & web** | Native Android app in Kotlin (published on Google Play), native iOS app **Mando** (Swift/SwiftUI, final stages before launch), and web apps in TypeScript / Next.js. |
| **Physical security & networks** | Hands-on experience with access control, CCTV / video surveillance and networks for buildings and communities. |

The product repository is private because it runs a live operation; I can walk through the architecture and tooling in an interview.

## Multi-agent engineering: `SCG/orch`

I designed, built and operate `SCG/orch`, a custom orchestration system that runs a fleet of AI coding agents (Claude Code, Codex, Grok Bot and others) in isolated git worktrees. Agents write most of the code; I engineer the control plane around them — task assignment, independent verification, shared memory and cost tracking. The agent that writes a change never approves it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/route-dark.svg">
  <img src="assets/route-light.svg" width="100%" alt="Eight checkpoints on a closed round: brief, agent, pull request, CI, verify, merge train, release gate, production. A failure found in production comes back as a brief with a failing test.">
</picture>

| Component | Role |
| --- | --- |
| `fila` | Task queue assigning work to agents. |
| `ws-sync` | Keeps agent git worktrees in sync. |
| `app_entrega` | Automated delivery pipelines for the apps. |
| `e2e-loop` | Playwright end-to-end verification loops on an isolated network. |
| `claude-spend` | Token and spend tracking. |
| `dash` | Fleet-wide monitoring dashboard. |
| `cb` | Shared fleet memory: Python CLI over a git-versioned Markdown vault indexed with SQLite FTS5 and ranked with BM25. |
| CI | GitHub Actions on self-hosted runners. |

Measured on 2026-12-07 on the private product repository:

| Metric | Count | How it was counted |
| --- | ---: | --- |
| Pull requests merged | 2,794&nbsp;in&nbsp;82&nbsp;days | GitHub API since the first PR on 2026-09-16 (excludes 836 merge-train PRs). |
| Median PR open-to-merge time | 7&nbsp;h | GitHub API over the same 2,794 PRs. |
| CI runs | 16,156 | GitHub Actions API. |
| Self-hosted runners | 23&nbsp;on&nbsp;5&nbsp;machines | GitHub Actions runners API. |
| Agent sessions | 7,694 | Claude Code transcripts on the workstation (30-day retention). |

## Open source

### New: Aporte series

Civic and climate tools, MIT licensed.

- **[suelovivo](https://github.com/pabloalvarez99/suelovivo)** (Rust) — How much the ground under your city is moving, measured from orbit.
- **[abrigo](https://github.com/pabloalvarez99/abrigo)** (Rust) — Where your home loses its heat, and what to fix first.
- **[cauce](https://github.com/pabloalvarez99/cauce)** (Rust) — Which ravines and rivers wake up with the coming rain.

### AI agents & infra

| Project | What it is | Stack |
| --- | --- | --- |
| **[pirca](https://github.com/pabloalvarez99/pirca)** | Transactional shell for AI agents. Every command runs in a Linux kernel jail over a copy-on-write view; inspect, undo, fork or retry steps — nothing touches real files until commit. | Rust, Linux namespaces, seccomp, Landlock, MCP |
| **[agent-fleet-kit](https://github.com/pabloalvarez99/agent-fleet-kit)** | Deterministic scripts extracted from `SCG/orch` (launch, PR ownership, CI watchdog, shared memory) with tests. No script calls a model. | Bash, Python, SQLite, `gh`, `jq` |
| **[production-rag](https://github.com/pabloalvarez99/production-rag)** | Document Q&A that cites sources and refuses to answer without evidence. Hybrid retrieval (dense + BM25 + RRF), reranking and offline evals. | Python, FastAPI, Qdrant |

```console
$ pirca exec 'rm -rf *; ls | wc -l'
0
pirca: step 1 exited 0 after 57ms, deleted 2 paths. /home/you/code/app is untouched.
$ pirca undo
main moved from step 1 to step 0. A commit would write nothing.
```

Four companion `v1.0.0` systems run offline by default with deterministic components to demonstrate control flow, budgets, observability and evals:

- **[ai-platform](https://github.com/pabloalvarez99/ai-platform)** (Python) — API gateway for AI services (auth, rate limits, prefix proxying, aggregate status).
- **[multi-agent-orchestration](https://github.com/pabloalvarez99/multi-agent-orchestration)** (Python) — Multi-agent orchestrator with explicit roles, handoff budgets, typed degraded mode and auditable traces.
- **[agentic-rag-research](https://github.com/pabloalvarez99/agentic-rag-research)** (Python) — Research agent that plans, retrieves and critiques under a step budget, with cited reports and evals.
- **[repomind](https://github.com/pabloalvarez99/repomind)** (Python) — Code Q&A over AST-aware chunks with `path:line` citations.

### Products

- **[Tu Farmacia](https://tu-farmacia.cl)** — Production online pharmacy built with TypeScript / Next.js on Vercel, Supabase, PostgreSQL on Google Cloud SQL, Firebase and Transbank Webpay Plus.
- **pharma-server** ([releases](https://github.com/pabloalvarez99/pharma-server-releases)) — Offline-first ERP and point of sale in Rust (private source): axum API, embedded SurrealDB, Windows MSI installer built in GitHub Actions, and Ed25519-signed federation envelopes.
- **[FarmaciaCompare](https://github.com/pabloalvarez99/FarmaciaCompare)** (Python) — Chilean pharmacy price comparison on Google Cloud: Python scrapers on Cloud Run Jobs, NestJS API on Cloud Run / Cloud SQL, Next.js web (now offline).
- **[portero](https://github.com/pabloalvarez99/portero)** (Go) — Lab-stage condo access-control system: Go API, Kotlin Android guard app and edge service with QR invites.
- **[prescribo](https://github.com/pabloalvarez99/prescribo)** (TypeScript) — Prototype for digital prescriptions, medical orders and certificates in Chile. Demo data only.
- **[GeoAgent-App](https://github.com/pabloalvarez99/GeoAgent-App)** (TypeScript) — Field geology data capture: Kotlin Android app, Next.js web and desktop app, synced through Firebase and Supabase.
- **[portafolio-3d](https://github.com/pabloalvarez99/portafolio-3d)** (HTML) — Interactive three.js walkthrough in 22 scales, from a silicon crystal lattice to a fleet of AI agents.
- **[ChileArrienda](https://github.com/pabloalvarez99/ChileArrienda)** (TypeScript) — Early prototype of a rental platform for Chile: Rust modular monolith with a Next.js web app. Not in production.

## Skills

| Area | Technologies |
| --- | --- |
| **AI & LLM agents** | Anthropic SDK, tool use, custom MCP servers, OpenAPI 3.1 → tool generation, CI evals, shadow mode, guardrails (per-role tools, RLS, redaction), multi-agent orchestration, RAG, Hugging Face ecosystem, local/self-hosted inference |
| **Languages** | Python, TypeScript / Node.js, Go, Rust, Bash, SQL, Kotlin, Swift |
| **Backend, web & data** | FastAPI, Next.js, React, Electron, Express, PostgreSQL + PostGIS, Redis, Supabase, MinIO (S3), SQLite FTS5, DuckDB, REST / OpenAPI |
| **DevOps & infra (secondary)** | Linux, Docker Compose, GitHub Actions (self-hosted runners), CI/CD with verified backups and rollback, Hetzner Cloud, Google Cloud, Vercel, Caddy, nginx, Tailscale, systemd |
| **Physical security & networks** | Access control systems, CCTV / video surveillance, networks for buildings and communities |
| **Security** | Linux namespaces, seccomp, Landlock, gitleaks, argon2id, JWT, Ed25519 |

## Education & languages

Information Technology Engineering (*Ingeniería en Tecnologías de la Información*, ITI) — Universidad Católica del Norte (UCN), Coquimbo, Chile. Started 2023 (4th year, in progress).

Spanish: native · English: native / bilingual

<sub>The graphic is set in PFA Text and PFA Mono, subsets of iA Writer Quattro S and iA Writer Mono S, used under the <a href="assets/OFL.txt">SIL Open Font License</a>.</sub>
