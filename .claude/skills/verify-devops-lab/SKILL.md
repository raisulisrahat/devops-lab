---
name: verify-devops-lab
description: Start a disposable DevOps Lab portal, drive it in a browser the way a learner would, and capture evidence. Use to prove a change to the portal (roadmap, lab library, lab workbench, Compose practice, accounts, rewards) works, or to reproduce a portal bug.
---

# Verify DevOps Lab

The portal is a FastAPI app with server-rendered pages, htmx, and a React lab library on `/labs`. Learners use it in a browser. A small CLI (`scripts/run.sh list`, `scripts/run.sh preflight`) shares its database.

Lab VMs sit behind [`Runtime`](../../../apps/controller/devlab/engine/runtime.py). By default this skill runs the whole portal with the tests' `FakeRuntime` in place of Vagrant and VirtualBox, so it works on any computer. A fake VM proves the portal. It proves nothing about a lab's provisioning, checker or solution. For those, follow [Test a lab](../../../docs/operations/00_development.md#test-a-lab) on a real VM.

Run every command from the repository root.

## Set up once per checkout

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r apps/controller/requirements-dev.txt
.venv/bin/python scripts/vendor_assets.py
pnpm --dir web install --frozen-lockfile && pnpm --dir web build
```

Any Python from 3.10 works. On Windows, use `.venv\Scripts\python`. `vendor_assets.py` downloads htmx, Motion and xterm.js so that pages do not wait for a CDN.

Skip the `pnpm` line to test `/labs` without its React client. Learners who never build the client see that version, so a change to `/labs` needs both.

The browser commands use [agent-browser](https://www.npmjs.com/package/agent-browser): `npm i -g agent-browser && agent-browser install`. Another browser tool can use the same roles, names and selectors.

## Launch

```bash
.venv/bin/python .claude/skills/verify-devops-lab/scripts/portal.py start
```

It picks a free port, creates an empty data folder, and returns once the port belongs to its own process, every lab has loaded and the roadmap renders. It prints three values. Set them in the shell that will drive the browser:

```bash
RUN=20270101-210225-64299
URL=http://127.0.0.1:64299
EVIDENCE=~/.devlab-verify/$RUN/evidence
export AGENT_BROWSER_SESSION=$RUN
```

If each of your commands runs in a new shell, set them again every time. Without `AGENT_BROWSER_SESSION` you drive a browser that other agents share.

Add `--port N` for a fixed port. Runs have separate ports, data and browser sessions, so several can run at once.

`start --real-vm` runs `python -m devlab` with Vagrant and VirtualBox. Those VMs belong to the checkout, not to the run. Never choose **Reset lab** or **Destroy** there without the user's permission. Without Vagrant, **Start lab** fails with "Vagrant is missing", which is the correct result.

## Doctor

```bash
.venv/bin/python .claude/skills/verify-devops-lab/scripts/portal.py doctor $RUN
```

Run it first when anything looks wrong. It changes nothing. It exits with 1 if the process is gone, the port belongs to something else, the portal serves another checkout, or a lab failed to load. It also prints which VM and which version of `/labs` you are driving, and whether htmx, Motion and xterm.js load from a CDN. If they do and you are offline, VM buttons and topic dialogs will not respond.

The server does not reload code. After a Python change, stop the run and start another.

## Drive

Open the [feature map](features/README.md), choose the matching file, and follow every entry point it lists. Use roles, names and ids, never coordinates.

`web/e2e/portal.spec.ts` covers many of the same paths. Run it as a regression check with `PATH="$PWD/.venv/bin:$PATH" pnpm --dir web e2e`. It needs port 18923 and Playwright's Chromium. It does not replace driving the change yourself.

## Evidence

Save proof in `$EVIDENCE`:

```bash
agent-browser screenshot $EVIDENCE/<feature>-<step>.png
agent-browser snapshot > $EVIDENCE/<feature>-<step>.txt
```

- Act through the page. Do not call `POST` routes, edit the database, or use the `/_test` route in `web/e2e/serve.py`.
- Capture the state before the action, the action, and the state after it.
- Confirm each saved change in a second place. Reload the page, or read the JSON API: `curl -s $URL/api/labs/<id>`. `curl` has no session cookie, so it shows guest progress only.
- Say which VM you used. Report anything that only a real VM can prove as unverified.
- Attach screenshots to the pull request. Keep them out of Git.

## Clean up

```bash
agent-browser close
.venv/bin/python .claude/skills/verify-devops-lab/scripts/portal.py stop $RUN
```

`stop` ends only the process that this run started and deletes the run's `data` folder. `evidence/`, `server.log` and `run.json` stay in `~/.devlab-verify/$RUN`. Run it after a failed attempt too. If you lost the run name, `ls ~/.devlab-verify` lists them.
