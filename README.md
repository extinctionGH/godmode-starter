# GodMode Starter

A private workspace for your coding agents. Keep project decisions in Markdown, pick up unfinished tasks across sessions, and avoid two agents editing the same files.

**Start with Python 3.11+ and Git.** No package install, API key, subscription or background service is required for the local tools. Windows is the tested platform. T3 chat continuation is optional and Windows-specific.

## First run

Run these from PowerShell. The demo uses an empty folder in your home directory.

```powershell
git clone https://github.com/extinctionGH/godmode-starter.git
cd godmode-starter
python test_setup.py
python gm.py setup
python gm.py doctor
mkdir "$HOME\godmode-demo"
python gm.py project demo "$HOME\godmode-demo"
python gm.py search demo
```

Open **GodMode-Brain** in your home folder as an Obsidian vault, or use any text editor. Start with PROJECT_REGISTRY.md. Set a goal in projects/demo/ONBOARDING.md and a next action in _ACTIVE_SESSION.md.

To connect an agent, open the demo folder in T3 Code, Codex or Claude Code. For this empty demo only, copy the generated local instructions into it.

```powershell
Copy-Item "$HOME\GodMode-Brain\projects\demo\AGENTS.md" "$HOME\godmode-demo"
Copy-Item "$HOME\GodMode-Brain\projects\demo\CLAUDE.md" "$HOME\godmode-demo"
```

Try **“Continue where I left off. Read the project handoff and verify the current state first.”** Grant read access to your notes if your client asks. For a real project, replace demo with a new slug and use the existing folder. Merge guidance into your client's private instructions if the repo is shared. Never overwrite team instructions or commit personal paths.

## What lives where

| Location | Contents |
| --- | --- |
| This checkout | Reusable code, templates and documentation |
| ~/GodMode-Brain | Your own registry, rules, project notes, decisions, plans and handoffs |
| ~/.godmode-kit | Local task database, hook examples and optional chat routes |
| Your code folder | Implementation and tests. Registration leaves it untouched. |

Setup preserves existing notes and refuses to adopt an unrelated vault. Keep this checkout outside the vault. Pull updates here and review template differences manually. To stop using the kit, remove only the hook entries and instructions you added. Keep the two private folders until you have verified your backup.

## Go further

- [Set up checkpoints, T3 chat continuation, tools and private backups](GUIDE.md)
- [Review the shared rules](brain/RULES.md) and [weekly checklist](brain/SYNC_CHECK.md)
- Run `python gm.py --help` and `python tools/gm_work.py --help` for commands.

This is a portable edition. It ships no personal notes, account settings, private project mappings, model access, chat exports or third-party skill bundles. Choose integrations individually. Never put your vault, task database or credentials in a public fork.
