<img src="assets/hero.svg" width="100%" alt="Pablo Figueroa Álvarez, AI engineer. Agent systems in production. I run a fleet of Claude Code agents that builds and operates a security platform in production: 2,794 pull requests merged in 82 days. No agent approves its own work. Open to AI engineering roles.">

I'm an AI engineer in Chile. Since September 2026 I have run a fleet of Claude Code agents that builds and operates SAFEDIPRO, a platform for physical-security companies: an Android app for guards, a command center for supervisors, a portal for residents and the API behind them.

The agents write the code. My work is the system they work inside: how a task is briefed, who owns it, who checks it, what the fleet remembers and what it costs.

The product repository is private because it runs a real operation. Every number below was measured on it, and I can walk through the code, the tooling and the agent transcripts in an interview.

I'm open to AI engineering roles. Write to [pablobfa1999@gmail.com](mailto:pablobfa1999@gmail.com).

This page with its charts, pull requests day by day and agent sessions hour by hour, is at **[pablofigueroa.vercel.app](https://pablofigueroa.vercel.app/)**.

## Measured on 2026-12-07

| | Count | How it was counted |
| --- | ---: | --- |
| Pull requests merged | 2,794&nbsp;in&nbsp;82&nbsp;days | GitHub API on the product repo, from its first PR on Sep 16. About 34 a day. The 836 pull requests that the merge train opened to land verified ones on `main` are not counted. |
| Median time from opening a pull request to merging it | 7&nbsp;h | GitHub API, over the same 2,794 pull requests. 77% merged within a day. |
| Commits on `main` | 9,028 | `git rev-list --count origin/main` |
| CI runs | 16,156 | GitHub Actions API |
| Self-hosted runners | 23&nbsp;on&nbsp;5&nbsp;machines | Actions runners API. Four PCs and a notebook, one of them Windows with WSL, Android emulators included. |
| Agent sessions | 7,694 | Claude Code transcripts on the workstation, which keeps the last 30 days |
| Agents in one audit snapshot | 28 | Fleet audit log, Oct 18 |
| Briefs written for agents | 1,726 | Brief files. The busiest day had 121. |
| Notes in the fleet's memory | 6,541 | Markdown notes in the vault |
| Lessons the fleet recorded | 435 | Lesson notes in the vault. A rule that repeats adds to its count instead of making a new note. The most repeated one was recorded 227 times. |
| Scripts and CLIs written for the fleet | 399 | Orchestration, CI, verification and memory tools. Backups excluded. |
| Code on `main` | 608,000&nbsp;lines | TypeScript, Kotlin, SQL, shell, Python and Go. Dependencies and build output excluded. |
| Test files | 1,964 | Unit and integration, plus 84 end-to-end specs in Playwright and Maestro |

## How a change reaches production

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/route-dark.svg">
  <img src="assets/route-light.svg" width="100%" alt="Eight checkpoints on a closed round: brief, agent, pull request, CI, verify, merge train, release gate, production. A failure found in production comes back as a brief with a failing test.">
</picture>

Every change walks the same round, the way a guard walks a patrol and scans each tag. A change that skips a checkpoint does not merge, and the agent that wrote it is never the one that approves it.

## What I built around the agents

| Piece | What it does |
| --- | --- |
| `herdr-agente` | Starts an agent in its own terminal pane and git worktree, with the model and effort its role calls for, a short brief and the team rules. |
| `vigia-pr` | Every ten minutes it looks for pull requests nobody is driving. Red CI gets a fixer agent. Green CI without a verdict gets a verifier. |
| `espera-ci` | An agent waiting for CI ends its turn. When the run finishes, its session resumes with the cache still warm, so waiting costs no tokens. |
| `verify-pr` | A skill that plans checks from the diff (unit suites, Playwright at 390 px, the Android lane, ratchets) and posts a signed verdict that the merge policy reads. |
| `verify-scg` | A skill that drives the deployed product the way its users do: the web apps through the Chrome DevTools Protocol, the guard app on an Android emulator through adb. It leaves screenshots as evidence. |
| Merge train and release gate | Merges land in order so `main` stays green. A release passes only with an evidence file for each stage. |
| `ci-local` | Reads the GitHub Actions workflow of a commit and runs its jobs on my own machines, to test a release before it reaches CI. |
| `cerebro` and `cb` | An Obsidian vault as the fleet's shared memory. Agents read it through a CLI that returns one section, not a whole file, because every line costs tokens. A nightly pass distills the day's logs into current state and lessons. |
| `pablo-mode` | A skill with my priorities, my limits and the questions agents should not ask me, so they decide the way I would and keep going. |
| `heavy` | One lane for heavy test runs. It watches load, memory and temperature so twenty agents don't take the workstation down. |
| Model routing | A script if a script can do the job, a small model if not, a large model for review, design, payments and production. A table maps each role to a model and an effort level. |

`herdr-agente`, `vigia-pr`, `espera-ci` and `cb` are open source, with their tests, in **[agent-fleet-kit](https://github.com/pabloalvarez99/agent-fleet-kit)**. Its README lists the rules the code enforces, each next to the date of the failure that produced it.

The fleet stands on other people's work too: [Claude Code](https://claude.com/claude-code), [herdr](https://github.com/herdrdev/herdr) for the panes, [pstack](https://github.com/ericlitman/open-pstack) for engineering skills and [hyprland-mcp](https://github.com/alderban107/hyprland-mcp) for desktop control.

## pirca, a transactional shell for agents

An agent that runs with every permission can delete what it should not. A sandbox bounds what a command reaches, and what the command did inside the bound is still done. **[pirca](https://github.com/pabloalvarez99/pirca)** is open source and covers both halves. Every command runs in a jail that the Linux kernel enforces and leaves a layer that can be read, undone, forked, raced against other attempts and run again. Nothing reaches the real files until `pirca commit`.

```console
$ pirca exec 'rm -rf *; ls | wc -l'
0
pirca: step 1 exited 0 after 57ms, deleted 2 paths. /home/you/code/app is untouched.
$ pirca undo
main moved from step 1 to step 0. A commit would write nothing.
```

| Part | What is there |
| --- | --- |
| The jail | User, mount, PID, network, IPC, UTS and cgroup namespaces, a root built on an empty tmpfs, overlayfs, a seccomp filter and Landlock. One Rust binary of 1.4 MB calls them directly, with no dependencies, no daemon and no root. |
| The transaction | An append-only journal with a SHA-256 chain. `undo`, `redo`, `goto` and `fork` move heads over sealed layers. `race` runs several attempts at once and keeps the first that passes a test. `replay` runs a step again and says whether it changes the same files. |
| For agents | Nine tools over MCP. Claude Code with Haiku fixed a failing test with no other tool, and the real directory stayed as it was until a person ran `commit`. |
| Proof on your machine | `pirca selftest` tries 30 ways out from inside a jail and prints what the kernel answered to each. |
| Tests | 272. A model test compares random sessions with what the kernel shows, 36 on every run and 450 in one long run. Other tests kill a commit half way, or seed a fault on purpose to see the second guard hold. CI runs them on x86-64 and on aarch64, and then `selftest` as a user and as root. |
| Measured | A whole step costs about what bubblewrap costs to start a program: 9.4 ms of CPU against 8.3 ms, on a busy machine. Finding out why led to `pivot_root`, which visits every task of the machine, and to calling it once instead of twice. |

Its [design document](https://github.com/pabloalvarez99/pirca/blob/main/docs/DESIGN.md) records each decision with the measurement or the test behind it, and lists what is still open.

## SAFEDIPRO, the product

Real-time operations for guard companies. A guard's phone has three big actions: patrol, report and SOS. Everything else lives in the command center.

| Surface | For | Built with |
| --- | --- | --- |
| Guard app | Guards on post or on patrol | Native Android in Kotlin and Jetpack Compose. QR and NFC checkpoints, GPS only while on duty, offline-first sync. |
| Mando | Supervisors and admins | Next.js. Live rounds, the incident and SOS queue, shifts and daily activity reports. |
| Residente | Residents | Next.js, mobile first. Visits and parcels. |
| API | Every surface | Node and TypeScript on PostgreSQL with PostGIS, behind a frozen OpenAPI contract. |
| `safedipro` | People and agents | The product's own CLI and MCP server, in Go with no dependencies. |

### Built for agents too

Each `safedipro` command is a tool generated from the OpenAPI contract, so the terminal, an MCP client and the API cannot drift apart.

```bash
safedipro rondas en curso -o tabla   # rounds in progress, as a table
safedipro incidentes ver <id>        # one incident with its photo evidence
safedipro mcp                        # the same tools over MCP, for Claude Code or any client
```

- An integration token opens only these tools, with its own scope, inside its own company. The server enforces it.
- Answers are short on purpose: 20 rows and a notice such as "20 of 143", default columns, no nulls. Every line an agent reads costs tokens.
- A tool that changes data shows what it would do and runs only with `confirmar: true`.
- No tool can reach SOS.
- Today it has 11 tools for shifts, rounds, incidents, sites and reports. A new one appears when an endpoint is tagged `x-agent` in the contract.

### An assistant inside the product

SAFEDIPRO has an assistant for supervisors, residents and guards, built on the Claude API. Its design came out of an arena: four candidate designs from three model families, merged into one contract before any code.

- **Names stay home.** The model reads "how was the week at ⟦h4⟧?". The server swaps the handle back for the site's name on the way out, so customer names never reach the provider.
- **The model proposes, a person decides.** A write arrives as a card with Confirm and Discard. When a resident invites a guest, they type the guest's name into the card. The model never sees it.
- **Isolation lives in the database.** Each assistant transaction takes a restricted Postgres role under row-level security. If it cannot take the role, the assistant is off.
- **Rollout has three modes.** Off, shadow and on, with a budget for each company.
- **Evals run in CI.** Prompt injection, cross-tenant leaks, canary strings and permission snapshots, plus a live suite against the real model.

## Public work you can run

[pirca](https://github.com/pabloalvarez99/pirca), the transactional shell above, and [agent-fleet-kit](https://github.com/pabloalvarez99/agent-fleet-kit), four tools of the fleet with their tests, are the two I would read first.

Then five systems from my AI engineering ladder, each tagged `v1.0.0`. They run without an API key, and their CI runs with empty provider secrets.

| Repo | What it shows |
| --- | --- |
| [production-rag](https://github.com/pabloalvarez99/production-rag) | Hybrid retrieval (dense, BM25, RRF). Answers cite their evidence or refuse. |
| [agentic-rag-research](https://github.com/pabloalvarez99/agentic-rag-research) | A research agent that plans, retrieves and critiques under a step budget, with traces. |
| [multi-agent-orchestration](https://github.com/pabloalvarez99/multi-agent-orchestration) | Explicit roles, a handoff budget and a typed degraded mode. |
| [repomind](https://github.com/pabloalvarez99/repomind) | Code Q&A over AST-aware chunks, with `path:line` citations. |
| [ai-platform](https://github.com/pabloalvarez99/ai-platform) | A gateway with auth, rate limits, prefix proxying and aggregate status. |

Also public: [pharma-server](https://github.com/pabloalvarez99/pharma-server), an offline-first ERP and point of sale in Rust, and [GeoAgent-App](https://github.com/pabloalvarez99/GeoAgent-App), field geology capture on Android, web and desktop.

## How I work

- The author never approves its own work. A different agent verifies and signs with its own name.
- Every pull request has one owner. A watchdog assigns one when it goes missing.
- Agents wait on events, not on timers.
- The cheapest executor that can do the job does it.
- A correction I give twice becomes a lint, a hook or a script, not a longer prompt.
- "Done" comes with the command, the log and the commit.

## Ask me about

1. How 28 agents work in parallel without touching each other's files
2. Why a verifier's name signs its verdict and is never reused
3. What a fleet should remember, and how to keep that memory cheap to read
4. How to keep customer names away from a model provider and still answer questions about them
5. When a model is the wrong tool and a 20-line script is the right one
6. How to keep CI busy on five machines without overheating one of them

## Stack

- **AI:** Claude Code, Claude API, Model Context Protocol, skills and hooks, multi-model design arenas
- **Languages:** TypeScript, Kotlin, Go, Python, Rust, SQL, shell
- **Systems:** Linux namespaces, overlayfs, seccomp, Landlock, pseudo terminals
- **Product:** Express, Postgres with row-level security, Next.js, Jetpack Compose, Playwright, Maestro
- **Infrastructure:** GitHub Actions on self-hosted runners, Docker, Hetzner, Linux

<details>
<summary>En español</summary>

<br>

Soy Pablo Figueroa Álvarez, ingeniero de IA en Chile. Desde septiembre de 2026 opero una flota de agentes de Claude Code que construye y mantiene SAFEDIPRO, una plataforma para empresas de seguridad física: app Android para guardias, centro de mando para supervisores, portal para residentes y la API.

Los agentes escriben el código. Mi trabajo es el sistema donde trabajan: cómo se encarga una tarea, quién es su dueño, quién la revisa, qué recuerda la flota y cuánto cuesta.

- 2.794 pull requests fusionados en 82 días. Ningún agente aprueba su propio trabajo: lo verifica otro.
- 23 runners propios en 5 máquinas y 16.156 corridas de CI.
- 7.694 sesiones de agentes, con una memoria compartida de 6.541 notas y 435 lecciones.
- 399 scripts y CLI propios para orquestar, verificar y medir el costo.
- Un asistente dentro del producto, sobre la API de Claude, donde los nombres de los clientes nunca llegan al proveedor del modelo y toda escritura la confirma una persona.
- SAFEDIPRO tiene su propio CLI y servidor MCP, generados desde el contrato OpenAPI, para que también lo operen agentes.
- `herdr-agente`, `vigia-pr`, `espera-ci` y `cb` son de código abierto, con sus pruebas, en [agent-fleet-kit](https://github.com/pabloalvarez99/agent-fleet-kit).
- [pirca](https://github.com/pabloalvarez99/pirca), de código abierto, es un shell transaccional para agentes. Cada comando corre en una jaula que el kernel de Linux hace cumplir y deja una capa que se puede leer, deshacer, bifurcar y volver a correr. Nada toca los archivos reales hasta `pirca commit`. Un binario de Rust de 1,4 MB sin dependencias, con 271 pruebas.

El repositorio del producto es privado porque opera un servicio real. Puedo mostrar el código, las herramientas y las transcripciones de los agentes en una entrevista.

Busco trabajo en ingeniería de IA. Escríbeme a [pablobfa1999@gmail.com](mailto:pablobfa1999@gmail.com).

La página completa, con los gráficos, está en [pablofigueroa.vercel.app/es/](https://pablofigueroa.vercel.app/es/).

</details>

<sub>The graphics are set in PFA Text and PFA Mono, subsets of iA Writer Quattro S and iA Writer Mono S, used under the <a href="assets/OFL.txt">SIL Open Font License</a>.</sub>
