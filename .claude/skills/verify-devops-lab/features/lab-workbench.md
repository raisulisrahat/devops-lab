# Lab workbench

The workbench puts a lab's guide beside its terminal. A learner starts the VM, checks their work, earns XP, and can stop, resume or reset the lab.

## Sub-features

- `lab-start` boots the VM and shows its log.
- `lab-check` grades the work, shows each result and awards XP once.
- `lab-stop` shuts the VM down and offers **Resume lab**.
- `lab-reset` restores the starting state after a confirmation and keeps progress.
- `lab-no-vm` explains what is missing when the VM cannot start.

## How to get to it (user POV)

- Choose **Open lab** or **Resume lab** on the roadmap.
- Choose a lab's title or **Open lab** in the library, or **Open lab** on its preview.
- Open `/labs/linux-service-rescue`.

## Driving it with agent-browser

Preconditions: a new run with the fake VM.

- **Open.** Run `agent-browser open $URL/`, `agent-browser find role link click --name "Open lab"`, then `agent-browser wait "#vm-start"`. The status reads `VM offline`.
- **Start.** Run `agent-browser find role button click --name "Start lab"`, then `agent-browser wait "#vm-check"`. `agent-browser get text "#status"` contains `VM running`.
- **Log.** Run `agent-browser wait --fn "document.querySelector('#job [data-job-action=start][data-job-status=succeeded]')"`, `agent-browser click "#tab-logs"`, then `agent-browser wait --text "succeeded"`.
- **Check.** Run `agent-browser find role button click --name "Check my work"`, then `agent-browser wait --text "All checks passed"`. `agent-browser get text "#check-result"` contains `+100 XP earned. +25 XP First-Try Ace bonus.` and the header reads `125 XP`.
- **Saved.** `curl -s $URL/api/labs/linux-service-rescue` contains `"progress":"completed","attempts":1`.
- **Check again.** Run `agent-browser find role button click --name "Check my work"`, then `agent-browser wait --fn "!document.querySelector('#check-result').textContent.includes('XP earned')"`. The header still reads `125 XP`, and the API now has `"attempts":2`.
- **Stop.** Run `agent-browser click "#vm-stop"`, then `agent-browser wait --text "VM stopped"`.
- **Resume.** Run `agent-browser find role button click --name "Resume lab"`, then `agent-browser wait "#vm-check"`.
- **Reset.** Run `agent-browser click "#vm-more"`, `agent-browser click "#vm-reset"`, then `agent-browser dialog accept`. Run `agent-browser wait --fn "document.querySelector('#job [data-job-action=reset][data-job-status=succeeded]')"`, `agent-browser click "#tab-logs"`, then `agent-browser wait --text "restored"`. The log reads `restored`, and the header still reads `125 XP`.
- **No Vagrant.** On a computer without Vagrant, start another run with `--real-vm`, open the same lab and choose **Start lab**. Run `agent-browser click "#tab-logs"`, then `agent-browser wait --text "Vagrant is missing"`. The log links to **Check system requirements**.
- **Proof.** Run `agent-browser screenshot $EVIDENCE/lab-check.png` after the first check.

## Gotchas

- The fake VM passes every check with one result named `A`. It cannot show a failed check, its hint, or the failed connection in the Compose diagram. Use a real VM for those. `web/e2e/portal.spec.ts` covers the diagram with seeded data.
- The fake VM has no shell. The terminal says `cannot open a shell: no VM in tests`. That is expected, and it means terminal input is unverified.
- When a start or reset succeeds, the page switches to **Terminal**. Wait for the action to finish before you open **VM logs**, or the log disappears.
- If you open a lab after an earlier VM action, the portal replaces the VM buttons once just after they appear. A click in that moment does nothing. If the next `wait` times out, take a snapshot and click again.
- **Reset lab** and **Destroy** open a browser confirmation that blocks every other command until you accept or dismiss it.
- All accounts share the VMs. A second account sees a lab that the first one started.
- With a real VM, the first start takes minutes. Watch **VM logs** and raise the timeout with `wait --timeout`.
