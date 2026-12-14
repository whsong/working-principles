#!/usr/bin/env python3
"""Tests of check_documents.py on small trees built in a temporary folder.

    py -3 -m unittest test_check_documents    run it from the folder this file is in

Each test builds a tree with a settings file, runs the script as a separate process, as a person, an agent or
the hook would, and compares what it prints.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check_documents.py"
SETTINGS = "check_documents.settings.json"
BASELINE = "check_documents.generated-reference-baseline.txt"
CLEAN_TREE = {
    SETTINGS: json.dumps({"unsorted_notes": ["inbox-to-be-filed.md"],
                          "material_from_others": ["source-material-from-others", "!* team"]}),
    "AGENTS.md": "Read `alpha/AGENTS.md`, `beta/AGENTS.md` and `shared-notes.md`. Paste into `inbox-to-be-filed.md`.\n",
    "inbox-to-be-filed.md": "Pasted: `shared-notes.md`, `gone.md`. password: Abc12345\n" + "line\n" * 500,
    "shared-notes.md": "Notes.\n",
    "alpha/AGENTS.md": "Read `alpha-guide.md` and `shared-notes.md`.\n",
    "alpha/alpha-guide.md": "The guide. The hub does not need a password: the owner types it once.\n",
    "alpha/source-material-from-others/their-page.md": "password: Abc12345\n" + "line\n" * 500,
    "alpha/!Software Team/their-notes.md": "password: Abc12345\n",
    "alpha/.git/description.md": "The folder .git is never looked into.\n",
    "beta/AGENTS.md": "Read `beta-guide.md`.\n",
    "beta/beta-guide.md": "The guide.\n",
    "no-project/loose-note.md": "A folder without an AGENTS.md is not checked for orphans.\n",
}


def build(root: Path, tree: dict) -> None:
    for name, text in tree.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8", newline="\n")


def run(folder: Path, *options: str, session_folder: Path = None, errors: bool = False) -> tuple:
    """Run the script in folder. A session-start hook is run elsewhere and told the session's folder on
    standard input, as Claude Code does it."""
    hook_input = json.dumps({"cwd": str(session_folder), "source": "startup"}) if session_folder else ""
    done = subprocess.run([sys.executable, str(SCRIPT), *options], cwd=folder, input=hook_input,
                          capture_output=True, text=True, encoding="utf-8", check=False)
    if errors:
        return done.returncode, done.stdout.splitlines(), done.stderr
    assert not done.stderr, done.stderr
    return done.returncode, done.stdout.splitlines()


class CheckDocuments(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name).resolve()
        build(self.root, CLEAN_TREE)

    def tearDown(self):
        self.folder.cleanup()

    def findings(self) -> list:
        status, lines = run(self.root)
        self.assertEqual(status, 1 if len(lines) > 1 else 0)
        return lines[:-1]

    def test_clean_tree_has_no_finding(self):
        self.assertEqual(self.findings(), [])
        status, lines = run(self.root)
        # 6, not 7: a reference is remembered by the file name of its document, and two AGENTS.md hold the same one
        self.assertEqual((status, lines), (0, ["7 reached documents, 6 references lead to a file, 0 findings, "
                                               "0 names lead to no file here (--unresolved lists them)"]))

    def test_a_deleted_file_is_broken_only_after_it_was_seen(self):
        run(self.root)                                       # the baseline now knows `alpha-guide.md`
        (self.root / "alpha/alpha-guide.md").rename(self.root / "alpha/alpha-manual.md")
        self.assertEqual(self.findings(), [
            "BROKEN     alpha/AGENTS.md: `alpha-guide.md` leads to no file",
            "ORPHAN     alpha/alpha-manual.md: no reached document refers to it"])

    def test_what_is_pasted_into_the_inbox_is_not_checked(self):
        run(self.root)                                       # a second run could call `gone.md` broken
        inbox = (self.root / "inbox-to-be-filed.md").read_text(encoding="utf-8")
        self.assertTrue("`gone.md`" in inbox and "password: Abc12345" in inbox and inbox.count("\n") > 400)
        self.assertEqual(self.findings(), [])

    def test_a_name_that_fits_two_files_is_ambiguous(self):
        run(self.root)
        build(self.root, {"beta/shared-notes.md": "A second file of the same name.\n"})
        self.assertEqual(self.findings(), [                  # the root's AGENTS.md has its file beside it
            "AMBIGUOUS  alpha/AGENTS.md: `shared-notes.md` fits shared-notes.md, beta/shared-notes.md",
            "ORPHAN     beta/shared-notes.md: no reached document refers to it"])

    def test_orphans_in_the_root_and_in_a_project_folder(self):
        build(self.root, {"pasted.md": "x\n", "beta/deep/forgotten.md": "x\n"})
        self.assertEqual(self.findings(), [
            "ORPHAN     beta/deep/forgotten.md: no reached document refers to it",
            "ORPHAN     pasted.md: no reached document refers to it"])

    def test_a_long_document(self):
        build(self.root, {"beta/beta-guide.md": "line\n" * 401, "shared-notes.md": "x" * 60_001})
        self.assertEqual(self.findings(), [
            "LONG       beta/beta-guide.md: 401 lines, 2 kB (limits: 400 lines, 60 kB)",
            "LONG       shared-notes.md: 0 lines, 60 kB (limits: 400 lines, 60 kB)"])

    def test_an_agents_file_has_a_lower_limit_of_bytes(self):
        references = "Read `beta-guide.md`.\n"
        build(self.root, {"beta/AGENTS.md": references + "x" * 10_001,
                          "beta/beta-guide.md": "x" * 10_001})   # an ordinary document may be that long
        self.assertEqual(self.findings(), [
            "LONG       beta/AGENTS.md: 1 lines, 10 kB (limits: 400 lines, 10 kB)"])

    def test_a_list_of_decisions_in_an_agents_file(self):
        table = "| Topic | Why | Hardness |\n|---|---|---|\n| The key | No prompt | Firm |\n"
        build(self.root, {
            "alpha/AGENTS.md": "Read `alpha-guide.md` and `shared-notes.md`.\n\n## Decisions\n\n" + table,
            "beta/AGENTS.md": "Read `beta-guide.md`.\n\n## 7. 决策\n\n| 主题 | 理由 | 硬度 |\n",
            "beta/beta-guide.md": "## Decisions\n\n" + table,     # only the AGENTS.md files are looked at
            "AGENTS.md": CLEAN_TREE["AGENTS.md"] + "\nThe key has no passphrase.\n*Firm. Why: no prompt.*\n"
                         "\n```\n## Decisions\n```\n\n## Decisions about the key\n\n| Hardness of steel |\n"})
        self.assertEqual(self.findings(), [                  # one finding per file: its first such line
            "DECISIONS  alpha/AGENTS.md:3 a list of decisions: write each one where the thing it decides is described",
            "DECISIONS  beta/AGENTS.md:3 a list of decisions: write each one where the thing it decides is described"])

    def test_british_spelling_in_an_agents_file(self):
        build(self.root, {"alpha/AGENTS.md": "\n".join([
            "Read `alpha-guide.md` and `shared-notes.md`.",
            "Folders are reorganised; the analysis is done, so analyse the behaviour.",       # line 2
            "The page “Confluence organisation tracker”, `artefacts/` and \"colour\" keep their names.",
            "An emphasis, a promise, two analyses and an organization are American. See https://example.com/organise",
            "```", "organise --all", "```",
            "The artefacts are labelled."]) + "\n",                                         # line 8
            "alpha/alpha-guide.md": "Only the AGENTS.md files are looked at: organise.\n"})
        self.assertEqual(self.findings(), [
            "SPELLING   alpha/AGENTS.md:2 British spelling: reorganised, analyse, behaviour",
            "SPELLING   alpha/AGENTS.md:8 British spelling: artefacts, labelled"])

    def test_passwords_and_keys_are_reported_without_their_text(self):
        build(self.root, {"beta/beta-guide.md": "\n".join([
            "The account's password: hunter",                          # line 1: the value ends the line
            "| WSL | 密码：`Tetra2026` for the account |",               # line 2: a letter and a digit
            "Type the password: the owner does it once.",              # prose
            "password = <the account's password>",                     # a placeholder
            "-----BEGIN OPENSSH PRIVATE KEY-----",                     # line 5
            "Set PASSWORD=$(cat secret.txt) first."]) + "\n"})         # a command, no value
        self.assertEqual(self.findings(), [
            f"SECRET     beta/beta-guide.md:{number} looks like a password or a private key"
            for number in (1, 2, 5)])

    def test_session_start_reports_the_session_folder_and_the_root_files_only(self):
        build(self.root, {"pasted.md": "x\n", "alpha/forgotten.md": "x\n", "beta/forgotten.md": "x\n"})
        status, lines = run(SCRIPT.parent, "--session-start", session_folder=self.root / "alpha")
        self.assertEqual(status, 0)
        self.assertTrue(lines[0].startswith(f"Document check of {self.root}: 2 findings"))
        self.assertEqual(lines[1:], ["ORPHAN     alpha/forgotten.md: no reached document refers to it",
                                     "ORPHAN     pasted.md: no reached document refers to it"])
        status, lines = run(SCRIPT.parent, "--session-start", session_folder=self.root)
        self.assertEqual((status, len(lines)), (0, 4))

    def test_session_start_is_silent_without_a_finding_and_outside_the_root(self):
        build(self.root, {"beta/forgotten.md": "x\n"})
        self.assertEqual(run(SCRIPT.parent, "--session-start", session_folder=self.root / "alpha"), (0, []))
        with tempfile.TemporaryDirectory() as elsewhere:
            build(self.root, {"pasted.md": "x\n"})
            self.assertEqual(run(SCRIPT.parent, "--session-start", session_folder=Path(elsewhere)), (0, []))

    def test_the_root_is_found_from_a_folder_below_it(self):
        build(self.root, {"beta/deep/forgotten.md": "x\n"})
        self.assertEqual(run(self.root / "beta/deep"), run(self.root))
        self.assertEqual(run(self.root / "beta/deep")[1][0],
                         "ORPHAN     beta/deep/forgotten.md: no reached document refers to it")
        self.assertFalse((self.root / "beta/deep" / BASELINE).exists())

    def test_a_tree_without_a_settings_file_is_not_checked(self):
        (self.root / SETTINGS).unlink()
        build(self.root, {"pasted.md": "x\n"})
        status, lines, error = run(self.root / "alpha", errors=True)
        self.assertEqual((status, lines), (2, []))
        self.assertIn(f"No {SETTINGS} in ", error)
        self.assertFalse((self.root / BASELINE).exists())
        self.assertEqual(run(SCRIPT.parent, "--session-start", session_folder=self.root / "alpha"), (0, []))

    def test_a_settings_file_of_empty_braces_uses_the_defaults(self):
        build(self.root, {SETTINGS: "{}", "beta/AGENTS.md": "Read `beta-guide.md`.\n\n## Decisions\n\nNormalise.\n"})
        # No file holds unsorted notes, no folder is other people's, and DECISIONS and SPELLING are run.
        # LONG looks at reached documents only, so the long page that nobody refers to is an orphan and no more.
        self.assertEqual(self.findings(), [
            "ORPHAN     alpha/!Software Team/their-notes.md: no reached document refers to it",
            "ORPHAN     alpha/source-material-from-others/their-page.md: no reached document refers to it",
            "LONG       inbox-to-be-filed.md: 501 lines, 2 kB (limits: 400 lines, 60 kB)",
            "DECISIONS  beta/AGENTS.md:3 a list of decisions: write each one where the thing it decides is described",
            "SPELLING   beta/AGENTS.md:5 British spelling: Normalise",
            "SECRET     alpha/!Software Team/their-notes.md:1 looks like a password or a private key",
            "SECRET     alpha/source-material-from-others/their-page.md:1 looks like a password or a private key",
            "SECRET     inbox-to-be-filed.md:1 looks like a password or a private key"])

    def test_the_two_checks_of_the_instruction_files_can_be_left_out(self):
        instructions = {"beta/AGENTS.md": "Read `beta-guide.md`.\n\n## Decisions\n\nNormalise.\n"}
        build(self.root, {SETTINGS: json.dumps({"checks_of_instruction_files": ["SPELLING"]}), **instructions})
        self.assertEqual([line for line in self.findings() if "beta/AGENTS.md" in line],
                         ["SPELLING   beta/AGENTS.md:5 British spelling: Normalise"])
        build(self.root, {SETTINGS: json.dumps({"checks_of_instruction_files": []})})
        self.assertEqual([line for line in self.findings() if "beta/AGENTS.md" in line], [])

    def test_the_limits_and_the_name_of_the_instruction_files_are_settings(self):
        build(self.root, {SETTINGS: json.dumps({"instruction_file": "CLAUDE.md", "max_lines": 2,
                                                "max_bytes_of_instruction_file": 20}),
                          "CLAUDE.md": "Read `shared-notes.md`.\n", "shared-notes.md": "1\n2\n3\n"})
        self.assertEqual(self.findings(), [                  # the AGENTS.md files are documents nobody refers to
            "ORPHAN     AGENTS.md: no reached document refers to it",
            "ORPHAN     inbox-to-be-filed.md: no reached document refers to it",
            "LONG       CLAUDE.md: 1 lines, 0 kB (limits: 2 lines, 0 kB)",
            "LONG       shared-notes.md: 3 lines, 0 kB (limits: 2 lines, 60 kB)",
            "SECRET     inbox-to-be-filed.md:1 looks like a password or a private key"])

    def test_a_folder_that_is_left_out_is_not_looked_into(self):
        build(self.root, {"beta/Run-Products/report.md": "password: Abc12345\n", "beta/kept/report.md": "x\n"})
        self.assertEqual(self.findings(), [
            "ORPHAN     beta/Run-Products/report.md: no reached document refers to it",
            "ORPHAN     beta/kept/report.md: no reached document refers to it",
            "SECRET     beta/Run-Products/report.md:1 looks like a password or a private key"])
        build(self.root, {SETTINGS: json.dumps({"left_out": ["run-*"]}), "beta/AGENTS.md": "Read `beta-guide.md`.\n"})
        self.assertIn("ORPHAN     beta/kept/report.md: no reached document refers to it", self.findings())
        self.assertFalse(any("Run-Products" in line for line in self.findings()))

    def test_a_name_in_the_settings_file_that_is_not_known(self):
        for settings in ({"inbox": "inbox-to-be-filed.md"}, {"checks_of_instruction_files": ["GRAMMAR"]}):
            build(self.root, {SETTINGS: json.dumps(settings)})
            status, lines, error = run(self.root, errors=True)
            self.assertEqual((status, lines), (2, []))
            self.assertIn("not known: " + ("inbox" if "inbox" in settings else "GRAMMAR"), error)

    def test_session_start_writes_no_file(self):
        run(SCRIPT.parent, "--session-start", session_folder=self.root)
        self.assertFalse((self.root / BASELINE).exists())
        run(self.root)
        self.assertTrue((self.root / BASELINE).exists())


if __name__ == "__main__":
    unittest.main()
