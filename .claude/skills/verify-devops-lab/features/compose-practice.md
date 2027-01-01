# Compose practice

Compose practice lets a learner repair three Docker Compose settings in the browser. It gives feedback without a VM and never changes attempts or XP.

## Sub-features

- `practice-open` opens the exercise from each entry point.
- `practice-check` counts the correct settings.
- `practice-reset` restores the broken values.
- `practice-isolated` leaves the lab's progress alone.

## How to get to it (user POV)

- Choose **Practice without a VM** on the roadmap.
- Choose **Practice without a VM** on the preview of the Compose lab, `/labs/compose-broken-app/preview`.
- In the Compose lab, choose the **Practice** tab, or **Practice without a VM** in the empty terminal.

## Driving it with agent-browser

Preconditions: a new run.

- **Open.** Run `agent-browser open $URL/`, `agent-browser find role link click --name "Practice without a VM"`, then `agent-browser wait "#practice-pane"`. The address ends in `/labs/compose-broken-app#practice`.
- **Check the broken file.** Run `agent-browser find role button click --name "Check settings"`, then `agent-browser wait --text "0 of 3"`.
- **Repair it.** Run `agent-browser fill "input[name=ports]" "8080:80"`, `agent-browser fill "input[name=bind]" "0.0.0.0"` and `agent-browser fill "input[name=redis]" "redis"`.
- **Check again.** Run `agent-browser find role button click --name "Check settings"`, then `agent-browser wait --text "All three settings are correct"`.
- **Start over.** Run `agent-browser find role button click --name "Start over"`, then `agent-browser get value "input[name=ports]"`. It prints `8080:8080` and the result is empty.
- **No progress.** `agent-browser get text "#nav-xp"` prints `0 XP`. `curl -s $URL/api/labs/compose-broken-app` contains `"progress":"not_started","attempts":0`.
- **Proof.** Run `agent-browser screenshot $EVIDENCE/practice-correct.png` before you start over.

## Gotchas

- The starting values come from the lab's own `docker-compose.yml`. If that file changes, the broken values here change too.
- A correct answer here does not pass the lab. Only **Check my work** does.
