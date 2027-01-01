# Lab library

The lab library lists all 17 labs. A learner can search by text, filter by stage and progress, and read a lab's details before opening it.

## Sub-features

- `library-search` filters by title, summary, ID or tag.
- `library-filter` filters by stage and progress.
- `library-details` expands one lab and keeps it open after a reload.
- `library-empty` explains that nothing matches and can clear the filters.
- `library-server` does the same through page loads when the React client is not built.

## How to get to it (user POV)

- Choose **Labs** in the header.
- Press `/` on any page outside a text field.
- Choose the search icon in the header.
- Open a filtered link such as `/labs?q=redis`.

## Driving it with agent-browser

Preconditions: a new run, and `doctor` prints `/labs     React client`.

- **Shortcut.** Run `agent-browser open $URL/`, `agent-browser press /`, then `agent-browser wait --url "**/labs*"`. The library opens and `agent-browser eval "document.activeElement.name"` prints `q`.
- **Search.** Run `agent-browser wait .library-count`, `agent-browser fill "input[type=search]" "redis"`, then `agent-browser get text .library-count`. It reads `2 of 17 labs`, and the address has `?q=redis`.
- **Stage.** Run `agent-browser select "select[name=stage]" 2`, then `agent-browser get text .library-count`. It reads `1 of 17 labs`.
- **Details.** Run `agent-browser find role button click --name "Details for Fix a broken Docker Compose app"`, then `agent-browser wait "#compose-broken-app"`. The summary, hardware and **Open lab** appear.
- **Reload.** Run `agent-browser reload`, then `agent-browser wait "#compose-broken-app"`. The search, the stage and the open details are still there.
- **No match.** Run `agent-browser fill "input[type=search]" "volcano"`, then `agent-browser wait --text "No labs match"`.
- **Clear.** Run `agent-browser find role button click --name "Clear filters"`, then `agent-browser wait --text "17 of 17 labs"`.
- **Proof.** Run `agent-browser screenshot $EVIDENCE/library-details.png` while the details are open.

Without the React client, `doctor` prints `/labs     server-rendered` and the controls differ:

- **Search.** Run `agent-browser open $URL/labs`, `agent-browser fill "input[type=search]" "redis"`, `agent-browser find role button click --name "Search"`, then `agent-browser wait --url "**q=redis*"`. `agent-browser get count .library-row` prints `2`.
- **Details.** Run `agent-browser find role link click --name "Details for Fix a broken Docker Compose app"`, then `agent-browser wait --url "**preview=compose-broken-app*"`.

## Gotchas

- The header's search icon is a link that is also named `Search labs`. `find label "Search labs" fill` picks that link, reports success and filters nothing. Use `input[type=search]`.
- **Details** is a button with the React client and a link without it.
- The build output in `static/dist/` is ignored by Git. After a change in `web/src`, run `pnpm --dir web build` again or you will drive the old client.
