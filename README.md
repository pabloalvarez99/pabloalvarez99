# Pablo Figueroa Álvarez

**Own your intelligence.**

I built mine: the harness, the data, the connections, the runtime, the agents. Most of it isn't on GitHub.

AI Engineer · Coquimbo, Chile · Spanish native, English native/bilingual (C2) · [Website](https://pablofigueroa.vercel.app/) · [LinkedIn](https://www.linkedin.com/in/pablo-figueroa-alvarez) · [pablobfa1999@gmail.com](mailto:pablobfa1999@gmail.com)

<img src="assets/hero.svg" width="100%" alt="Pablo Figueroa Álvarez. Own your intelligence. I built mine: the harness, the data, the connections, the runtime, the agents. AI Engineer. Agents in production. Native Android and iOS. DevOps and platform. Open to AI and platform roles.">

**What I know**

- LLM agents and tool use (Anthropic SDK)
- Guardrails and evals
- MCP servers and agent tooling (Go, Rust, Python)
- Multi-agent coding with AI coding agents (Claude Code, Codex, Grok Bot)
- RAG
- Open-source and local models (Hugging Face, Transformers, self-hosted inference, fine-tuning)
- My own agent stack and knowledge base (~1 TB)
- Native Android (Kotlin), published on Google Play
- Native iOS (Swift), App Store release in its final stages
- DevOps and platform (CI/CD, Docker, Linux, GitHub Actions, cloud)

AI & Infrastructure Engineer at Safety Circle. Before that, Freelance Software & AI Engineer, January 2021 – August 2026. 4th-year Information Technology Engineering student at Universidad Católica del Norte. Open to AI engineering, DevOps and platform roles.

## Start here

| Project | What it is | Stack |
| --- | --- | --- |
| **[pirca](https://github.com/pabloalvarez99/pirca)** | A safety shell for AI coding agents on Linux. Every command the agent runs is jailed by the Linux kernel and recorded as a step you can review, undo or retry. Nothing touches your real files until you commit. 272 tests, v0.1.0 released. | Rust, Linux namespaces, seccomp, Landlock, MCP |
| **[agent-fleet-kit](https://github.com/pabloalvarez99/agent-fleet-kit)** | The scripts that run a fleet of coding agents. They launch each agent, track who owns each pull request, and send a separate verifier so the author never approves its own change. Ships with its tests. | Bash, Python, SQLite |
| **[production-rag](https://github.com/pabloalvarez99/production-rag)** | Question answering over documents. It cites the exact passages it used and refuses to answer when the evidence is missing. Hybrid retrieval (dense, BM25, RRF). Runs offline by default, with deterministic components and no LLM call. | Python, FastAPI, Qdrant |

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
| **AI** (LLM and agents since 2023) | Anthropic SDK (Claude API) with tool use, MCP servers, RAG, evals in CI, multi-agent orchestration, prompt and token cost control |
| **Open models** | Hugging Face ecosystem: Transformers, local and self-hosted inference, fine-tuning workflows |
| **Mobile** | Native Android in Kotlin, released on Google Play. Native iOS in Swift, App Store release in its final stages |
| **DevOps and platform** (4+ years) | Docker, CI/CD, GitHub Actions, self-hosted runners, Linux, Hetzner, Google Cloud and AWS (since 2018) |
| **Languages and data** | Python and SQL (since 2018), TypeScript, Go, Rust, Kotlin, Swift, Bash, PostgreSQL |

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

**Sé dueño de tu inteligencia.**

Yo construí la mía: el harness, los datos, las conexiones, el runtime, los agentes. La mayor parte no está en GitHub.

**Lo que sé**

- Agentes LLM y tool use (SDK de Anthropic)
- Resguardos y evaluaciones
- Servidores MCP y herramientas para agentes (Go, Rust, Python)
- Programación multiagente con agentes de IA (Claude Code, Codex, Grok Bot)
- RAG
- Modelos abiertos y locales (Hugging Face, Transformers, inferencia autoalojada, fine-tuning)
- Mi propio stack de agentes y base de conocimiento (~1 TB)
- Android nativo (Kotlin), publicado en Google Play
- iOS nativo (Swift), publicación en el App Store en la etapa final
- DevOps y plataforma (CI/CD, Docker, Linux, GitHub Actions, nube)

AI & Infrastructure Engineer. Antes, Freelance Software & AI Engineer, enero de 2021 – agosto de 2026. Curso 4° año de Ingeniería en Tecnologías de la Información en la Universidad Católica del Norte. Español nativo e inglés nativo/bilingüe (C2). Coquimbo, Chile.

Para empezar: [pirca](https://github.com/pabloalvarez99/pirca), un shell seguro para agentes de IA donde nada toca tus archivos hasta confirmar. [agent-fleet-kit](https://github.com/pabloalvarez99/agent-fleet-kit), los scripts que lanzan, asignan y vigilan una flota. [production-rag](https://github.com/pabloalvarez99/production-rag), preguntas sobre documentos que cita sus fuentes y se niega a responder sin evidencia.

Busco trabajo en ingeniería de IA, y también en DevOps y plataforma. [pablobfa1999@gmail.com](mailto:pablobfa1999@gmail.com) · [LinkedIn](https://www.linkedin.com/in/pablo-figueroa-alvarez) · [La web en español](https://pablofigueroa.vercel.app/es/)

</details>

<sub>The graphics are set in PFA Text and PFA Mono, subsets of iA Writer Quattro S and iA Writer Mono S, used under the <a href="assets/OFL.txt">SIL Open Font License</a>.</sub>
