# Installation and sharing

[Français](INSTALLATION.md) · **English**

Replace `user@mon-serveur` with your SSH access. Each block states which machine to run it on.

## Server prerequisites
- Linux (for example Ubuntu 20.04 or Debian 10 at minimum), x64 or ARM64, 4 GB of RAM or more, internet access.
- `git`, `python3`, `tmux`.
- A dedicated user, without administrator rights.
- A Claude access that provides the Sonnet 5.5 and Fable 5.2 models. Without Fable, set `model: claude-sonnet-5-5` in `.claude/agents/ceo.md`.

## 1. Get the harness onto your server
**From GitHub (the simplest way)**, on the server:
```bash
git clone https://github.com/pejmang/Claude-harnais-Maker.git ~/harnais-startup
```
Then go to section 2.

**Variant without GitHub.** A Git repository hosted on your own server is enough, with no third-party service.

On the **server**, create the central repository:
```bash
git init --bare ~/depots/harnais-startup.git
```

On your **workstation**, in the `harnais-startup/` folder:
```bash
git remote add serveur user@mon-serveur:depots/harnais-startup.git
```

```bash
git push -u serveur main
```

On the **server**, create the working copy:
```bash
git clone -b main ~/depots/harnais-startup.git ~/harnais-startup
```

## 2. Install Claude Code (server)
```bash
curl -fsSL https://claude.ai/install.sh | bash
```

```bash
claude --version && claude doctor
```

If `claude` is not found, open a new terminal or follow the installer's message about the `PATH`.

## 3. Check the harness (server)
```bash
cd ~/harnais-startup/outils && python3 -m unittest test_calcul_financier
```

The expected output ends with `OK`.

## 4. Launch (server)
```bash
tmux new -s harnais
```

```bash
cd ~/harnais-startup && claude
```

1. Sign in. If no browser opens, press `c`, open the copied address on your workstation, then paste the requested code.
2. Check with `/agents` that the 8 agents are present.
3. Choose Sonnet 5.5, high effort, then type `/lancer`.

Leave without stopping the run: `Ctrl+b` then `d`. Come back:
```bash
tmux attach -t harnais
```

A permission request puts the step concerned on hold until you answer.

## 5. Update
On the **workstation**, after changing the harness:
```bash
git add -A && git commit -m "Mise à jour du harnais"
```

```bash
git push origin main
```
With the variant without GitHub, replace `origin` with `serveur`. Before any push to a public repository, check that no sensitive data has been added.

On the **server**:
```bash
cd ~/harnais-startup && git pull --ff-only
```

Change the harness in one place only (the workstation). The runs in `projets/` are not affected.

## `/harnais` from any folder (optional)
On the machine of your choice, in the copy of the repository, and to be run again after each update:
```bash
python3 outils/installer_global.py
```
Then open a new session and type `/harnais`. Results go to `harnais-projets/` in the current folder: back them up from there. See the [README](README.en.md).

## 6. Retrieve the results of a run
The `projets/` folders do not go through Git. From the **workstation**, with `rsync` installed on both sides:
```bash
rsync -av user@mon-serveur:harnais-startup/projets/ ./projets/
```

Remember to back up `projets/`: Git does not do it.

## 7. Share with other people
- **On your server**: give each person access to the `depots/harnais-startup.git` repository, with their own system account. The Unix permissions on the repository then need to be configured (shared group, `git init --bare --shared=group`).
- **Through a Git host**: create a **private** repository, then add it as a second `remote` and push. Check that it really is private before the first push.
- The Git history contains the name and email address of the commit author.
- Each person uses their own Claude access. Check the terms of your plan before sharing any account.

## Security
- The PO, Tech Lead and Dev agents run commands. The server user must hold no SSH keys or unnecessary cloud credentials, and no real data.
- `/sandbox` isolates commands (`bubblewrap` and `socat` packages). It does not cover the file read and write tools, commands can still read many files, and its network access is restricted by a list that starts empty.
- A dedicated virtual machine or container isolates better.
- Do not use `bypassPermissions` mode on a shared or connected server.
- If `ANTHROPIC_API_KEY` is set and accepted, it takes precedence over the subscription: usage is billed through the API.

## Not supported
- Non-interactive execution (`claude -p`, cron): `/lancer` asks two questions.
- Distribution as a plugin: `CLAUDE.md` would not be loaded and the script paths would need to be adapted.

## References
[Installation](https://code.claude.com/docs/en/setup) · [Sign-in](https://code.claude.com/docs/en/authentication) · [Sandbox](https://code.claude.com/docs/en/sandboxing) · [Plugins](https://code.claude.com/docs/en/plugins)
