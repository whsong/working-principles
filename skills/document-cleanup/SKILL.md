---
name: document-cleanup
description: "Reorganize and clean up the working documents of a project: notes, knowledge files and instruction files such as AGENTS.md. Sort every piece by subject, give each fact one home, discard what is no longer in force, update what is still worth keeping, and leave a structure in which a newcomer finds things from the folder and file names. Use when the user asks to organize, reorganize, tidy, clean up, restructure, split or merge documents or notes, says that the documents are messy, outdated or duplicated, or asks to file pasted notes or an inbox. Also use to run or set up the script that checks the documents: references that lead nowhere, documents nobody is led to, documents grown too long, lines that look like a password."
---

# Cleaning up a project's documents

This skill is the method. Which documents, which of them may be changed, and where the truth is are settings, kept outside this skill (section 0).

The result is judged by one test: a person who has never seen the project finds a piece of information from the folder names and the file names, without searching.

Documents decay for reasons that no single task repairs, and these are what a cleanup looks for:

- An agent adds a sentence where its task touches a document and never regroups, so documents grow and their sections drift apart from their headings.
- No session reads all the documents, so a document that no task needs goes out of date unnoticed.
- The rules for documents change, and documents written under the old rules keep the old form.
- A copy of something that is maintained elsewhere (a tracker, a sheet, an issue) is wrong as soon as the original changes.
- Pasted notes and answers collect in one file because no other place was named for them.

## 0. Find the settings before any change

1. The instruction file of the working folder (`AGENTS.md`) either states the settings itself or names a settings file. The settings are listed in [settings-template.md](settings-template.md): the scope, the kinds of files, the sources of truth, the records kept elsewhere, the checks, and the conventions.
2. The setting that matters most is which files may be changed. Material from other people is never edited. If the instructions do not say which files are whose, ask; do not infer it from who seems to have written a file.
3. When a setting is missing, ask for it, and offer to write the answers where the instruction file will find them.
4. Say back what is to be cleaned up and what done looks like before reading in depth: the folders, and the questions a newcomer should be able to answer afterwards.

The section names used below (`Scope`, `Kinds of files`, `Sources of truth`, `Records kept elsewhere`, `Checks`, `Conventions`) are the headings of the settings.

## 1. Read everything first

- When the tree is set up for the check script (section 8), run it first. Its findings are the first entries of the inventory: documents that nobody is led to, documents that have grown too long, lines that look like a secret. They do not replace the reading.
- Read every document in `Scope` yourself, in full, and the instruction files and principles that the documents must follow today. A survey by a subagent is a map for planning the reading, not a reading: it misses the sentence that decides whether a section is kept.
- Make an inventory as you read, in the conversation or in a scratch file, not in a project document. For each document, and for each large section of a mixed document, note:
  - the subject;
  - the kind of content: how something works now; how to do a task; a plan or design that is not carried out yet; a record of what happened; a rule or a decision; material from other people; an unsorted note or a pasted answer;
  - its date, and whether it is still in force;
  - what else says the same thing.
- Note every password, key or token by file and line only. Never copy one, not into the inventory either.

## 2. Check against the truth before deciding what to keep

- A statement that is worth keeping is checked against the first source of `Sources of truth` that can settle it: the code at the commit in use, the system itself, the record that is maintained. Check read-only. What cannot be checked is kept only with a sentence that says so and says from when it dates.
- For each entry of `Records kept elsewhere`, read the record. What it holds is not kept in a local document; the local document keeps a pointer and what the record has no place for. What a local document holds and the record lacks becomes a draft for the owner to post, in a file whose name says that it is a draft and not yet posted. The cleanup itself writes nothing to those records.
- A copy of a source that changes elsewhere is replaced by a pointer to the source, how to read it, and the things the source has no place for.

## 3. Design the target structure

- **Group by the question a reader comes with**, not by the kind of record and not by when it was written: how does this work, how do I change it, what is planned, what did others give us.
- **One subject per file, and everything about that subject in it.** A fact has one home; every other place points to it. Many cross-references between two files mean that the boundary between them is wrong.
- **Names say what a thing is.** A file name states the subject, a folder name the question. A snapshot carries its date in the name and one line at its top that says it is not maintained. A draft and material from other people are named as such.
- **One index, in the instruction file, that leads to every document.** The instruction file keeps what every session needs and nothing else.
- **A rule lives in the document of the subject it governs,** with its reason and how firm it is. Rules are not numbered across documents: numbers invite references that break.
- **Only what is in force stays.** Finished phases, logs of past verifications, progress sections, answered questions and superseded answers leave. The reason for a decision stays with the decision.
- Each document keeps its language unless `Conventions` says otherwise.

Test the design before proposing it: take five questions a newcomer would ask and name, from the tree alone, the file that answers each.

## 4. Ask once, before changing anything

Put everything that needs the owner into one round of numbered questions, each with a recommendation:

1. The target structure, shown as a tree with one line per file.
2. What will be discarded, by group and with examples, and above all anything whose value only the owner can judge.
3. The secrets found, by file and line. The owner moves them to a safe place; a file that holds one is not deleted before the owner says that this is done.
4. Files and tool code proposed for deletion.
5. Whatever departs from the way the documents were kept so far: rules that lose their numbers, a changed convention, a changed language.

Nothing is deleted and no file of the owner's is rewritten before the answers are in.

## 5. Carry it out

- Write each target document from its sources; do not paste sections together. Pasting keeps the duplicates and the old order.
- When the work shows that an approved recommendation was wrong, for example a tool marked for deletion that a later step still needs, follow the evidence, keep the thing, and report the departure.
- A change that moves, renames, splits or deletes a file corrects every reference to it in the same change.
- Material from other people is moved or renamed only when that was approved, and its content is never edited.
- An inbox or another place for unsorted notes is handled as `Kinds of files` says: some owners want it filed whenever an agent sees it, others only when they ask. When filing, each piece goes into the document it belongs to, the owner is told where it went, and the piece is removed from the inbox. A piece whose place is unclear is asked about.
- Discard by deleting. An "old" or "archive" folder is one more place to search; the file history of the folder or the repository is the archive.
- Keep the line endings and the encoding of a file, and do not reformat what you do not change.

## 6. Verify

- Run the commands of `Checks` until nothing is reported. Where the tree is set up for the check script of this skill, that is `<python> "${CLAUDE_SKILL_DIR}/check_documents.py"`, run in the tree; `<python>` is `py -3` on Windows and `python3` elsewhere.
- Search all documents for every old file name, every old rule number, and every section number that another document cites.
- Confirm that the index leads to every document: a document no index leads to is lost again. The check script reports such a document as an orphan.
- Tool code whose comments or index were touched must still parse; run its tests when it has any.
- List what was checked against a source of truth and what was not.

## 7. Report

Conclusion first, then:

- the new structure;
- what was discarded;
- where the work departed from an approved recommendation, and why;
- what was verified, what was not, and what failed;
- what the owner still has to do: move secrets, post or drop drafts, confirm the firmness labels the cleanup proposed, answer open questions.

## 8. Keep it from decaying again

A cleanup that changes nothing else has to be repeated. Propose, and do not impose, what the project lacks:

- A rule in the instruction file that tells the kinds of files apart by name and place, so that an agent knows which documents it may restructure without asking and which it never edits.
- One named place for unsorted notes.
- An automatic check that runs without anybody remembering it. `check_documents.py` beside this skill is one; it needs Python and nothing else. It reports references that lead nowhere, documents that no instruction file leads to, documents and instruction files that have grown too long, and lines that look like a password, with the file and the line and never a secret's text. In the instruction files it also reports a list of decisions and British spelling, unless the settings leave those two out. Setting it up for a tree takes three things, and the comment at the top of the script gives the first and the third:
  - a settings file in the root of the tree, written from `Scope` and `Kinds of files`;
  - a sentence in the instruction file that says when to run the check and that a finding is handled before other work;
  - for the check to run unasked, a session-start hook in the agent's user-level configuration. That configuration is the person's own: add the hook only with their yes.
- What such a check cannot see: a statement that is no longer true, and the same fact written twice in different words. Those remain the work of a cleanup, so say when the next one is due: when a phase ends, or when the findings of the check accumulate.
