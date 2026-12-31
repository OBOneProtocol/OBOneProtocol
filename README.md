<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
    <img src="assets/header-light.svg" alt="Jesse / O-B-ONE. AI automation and cloud, built on 4+ years of enterprise service desk work. Tested upstream fixes, human in the lead, evidence before claims." width="880">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/OBOneProtocol/OBOneProtocol/output/impact-dark.svg">
    <img src="https://raw.githubusercontent.com/OBOneProtocol/OBOneProtocol/output/impact-light.svg" alt="Impact, rebuilt daily from GitHub: merged upstream pull requests, projects with my merged fixes, GitHub stars on those projects, and fixes in review" width="880">
  </picture>
</p>

<p align="center">
  <b>Open to</b> AI automation, cloud and technical support roles · Los Angeles / Long Beach area or remote<br><br>
  <a href="https://oboneprotocol.github.io"><img src="https://img.shields.io/badge/Portfolio-0d1117?style=flat&logo=githubpages&logoColor=white" height="20" alt="Portfolio site"></a>
  <a href="https://www.linkedin.com/in/oboneprotocol"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat&logo=linkedin&logoColor=white" height="20" alt="LinkedIn profile"></a>
</p>

The service desk taught me that a failure people can see is easier to fix than
one that stays hidden. I build AI automation and cloud tooling on that idea.
I designed and run the multi-agent system I work with: I set the scope, decide
what it can touch, and review and sign off on everything that goes out under
my name.

Start here: a service desk prototype, a planner that runs in your browser, and a fix the maintainers merged.
[tierline](https://github.com/OBOneProtocol/tierline) · [payoffpath demo](https://oboneprotocol.github.io/payoffpath/) · [career-ops #8378](https://github.com/career-ops-hq/career-ops/pull/8378)

<!-- play:start -->
## Take me apart

Every part of this machine is something I do. Pick a part to see the work behind it, or [take it apart by hand](https://oboneprotocol.github.io/#workshop) on my site.

<p align="center"><picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme:dark)" srcset="assets/play/machine-wait-still.png"><source media="(prefers-reduced-motion: reduce)" srcset="assets/play/machine-wait-still-light.png"><source media="(prefers-color-scheme: dark)" srcset="assets/play/machine-wait.gif"><img src="assets/play/machine-wait-light.gif" alt="A machine drawn in light comes apart into seven parts, then closes again." width="880"></picture></p>

<p align="center"><a href="play/proof.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/play/part-proof.svg"><img src="assets/play/part-proof-light.svg" alt="Proof" width="170"></picture></a> <a href="play/open-source.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/play/part-open-source.svg"><img src="assets/play/part-open-source-light.svg" alt="Open source" width="170"></picture></a> <a href="play/gate.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/play/part-gate.svg"><img src="assets/play/part-gate-light.svg" alt="Approval gate" width="170"></picture></a> <a href="play/core.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/play/part-core.svg"><img src="assets/play/part-core-light.svg" alt="AI core" width="170"></picture></a><br><a href="play/automation.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/play/part-automation.svg"><img src="assets/play/part-automation-light.svg" alt="Automation" width="170"></picture></a> <a href="play/cloud.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/play/part-cloud.svg"><img src="assets/play/part-cloud-light.svg" alt="Cloud and systems" width="170"></picture></a> <a href="play/service-desk.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/play/part-service-desk.svg"><img src="assets/play/part-service-desk-light.svg" alt="Service desk" width="170"></picture></a></p>
<!-- play:end -->

<!-- projects:start -->
## Projects I built

Small tools I designed and built end to end, each with tests and its limits written down.

<p align="center">
  <a href="https://github.com/OBOneProtocol/llmops-infra-guide"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/project-llmops-infra-guide-dark.svg">
    <img src="assets/project-llmops-infra-guide-light.svg" alt="llmops-infra-guide, Public. dockergen: writes a Dockerfile with a local model, and docker build decides if it worked. A failed build sends its last 40 lines back for the next attempt. Refuses risky Dockerfiles (remote ADD, --mount, custom frontends). No dependencies to run; 101 offline tests on Python 3.11 to 3.14. Built with Python, Docker, Ollama, pytest, GitHub Actions." width="880">
  </picture></a><br>
  <sup><a href="https://github.com/OBOneProtocol/llmops-infra-guide"><b>llmops-infra-guide</b></a>: try the retry loop with no model or Docker using --replay. Limits are listed in the README.</sup><br>
  <a href="https://github.com/OBOneProtocol/llmops-infra-guide/actions/workflows/tests.yml"><img src="https://github.com/OBOneProtocol/llmops-infra-guide/actions/workflows/tests.yml/badge.svg" height="20" alt="llmops-infra-guide CI status"></a>
  <img src="https://img.shields.io/github/license/OBOneProtocol/llmops-infra-guide?style=flat" height="20" alt="llmops-infra-guide license">
  <img src="https://img.shields.io/badge/Python-3.11_to_3.14-3776AB?style=flat&logo=python&logoColor=white" height="20" alt="llmops-infra-guide runtime: Python 3.11 to 3.14">
</p>

<p align="center">
  <a href="https://github.com/OBOneProtocol/tierline"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/project-tierline-dark.svg">
    <img src="assets/project-tierline-light.svg" alt="tierline, Public. IT service desk: AI works the ticket, a person approves anything touching an account. Password, access and MFA changes always wait for a person. Holds injected and zero-width-disguised requests for sign-off. 57 tests on Node 22 and 24, zero dependencies. Built with Node.js, JavaScript, node:test, GitHub Actions, LLMs." width="880">
  </picture></a><br>
  <sup><a href="https://github.com/OBOneProtocol/tierline"><b>tierline</b></a>: npm run demo seeds a made-up queue on 127.0.0.1. A prototype, with its limits in the README.</sup><br>
  <a href="https://github.com/OBOneProtocol/tierline/actions/workflows/ci.yml"><img src="https://github.com/OBOneProtocol/tierline/actions/workflows/ci.yml/badge.svg" height="20" alt="tierline CI status"></a>
  <img src="https://img.shields.io/github/license/OBOneProtocol/tierline?style=flat" height="20" alt="tierline license">
  <img src="https://img.shields.io/badge/Node-%3E%3D22-339933?style=flat&logo=nodedotjs&logoColor=white" height="20" alt="tierline runtime: Node &gt;=22">
</p>

<p align="center">
  <a href="https://github.com/OBOneProtocol/payoffpath"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/project-payoffpath-dark.svg">
    <img src="assets/project-payoffpath-light.svg" alt="payoffpath, Public. Debt payoff planner that runs in the browser: no accounts, no server, no bank connections. Compares avalanche and snowball by payoff date and total interest. Data stays in the browser; a test fails on any network call. 86 tests on Node 22; build check blocks remote URLs and trackers. Built with React 19, TypeScript, Vite, Recharts, Vitest." width="880">
  </picture></a><br>
  <sup><a href="https://github.com/OBOneProtocol/payoffpath"><b>payoffpath</b></a>: Opens on made-up sample debts, and one control deletes everything saved. Estimates, not financial advice.</sup><br>
  <a href="https://github.com/OBOneProtocol/payoffpath/actions/workflows/ci.yml"><img src="https://github.com/OBOneProtocol/payoffpath/actions/workflows/ci.yml/badge.svg" height="20" alt="payoffpath CI status"></a>
  <img src="https://img.shields.io/github/license/OBOneProtocol/payoffpath?style=flat" height="20" alt="payoffpath license">
  <img src="https://img.shields.io/badge/Node-22-339933?style=flat&logo=nodedotjs&logoColor=white" height="20" alt="payoffpath runtime: Node 22">
</p>

<p align="center">
  <a href="https://github.com/OBOneProtocol/yourcall"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/project-yourcall-dark.svg">
    <img src="assets/project-yourcall-light.svg" alt="yourcall, Public. Runs one coding-agent task and waits for a typed yes before anything that changes or costs. No countdown, no approve-all, no timeout: an idle run just waits. Ctrl+C ends the agent's whole process tree within 5 seconds. 150 tests on Node 22 and 24, zero runtime dependencies. Built with Node.js, JavaScript, node:test, Claude Code hooks, GitHub Actions." width="880">
  </picture></a><br>
  <sup><a href="https://github.com/OBOneProtocol/yourcall"><b>yourcall</b></a>: the Claude Code adapter is checked per version; results are in docs/SPIKE-RESULTS.md. Limits are listed in the README.</sup><br>
  <a href="https://github.com/OBOneProtocol/yourcall/actions/workflows/test.yml"><img src="https://github.com/OBOneProtocol/yourcall/actions/workflows/test.yml/badge.svg" height="20" alt="yourcall CI status"></a>
  <img src="https://img.shields.io/github/license/OBOneProtocol/yourcall?style=flat" height="20" alt="yourcall license">
  <img src="https://img.shields.io/badge/Node-%3E%3D22-339933?style=flat&logo=nodedotjs&logoColor=white" height="20" alt="yourcall runtime: Node &gt;=22">
</p>
<!-- projects:end -->

## Upstream contributions

Each fix starts from a reproduction and lands with a regression test. The
table rebuilds itself from GitHub, and the badges show live state.

<!-- contributions:start -->
<!-- merged: Zaneris/passenger#3188 career-ops-hq/career-ops#3591 career-ops-hq/career-ops#3711 career-ops-hq/career-ops#7098 career-ops-hq/career-ops#7800 career-ops-hq/career-ops#8378 career-ops-hq/career-ops#8778 career-ops-hq/career-ops#8791 career-ops-hq/career-ops#8793 career-ops-hq/career-ops#9240 career-ops-hq/career-ops#9241 conductor-oss/conductor#1831 eugenioenko/ttt#1601 vercel-labs/agent-browser#2737 we-promise/sure#5038 we-promise/sure#6692 -->
<table>
<tr><th align="left">Project</th><th align="left">Pull request</th><th align="left">What changed for users</th></tr>
<tr><td rowspan="11" valign="top"><img src="https://github.com/career-ops-hq.png?size=40" width="20" height="20" alt="career-ops-hq avatar"> <a href="https://github.com/career-ops-hq/career-ops"><b>career-ops</b></a><br><img src="https://img.shields.io/github/stars/career-ops-hq/career-ops?style=flat&label=stars&logo=github&color=555" height="20" alt="career-ops GitHub stars"><br><sub>On the project's Contributor team since November 2026.</sub></td><td valign="top" nowrap><a href="https://github.com/career-ops-hq/career-ops/pull/9241"><b>#9241</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/career-ops-hq/career-ops/9241?style=flat&label=PR" height="20" alt="PR #9241 live state"></td><td valign="top">Interview-prep progress the viewer could load was refused on every edit once it passed 2 MiB. The save limit now matches what the route keeps, and anything over it gets a clear 413 instead of a misleading error.</td></tr>
<tr><td valign="top" nowrap><a href="https://github.com/career-ops-hq/career-ops/pull/8778"><b>#8778</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/career-ops-hq/career-ops/8778?style=flat&label=PR" height="20" alt="PR #8778 live state"></td><td valign="top">A job link found outside the scanner can now be pasted on the Pipeline page and goes through the scanner's own path, with nothing fetched. Explore no longer counts postings already in the pipeline as new.</td></tr>
<tr><td valign="top" nowrap><a href="https://github.com/career-ops-hq/career-ops/pull/9240"><b>#9240</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/career-ops-hq/career-ops/9240?style=flat&label=PR" height="20" alt="PR #9240 live state"></td><td valign="top">A CV larger than the save limit could be opened but never saved, because every save resent the old text for conflict checks. Saves now name the version they started from by its SHA-256 hash.</td></tr>
<tr><td valign="top" nowrap><a href="https://github.com/career-ops-hq/career-ops/pull/8793"><b>#8793</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/career-ops-hq/career-ops/8793?style=flat&label=PR" height="20" alt="PR #8793 live state"></td><td valign="top">A new user who cloned the repo and opened the CLI saw an empty prompt, and a greeting didn't start setup. Now it does, a profile copied from the example is flagged, and setup ends by offering a first scan.</td></tr>
<tr><td valign="top" nowrap><a href="https://github.com/career-ops-hq/career-ops/pull/8791"><b>#8791</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/career-ops-hq/career-ops/8791?style=flat&label=PR" height="20" alt="PR #8791 live state"></td><td valign="top">The web API no longer returns a 500 on malformed run-log steps, and a newline in a field can't add a stray heading to the saved log. Request bodies now have a 1 MiB default cap.</td></tr>
<tr><td valign="top" nowrap><a href="https://github.com/career-ops-hq/career-ops/pull/8378"><b>#8378</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/career-ops-hq/career-ops/8378?style=flat&label=PR" height="20" alt="PR #8378 live state"></td><td valign="top">A web unit test batch that runs out of time is now reported as killed after its time budget, not as a failed test, so a slow CI run no longer reads like a broken assertion.</td></tr>
<tr><td valign="top" nowrap><a href="https://github.com/career-ops-hq/career-ops/pull/7800"><b>#7800</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/career-ops-hq/career-ops/7800?style=flat&label=PR" height="20" alt="PR #7800 live state"></td><td valign="top">Windows CI no longer drops approved PRs from the merge queue on a slow child start-up. The per-child test timeout now scales with the suite budget, and a real hang still fails.</td></tr>
<tr><td valign="top" nowrap><a href="https://github.com/career-ops-hq/career-ops/pull/7098"><b>#7098</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/career-ops-hq/career-ops/7098?style=flat&label=PR" height="20" alt="PR #7098 live state"></td><td valign="top">The updater no longer says "up to date" when the commit lookup fails, such as on an API rate limit. It reports drift, and a test stubs the failed lookup.</td></tr>
<tr><td valign="top" nowrap><a href="https://github.com/career-ops-hq/career-ops/pull/3711"><b>#3711</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/career-ops-hq/career-ops/3711?style=flat&label=PR" height="20" alt="PR #3711 live state"></td><td valign="top">The doctor command detects project-scoped Playwright MCP installs, resolving config in precedence order.</td></tr>
<tr><td valign="top" nowrap><a href="https://github.com/career-ops-hq/career-ops/pull/3591"><b>#3591</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/career-ops-hq/career-ops/3591?style=flat&label=PR" height="20" alt="PR #3591 live state"></td><td valign="top">Compressing a prompt to fit the context budget can no longer drop the rules for where user data and the tracker live, and prompt assembly works when called with no options. Regression tests cover both.</td></tr>
<tr><td valign="top" nowrap><a href="https://github.com/career-ops-hq/career-ops/pull/8792"><b>#8792</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/career-ops-hq/career-ops/8792?style=flat&label=PR" height="20" alt="PR #8792 live state"></td><td valign="top">The capture server printed its full token on every start and committed each capture to the user's repo by default. Now the full token prints only on the first run, the token file is owner-only, and commits are opt-in.</td></tr>
<tr><td valign="top"><img src="https://github.com/conductor-oss.png?size=40" width="20" height="20" alt="conductor-oss avatar"> <a href="https://github.com/conductor-oss/conductor"><b>conductor</b></a><br><img src="https://img.shields.io/github/stars/conductor-oss/conductor?style=flat&label=stars&logo=github&color=555" height="20" alt="conductor GitHub stars"></td><td valign="top" nowrap><a href="https://github.com/conductor-oss/conductor/pull/1831"><b>#1831</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/conductor-oss/conductor/1831?style=flat&label=PR" height="20" alt="PR #1831 live state"></td><td valign="top">The MySQL queue keeps its unack sweep scheduled after a failed run, so a dropped DB connection no longer strands workflows until restart.</td></tr>
<tr><td rowspan="3" valign="top"><img src="https://github.com/we-promise.png?size=40" width="20" height="20" alt="we-promise avatar"> <a href="https://github.com/we-promise/sure"><b>sure</b></a><br><img src="https://img.shields.io/github/stars/we-promise/sure?style=flat&label=stars&logo=github&color=555" height="20" alt="sure GitHub stars"></td><td valign="top" nowrap><a href="https://github.com/we-promise/sure/pull/6692"><b>#6692</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/we-promise/sure/6692?style=flat&label=PR" height="20" alt="PR #6692 live state"></td><td valign="top">Details in the pull request.</td></tr>
<tr><td valign="top" nowrap><a href="https://github.com/we-promise/sure/pull/5038"><b>#5038</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/we-promise/sure/5038?style=flat&label=PR" height="20" alt="PR #5038 live state"></td><td valign="top">Rotating the Brandfetch client ID in settings repairs every stored merchant and security logo, with no data backfill.</td></tr>
<tr><td valign="top" nowrap><a href="https://github.com/we-promise/sure/pull/6679"><b>#6679</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/we-promise/sure/6679?style=flat&label=PR" height="20" alt="PR #6679 live state"></td><td valign="top">Details in the pull request.</td></tr>
<tr><td valign="top"><img src="https://github.com/Zaneris.png?size=40" width="20" height="20" alt="Zaneris avatar"> <a href="https://github.com/Zaneris/passenger"><b>passenger</b></a><br><img src="https://img.shields.io/github/stars/Zaneris/passenger?style=flat&label=stars&logo=github&color=555" height="20" alt="passenger GitHub stars"></td><td valign="top" nowrap><a href="https://github.com/Zaneris/passenger/pull/3188"><b>#3188</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/Zaneris/passenger/3188?style=flat&label=PR" height="20" alt="PR #3188 live state"></td><td valign="top">Define Step now writes a definition that binds its own step, even when the text ends in $ or starts with ^. Before, Reqnroll could read it the wrong way and leave the step undefined. Tests cover all four snippet styles.</td></tr>
<tr><td valign="top"><img src="https://github.com/eugenioenko.png?size=40" width="20" height="20" alt="eugenioenko avatar"> <a href="https://github.com/eugenioenko/ttt"><b>ttt</b></a><br><img src="https://img.shields.io/github/stars/eugenioenko/ttt?style=flat&label=stars&logo=github&color=555" height="20" alt="ttt GitHub stars"></td><td valign="top" nowrap><a href="https://github.com/eugenioenko/ttt/pull/1601"><b>#1601</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/eugenioenko/ttt/1601?style=flat&label=PR" height="20" alt="PR #1601 live state"></td><td valign="top">New untitled files follow the editor's insertSpaces and tabSize settings, checked against the built binary.</td></tr>
<tr><td rowspan="2" valign="top"><img src="https://github.com/vercel-labs.png?size=40" width="20" height="20" alt="vercel-labs avatar"> <a href="https://github.com/vercel-labs/agent-browser"><b>agent-browser</b></a><br><img src="https://img.shields.io/github/stars/vercel-labs/agent-browser?style=flat&label=stars&logo=github&color=555" height="20" alt="agent-browser GitHub stars"><br><sub>My fix was folded into a maintainer PR, with co-author credit.</sub></td><td valign="top" nowrap><a href="https://github.com/vercel-labs/agent-browser/pull/2737"><b>#2737</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/vercel-labs/agent-browser/2737?style=flat&label=PR" height="20" alt="PR #2737 live state"><br><sub>co-author, from my <a href="https://github.com/vercel-labs/agent-browser/pull/2549">#2549</a></sub></td><td valign="top">frame "#selector" resolves cross-origin iframes, covered by an end-to-end test in real Chrome.</td></tr>
<tr><td valign="top" nowrap><a href="https://github.com/vercel-labs/agent-browser/pull/2904"><b>#2904</b></a><br><img src="https://img.shields.io/github/pulls/detail/state/vercel-labs/agent-browser/2904?style=flat&label=PR" height="20" alt="PR #2904 live state"></td><td valign="top">The installer compared Chrome build folders as text, so an older build could be picked over a newer one. Versions are now compared as numbers, with a unit test for the order.</td></tr>
</table>
<!-- contributions:end -->

## Tools I work with

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white" height="20" alt="Python">
  <img src="https://img.shields.io/badge/TypeScript-3178C6?style=flat&logo=typescript&logoColor=white" height="20" alt="TypeScript">
  <img src="https://img.shields.io/badge/Node.js-339933?style=flat&logo=nodedotjs&logoColor=white" height="20" alt="Node.js">
  <img src="https://img.shields.io/badge/C-00599C?style=flat&logo=c&logoColor=white" height="20" alt="C">
  <img src="https://img.shields.io/badge/Bash-4EAA25?style=flat&logo=gnubash&logoColor=white" height="20" alt="Bash">
  <img src="https://img.shields.io/badge/AWS-232F3E?style=flat&logo=amazonwebservices&logoColor=white" height="20" alt="AWS">
  <img src="https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white" height="20" alt="Docker">
  <img src="https://img.shields.io/badge/Playwright-2EAD33?style=flat&logo=playwright&logoColor=white" height="20" alt="Playwright">
  <img src="https://img.shields.io/badge/Claude_Code-D97757?style=flat&logo=anthropic&logoColor=white" height="20" alt="Claude Code">
  <img src="https://img.shields.io/badge/Copilot_CLI-24292F?style=flat&logo=githubcopilot&logoColor=white" height="20" alt="Copilot CLI">
</p>

<details>
<summary><b>What I work on</b></summary>
<br>

- **Supervised agent systems.** Permission boundaries for agent actions,
  failures that recover or halt in a known state, and approval gates with a
  report for every run.
- **Upstream fixes.** Reproduce the issue, confirm it is unclaimed and wanted,
  follow the project's contribution and AI policies, then write the failing
  test before the code.
- **Cloud and defensive security.** Container build pipelines, AWS reliability,
  and hardening against prompt injection, over-privileged CI tokens and
  unpinned dependencies.

</details>

<details>
<summary><b>The system I built</b></summary>
<br>

I designed and built this system: a lead orchestrator with specialist roles,
running on Claude Code and Copilot CLI, among other tools. I modeled its
operating rules on IT service management.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/system-dark.svg">
    <img src="assets/system-light.svg" alt="Flow diagram: I brief a personal agent, which briefs a lead orchestrator. The orchestrator hands work to specialist roles (build and test, security review, reproduction, product and content). Results come back through the orchestrator to the personal agent, which presents them for approval; approved work goes back to the specialists to finish." width="880">
  </picture>
</p>

- **Human in the lead.** Pull requests, public posts and anything that spends
  money wait for my approval of the exact item.
- **Independent verification.** The final reviewer reruns the tests and reads
  the diff. Another agent's summary is not evidence.
- **Examined fixes, not blind retries.** Each attempt records what failed, the
  likely cause and what the next one changes, up to three. Then it escalates.
- **Resumable take-over.** A person can stop any run and pick it up at the same
  step, with its session intact.

</details>

## Engineering principles

- A bug report becomes a failing test before it becomes a diff.
- A mismatch between code and docs may be intentional, so I ask the
  maintainers before changing either.
- External actions are non-idempotent until proven otherwise: gate them, don't
  retry them.
- Decisions are written down, dated, and revised when they prove wrong.

## Activity

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/OBOneProtocol/OBOneProtocol/output/github-contribution-grid-snake-dark.svg">
    <img src="https://raw.githubusercontent.com/OBOneProtocol/OBOneProtocol/output/github-contribution-grid-snake.svg" alt="My GitHub contribution graph for the last year, with a snake eating the days I contributed" width="880">
  </picture>
</p>

<!-- Commit hook: scripts/hooks/commit-msg rejects tool co-author and "Generated with" lines; enable it with ln -s ../../scripts/hooks/commit-msg .git/hooks/commit-msg -->
