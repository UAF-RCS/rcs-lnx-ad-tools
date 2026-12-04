# ai/: agent handoff, notes and project management

| Path | What it holds |
| --- | --- |
| [`HANDOFF.md`](HANDOFF.md) | Where the project stands: state, decisions, open questions, next steps. Newest first; updated at the end of every session |
| [`NOTES.md`](NOTES.md) | Lasting project notes: design decisions and why, environment facts, conventions |
| [`pm/BOARD.md`](pm/BOARD.md) | The Kanban board: every card, by column |
| [`pm/cards/`](pm/cards/) | One file per card, `LAT-NNN-short-slug.md` |
| [`pm/CARD-TEMPLATE.md`](pm/CARD-TEMPLATE.md) | Copy it for a new card |

## Kanban rules

- Columns: **Backlog** (wanted, not yet ready) → **Ready** (defined, with acceptance criteria) →
  **In Progress** → **Review** (done by the agent, waiting for the owner) → **Done**. A card
  that can't move goes to **Blocked**, saying on what.
- A card's `Status` field and its row on the board always agree; change both in the same commit.
- IDs are never reused. The next free ID is at the top of the board.
- Priority: **P1** (needed for the next release), **P2** (soon), **P3** (some day).
- Done cards stay on the board for the release they shipped in, then move to the
  **Done (archive)** list.
