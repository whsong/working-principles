# Guide: Project records

**Applies to:** any project lasting more than a few sessions.

**Last checked:** 2026-11-16.

## `AGENTS.md` is the entry point

A project's documents start from the `AGENTS.md` at its root; how agents load that file is in `guides/ai-agents.md`. It holds what is specific to the project and cannot be seen from the work itself:

- the background: what the project is for and who uses the result;
- the requirements and the acceptance criteria: what done looks like and how it will be checked;
- the phases and the current status: what exists now, what is in progress, what comes next. Finished steps are not listed (handbook, chapter 8);
- working knowledge: lessons learned and pitfalls already met;
- the one command each for set up, check, build and run;
- a short map of where things live;
- the ground-truth sources;
- the open questions, in the format below;
- project rules that have no automatic check yet. For a code project these include the refactoring policy (handbook, chapter 6).

Decisions are not an item of their own in this list. Each one is written with the subject it decides, as "Decisions" below describes.

Leave out what a linter enforces, what an agent already knows about common tools, and anything that restates the working principles. A project records where it departs from a global rule, with the reason, and not that it follows one (handbook, chapter 10).

At the start of a project the agent fills these in from the interview described in the handbook, Part II.

## Splitting a large `AGENTS.md`

A small project keeps everything in `AGENTS.md`. When the file passes about 200 lines, move whole subjects into documents of their own, by default under `docs/`. Split along the structure the information already has (handbook, chapter 3, "Structure documents as you structure code"). A usual split is: the requirements; the design, one document per part of the system that can be understood on its own; how the project is built and checked; the open questions.

`AGENTS.md` keeps what an agent needs in every session, and an index table: every sub-document, what it holds, and when to read it. This table is the only index of the project's documents. Other files, the `README.md` included, point to it and do not repeat it. An agent then loads `AGENTS.md` in every session and opens a sub-document only when the task needs it.

## Where the documents are kept

Usually in the repository, with the work they describe, so that both change in the same commit. This is not always right: see "Where each instruction lives" in `guides/ai-agents.md` for the cases where the documents belong outside the repository or above it. Decide per project.

Knowledge that does not depend on the project, such as facts about the domain that would stay true if the project were abandoned, may belong to the owner's own notes outside the project. Where a project makes that separation, its `AGENTS.md` says where those notes are and which kind of statement goes where, and the project's documents refer to the notes instead of copying from them.

## Keeping the records current

The rules are in the handbook, chapter 8. Applied to these records:

- A fact has one home. When it changes, rewrite it there.
- No superseded entries, status columns, change logs, finished to-do lists or correction banners.
- A dated snapshot, such as a research report kept as evidence for a decision, is the one kind of document that is not kept current. Its name carries the date, it says at the top that it is a snapshot, and no rule or decision in force is written only there.

## Projects with an online issue tracker

This section applies only to a project that tracks its work in an online issue tracker (Jira, GitHub Issues and the like). A project without one keeps its items in its own records, as the rest of this guide describes.

In such a project the tracker is the only source for every item registered there: its status, plan, steps, findings, discussion, and the decisions taken on it. This is "One source of truth" (handbook, chapter 3) applied to the copy that drifts most often, because a status written into a local document is stale the day the item moves.

- A local document names an item by its key and adds nothing about its state or its content.
- The open questions list holds only questions not yet mature enough to become an item. When a question becomes an item, delete it from the list in the same change.
- A decision taken on one item is recorded in that item; the local document that describes the thing decided may point to the key.
- Local documents keep what is not about one item: how the system works, the project's rules, the priority order across items.
- Before reporting an item's status, read it from the tracker, not from a local document.

## Decisions

A decision is written once, at the place where the thing it decides is described: a requirement in the requirements, a scoring rule in the document that describes the scoring, a choice of tool in the document that describes the build, a working rule in `AGENTS.md`. There is no separate list of decisions. The reason is in the handbook, chapter 3.

At that place the text states what holds now, and directly after it a short note gives the hardness and the reason:

```markdown
A build must be a complete set: four outer pieces of one set and two inner pieces of one set.

*Firm. Why: without this rule the advice was full of single pieces whose use would break a set bonus; the value of a set bonus cannot be turned into a score before damage is calculated.*
```

- **Hardness** is Hard, Firm or Provisional, as defined in the handbook, Part II. It is the first word of the note, so that a search for the three words finds every recorded decision. A project whose documents are in another language uses one fixed translation of the three words and states it in `AGENTS.md`.
- **Why** gives the reason and, for a Provisional decision, what evidence would overturn it.
- One note may cover a whole section when the section is one decision.
- Not every sentence of a design is a decision in this sense. Mark what the owner decided, what was chosen among real alternatives, and every working assumption. A description of how something works needs no note.
- A decision that needs more than a few lines of reasoning, such as a comparison of alternatives, keeps that analysis in a document of its own, usually a dated snapshot. The decision, its hardness and the short reason stay at the decision's place, which points to the analysis.

## Open questions

Open questions are the one kind of record kept on a list, because a question has no settled place until it is answered.

```markdown
| ID | Question | Blocking? | Working assumption | What would settle it | Raised |
|---|---|---|---|---|---|
| Q1 | Which UI form: web page or desktop? | No | None yet | A prototype of each | 2026-11-15 |
```

- A question that blocks work is put to the owner at once.
- A question that does not block gets a working assumption, which is acted on as a Provisional decision.
- A question leaves the list when it is decided, stops mattering, or becomes an item in the project's online issue tracker. Where its answer is written is in the handbook, Part II.
