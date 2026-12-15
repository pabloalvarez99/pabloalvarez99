# Pablo Figueroa Álvarez

**Own your intelligence. I built mine.**

The harness. The data. The connections. The runtime. The agents. Built end to end, by me. Most of it isn't on GitHub.

AI Engineer · Coquimbo, Chile · Spanish native, English native/bilingual (C2) · [Website](https://pablofigueroa.vercel.app/) · [LinkedIn](https://www.linkedin.com/in/pablo-figueroa-alvarez) · [pablobfa1999@gmail.com](mailto:pablobfa1999@gmail.com)

<img src="assets/hero.svg" width="100%" alt="Pablo Figueroa Álvarez. Own your intelligence. I built mine: the harness, the data, the connections, the runtime, the agents, end to end. AI Engineer. Agents in production, native Android and iOS, DevOps and platform. Open to AI and platform roles.">

I'm an AI Engineer. I also do DevOps and platform engineering. The proof:

- **My own intelligence stack.** A personal knowledge base and agent memory of around 1 TB, at work and on my own PC at home. Open-source and local models where they fit, from the Hugging Face ecosystem: Transformers, local and self-hosted inference, and fine-tuning workflows.
- **LLM agents in production, with guardrails.** Tool use on the Anthropic SDK. Each agent gets only the tools its user's role allows. It reads data through a restricted PostgreSQL role with per-tenant Row-Level Security. A redaction layer sits between the data and the model provider. Evals run in CI. Changes roll out in stages: off, shadow, on.
- **A fleet of AI coding agents.** Claude Code, Codex, Grok Bot and others, each in its own git worktree. The agent that writes never approves its own work: a named verifier signs every verdict.
- **Agent tooling in Go, Rust and Python.** That includes a CLI and an MCP server in Go that generate 100+ agent tools from an OpenAPI 3.1 contract.
- **Native mobile apps.** An Android app in Kotlin, released on Google Play, with the release pipeline handled end to end: signed builds, R8, store review and privacy declarations. An iOS app in Swift, with its App Store release in the final stages.
- **DevOps and platform.** CI/CD with verified backups and automatic rollback, self-hosted CI on GitHub Actions, Linux, Docker and cloud.

Since September 2026 I have been AI & Infrastructure Engineer at Safety Circle. Before that I was a Freelance Software & AI Engineer, from January 2021 to August 2026. I am also in my 4th year of Information Technology Engineering at Universidad Católica del Norte. I'm open to AI engineering roles, and to DevOps and platform roles.

The production code is private. The projects below are public, and I can walk through the rest in an interview.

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
| **Languages and data** | Python and SQL (since 2018), TypeScript, Go, Rust, Kotlin, Swift, Bash, PostgreSQL with row-level security |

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

**Sé dueño de tu inteligencia. Yo construí la mía.**

El harness. Los datos. Las conexiones. El runtime. Los agentes. De punta a punta, hechos por mí. La mayor parte no está en GitHub.

Soy AI Engineer, en Coquimbo, Chile. También hago DevOps y plataforma.

- **Mi propio stack de inteligencia.** Una base de conocimiento personal y memoria de agentes de alrededor de 1 TB, en el trabajo y en mi PC de casa. Modelos abiertos y locales donde calzan, del ecosistema de Hugging Face: Transformers, inferencia local y autoalojada, y flujos de fine-tuning.
- **Agentes LLM en producción, con resguardos.** Tool use sobre el SDK de Anthropic, herramientas según el rol del usuario, un rol restringido de PostgreSQL con seguridad a nivel de fila por empresa, una capa de redacción antes del proveedor del modelo, evaluaciones en la CI y despliegue por etapas: apagado, sombra, encendido.
- **Una flota de agentes de IA que programan.** Claude Code, Codex, Grok Bot y otros, cada uno en su propio worktree de git. El agente que escribe nunca aprueba su propio trabajo: un verificador con nombre firma cada veredicto. 2.794 pull requests fusionados en 82 días.
- **Herramientas para agentes en Go, Rust y Python.** Entre ellas, una CLI y un servidor MCP en Go que generan más de 100 herramientas desde un contrato OpenAPI 3.1.
- **Apps móviles nativas.** Una app Android en Kotlin, publicada en Google Play. Una app iOS en Swift, con su publicación en el App Store en la etapa final.
- **DevOps y plataforma.** CI/CD con respaldos verificados y rollback automático, CI con runners propios en GitHub Actions, Linux, Docker y nube.

Desde septiembre de 2026 soy AI & Infrastructure Engineer. Antes fui Freelance Software & AI Engineer, de enero de 2021 a agosto de 2026. Curso 4° año de Ingeniería en Tecnologías de la Información en la Universidad Católica del Norte.

Para empezar: [pirca](https://github.com/pabloalvarez99/pirca), un shell seguro para agentes de IA donde nada toca tus archivos hasta confirmar. [agent-fleet-kit](https://github.com/pabloalvarez99/agent-fleet-kit), los scripts que lanzan, asignan y vigilan una flota. [production-rag](https://github.com/pabloalvarez99/production-rag), preguntas sobre documentos que cita sus fuentes y se niega a responder sin evidencia.

Busco trabajo en ingeniería de IA, y también en DevOps y plataforma. [pablobfa1999@gmail.com](mailto:pablobfa1999@gmail.com) · [LinkedIn](https://www.linkedin.com/in/pablo-figueroa-alvarez) · [La web en español](https://pablofigueroa.vercel.app/es/)

</details>

<sub>The graphics are set in PFA Text and PFA Mono, subsets of iA Writer Quattro S and iA Writer Mono S, used under the <a href="assets/OFL.txt">SIL Open Font License</a>.</sub>
