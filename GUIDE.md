# Operating guide

## One task across sessions

Run from the checkout for this demo. For real work use the absolute path to gm_work.py from the project directory. Always resume from the same directory where you began.

```powershell
$work = (Resolve-Path tools/gm_work.py).Path
Set-Location "$HOME\godmode-demo"
$task = (python $work begin codex . | ConvertFrom-Json).task
@{objective="Write a welcome page"; progress="Draft ready"; evidence="Opened locally"; next="Check keyboard navigation"; blocker="None"} | ConvertTo-Json -Compress | python $work save $task
python $work status
python $work resume $task
python $work log $task skill accessibility pass
python $work stats
python $work finish $task
Set-Location (Split-Path (Split-Path $work))
```

Replace the sample evidence with actual results. Use narrower targets such as src/header when sharing a project. Claims coordinate participating agents only. They expire after eight hours and renew on save. Finish removes the checkpoint. Save durable outcomes in the vault first. The database stores plaintext summaries and hashed paths. Keep sensitive details out.

## Optional agent hooks

Run `python gm.py hooks`. Review the two JSON examples in ~/.godmode-kit. They contain absolute commands for this checkout. Keep the checkout trusted and review updates before running hooks. Back up your client settings. Merge only desired events into the existing hooks object in ~/.codex/hooks.json or ~/.claude/settings.json. Never replace the whole settings file. Review any client trust prompt. If paths change, move the old examples aside and regenerate.

**PreCompact** freezes the last manually saved checkpoint for a single matching active task. It does not summarize an unsaved conversation. Use `python tools/gm_work.py resume TASK_ID --frozen` from the original directory. If your client lacks compatible hooks, use save and resume manually.

**SessionStart** enables optional Windows T3 history for Codex. Skip this event if prior messages must stay out of model requests. The hook can include text from previous local T3 and Codex sessions in a new model request. Filtering is best effort. Use only trusted, single-user projects.

1. Create a disposable T3 project. Find its project UUID in T3 project metadata or thread listing. Use the project ID, never a thread ID.
2. Run `python gm.py chat link "C:\path\to\project" PROJECT_UUID` with real values. Use one folder per project. Review ~/.godmode-kit/routes.json locally.
3. Run `python gm.py chat status`. This reports local routing and pause state only. Check that the SessionStart hook is installed separately.
4. In a disposable conversation leave a harmless unique phrase. Start a new Codex thread in that project and ask for the phrase. Repeat in an unrelated project and confirm it is absent.
5. Use `python gm.py chat pause` or `python gm.py chat resume`. Remove a mapping by editing the local JSON array with clients closed.

The adapter targets the Windows T3 Code Beta layout under AppData/Local/Programs/t3code and the optional npm Windows Codex binary described in tools/t3_context.py. Client paths and internal interfaces can change. It skips ambiguous activity or unsupported clients silently. Excerpts contain up to six messages within 4,000 UTF-8 bytes before the explanatory wrapper. No cloud ChatGPT sync. If the smoke test fails, use the Markdown handoff.

## Build your own tool stack

The core works offline. Use the following as a menu, not a requirement. Install from the publisher, authenticate with your own account, review permissions and test on a sample project before granting access to real data. Log versions and results in brain/SKILLS_CURATED.md.

| Layer | Options | First check |
| --- | --- | --- |
| Coding | T3 Code, Codex, Claude Code | Read only the demo handoff |
| Memory | Obsidian, optional vault-scoped Obsidian MCP | Find one demo note |
| Documentation | Context7, official docs | Check a specific installed library version |
| Research | Firecrawl | Extract a public sample page |
| Code navigation | Morph, local text search | Locate a known function |
| Browser | Playwright, Chrome DevTools | Check a local page in a clean browser profile |
| Design | Figma, Taste, accessibility review | Compare a demo layout at two widths |
| Engineering | Superpowers, test-driven development, Vibe Security, skill inspection | Review source and exercise one failing test |
| Delivery | GitHub, Vercel, Netlify | Read a sandbox repository or preview status |
| Data and commerce | Supabase, Shopify, Sanity | Use a sandbox with minimal read permissions |
| Productivity | Google Drive, Gmail, Calendar | Use a test document and avoid send permissions |

Never paste tokens into prompts or commit MCP settings containing credentials. Disable unused integrations. For new skills inspect the exact version outside active skill folders, scan dependencies and review scripts before enabling. Some services charge for use.

## Private backup and recovery

Keep backups separate from the public clone. Verify your GitHub account, enable private access and review all files first. A private Git repository is not encrypted secret storage. The following first-time example assumes GitHub CLI and Gitleaks are installed, a new vault, and no existing repository in its parents. Stop on any error.

```powershell
Set-Location "$HOME\GodMode-Brain"
git init -b main
git add -- .gitignore .godmode-kit PROJECT_REGISTRY.md brain projects
git diff --cached --stat
gitleaks git --staged --redact
```

Review the staged diff privately. Only after approval, create a new **private** repository. Never use the starter remote.

```powershell
git commit -m "chore: initial private notes"
gh repo create my-private-godmode --private --source=. --remote=origin
gh repo view --json isPrivate,nameWithOwner
```

Confirm the owner and private flag before pushing. Then run `git push -u origin main`. From the starter checkout run `python gm.py backup` to check the remote branch against the clean local vault. This check never pushes and does not verify remote visibility. For later backups review and scan selected changes before committing and pushing. No automatic schedule is installed.

For a recovery drill clone the private remote into a new temporary directory and compare a handoff with the live note using `git diff --no-index --ignore-space-at-eol`. Preserve newer edits. Ignored files, local routes and task checkpoints require separate protected storage.
