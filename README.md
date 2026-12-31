<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <img src="assets/header-light.svg" width="100%" alt="Pablo Figueroa Álvarez, AI Engineer: LLM agents, RAG and ML infrastructure">
</picture>

I build AI agents that work safely with real company data, and I run the systems behind them.

CTO at [SAFEDIPRO](https://safedipro.com/) · Chile · Building with AI since 2021

[Website](https://pablofigueroa.vercel.app/) · [CV](https://pablofigueroa.vercel.app/cv/Pablo-Figueroa-Alvarez-CV.pdf) · [LinkedIn](https://www.linkedin.com/in/pablo-figueroa-alvarez) · [Español](https://pablofigueroa.vercel.app/es/)

## Selected work

### [cauce](https://github.com/pabloalvarez99/cauce)

Shows which rivers and ravines run near a town, and tests a flood model against real past floods. It is not a hazard warning, and [the test it failed](https://github.com/pabloalvarez99/cauce#the-test-it-failed) comes first in its README. `Rust` `WebAssembly` `TypeScript`

<img src="assets/cauce-town.png" width="440" alt="cauce showing Chañaral: official and computed watercourses over contour lines and census blocks, with the caveat that the line may be off">

### [pirca](https://github.com/pabloalvarez99/pirca)

Lets an AI agent run a command without touching your real files until you approve the result. `Rust` `Linux namespaces` `seccomp` `Landlock`

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/pirca-dark.svg">
  <img src="assets/pirca-light.svg" width="600" alt="Terminal session: pirca runs rm -rf inside a workspace, the real files stay, and pirca undo reverts the step">
</picture>

### [production-rag](https://github.com/pabloalvarez99/production-rag)

Answers questions from your documents, cites the passages it used, and refuses when the evidence is missing. `Python` `FastAPI` `Qdrant`

<img src="assets/rag-refusal.png" width="600" alt="production-rag refusing to answer a question its documents do not support">

<sub>A refusal in the free demo mode, which uses a fake model and no API key.</sub>

## Tools for people

Five open projects about water, air, heat and ground in Chile.

| Project | The question it looks at |
| --- | --- |
| [cauce](https://github.com/pabloalvarez99/cauce) | Which watercourses pass near my town? |
| [bruma](https://github.com/pabloalvarez99/bruma) | What do I do about wood smoke in Temuco tonight? |
| [abrigo](https://github.com/pabloalvarez99/abrigo) | Where does my home lose its heat? |
| [riegocero](https://github.com/pabloalvarez99/riegocero) | How much should I water today? |
| [suelovivo](https://github.com/pabloalvarez99/suelovivo) | How much is the ground under my city moving? The viewer shows a simulation for now. |

Each README states its limits. Read them before relying on any of these.

## How I work

I run several coding agents in parallel, each in its own git worktree. The one that writes a change never approves it: another agent reads it and CI has to pass. The launch, ownership and memory scripts are public in [agent-fleet-kit](https://github.com/pabloalvarez99/agent-fleet-kit).

On the private SAFEDIPRO repository, measured on 2026-12-07: 2,794 pull requests merged in 82 days (GitHub API, merge-train PRs excluded).

## Contact

I'm open to AI Engineer roles: remote anywhere, or hybrid and on-site in Santiago. Write to me on [LinkedIn](https://www.linkedin.com/in/pablo-figueroa-alvarez) or through [my website](https://pablofigueroa.vercel.app/).
