# Settings for the skill `document-cleanup`: template

The skill holds the method only. What is true of one set of documents is a setting. Write the settings into the `AGENTS.md` of the folder you start sessions from, or into a file of their own that this `AGENTS.md` names, so that step 0 of the skill finds them. Keep the headings exactly as they are (the skill refers to them by name), and fill in the last column. Leave a value as "not decided; ask" when it is open: the agent then asks instead of guessing.

## Scope

| Setting | Meaning | Value |
|---|---|---|
| Folders | The folders whose documents a cleanup covers. A cleanup may be asked for one of them only | |
| Left out | Folders inside them that are not documents: code repositories, run products, exports | |

## Kinds of files

| Setting | Meaning | Value |
|---|---|---|
| Documents an agent maintains | How they are recognized, and whether an agent may restructure them without asking while it works in the project | |
| Material from other people | The folder names that mark it. An agent never edits it | |
| Unsorted notes | The one file or folder where notes are pasted, and when an agent files them: whenever it sees them, or only when asked | |
| Files that may hold secrets | Files known to hold passwords or keys. An agent copies nothing out of them | |

## Sources of truth

| Setting | Meaning | Value |
|---|---|---|
| Order | What decides when sources disagree, first to last: the system itself, the code at the commit in use, a tracker, the documents | |
| How to read each | The command, connector or path that reads it without changing it | |

## Records kept elsewhere

| Setting | Meaning | Value |
|---|---|---|
| Records | Each record that is maintained outside the documents and must not be copied into them: an issue tracker, a shared sheet, a wiki page | |
| Who writes to them | Whether an agent may write there, or drafts for the owner to post | |

## Checks

| Setting | Meaning | Value |
|---|---|---|
| Commands | The commands that check the documents, with the folder to run them from, and what counts as passing | |
| Check script of this skill | Whether the tree is set up for `check_documents.py`, and the folder that holds its `check_documents.settings.json` (the root of the tree). That file is then the one place for the names it holds: the files of unsorted notes, the folder names of material from other people, and the folders left out. The rows above point to it and do not repeat them | |

## Conventions

| Setting | Meaning | Value |
|---|---|---|
| Language | The language of the documents, when a cleanup should change it or when it differs between kinds of documents | |
| References | How one document names another: by full path, by a relative path, by the shortest unique ending | |
| Decisions | How a decision is recorded and labeled, and where open questions are listed | |
