# working-principles

Working principles for engineering projects done with AI agents: general principles, one person's fixed preferences, and guides with concrete defaults for particular kinds of project.

- [CORE.md](CORE.md): the short version, kept in an agent's context in every session. Start here.
- [HANDBOOK.md](HANDBOOK.md): the long version, with the reasons and examples. Read when starting a project or when a rule in the core needs explaining.
- [guides/](guides/): concrete tools, defaults and templates. Each guide states what it applies to and when it was last checked.
- [skills/](skills/): skills for AI agents that are useful in every project, one folder each: `jira-issues` (issue tracking in Jira), `confluence-organization` (keeping a Confluence site in order) and `document-cleanup` (reorganizing a project's working documents, with a script that checks them). They hold the method only; your site and project facts go into settings files that you keep yourself. How to install one is under Per-machine setup below.
- [tools/ccs.py](tools/ccs.py): `ccs`, one file for Windows and Linux (Python 3, standard library only) that browses the Claude Code sessions of the current folder or of every folder, grouped by folder, with session id, title and first input. It previews and resumes a session, and deletes one to the trash. Install once per machine with `python tools/ccs.py install`, then run `ccs`.
- [AGENTS.md](AGENTS.md): how to work on this repository itself.

## Using it in a project

Reference `CORE.md` from the project's `AGENTS.md`; do not copy it.


### Referencing the working principles

Put this near the top of a project's `AGENTS.md`:

```markdown
## Working principles

This project follows the owner's working principles. If "Working Principles: Core" is not already in your context, read it before starting work: https://raw.githubusercontent.com/whsong/working-principles/main/CORE.md

It says when to read the longer handbook and guides in the same repository. This file adds only what is specific to this project.
```

An agent reads a URL only if it follows this instruction and has network access, so loading is likely but not guaranteed. On a machine used regularly, also load the core from a local clone (see Per-machine setup below).

### Per-machine setup

Decide on each machine whether to do this. It makes the core load in every session there, without depending on the agent fetching a URL.

1. Clone `https://github.com/whsong/working-principles` to a directory outside any file-sync folder.
2. **Claude Code:** in `~/.claude/CLAUDE.md`, import the clone's `CORE.md` with an `@` line and state the clone's path, so the handbook and guides can be found.
3. **Claude Code, keeping the clone current:** without this step the clone is only as new as the last manual `git pull`. In `~/.claude/settings.json`, add a `SessionStart` hook that pulls when a new session starts:

   ```json
   "hooks": {
     "SessionStart": [
       {
         "matcher": "startup",
         "hooks": [
           {
             "type": "command",
             "command": "git",
             "args": ["-C", "<absolute path of the clone>", "pull", "--ff-only", "--quiet"],
             "timeout": 30
           }
         ]
       }
     ]
   }
   ```

   A pull that fails, for example with no network or over local changes that conflict, shows a notice and the session starts anyway. The documentation does not say whether the hook runs before `CLAUDE.md` is read, so assume that a pull which brings changes takes effect in the next session. Checked on 2026-11-18 against the Claude Code hooks documentation.
4. **Cursor:** global rules live in the settings screen (Customize → Rules), not in a file. Paste one sentence there pointing to the clone's `CORE.md`.
5. **Claude Code, skills:** to use a skill from the clone's `skills/`, link its folder into the personal skill directory, so that the clone stays the only copy:

   ```powershell
   # Windows: a directory junction needs no administrator rights
   New-Item -ItemType Junction -Path "$HOME\.claude\skills\<name>" -Target "<absolute path of the clone>\skills\<name>"
   ```

   ```bash
   # Linux and WSL
   ln -s "<absolute path of the clone>/skills/<name>" ~/.claude/skills/<name>
   ```

   The Claude Code documentation says that a skill folder may be a symbolic link; it does not mention junctions. A junction was tested on 2026-11-20 on Windows 11: the skill loaded in a new session. Then install what the skill's `requirements.txt` names, if it has one, and fill in its settings (`guides/ai-agents.md`, Skills).
6. **Claude Code, the document check:** to have `skills/document-cleanup/check_documents.py` run at the start of every session, add a second hook to the `SessionStart` group of step 3. The comment at the top of the script gives the hook, and says what a tree of documents needs before the script checks it; in every other folder the hook prints nothing.

Each machine, and each WSL distribution, has its own clone and its own `~/.claude/` (`guides/environments.md`); do not share one clone across the Windows and WSL file systems.

Do not do this on a machine where several people work under one shared login account: a personal `~/.claude/CLAUDE.md` there would apply to everyone's sessions. On such a machine, rely on the URL reference in the project's `AGENTS.md`, or run the agent on a personal machine and reach the shared one over SSH.

A cloud sandbox sees only the repository, so there the URL reference is the only route.

## Starting a project

An agent asked to initialize a project folder by these principles does the following, in this order. Each step names the place where the rule is written; this list adds no rule of its own.

1. Read [CORE.md](CORE.md), then [HANDBOOK.md](HANDBOOK.md) in full.
2. Read what the folder already holds before changing anything (handbook, chapter 1).
3. Interview the owner until the background, the requirements, the phases and the acceptance criteria are clear, and for a code project the refactoring policy (handbook, Part II, Interview at the start).
4. Classify the work by kind and size and choose its workflow (handbook, chapter 2, Fit the process to the work). For a medium-sized code project the template is [guides/software-project.md](guides/software-project.md).
5. Decide with the owner whether the folder is kept in git; many are not (handbook, chapter 6, Keep history). Only if it is, set up the repository as in [guides/git-repository.md](guides/git-repository.md).
6. Write `AGENTS.md` at the root of the folder from the interview. What it holds is in [guides/project-records.md](guides/project-records.md); the paragraph that references `CORE.md`, and what to do with an existing `CLAUDE.md`, are in [guides/ai-agents.md](guides/ai-agents.md).
7. If the project will have tool code or intermediate outputs, lay out the folder as in [guides/tool-code-and-outputs.md](guides/tool-code-and-outputs.md).
8. Report what was set up and what is still open (handbook, chapter 9).

## License

[CC BY-SA 4.0](LICENSE).
