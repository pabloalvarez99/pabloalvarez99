# Pablo Figueroa Álvarez

**Own your intelligence.**

I built mine: the harness, the data, the connections, the runtime, the agents. Most of it isn't on GitHub.

Coquimbo, Chile · Spanish and English, native · [Website](https://pablofigueroa.vercel.app/) · [CV (PDF)](https://pablofigueroa.vercel.app/cv/Pablo-Figueroa-Alvarez-CV.pdf) · [CV en español (PDF)](https://pablofigueroa.vercel.app/cv/Pablo-Figueroa-Alvarez-CV-ES.pdf) · [LinkedIn](https://www.linkedin.com/in/pablo-figueroa-alvarez) · [pablobfa1999@gmail.com](mailto:pablobfa1999@gmail.com)

<img src="assets/hero.svg" width="100%" alt="Pablo Figueroa Álvarez. Own your intelligence. I built mine: the harness, the data, the connections, the runtime, the agents. Agents in production. A fleet that codes. Native Android and iOS. DevOps and platform. Open to AI and platform roles.">

Here is the proof.

- A personal knowledge base and agent memory of around 1 TB. At work, and on my own PC at home.
- Open-source and local models where they fit. Options open across providers.
- Open-weight models from the Hugging Face ecosystem: Transformers, local and self-hosted inference, fine-tuning workflows. A fraction of the cost of proprietary APIs.

**I build LLM agents with tool use on the Anthropic SDK.** Guardrails are part of the design.

- An agent gets only the tools its user's role allows.
- It reads data through a restricted PostgreSQL role with per-tenant Row-Level Security.
- A redaction layer sits between the data and the model provider.
- Evals run in CI. No tool ships without its eval case. Changes roll out in stages: off, shadow, on.

**I do most of my engineering through multi-agent coding.**

- I design and run a fleet of AI coding agents: Claude Code, Codex, Grok Bot and others. Each in its own git worktree.
- One rule: the agent that writes never approves its own work. A named verifier signs every verdict.
- I build the tools agents need in Go, Rust and Python. A CLI and an MCP server in Go generate 100+ agent tools from an OpenAPI 3.1 contract.

**I ship beyond AI.**

- **Native Android app (Kotlin):** built and deployed, released on Google Play. I ran the release pipeline: signed builds, R8, store review, privacy declarations.
- **Native iOS app (Swift):** built; its App Store release is in the final stages.
- **DevOps and platform:** CI/CD with verified backups and automatic rollback. Self-hosted CI on GitHub Actions. Production on Linux with Docker, on cloud infrastructure I manage myself.

The production code is private. The projects below are public. I can walk through the rest in an interview.

Open to AI engineering, DevOps and platform roles.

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

Also public: [pharma-server](https://github.com/pabloalvarez99/pharma-server), an offline-first ERP and point of sale in Rust with Windows and Android clients (public code, proprietary license).

## Skills

| | |
| --- | --- |
| **AI** | Anthropic SDK (Claude API) with tool use, MCP servers, RAG, evals in CI, multi-agent orchestration, prompt and token cost control |
| **Open models** | Hugging Face ecosystem: Transformers, local and self-hosted inference, fine-tuning workflows |
| **Mobile** | Native Android in Kotlin, released on Google Play. Native iOS in Swift, App Store release in its final stages |
| **DevOps and platform** | Docker, CI/CD, GitHub Actions, self-hosted runners, Linux, Hetzner, Google Cloud and AWS |
| **Languages and data** | Python, SQL, TypeScript, Go, Rust, Kotlin, Swift, Bash, PostgreSQL with row-level security |

<details>
<summary>En español</summary>

<br>

**Sé dueño de tu inteligencia.**

Yo construí la mía: el harness, los datos, las conexiones, el runtime, los agentes. La mayor parte no está en GitHub.

Aquí está la prueba.

- Una base de conocimiento personal y memoria de agentes de alrededor de 1 TB. En el trabajo y en mi PC de casa.
- Modelos abiertos y locales donde calzan. Opciones abiertas entre proveedores.
- Modelos de pesos abiertos del ecosistema de Hugging Face: Transformers, inferencia local y autoalojada, flujos de fine-tuning. Una fracción del costo de las API propietarias.

**Construyo agentes LLM con tool use sobre el SDK de Anthropic.** Los resguardos son parte del diseño.

- Un agente recibe solo las herramientas que permite el rol de su usuario.
- Lee los datos con un rol restringido de PostgreSQL, con seguridad a nivel de fila por empresa.
- Una capa de redacción queda entre los datos y el proveedor del modelo.
- Las evaluaciones corren en la CI. Ninguna herramienta sale sin su caso de evaluación. Los cambios se despliegan por etapas: apagado, sombra, encendido.

**Hago la mayor parte de mi ingeniería con varios agentes que programan a la vez.**

- Diseño y opero una flota de agentes de IA que programan: Claude Code, Codex, Grok Bot y otros. Cada uno en su propio worktree de git.
- Una regla: el agente que escribe nunca aprueba su propio trabajo. Un verificador con nombre firma cada veredicto.
- Construyo las herramientas que los agentes necesitan en Go, Rust y Python. Una CLI y un servidor MCP en Go generan más de 100 herramientas desde un contrato OpenAPI 3.1.

**También publico fuera de la IA.**

- **App nativa de Android (Kotlin):** construida y desplegada, publicada en Google Play. Llevé el proceso de publicación: builds firmados, R8, revisión de la tienda, declaraciones de privacidad.
- **App nativa de iOS (Swift):** construida; su publicación en el App Store está en la etapa final.
- **DevOps y plataforma:** CI/CD con respaldos verificados y rollback automático. CI con runners propios en GitHub Actions. Producción en Linux con Docker, en infraestructura en la nube que administro yo mismo.

Para empezar: [pirca](https://github.com/pabloalvarez99/pirca), un shell seguro para agentes de IA donde nada toca tus archivos hasta confirmar. [agent-fleet-kit](https://github.com/pabloalvarez99/agent-fleet-kit), los scripts que lanzan, asignan y vigilan una flota. [production-rag](https://github.com/pabloalvarez99/production-rag), preguntas sobre documentos que cita sus fuentes y se niega a responder sin evidencia.

Coquimbo, Chile. Español e inglés, nativos. Busco trabajo en ingeniería de IA, y también en DevOps y plataforma. [pablobfa1999@gmail.com](mailto:pablobfa1999@gmail.com) · [CV (PDF)](https://pablofigueroa.vercel.app/cv/Pablo-Figueroa-Alvarez-CV-ES.pdf) · [LinkedIn](https://www.linkedin.com/in/pablo-figueroa-alvarez) · [La web en español](https://pablofigueroa.vercel.app/es/)

</details>

<sub>The graphics are set in PFA Text and PFA Mono, subsets of iA Writer Quattro S and iA Writer Mono S, used under the <a href="assets/OFL.txt">SIL Open Font License</a>.</sub>
