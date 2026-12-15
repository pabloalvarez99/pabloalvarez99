# Pablo Figueroa Álvarez

**AI Engineer, LLM agents in production.** Also DevOps and platform engineering.

Coquimbo, Chile · Spanish native, English native/bilingual (C2) · [Website](https://pablofigueroa.vercel.app/) · [LinkedIn](https://www.linkedin.com/in/pablo-figueroa-alvarez) · [pablobfa1999@gmail.com](mailto:pablobfa1999@gmail.com)

<img src="assets/hero.svg" width="100%" alt="Pablo Figueroa Álvarez, AI Engineer. Also DevOps and platform. I built and run the AI assistant of a live SaaS product, the fleet of coding agents that ships it (2,794 PRs in 82 days), and the CI/CD and servers it runs on. Open to AI and platform roles.">

Since September 2026 I have been the AI & Infrastructure Engineer at Safety Circle, the company behind SAFEDIPRO, a SaaS platform for private security companies. I am also in my 4th year of Information Technology Engineering at Universidad Católica del Norte.

- **The product's AI assistant, in production.** Built on the Claude API with tool use. Each user gets only the tools their role allows, customer names are replaced before the model sees them, and evals run in CI.
- **A fleet of Claude Code agents.** They write most of the code. I design the system they work in: briefs, ownership, verification, shared memory and cost. A different agent verifies every change.
- **CI/CD and production infrastructure.** Docker, GitHub Actions on self-hosted runners, and cloud deploys that are checked before and after, with a verified backup and automatic rollback.

The product's code is private. The projects below are public, and I can walk through the rest in an interview.

## Start here

| Project | What it shows | Stack |
| --- | --- | --- |
| **[pirca](https://github.com/pabloalvarez99/pirca)** | A transactional shell for AI agents. Every command runs in a jail the Linux kernel enforces and can be undone. Nothing reaches your files until you commit. 272 tests, v0.1.0 released. | Rust, Linux namespaces, seccomp, Landlock, MCP |
| **[agent-fleet-kit](https://github.com/pabloalvarez99/agent-fleet-kit)** | The tools that launch, assign, watch and resume the agents of the fleet above, with their tests. | Bash, Python, SQLite |
| **[production-rag](https://github.com/pabloalvarez99/production-rag)** | Hybrid retrieval (dense, BM25, RRF). Answers cite their evidence or refuse. Runs offline by default, with deterministic components and no LLM call. | Python, FastAPI, Qdrant |

```console
$ pirca exec 'rm -rf *; ls | wc -l'
0
pirca: step 1 exited 0 after 57ms, deleted 2 paths. /home/you/code/app is untouched.
$ pirca undo
main moved from step 1 to step 0. A commit would write nothing.
```

## More public work

These four have a `v1.0.0` release and run offline, with deterministic components and no LLM call. They show the control flow, limits and evals, not model quality.

- [agentic-rag-research](https://github.com/pabloalvarez99/agentic-rag-research): a research agent that plans, retrieves and critiques under a step budget, with traces.
- [multi-agent-orchestration](https://github.com/pabloalvarez99/multi-agent-orchestration): explicit roles, a handoff budget and a typed degraded mode.
- [repomind](https://github.com/pabloalvarez99/repomind): code Q&A with `path:line` citations.
- [ai-platform](https://github.com/pabloalvarez99/ai-platform): an API gateway with auth, rate limits and aggregate status.

Product work before the AI role: [pharma-server](https://github.com/pabloalvarez99/pharma-server), an offline-first ERP and point of sale in Rust with Windows and Android clients (public code, proprietary license).

## Skills

| | |
| --- | --- |
| **AI** (LLM and agents since 2023) | Claude API, tool use, MCP servers, RAG, evals in CI, multi-agent orchestration, prompt and token cost control |
| **DevOps and platform** (4+ years) | Docker, CI/CD, GitHub Actions, self-hosted runners, Linux, Hetzner, Google Cloud and AWS (since 2018) |
| **Languages and data** | Python and SQL (since 2018), TypeScript, Go, Rust, Kotlin, Bash, PostgreSQL with row-level security |

## The fleet in numbers

Measured on 2026-12-07. [The website](https://pablofigueroa.vercel.app/#numbers) has the full table, the charts and how each figure was counted.

| | Count | How it was counted |
| --- | ---: | --- |
| Pull requests merged | 2,794&nbsp;in&nbsp;82&nbsp;days | GitHub API, from the first PR on Sep 16. The 836 that the merge train opened to land verified ones are not counted. |
| Median time from opening a PR to merging it | 7&nbsp;h | Same pull requests. 77% merged within a day. |
| CI runs | 16,156 | GitHub Actions API, on 23 self-hosted runners in 5 machines |
| Agents at work in one audit snapshot | 28 | Fleet audit log, Oct 18 |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/route-dark.svg">
  <img src="assets/route-light.svg" width="100%" alt="Eight checkpoints on a closed round: brief, agent, pull request, CI, verify, merge train, release gate, production. A failure found in production comes back as a brief with a failing test.">
</picture>

A change that skips a checkpoint goes no further.

<details>
<summary>En español</summary>

<br>

**AI Engineer, agentes LLM en producción.** También DevOps y plataforma. Coquimbo, Chile.

Desde septiembre de 2026 soy AI & Infrastructure Engineer en Safety Circle, la empresa de SAFEDIPRO, una plataforma SaaS para empresas de seguridad privada. Curso 4° año de Ingeniería en Tecnologías de la Información en la Universidad Católica del Norte.

- **El asistente de IA del producto, en producción.** Usa la API de Claude con tool use, permisos por rol y evaluaciones en la CI. Los nombres de los clientes se reemplazan antes de llegar al modelo.
- **Una flota de agentes de Claude Code.** Escriben la mayor parte del código. Yo diseño el sistema donde trabajan, y otro agente verifica cada cambio: 2.794 pull requests fusionados en 82 días.
- **CI/CD e infraestructura de producción.** Docker, GitHub Actions con runners propios y despliegues en la nube con comprobaciones, respaldo verificado y rollback automático.

Para empezar: [pirca](https://github.com/pabloalvarez99/pirca), [agent-fleet-kit](https://github.com/pabloalvarez99/agent-fleet-kit) y [production-rag](https://github.com/pabloalvarez99/production-rag).

Busco trabajo en ingeniería de IA y plataforma. [pablobfa1999@gmail.com](mailto:pablobfa1999@gmail.com) · [LinkedIn](https://www.linkedin.com/in/pablo-figueroa-alvarez) · [La web en español](https://pablofigueroa.vercel.app/es/)

</details>

<sub>The graphics are set in PFA Text and PFA Mono, subsets of iA Writer Quattro S and iA Writer Mono S, used under the <a href="assets/OFL.txt">SIL Open Font License</a>.</sub>
