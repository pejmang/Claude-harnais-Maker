# Startup harness

[Français](README.md) · **English**

From a market scope to an MVP tested locally, running on its own after 2 questions.

Server installation and sharing: [INSTALLATION.en.md](INSTALLATION.en.md).

> The harness itself (agents, skills, prompts and the files it produces) is written in French. Command names, agent names, file names and labels such as `[ESTIMÉ]` are kept as they appear in the code.

## Three modes
| Command (`/lancer` in this folder, `/harnais` anywhere) | Purpose | Flow |
|---|---|---|
| `/harnais <idea>` (**express**, default) | Decide whether the idea deserves to go further | 2 analysts → CEO → calculation → Challenger → field test, then stop. 5 agents (6 with a correction) |
| `/harnais challenge <slug> <angles>` | Test 1 or 2 angles of a study | 1 analyst per angle → CEO → calculation → Challenger → response note |
| `/harnais complet <idea>` | Go all the way to the MVP | Full flow described below |
| `/harnais reprendre <slug>` | Resume a run | `complet reprendre <slug>` deepens a validated express run |

In express and challenge modes: capped documents (2,000 words at most) with a one-page summary sheet, limited research, a single drafting pass, no panel and no committee, CEO on Sonnet (add `fable` to the request to keep Fable). These budgets are **instructions to the model**, not technical limits.

Benchmarks: the first full run took about 106 minutes, with 36 agents and about 76 million tokens, cache re-reads included, half of which went to an orchestrator launched in an already very long conversation. **Launch the harness in a new session.** For express mode, the target is 35 to 45 minutes and 10 to 15 million tokens: `[ESTIMÉ]` (estimated), not yet measured.

## `/harnais`: from any folder
```bash
python3 outils/installer_global.py
```
This command installs `/harnais` and 8 `harnais-*` agents in `~/.claude` (or `$CLAUDE_CONFIG_DIR`). Then open a new session in the folder of your choice and type `/harnais`, `/harnais <idea>` or `/harnais reprendre <slug>`.

- Results go to `harnais-projets/<slug>/` **in the current folder**, with a `.gitignore` so they are not versioned. Resuming is done from that same folder.
- The agents are instructed not to read or modify the other files in the current folder. This is an instruction, not a technical block: for a first use, prefer an empty folder. A `CLAUDE.md` present in that folder is also loaded and can influence the run.
- This repository remains the source: after a change or a `git pull`, run the installation again. It refuses to overwrite a file it did not create or that was edited by hand.
- Preview: `--dry-run`. Removal: `--uninstall`.

## Usage
1. In the Claude app (Code tab), open a **new session on the `harnais-startup/` folder**.
2. Choose the **Sonnet 5.5, high effort** model for the session (the setting in the `/lancer` skill only applies to the turn that launches it), then the permission mode (see below).
3. Type one of these commands:
   - `/lancer`: the CEO looks for opportunities;
   - `/lancer plateforme de conformité IA pour les PME`: imposed idea (here, "AI compliance platform for SMEs");
   - `/lancer reprendre <slug>`: resume an interrupted run.
4. Answer the 2 questions: geography, then B2B or B2C.
5. Read `projets/<slug>/99-rapport-final.md`.

## Flow of the full mode
```
2 questions
  → Market study (3 specialists in parallel, then synthesis)
  → Opportunities and product concepts (CEO as business developer)
  → Business model (CEO) + financial calculation (script)
  → Simulated panel (20 or 21 fictional buyers) → improved offer
  → Challenger                                  gate: score ≥ 70 and non-eliminating calculation, otherwise stop
  → CEO / CTO / PO committee (2 rounds + decision) gate: GO or NO GO
  → Program (PO) + Architecture (CTO) + Backlog
  → Field test + go-to-market (prepared, for you to execute)
  → Dev: Tech Lead → up to 3 Devs in parallel → review
  → Acceptance (PO) → Final report
```

## Team
| Agent | Model | Effort |
|---|---|---|
| Orchestrator (`/lancer`) | Sonnet 5.5 | high |
| `ceo` | Fable 5.2 | high |
| `analyste-marche`, `challenger`, `cto`, `po`, `techlead` | Sonnet 5.5 | high |
| `dev` | Sonnet 5.5 | medium |
| `acheteur-simule` (one per profile) | Sonnet 5.5 | low |

For a CEO on Sonnet 5.5: in `.claude/agents/ceo.md`, set `model: claude-sonnet-5-5`.

## Permissions and autonomy
The harness does not change any permission setting. In default mode, the app asks for confirmation before writes and commands. To reduce these interruptions, choose a more autonomous mode yourself (for example Auto, if offered) in the mode selector.

The limits in `CLAUDE.md` (no spending, no publishing, no push, no action outside the folder) are **instructions given to the model**, not a sandbox. The devs have access to Bash: keep this folder free of secrets and real data.

## Design choices
- Sub-agents cannot question the user: the questions are asked by `/lancer`.
- The orchestrator launches all agents, including the devs. The Tech Lead and the PO supervise through plans, reviews and acceptance tests.
- The committee is held in written rounds. Agent Teams (direct discussion) are experimental and are not enabled.
- `challenger` prevents the CEO from validating its own business model alone.

## Self-contained operation
The harness needs no other skill or plugin (neither business development nor founder-pack). It requires Claude Code, access to the models above, web search and Python 3 (no package to install).

`/lancer` removes the `Skill` tool from the orchestrator, and the agents do not have it. This removal may end at the next message; the rule written in `CLAUDE.md` continues to apply. Your plugins stay installed and usable in your other sessions.

## Financial calculation
`outils/calcul_financier.py` computes over 36 months (monthly recurring revenue): LTV/CAC, payback period, break-even point, cash requirement, sensitivities. Verdict: `ÉLIMINÉ` (eliminated) if the central LTV/CAC is < 1; `SOUS CONDITIONS` (conditional) if it is < 3, if the low scenario is < 1, without a lasting break-even point or with insufficient cash. Excludes VAT, tax and payment delays.

Tests:
```bash
cd outils && python3 -m unittest test_calcul_financier test_installer_global
```

## Origin
The simulated panel, the critique angles, the offer construction and the preliminary test are inspired by [founder-skill](https://github.com/Jakeschincariol/founder-skill) (MIT license). The texts and the script were rewritten for this harness, which loads nothing from that repository.

## Limits
- The simulated panel is there to find objections; it proves nothing.
- A "validated" business model is validated **on paper**. Only field tests prove demand.
- Development covers the wave 1 MVP, locally, with no production deployment.
- A full run launches many agents: high consumption. Monitor usage on the first try.

## Adding a skill
Create `.claude/skills/<name>/SKILL.md` (`name` and `description` fields), then add `<name>` to the `skills:` list of the relevant agent. Do not set `disable-model-invocation: true` on a skill preloaded by an agent.
