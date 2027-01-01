# Accounts and rewards

A learner can create a local account with its own progress, set the name on their certificates, and log in and out. Guests share one separate history.

## Sub-features

- `account-signup` creates an account and rejects passwords that do not match.
- `account-separate` keeps account and guest progress apart.
- `account-cert-name` saves the certificate name.
- `account-session` logs out and back in with progress intact.

## How to get to it (user POV)

- Choose **Log in** in the header, then **Create an account**.
- Choose **Navigation**, then **Create account**.
- Choose the XP score in the header to open **Rewards**.
- Choose the initial in the header to open the profile.

## Driving it with agent-browser

Preconditions: a new run where the guest has finished the Docker Compose topic and has `15 XP`. Follow [Roadmap](roadmap.md) up to **Finish it**.

- **Open.** Run `agent-browser open $URL/login`, `agent-browser find role link click --name "Create an account"`, then `agent-browser wait --url "**/signup"`.
- **Mismatch.** Run `agent-browser fill "input[name=name]" "Test Learner"`, `agent-browser fill "input[name=email]" "learner@example.test"`, `agent-browser fill "input[name=password]" "practice-only"` and `agent-browser fill "input[name=confirm]" "different"`. Run `agent-browser find role button click --name "Sign up"`, then `agent-browser wait --text "Passwords do not match."`. The name and email are still filled in.
- **Sign up.** Fill `password` and `confirm` with `practice-only`. Run `agent-browser find role button click --name "Sign up"`, then `agent-browser wait --url "**/rewards"`. The header reads `0 XP`, not the guest's `15 XP`.
- **Certificate name.** Run `agent-browser fill "#learner-name" "Learner Example"`, `agent-browser find role button click --name "Save"`, then `agent-browser open $URL/rewards`. `agent-browser get value "#learner-name"` prints `Learner Example`.
- **Log out.** Run `agent-browser find role link click --name "Profile for Test Learner"`, `agent-browser wait --url "**/account"`, `agent-browser find role button click --name "Log out"`, then `agent-browser wait --url "**/home"`. The header reads `15 XP` again.
- **Log in.** Run `agent-browser open $URL/login`, fill `email` and `password`, run `agent-browser find role button click --name "Log in"`, then `agent-browser wait --fn "document.querySelector('#nav-xp').textContent === '0 XP'"`. The header has `Profile for Test Learner`.
- **Proof.** Run `agent-browser screenshot $EVIDENCE/account-rewards.png` on `/rewards` after you save the name.

## Gotchas

- `curl` has no session cookie and always sees the guest. To read the account's data, run `agent-browser eval "fetch('/api/me').then(r => r.text())"`.
- Accounts exist only in the run's data folder. Use made-up details, never a real person's.
