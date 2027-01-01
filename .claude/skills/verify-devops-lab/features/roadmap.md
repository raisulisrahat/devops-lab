# Roadmap

The roadmap shows 11 stages with their labs and topics, tracks which topics a learner has studied, and suggests the next lab or the one to resume.

## Sub-features

- `roadmap-stages` opens the stage list and one stage at a time.
- `roadmap-topic` opens a topic and saves its progress.
- `roadmap-suggest` offers the next lab, or **Resume lab** for unfinished work.

## How to get to it (user POV)

- Open `/`, or choose **Roadmap** in the header.
- Choose **All 11 stages**.
- Open a stage link such as `/#stage-2`.

## Driving it with agent-browser

Preconditions: a new run.

- **Suggested lab.** Run `agent-browser open $URL/` and `agent-browser get text .feature-actions`. It contains `Open lab`.
- **Stages.** Run `agent-browser find role link click --name "All 11 stages"`, then `agent-browser wait "#stage-2 summary"`. The stage list replaces the preview cards.
- **One stage.** Run `agent-browser click "#stage-2 summary"`, then `agent-browser wait "#topic-docker-compose"`. The lab and topics for stage 2 appear.
- **Open a topic.** Run `agent-browser click "#topic-docker-compose"`, then `agent-browser wait "#drawer-body .topic-actions"`. A dialog titled `Docker Compose stacks` has the buttons Learning, Done, Skip and Clear.
- **Finish it.** Run `agent-browser find role button click --name "Done"`, then `agent-browser wait --text "15 XP"`. The header score changes from `0 XP` to `15 XP`.
- **Close it.** Run `agent-browser press Escape`, then `agent-browser eval "document.activeElement.id"`. Focus is back on `topic-docker-compose`.
- **Saved.** Run `agent-browser reload`, then `agent-browser get text .progress-values`. It contains `1 / 31 topics`. `curl -s $URL/api/roadmap` has `"topics_done":1`.
- **Resume.** Start a lab as in [Lab workbench](lab-workbench.md) without checking it. Run `agent-browser open $URL/` and `agent-browser get text .feature-actions`. It contains `Resume lab`.
- **Proof.** Run `agent-browser screenshot $EVIDENCE/roadmap-topic.png` after the reload.

## Gotchas

- Opening a stage closes the one that was open.
- The preview cards and the stage list share the page. Topic buttons are hidden until you open the stages.
- Topic dialogs need htmx. If one does not open, run `doctor` and check where the libraries load from.
