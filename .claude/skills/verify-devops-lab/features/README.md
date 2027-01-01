# DevOps Lab verification map

This folder is the maintained source for verifying what learners see in the portal. Read this page, then follow the file for the feature you changed.

## Baseline

- Start a run with the fake VM, run `doctor`, and set `RUN`, `URL`, `EVIDENCE` and `AGENT_BROWSER_SESSION` as [the skill](../SKILL.md#launch) shows.
- A new run has one guest with 0 XP, no attempts and no accounts. Every recipe assumes this. Start a new run instead of undoing changes.
- Never drive a portal that this run did not start. Port 8800 is usually the user's own.

## Driving conventions

- Commands are literal. Keep names and quotes as written.
- Wait for the expected text or element, never for a fixed time. `wait --text` sees only visible text, so open the right tab first.
- `agent-browser click` can report success before the page responds. The `wait` after it is the assertion.

## Proof and skip reporting

- Name the feature, the sub-feature ID and the entry point with each artifact.
- Report a path you could not reach with the command you tried and what was missing. Do not count it as verified because another entry point worked.

## Feature entry contract

Each file has an H1, one paragraph, and four H2s in this order: `Sub-features`, `How to get to it (user POV)`, `Driving it with agent-browser`, `Gotchas`. Leave implementation details out.

## Features

- [Roadmap](roadmap.md): stages, topics, and the suggested or unfinished lab.
- [Lab library](lab-library.md): search, filters and lab details, with and without the React client.
- [Lab workbench](lab-workbench.md): start, check, stop, resume and reset a lab.
- [Compose practice](compose-practice.md): the browser exercise that needs no VM.
- [Accounts and rewards](accounts-and-rewards.md): sign up, separate progress, certificate name, log in and out.

Not mapped yet: the Linux course (`/linux`, `/roadmaps/linux`), exam objectives (`/certifications`, `/exams`), lab previews, the **Tools**, **VS Code** and **Browser** tabs, **System check** (`/preflight`), and the CLI. Add a file when you change one.
