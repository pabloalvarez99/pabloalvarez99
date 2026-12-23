# Pablo Figueroa Álvarez

**AI & Infrastructure Engineer at SAFEDIPRO (Safety Circle)** · Full-Stack, DevOps & Platform

Coquimbo, Chile · [Website](https://pablofigueroa.vercel.app/) · [CV (PDF)](https://pablofigueroa.vercel.app/cv/Pablo-Figueroa-Alvarez-CV.pdf) · [LinkedIn](https://www.linkedin.com/in/pablo-figueroa-alvarez) · [pablobfa1999@gmail.com](mailto:pablobfa1999@gmail.com) · [Español](https://pablofigueroa.vercel.app/es/)

I build LLM agents and run the production infrastructure behind web and mobile apps for buildings and communities. I have been developing with AI since 2021 (5+ years), first as a freelance software and AI engineer and now at SAFEDIPRO (Safety Circle).

I'm open to AI Engineer, AI Infrastructure Engineer and Full-Stack AI Engineer roles, remote worldwide or hybrid and on-site in Santiago.

## What I do at SAFEDIPRO (Safety Circle)

| Area | What I build and run |
| --- | --- |
| **AI agents** | LLM agents with tool use on the Anthropic SDK. Each agent gets only the tools its user's role allows. It reads PostgreSQL through a restricted role with per-tenant Row-Level Security, and a redaction layer sits between the data and the model provider. Evals run in CI, and changes roll out in stages: off, shadow, on. |
| **Agent tools** | A Go CLI and MCP server that generate 100+ agent tools from an OpenAPI 3.1 contract. CI fails if the code drifts from the contract. |
| **Infrastructure** | Hetzner Cloud, Linux, Docker Compose, PostgreSQL/PostGIS, Caddy and nginx, private networks with Tailscale, and GitHub Actions on self-hosted runners. Deploys have verified backups and automatic rollback. |
| **Mobile and web** | A native Android app in Kotlin, published on Google Play. A native iOS app (Mando, in Swift and SwiftUI) in its final stages before launch. Web apps in Next.js. |
| **Physical security and networks** | Hands-on work with access control, CCTV / video surveillance and networks for buildings and communities. |

The product code is private because it runs a real operation. I can walk through the design and the tooling in an interview.

## The multi-agent system behind the code

I designed, built and operate a custom orchestration system for software engineering with AI agents, `SCG/orch`. It runs a fleet of coding agents (Claude Code, Codex, Grok Bot and others), each in its own git worktree. The agents write most of the code. My work is the system around them: how a task is assigned, who checks it, what the fleet remembers and what it costs. The agent that writes a change never approves it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/route-dark.svg">
  <img src="assets/route-light.svg" width="100%" alt="Eight checkpoints on a closed round: brief, agent, pull request, CI, verify, merge train, release gate, production. A failure found in production comes back as a brief with a failing test.">
</picture>

| Part | What it does |
| --- | --- |
| `fila` | Task queues that hand work to the agents. |
| `ws-sync` | Keeps the agents' git worktrees in sync. |
| `app_entrega` | Automated delivery pipelines for the apps. |
| `e2e-loop` | Playwright end-to-end verification loops in an isolated network. |
| `claude-spend` | Token and spend tracking. |
| `dash` | A dashboard for the whole fleet. |
| `cb` | The fleet's shared memory: a Python CLI over a git-versioned Markdown vault, indexed with SQLite FTS5 and ranked with BM25. |
| CI | GitHub Actions on self-hosted runners. |

Measured on 2026-12-07, on the private product repository:

| | Count | How it was counted |
| --- | ---: | --- |
| Pull requests merged | 2,794&nbsp;in&nbsp;82&nbsp;days | GitHub API, from the first pull request on 2026-09-16. The 836 that the merge train opened to land verified ones are not counted. |
| Median time from opening a pull request to merging it | 7&nbsp;h | GitHub API, over the same 2,794 pull requests. |
| CI runs | 16,156 | GitHub Actions API. |
| Self-hosted runners | 23&nbsp;on&nbsp;5&nbsp;machines | GitHub Actions runners API. |
| Agent sessions | 7,694 | Claude Code transcripts on the workstation, which keeps the last 30 days. |

## Open source

| Project | What it is | Stack |
| --- | --- | --- |
| **[pirca](https://github.com/pabloalvarez99/pirca)** | A transactional shell for AI agents. Every command runs in a jail that the Linux kernel enforces, over a copy-on-write view. You can read, undo, fork or retry each step, and nothing touches the real files until you commit. | Rust, Linux namespaces, seccomp, Landlock, MCP |
| **[agent-fleet-kit](https://github.com/pabloalvarez99/agent-fleet-kit)** | Scripts from the fleet above, with their tests. They launch agents, track who owns each pull request, wait for CI and share memory. None of them calls a model. | Bash, Python, SQLite, `gh`, `jq` |
| **[production-rag](https://github.com/pabloalvarez99/production-rag)** | Question answering over documents. It cites the passages it used and refuses to answer without evidence. Hybrid retrieval: dense, BM25 and RRF. | Python, FastAPI, Qdrant |

```console
$ pirca exec 'rm -rf *; ls | wc -l'
0
pirca: step 1 exited 0 after 57ms, deleted 2 paths. /home/you/code/app is untouched.
$ pirca undo
main moved from step 1 to step 0. A commit would write nothing.
```

Four smaller systems complete the set. Like production-rag, each has a `v1.0.0` release and runs offline by default with deterministic components, so they show control flow, limits and evals, not model quality.

- [ai-platform](https://github.com/pabloalvarez99/ai-platform) is an API gateway for AI services, with auth, rate limits, prefix proxying and aggregate status.
- [multi-agent-orchestration](https://github.com/pabloalvarez99/multi-agent-orchestration) coordinates research, critic and writer agents under a handoff budget, with a typed degraded mode.
- [agentic-rag-research](https://github.com/pabloalvarez99/agentic-rag-research) is a research agent that plans, retrieves and critiques under a step budget, with traces.
- [repomind](https://github.com/pabloalvarez99/repomind) answers questions about code over AST-aware chunks, with `path:line` citations.

## Other projects

- **[Tu Farmacia](https://tu-farmacia.cl)** is an online pharmacy in production. It uses Next.js on Vercel, Transbank Webpay Plus payments, PostgreSQL on Cloud SQL, Firebase and Supabase.
- **pharma-server** (private code) is an offline-first ERP and point of sale for Chilean small businesses, in Rust. It has an axum API, embedded SurrealDB, a Windows service with an MSI installer built in GitHub Actions, and a federation protocol with Ed25519-signed JSON envelopes.
- **[FarmaciaCompare](https://github.com/pabloalvarez99/FarmaciaCompare)** compared prices across Chilean pharmacies on Google Cloud, with Python scrapers on Cloud Run Jobs and a NestJS API on Cloud Run and Cloud SQL. It is now offline.
- **[portero](https://github.com/pabloalvarez99/portero)** is a condo access-control system in Go and Kotlin, in lab stage.

## Skills

| | |
| --- | --- |
| **AI and LLM agents** | Anthropic SDK, tool use, custom MCP servers, tools generated from OpenAPI 3.1, evals in CI, shadow mode, guardrails, multi-agent orchestration, RAG, Hugging Face ecosystem, local and self-hosted inference |
| **Languages** | Python, TypeScript and Node.js, React and Electron, Go, Rust, Bash, SQL, Kotlin, Swift |
| **Data and backend** | PostgreSQL with PostGIS, Redis, MinIO (S3), SQLite FTS5, DuckDB, Express, Next.js, REST APIs with OpenAPI |
| **DevOps and infrastructure** | Linux, Docker Compose, GitHub Actions with self-hosted runners, CI/CD with verified backups and automatic rollback, Hetzner Cloud, Google Cloud, Vercel, Caddy, nginx, Tailscale, systemd |
| **Physical security and networks** | Access control systems, CCTV / video surveillance, networks for buildings and communities |
| **Security** | Linux namespaces, seccomp, Landlock, secret scanning with gitleaks, argon2id, JWT, Ed25519 |

## Education and languages

Fourth-year student of Information Technology Engineering at Universidad Católica del Norte (UCN) in Coquimbo. I started in 2023 and the degree is in progress. Spanish is my native language, and my English is native / bilingual.

<sub>The graphic is set in PFA Text and PFA Mono, subsets of iA Writer Quattro S and iA Writer Mono S, used under the <a href="assets/OFL.txt">SIL Open Font License</a>.</sub>
