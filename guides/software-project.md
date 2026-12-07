# Guide: A medium-sized software project

**Applies to:** a code project that one owner builds with AI agents and that is too large to hold in one session: weeks to months of work, thousands to tens of thousands of lines, several parts that can each be understood on their own. It does not apply to a script or a task of a day or two, to a non-code project, or unchanged to a project with several teams or outside users; "Other sizes and kinds" at the end says what changes.

**Last checked:** 2026-12-05. This is a first draft, drawn from one project of the owner and from a survey of published practice; correct it as more projects use it. The sources under "Background" were read on that day by a fetching agent. The statements quoted from the first seven were confirmed by a second fetch that returned the sentences word for word; the last three were read once.

## Choose the workflow first

This guide is one template among several, and the handbook requires that the workflow be chosen for the work at hand (chapter 2, "Fit the process to the work"). Before using it, check that the project is of the kind and size described above, and tell the owner which workflow was chosen and why.

## The flow

The stages are entered in this order the first time. After that the work moves between them freely: a finding in a later stage rewrites the documents of an earlier one, and every phase of the project passes through them again for its own scope.

| Stage | What happens | What it produces |
|---|---|---|
| 1. Frame | The interview of the handbook, Part II: background, users, what is in scope and what is not, phases, acceptance criteria, ground-truth sources, refactoring policy | `AGENTS.md`, the requirements, the list of open questions |
| 2. Survey | Look at comparable tools and at the data sources the project could rely on, before designing. Decide what to reuse and what to build | A dated snapshot under `docs/background/` (`guides/project-records.md`, "Keeping the records current") |
| 3. Toolchain | Choose language, runtime and tools. Set up the one check command (type check, lint, tests) and pin the versions before any feature code exists | The engineering document: the choices, each with the alternatives rejected in a line |
| 4. Design | Model first (handbook, chapter 3): the concepts and types, then how each part works. Write a design document for a part only where the solution is not obvious | One design document per part; the component map |
| 5. Thin slice | Build the thinnest path from real input to a visible result through every layer, with the check command and the boundary check in place. It shows whether the design holds before any breadth is added | Running code; the map shows what exists |
| 6. Slices | One slice at a time: say what it adds and how it will be verified, implement it with its tests, run the check, show the owner a result on real data, update the documents in the same change | Code, tests, documents that state the new truth |
| 7. Phase review | The owner judges the results against the acceptance criteria. Requirements and map are rewritten for what was learned; what is obsolete is deleted | The frame of the next phase |

## Documents

| Document | Holds |
|---|---|
| `AGENTS.md` | What `guides/project-records.md` lists, and the index of the documents below |
| `README.md` | What the project is and the commands to set it up and check it; points to `AGENTS.md` |
| `docs/requirements.md` | Purpose, phases, what is out of scope, the questions or decisions the product must answer (each with a short label), acceptance criteria |
| `docs/open-questions.md` | The open questions (`guides/project-records.md`) |
| `docs/design/<part>.md` | One per part that can be understood on its own: its model, how it works, its decisions written in place |
| `docs/design/engineering.md` | Technology and toolchain, the component map, the boundaries and how they are enforced, where data comes from, the verification table |
| `docs/background/<topic>-<date>.md` | Dated snapshots of research |

Not kept, on purpose:

- **A decision log** (a directory of architecture decision records). Decisions are written where the thing decided is described (handbook, chapter 3). The rejected alternative goes into the note beside the decision, because nothing else will preserve it.
- **A task list with finished steps, a changelog, a roadmap.** The documents state the present; the version history holds the past (handbook, chapter 8). Commit messages therefore have to carry the reason for each change.

These choices depart from common practice, which keeps superseded decision records and checked-off task files. They fit a project with one owner and no outside readers. When that changes, see "Other sizes and kinds".

## The component map

The plan of a project of this size is a map of its parts, not a numbered sequence of steps: a project with several interdependent parts is not linear, and the division into parts changes as the problem is understood.

- **A diagram.** One node per part; an arrow from the part that uses to the part that is used; a part that does not exist yet is drawn differently, for example with a dashed border. The arrows form no cycle (handbook, chapter 3, "Organize in layers"). The level is the one arc42 calls the building-block view, level 1. Finer diagrams are not drawn: the code shows that level.
- **A table.** One row per part: what it does, where its code is, and its state. The state is "exists", "exists, except ..." or "does not exist", with what it waits for.
- **What comes next.** A paragraph naming the next one or two parts and the owner's decision behind the choice. Parts further out are not put in an order.
- **It is rewritten, not appended to.** When a part is built, its row says that it exists; no record of the step remains. When the understanding of the problem changes, the parts are divided anew and the map is redrawn.
- **Labels can be found.** A part that serves a requirement names it by the label the requirements document defines. A label is defined in one place.

## Code layout

- **A core library** that holds the logic and depends on no user interface, no runtime environment and no file outside itself. An automatic check enforces the boundary: a compiler configuration that loads no environment types, or a test that scans the imports (handbook, chapter 4). Prove the check once with a deliberate violation.
- **Thin entry points** (command line, user interface) that hold no logic of their own. A result is visible on the command line before a user interface is built for it.
- **Generated data** in a directory whose name says so, never edited by hand, regenerated by one command. An input that cannot be verified against the ground truth carries a note of where it came from.
- **Tests** beside the code they test; tests about the repository as a whole in a directory of their own.
- **Scripts** (generators, one-off tools) apart from the deliverable code.
- **User data and personal exports** in a directory that version control ignores.

## Verification

- One command runs every check, and a change is not done until it passes.
- Every computed result has an independent comparison: a simulation written separately, an earlier tool, a table worked out by hand. The engineering document lists them in a table: what is checked, against what, in which test file. A comparison not yet made is listed as not made.
- Each slice ends with a run on real input whose result the owner judges.

## Tracking progress

- The state of the project is three things: the component map, the acceptance criteria, and the open questions. Nothing else records progress.
- The plan of the slice in progress lives in the session. If it has to survive the session, it is a file that is deleted when the slice lands.
- Progress is read per part (does it exist, is it verified), not by counting tasks: a task list grows while the work is being understood, so its length says little.
- The test of the records is the handbook's (chapter 8): a new session that reads `AGENTS.md`, the requirements and the open questions can say what exists and what comes next.

## Other sizes and kinds

| The work | What changes |
|---|---|
| A task of a day or two, a single script | No design document and no map. A header comment or a README paragraph states the purpose and how to run it; a check if it will be run again. The plan is the conversation |
| A large project: several teams, parts deployed separately, outside users | Everything above, and what other readers need: interface contracts, a changelog for users, an issue tracker (`guides/project-records.md`), architecture views below level 1, and possibly immutable decision records. No guide covers this yet |
| A non-code project | This guide does not apply. There is no component map and no code layout; the design is an outline or a method, and what remains to do is a plain list. Tool code and outputs follow `guides/tool-code-and-outputs.md` |

## Background

What the template takes from published practice, and where it departs from it.

- **arc42**, FAQ B-4 (https://faq.arc42.org/questions/B-4/): no general minimum of architecture documentation exists; it suggests always documenting three to five quality requirements, the context with external interfaces, the solution strategy with the most important decisions, the building-block view at level 1, and the most important cross-cutting concepts. The requirements, the engineering document and the component map cover these.
- **C4 model** (https://c4model.com/diagrams): of its four diagram levels, the system context and container diagrams "are sufficient for most software development teams".
- **Design Docs at Google**, Malte Ubl, 2020 (https://www.industrialempathy.com/posts/design-docs-at-google/): a design document holds context and scope, goals and non-goals, the design, alternatives considered and cross-cutting concerns; it has little value where the solution is not ambiguous, or where it would be an implementation manual.
- **Shape Up**, chapter 13 (https://basecamp.com/shapeup/3.4-chapter-13): work has an uphill phase of finding the approach and a downhill phase of execution, and to-do lists grow as work is discovered, so progress is not judged by counting tasks.
- **Claude Code, best practices** (https://code.claude.com/docs/en/best-practices): give the agent a check it can run that comes back pass or fail; write into the instruction file only what cannot be found by reading the repository; have the agent interview the owner and write a specification, then build in a fresh session.
- **Claude Code, memory** (https://code.claude.com/docs/en/memory): target under 200 lines for an instruction file.
- **AGENTS.md** (https://agents.md/): the open format for the instruction file.
- **Architecture decision records**, Michael Nygard, 2011 (https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions): one immutable file per decision, superseded and never edited. Not adopted here; see "Documents".
- **GitHub Spec Kit** (https://github.com/github/spec-kit) and **Kiro specs** (https://kiro.dev/docs/specs/): a specification, a plan and a task file per feature, the task file recording finished tasks. Not adopted here for the same reason.
- **Birgitta Böckeler on spec-driven tools**, 2025-10 (https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html): found their generated files verbose to review and too heavy for small changes. Older than six months; both tools have changed since.
