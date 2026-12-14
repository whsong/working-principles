#!/usr/bin/env python3
"""Check a tree of working documents: file references, orphans, length, passwords, and in the instruction
files a list of decisions and British spelling.

    <python> check_documents.py                  all checks
    <python> check_documents.py --unresolved     also list the names that lead to no file in the tree
    <python> check_documents.py --session-start  the form a session-start hook of Claude Code calls

<python> is "py -3" on Windows and "python3" elsewhere. Standard library only. The tests are
test_check_documents.py beside this script.

The root and the settings
    The root of the tree is the nearest folder, from the current folder upward, that holds a file
    check_documents.settings.json. The script is therefore run in the root or anywhere below it, and a tree
    without that file is not checked: the script says so and exits with 2. The file is written by hand and
    holds one JSON object. Every key may be left out; "{}" is a complete settings file.

    "instruction_file"                the name of the instruction files. Default "AGENTS.md".
    "unsorted_notes"                  names of files that hold pasted notes nobody has sorted yet, for
                                      example ["inbox.md"]. Default [].
    "material_from_others"            patterns of folder names that mark material from other people, for
                                      example ["from-others", "* team"]. "*" stands for any characters;
                                      upper and lower case are the same. Default [].
    "left_out"                        patterns of folder names that are not looked into at all, for example
                                      ["node_modules", "run-products"]: no document in them is checked,
                                      and a reference to a file in them leads to no file. A folder .git is
                                      always left out. Default [].
    "max_lines", "max_bytes"          the limits of LONG for a document. Default 400 and 60000.
    "max_bytes_of_instruction_file"   the limit of LONG for an instruction file. Default 10000.
    "checks_of_instruction_files"     which of "DECISIONS" and "SPELLING" are run; [] runs neither.
                                      Default ["DECISIONS", "SPELLING"].

Which documents
    Instruction files: every file under the root with the name of "instruction_file".
    Reached documents: every instruction file, and every .md file that a reached document refers to. No list
    of documents is kept.
    Project folders: the root itself (its own files only) and every folder below it that holds an instruction
    file, with its subfolders.
    Material from other people: any file with a folder on its path whose name fits "material_from_others".
    It is not the agents' to edit, so ORPHAN, LONG and SECRET leave it out.
    Unsorted notes: a file named in "unsorted_notes" is a reached document when a document refers to it, but
    what is in it is not checked: a name in a pasted piece is not a reference that anybody keeps working.

What is reported, one line per finding
    BROKEN     a reference that led to a file at an earlier run and leads to none now: the file was renamed,
               split or deleted. Files of the same name are listed as candidates.
    AMBIGUOUS  a reference that led to one file at an earlier run and fits several now. Put a folder in front.
    ORPHAN     a .md file in a project folder that no reached document refers to: nobody is led to it. Refer
               to it from the document it belongs under, merge it into one, or delete it.
    LONG       a reached document of more than "max_lines" lines or "max_bytes" bytes: split it by subject.
               An instruction file may have "max_bytes_of_instruction_file" bytes only, because it is loaded
               into every session: say each thing once, drop what is no longer in force and what a higher
               instruction file already says, then move whole subjects into documents of their own. A count
               of lines alone does not see an instruction file of few and very long lines.
    SECRET     a line that looks like a password with its value, or a private key. Only the file and the line
               number are printed, never the text. A password counts when a word for it is followed by ":" or
               "=" and a value that ends the line or holds a letter and a digit; "a password: the owner types
               it" is prose and is not reported. A password of letters only in the middle of a line is missed.
    DECISIONS  in an instruction file, a heading "Decisions" or a table with a column "Hardness" (also in
               Chinese): a list of decisions. Write each decision, with its hardness and its reason, where
               the thing it decides is described, and delete the list (guides/project-records.md of this
               repository, "Decisions"). Only the first such line of a file is reported.
    SPELLING   in an instruction file, a word in British spelling (BRITISH below): write the American one. A
               name that is defined elsewhere keeps its spelling and is not reported when it stands between
               backquotes or double quotation marks, or in a fenced code block or a link.

What no check sees
    A statement that is no longer true, the same fact written twice in different words, history left in the
    text, and a rule restated from a higher level. A review finds those. An old status date is not reported
    either: old is not wrong. The default limits of length are a first guess.

A reference
    A name between single backquotes that ends in a file extension or in "/". Fenced code blocks, command
    lines, and names that start with ~, /, ./, ../, a drive letter or http are left out. It leads to a file
    when the file exists beside the document that holds it, or when exactly one file or folder under the root
    ends with it: `setup-guide.md`, `backend/AGENTS.md`, `docs/backend/AGENTS.md`. A path from the root, a
    path from the document's own folder and the shortest ending that fits one file only are therefore all
    understood, and a common name needs as many folders in front of it as make it unique. Names that never
    led to a file in the tree (files of other repositories and other machines, or mistakes) cannot be told
    apart and are only counted; --unresolved lists them.

The earlier runs are remembered in check_documents.generated-reference-baseline.txt in the root: one line per
reference that has led to a file and is still written, as "<file name of the document><tab><reference>". The
document is kept by its file name only, so that moving the document does not make the script forget its
references. A run without --session-start rewrites the file. A line may be deleted by hand when a name that
once was a file in the tree now means something else. In a git repository the file is committed: without it
a clone knows no earlier run and reports nothing as BROKEN.

--session-start
    Reads the JSON that Claude Code gives a SessionStart hook on standard input, takes the session's folder
    from its "cwd", and looks for the root from that folder upward. Without a root it prints nothing, so one
    hook serves every tree that has a settings file and disturbs no other session. With a root it prints
    the findings about the documents in the session's folder and about the files directly in the root, which
    Claude Code puts into the session's context; a session in one project folder is not told of another
    project folder's findings. Without such a finding it prints nothing. It writes no file and always
    exits with 0.

    The hook goes into the user-level ~/.claude/settings.json, because Claude Code reads project settings
    only from the folder a session starts in (guides/ai-agents.md of this repository). Inside "hooks":

        "SessionStart": [
          {
            "matcher": "startup",
            "hooks": [
              {
                "type": "command",
                "command": "<py or python3>",
                "args": ["<-3, with py only>", "<absolute path of this script>", "--session-start"],
                "timeout": 60,
                "statusMessage": "Checking the documents"
              }
            ]
          }
        ]

Exit status without --session-start: 0 when there is no finding, 1 when there is one, 2 without a root or
with a name in the settings file that is not known.
"""
import argparse
import collections
import dataclasses
import fnmatch
import json
import os
import re
import sys
from pathlib import Path

SETTINGS_NAME = "check_documents.settings.json"
BASELINE_NAME = "check_documents.generated-reference-baseline.txt"
CHECKS_OF_INSTRUCTION_FILES = {"DECISIONS", "SPELLING"}
MAX_LINES_AT_SESSION_START = 40

FENCE = re.compile(r"^\s*(```|~~~)")
INLINE = re.compile(r"`([^`\n]+)`")
EXTENSION = re.compile(r"\.[A-Za-z0-9]{1,8}$")
OUTSIDE = re.compile(r"^(~|/|\\|[A-Za-z]:|https?:|\.\.?/)")
NOT_A_NAME = set("<>*|$=\"'")
PASSWORD = re.compile(r"(?i)(?:password|passwd|passphrase|密码|口令)\s*(?:is|are|为|是)?\s*[:=：]\s*`?([^\s`]+)(.*)")
PLACEHOLDER = re.compile(r"^[<(\[{]|^\W*$")
PRIVATE_KEY = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
DECISION_LIST = re.compile(r"(?i)^\s*(#{1,6}\s+(\d+[.、]?\s*)?(decisions?|decision log|决策|决定)\s*$|\|(.*\|)?\s*(hardness|硬度)\s*\|)")
BRITISH = re.compile(
    r"(?i)\b(\w*(organ|recogn|synchron|normal|standard|summar|optim|initial|priorit|minim|maxim|custom|final|util"
    r"|categor|character|general|special)is(e[sd]?|ing|ations?|ers?)|analys(ed?|ing)"
    r"|\w*(behaviour|colour|favour|honour|labour|neighbour)\w*|artefacts?|centre[sd]?|licence[sd]?"
    r"|(modell|labell|cancell|travell)(ed|ing))\b")
NAMED_ELSEWHERE = re.compile(r"`[^`]*`|“[^”]*”|\"[^\"]*\"|https?://\S+")


@dataclasses.dataclass(frozen=True)
class Settings:
    """What check_documents.settings.json holds. The keys are explained in the comment at the top."""
    instruction_file: str = "AGENTS.md"
    unsorted_notes: tuple = ()
    material_from_others: tuple = ()
    left_out: tuple = ()
    max_lines: int = 400
    max_bytes: int = 60_000
    max_bytes_of_instruction_file: int = 10_000
    checks_of_instruction_files: tuple = ("DECISIONS", "SPELLING")

    @classmethod
    def load(cls, file: Path) -> "Settings":
        given = json.loads(file.read_text(encoding="utf-8"))
        unknown = set(given) - {field.name for field in dataclasses.fields(cls)}
        unknown |= set(given.get("checks_of_instruction_files", [])) - CHECKS_OF_INSTRUCTION_FILES
        if unknown:
            print(f"{file}: not known: {', '.join(sorted(unknown))}", file=sys.stderr)
            raise SystemExit(2)
        return cls(**{key: tuple(value) if isinstance(value, list) else value for key, value in given.items()})

    def is_instruction_file(self, document: str) -> bool:
        return document.rsplit("/", 1)[-1].lower() == self.instruction_file.lower()

    def is_unsorted_notes(self, document: str) -> bool:
        return document.rsplit("/", 1)[-1].lower() in {name.lower() for name in self.unsorted_notes}

    def is_from_others(self, document: str) -> bool:
        return any(fits(folder, self.material_from_others) for folder in document.split("/")[:-1])


def fits(folder_name: str, patterns: tuple) -> bool:
    return any(fnmatch.fnmatchcase(folder_name.lower(), pattern.lower()) for pattern in patterns)


def find_root(start: Path):
    """The nearest folder, from start upward, that holds the settings file, or None."""
    return next((folder for folder in (start, *start.parents) if (folder / SETTINGS_NAME).is_file()), None)


def index_tree(root: Path, left_out: tuple) -> dict:
    """Map the lower-case last component of every file and folder under root to its paths (posix, relative).
    Folders that are left out are not entered and not listed."""
    by_last = collections.defaultdict(list)
    for folder, subfolders, files in os.walk(root):
        subfolders[:] = [name for name in subfolders if not fits(name, (".git", *left_out))]
        relative = Path(folder).relative_to(root).as_posix()
        for name in subfolders + files:
            by_last[name.lower()].append(name if relative == "." else f"{relative}/{name}")
    return by_last


def references_in(text: str) -> set:
    found, fenced = set(), False
    for line in text.splitlines():
        if FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        for token in INLINE.findall(line):
            token = token.strip()
            if OUTSIDE.match(token) or NOT_A_NAME & set(token):
                continue
            if token.endswith("/") or EXTENSION.search(token):
                found.add(token)
    return found


def matches(reference: str, document: Path, root: Path, by_last: dict) -> list:
    """The paths a reference leads to: the one beside its document, otherwise every path that ends with it."""
    wanted = reference.rstrip("/").replace("\\", "/")
    beside = document.parent / wanted
    if beside.exists():
        return [beside.relative_to(root).as_posix()]
    lowered = wanted.lower()
    return [path for path in by_last.get(lowered.rsplit("/", 1)[-1], [])
            if path.lower() == lowered or path.lower().endswith("/" + lowered)]


def read(document: Path) -> str:
    return document.read_text(encoding="utf-8", errors="replace")


def reach_documents(root: Path, by_last: dict, settings: Settings) -> tuple:
    """Follow the references from every instruction file. Returns the reached documents (posix, relative)
    with their text, and one (document, reference, paths it leads to) per reference."""
    pending = list(by_last.get(settings.instruction_file.lower(), []))
    texts, results = {}, []
    while pending:
        document = pending.pop()
        if document in texts or not (root / document).is_file():
            continue
        texts[document] = "" if settings.is_unsorted_notes(document) else read(root / document)
        for reference in references_in(texts[document]):
            found = matches(reference, root / document, root, by_last)
            results.append((document, reference, found))
            if len(found) == 1 and found[0].lower().endswith(".md"):
                pending.append(found[0])
    return texts, results


def baseline_key(document: str, reference: str) -> str:
    return f"{document.rsplit('/', 1)[-1]}\t{reference}"


def check_references(results: list, known: set, by_last: dict) -> tuple:
    problems, unresolved = [], []
    for document, reference, found in sorted(results):
        if len(found) == 1:
            continue
        if baseline_key(document, reference) not in known:
            unresolved.append(f"  {document}: `{reference}`" + (f"  ({len(found)} files fit)" if found else ""))
        elif found:
            problems.append((document, f"AMBIGUOUS  {document}: `{reference}` fits " + ", ".join(found[:5])))
        else:
            same_name = by_last.get(reference.rstrip("/").rsplit("/", 1)[-1].lower(), [])
            hint = "; same name: " + ", ".join(same_name[:5]) if same_name else ""
            problems.append((document, f"BROKEN     {document}: `{reference}` leads to no file{hint}"))
    return problems, unresolved


def documents_of_project_folders(by_last: dict, settings: Settings) -> list:
    """Every .md file directly in the root or anywhere in a folder below the root that holds an instruction file."""
    project_folders = [path.rsplit("/", 1)[0] + "/"
                       for path in by_last.get(settings.instruction_file.lower(), []) if "/" in path]
    return sorted(path for name, paths in by_last.items() if name.endswith(".md") for path in paths
                  if "/" not in path or path.startswith(tuple(project_folders)))


def check_orphans(in_project_folders: list, reached: dict, settings: Settings) -> list:
    return [(document, f"ORPHAN     {document}: no reached document refers to it")
            for document in in_project_folders if document not in reached and not settings.is_from_others(document)]


def check_long(reached: dict, settings: Settings) -> list:
    problems = []
    for document, text in sorted(reached.items()):
        lines, size = text.count("\n"), len(text.encode("utf-8"))
        max_bytes = (settings.max_bytes_of_instruction_file if settings.is_instruction_file(document)
                     else settings.max_bytes)
        if not settings.is_from_others(document) and (lines > settings.max_lines or size > max_bytes):
            problems.append((document, f"LONG       {document}: {lines} lines, {size // 1000} kB "
                                       f"(limits: {settings.max_lines} lines, {max_bytes // 1000} kB)"))
    return problems


def check_instruction_files(reached: dict, settings: Settings) -> list:
    """A list of decisions and British spelling, in every instruction file, each unless the settings leave it out."""
    decisions, spelling = (name in settings.checks_of_instruction_files for name in ("DECISIONS", "SPELLING"))
    problems = []
    for document, text in sorted(reached.items()):
        if not settings.is_instruction_file(document):
            continue
        fenced, decisions_seen = False, not decisions
        for number, line in enumerate(text.splitlines(), start=1):
            if FENCE.match(line):
                fenced = not fenced
            if fenced or FENCE.match(line):
                continue
            if not decisions_seen and DECISION_LIST.match(line):
                decisions_seen = True
                problems.append((document, f"DECISIONS  {document}:{number} a list of decisions: write each one "
                                           f"where the thing it decides is described"))
            words = [found.group(0) for found in BRITISH.finditer(NAMED_ELSEWHERE.sub(" ", line))] if spelling else []
            if words:
                problems.append((document, f"SPELLING   {document}:{number} British spelling: " + ", ".join(words)))
    return problems


def check_secrets(texts: dict, settings: Settings) -> list:
    problems = []
    for document, text in sorted(texts.items()):
        if settings.is_from_others(document):
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            if PRIVATE_KEY.search(line) or has_password(line):
                problems.append((document, f"SECRET     {document}:{number} looks like a password or a private key"))
    return problems


def has_password(line: str) -> bool:
    found = PASSWORD.search(line)
    if not found or PLACEHOLDER.match(found.group(1)):
        return False
    value, rest = found.groups()
    ends_the_line = not rest.strip(" `.,;:)|*")
    return ends_the_line or bool(re.search(r"[A-Za-z]", value) and re.search(r"[0-9]", value))


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(description="Check a tree of working documents.")
    parser.add_argument("--unresolved", action="store_true", help="list the names that lead to no file")
    parser.add_argument("--session-start", action="store_true",
                        help="called by the SessionStart hook: silent without findings, writes no file")
    arguments = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    start = Path(json.loads(sys.stdin.read())["cwd"] if arguments.session_start else Path.cwd()).resolve()
    root = find_root(start)
    if root is None:
        if arguments.session_start:
            return 0
        print(f"No {SETTINGS_NAME} in {start} or in a folder above it: this tree is not set up for the check. "
              f"The comment at the top of {Path(__file__).name} says what the file holds.", file=sys.stderr)
        return 2
    settings = Settings.load(root / SETTINGS_NAME)

    by_last = index_tree(root, settings.left_out)
    baseline_file = root / BASELINE_NAME
    known = set(baseline_file.read_text(encoding="utf-8").splitlines()) if baseline_file.exists() else set()
    reached, results = reach_documents(root, by_last, settings)
    in_project_folders = documents_of_project_folders(by_last, settings)
    texts = dict(reached)
    for document in in_project_folders:
        if document not in texts and not settings.is_from_others(document) and not settings.is_unsorted_notes(document):
            texts[document] = read(root / document)

    reference_problems, unresolved = check_references(results, known, by_last)
    problems = (reference_problems + check_orphans(in_project_folders, reached, settings)
                + check_long(reached, settings) + check_instruction_files(reached, settings)
                + check_secrets(texts, settings))

    if arguments.session_start:
        session = start.relative_to(root).as_posix()
        lines = [line for document, line in problems
                 if session == "." or "/" not in document or document.startswith(session + "/")]
        if lines:
            print(f"Document check of {root}: {len(lines)} findings for this session's folder. Handle them before "
                  f"other work, as the {settings.instruction_file} of that folder says, or tell the owner why not. "
                  f"The full report: run \"{Path(__file__).resolve()}\" with Python in this session's folder.")
            for line in lines[:MAX_LINES_AT_SESSION_START]:
                print(line)
            if len(lines) > MAX_LINES_AT_SESSION_START:
                print(f"... and {len(lines) - MAX_LINES_AT_SESSION_START} more")
        return 0

    resolved = {baseline_key(document, reference) for document, reference, found in results if len(found) == 1}
    still_written = {baseline_key(document, reference) for document, reference, _ in results}
    baseline_file.write_text("".join(f"{line}\n" for line in sorted(resolved | (known & still_written))),
                             encoding="utf-8", newline="\n")
    for _, line in problems:
        print(line)
    if arguments.unresolved:
        print("Names that lead to no single file here and never did:")
        for line in unresolved:
            print(line)
    print(f"{len(reached)} reached documents, {len(resolved)} references lead to a file, "
          f"{len(problems)} findings, {len(unresolved)} names lead to no file here"
          + ("" if arguments.unresolved else " (--unresolved lists them)"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
