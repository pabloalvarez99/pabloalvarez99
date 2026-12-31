<p>
<picture>
  <source media="(max-width: 600px)" srcset="assets/hero-phone.webp">
  <img src="assets/hero-wide.webp" width="100%" alt="Pablo Figueroa Álvarez, AI Engineer: LLM agents, RAG and ML infrastructure. Beside the name, a glass building with one floor for each thing I work on: AI agents, agent tools, apps and API, data, servers and delivery, access and CCTV.">
</picture>
</p>

**I build AI agents that work safely with real company data, and I run the systems behind them.**

CTO at [SAFEDIPRO](https://safedipro.com/) · Chile · Building with AI since 2021<br>
[Website](https://pablofigueroa.vercel.app/) · [CV](https://pablofigueroa.vercel.app/cv/Pablo-Figueroa-Alvarez-CV.pdf) · [LinkedIn](https://www.linkedin.com/in/pablo-figueroa-alvarez) · [Español](https://pablofigueroa.vercel.app/es/)

## Selected work

### [pirca](https://github.com/pabloalvarez99/pirca)

Lets an AI agent run a command without touching your real files until you approve the result.

<picture>
  <source media="(max-width: 600px)" srcset="assets/pirca-phone.webp">
  <img src="assets/pirca-wide.webp" width="100%" alt="A real pirca session. Inside the workspace, rm -rf deletes everything and ls counts 0 files. Outside, ls still shows README.md and src. Then pirca undo goes back to step 0.">
</picture>

<sub>A real session with v0.1.0. Rust, Linux namespaces, seccomp and Landlock.</sub>

### [cauce](https://github.com/pabloalvarez99/cauce)

Shows which rivers and ravines run near a town, and tests a flood model against real past floods. Its README opens with [the test it failed](https://github.com/pabloalvarez99/cauce#the-test-it-failed).

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/cauce-still.webp">
  <img src="assets/cauce-water.webp" width="100%" alt="Water runs down two ravines that join and spreads over a plain, computed by the engine of cauce on invented terrain.">
</picture>

<sub>Its water engine on invented terrain, drawn by my website. Not a hazard warning. Rust, WebAssembly and TypeScript.</sub>

### [production-rag](https://github.com/pabloalvarez99/production-rag)

Answers questions from your documents, cites the passages it used, and refuses when the evidence is missing.

<picture>
  <source media="(max-width: 600px)" srcset="assets/rag-phone.webp">
  <img src="assets/rag-wide.webp" width="100%" alt="Asked who won the Antarctic underwater chess championship, production-rag replies: No supported answer. The system searched the corpus, found no supporting evidence, and declined to answer.">
</picture>

<sub>The question and the reply, cropped from its screen in the free demo mode, which uses a fake model. Python, FastAPI and Qdrant.</sub>

## Five tools for the place where you live

<p>
<picture>
  <source media="(max-width: 600px)" srcset="assets/valle-phone.webp">
  <img src="assets/valle-wide.webp" width="100%" alt="Illustration of a slice of Chile at sunset, from the mountains to the sea, with a label for each project: cauce on the river, bruma over a smoky town, abrigo on a house, riegocero on an orchard and suelovivo on a city.">
</picture>
</p>

- **[cauce](https://github.com/pabloalvarez99/cauce)**: which rivers pass near my town?
- **[bruma](https://github.com/pabloalvarez99/bruma)**: what do I do on a smoky night in Temuco?
- **[abrigo](https://github.com/pabloalvarez99/abrigo)**: where does my home lose heat, and what do I fix first?
- **[riegocero](https://github.com/pabloalvarez99/riegocero)**: how long do I drip-irrigate today, without sensors?
- **[suelovivo](https://github.com/pabloalvarez99/suelovivo)**: how much does the ground under my city move? Simulated for now.

<sub>The picture is an illustration, not data. Each README states its limits; read them before relying on any of these.</sub>

## How I work

I run several coding agents in parallel, each in its own git worktree. The one that writes a change never approves it: another agent reads it, and CI has to pass. The launch, ownership and memory scripts are public in [agent-fleet-kit](https://github.com/pabloalvarez99/agent-fleet-kit).

On the private SAFEDIPRO repository, measured on 2026-12-07: 2,794 pull requests merged in 82 days (GitHub API, merge-train PRs excluded).

## Contact

I'm open to AI Engineer roles: remote anywhere, or hybrid and on-site in Santiago. Write to me on [LinkedIn](https://www.linkedin.com/in/pablo-figueroa-alvarez) or through [my website](https://pablofigueroa.vercel.app/).
