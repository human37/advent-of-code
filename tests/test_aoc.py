from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
import importlib.machinery
import importlib.util
import io
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
AOC_PATH = REPO_ROOT / "aoc"

_loader = importlib.machinery.SourceFileLoader("aoc_cli", str(AOC_PATH))
_spec = importlib.util.spec_from_loader("aoc_cli", _loader)
assert _spec is not None
aoc = importlib.util.module_from_spec(_spec)
sys.modules["aoc_cli"] = aoc
_loader.exec_module(aoc)

EST = timezone(timedelta(hours=-5))

_data_home = tempfile.TemporaryDirectory()


def setUpModule() -> None:
    # Keep install_nvim_plugin() out of the real Neovim data directory.
    mock.patch.dict(os.environ, {"XDG_DATA_HOME": _data_home.name}).start()


def tearDownModule() -> None:
    mock.patch.stopall()
    _data_home.cleanup()

PART1_HTML = """<!DOCTYPE html>
<html><body><main>
<article class="day-desc">
  <h2>--- Day 4: Sample Puzzle ---</h2>
  <p>Before we begin, note that syntax looks like <code>KEY=VALUE</code> in configs.</p>
  <pre><code>HEADER=1
</code></pre>
  <p>For example, consider the following grid with <em>highlighted</em> cells and &lt;tags&gt; &amp; entities:</p>
  <pre><code>    [D]    
[N] [C]    
[Z] [M] [P]
 1   2   <em>3</em> 
</code></pre>
  <p>Rules:</p>
  <ul>
    <li>Move <code>top</code> item from stack <em>one</em>.</li>
    <li>Keep leading spaces intact.</li>
  </ul>
</article>
</main></body></html>
"""

PART2_HTML = """<!DOCTYPE html>
<html><body><main>
<article class="day-desc">
  <h2>--- Day 4: Sample Puzzle ---</h2>
  <p>For example:</p>
  <pre><code>10
20
</code></pre>
</article>
<p>Your puzzle answer was <code>30</code>.</p>
<article class="day-desc">
  <h2 id="part2">--- Part Two ---</h2>
  <p>Now multiply instead of add.</p>
</article>
</main></body></html>
"""


class HtmlParsingTests(unittest.TestCase):
    def test_parse_part1_preserves_spaces_and_strips_pre_em(self) -> None:
        problem_text, blocks = aoc.parse_problem_html(PART1_HTML)
        self.assertEqual(len(blocks), 2)
        self.assertEqual(blocks[0].text, "HEADER=1\n")
        self.assertEqual(
            blocks[1].text,
            "    [D]    \n[N] [C]    \n[Z] [M] [P]\n 1   2   3 \n",
        )
        self.assertIn("## --- Day 4: Sample Puzzle ---", problem_text)
        self.assertIn("**highlighted**", problem_text)
        self.assertIn("<tags> & entities", problem_text)
        self.assertIn("`KEY=VALUE`", problem_text)
        self.assertIn("- Move `top` item from stack **one**.", problem_text)
        self.assertIn("```aoc\n", problem_text)
        self.assertIn(" 1   2   <b>3</b> \n", problem_text)
        self.assertIn("---\n\n[Part 2 not unlocked yet", problem_text)

    def test_pick_example_block_prefers_for_example_cue(self) -> None:
        _, blocks = aoc.parse_problem_html(PART1_HTML)
        chosen = aoc.pick_example_block(blocks)
        self.assertIsNotNone(chosen)
        assert chosen is not None
        self.assertEqual(chosen.index, 2)
        self.assertTrue(chosen.text.startswith("    [D]    \n"))

    def test_pick_example_block_fallback_and_explicit(self) -> None:
        html = """<article class="day-desc"><h2>--- Day 1 ---</h2>
        <p>Input looks like this:</p><pre><code>alpha\n</code></pre>
        <p>Another block:</p><pre><code>beta\n</code></pre></article>"""
        _, blocks = aoc.parse_problem_html(html)
        first = aoc.pick_example_block(blocks)
        assert first is not None
        self.assertEqual(first.index, 1)
        second = aoc.pick_example_block(blocks, explicit_index=2)
        assert second is not None
        self.assertEqual(second.text, "beta\n")
        with self.assertRaises(aoc.AocError):
            aoc.pick_example_block(blocks, explicit_index=3)

    def test_parse_part2_and_answers(self) -> None:
        problem_text, blocks = aoc.parse_problem_html(PART2_HTML)
        self.assertEqual(len(blocks), 1)
        self.assertIn("## --- Part Two ---", problem_text)
        self.assertIn("Your puzzle answer was 30.", problem_text)
        self.assertNotIn("[Part 2 not unlocked yet", problem_text)

    def test_em_inside_inline_code_and_pre_ansi_rendering(self) -> None:
        html = """<article class="day-desc">
          <h2>--- Day 4: Bingo ---</h2>
          <p>Row: <code><em>14 21 17 24 4</em></code> and score <code>188 * 24 = <em>4512</em></code>.</p>
          <pre><code>22 13 17 <em>11</em>  0\n</code></pre>
        </article>"""
        problem_md, blocks = aoc.parse_problem_html(html)
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0].text, "22 13 17 11  0\n")
        self.assertIn("**`14 21 17 24 4`**", problem_md)
        self.assertIn("`188 * 24 = `**`4512`**", problem_md)
        self.assertIn("```aoc\n22 13 17 <b>11</b>  0\n```", problem_md)

        clean_md, spans = aoc.split_emphasis(problem_md)
        self.assertIn("```\n22 13 17 11  0\n```", clean_md)
        self.assertNotIn("<b>", clean_md)
        self.assertEqual(spans, [(clean_md.split("\n").index("22 13 17 11  0"), 9, 11)])
        self.assertEqual(aoc.render_problem_ansi(clean_md, spans), aoc.render_problem_ansi(problem_md))

        ansi = aoc.render_problem_ansi(problem_md)
        self.assertNotIn("<b>", ansi)
        self.assertNotIn("```", ansi)
        self.assertIn("\033[1;36m--- Day 4: Bingo ---\033[0m", ansi)
        self.assertIn("\033[1;33m11\033[0m", ansi)
        self.assertIn("\033[1;33m4512\033[0m", ansi)


class TargetResolutionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "2024" / "p2").mkdir(parents=True)
        (self.root / "2025" / "p3").mkdir(parents=True)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_explicit_year_and_day(self) -> None:
        t = aoc.resolve_target(self.root, self.root, [2025, 4], mode="pull")
        self.assertEqual(t, aoc.ProblemTarget(2025, 4))

    def test_single_day_inside_year_dir(self) -> None:
        t = aoc.resolve_target(self.root, self.root / "2024", [5], mode="pull")
        self.assertEqual(t, aoc.ProblemTarget(2024, 5))

    def test_zero_args_inside_problem_dir(self) -> None:
        t = aoc.resolve_target(self.root, self.root / "2025" / "p3", [], mode="run")
        self.assertEqual(t, aoc.ProblemTarget(2025, 3))

    def test_zero_args_run_from_root_picks_latest(self) -> None:
        buf = io.StringIO()
        with redirect_stderr(buf):
            t = aoc.resolve_target(self.root, self.root, [], mode="run")
        self.assertEqual(t, aoc.ProblemTarget(2025, 3))
        self.assertIn("2025/p3", buf.getvalue())

    def test_zero_args_pull_in_december_vs_off_season(self) -> None:
        dec = datetime(2025, 12, 7, 10, 0, tzinfo=EST)
        t = aoc.resolve_target(self.root, self.root, [], mode="pull", now_est=dec)
        self.assertEqual(t, aoc.ProblemTarget(2025, 7))

        nov = datetime(2026, 11, 27, 10, 0, tzinfo=EST)
        with self.assertRaises(aoc.AocError) as ctx:
            aoc.resolve_target(self.root, self.root, [], mode="pull", now_est=nov)
        self.assertIn("2025 4", str(ctx.exception))


class InitTests(unittest.TestCase):
    def test_init_links_checkout_and_updates_zsh_path_once(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            rc = home / ".zshrc"
            rc.write_text("# existing config\n", encoding="utf-8")
            args = aoc.build_parser().parse_args(["init"])
            with mock.patch.dict(os.environ, {"PATH": "/usr/bin", "SHELL": "/bin/zsh"}):
                with redirect_stdout(io.StringIO()):
                    self.assertEqual(aoc.cmd_init(args, home=home), 0)
                    self.assertEqual(aoc.cmd_init(args, home=home), 0)
            self.assertEqual((home / ".local/bin/aoc").resolve(), AOC_PATH)
            self.assertEqual(rc.read_text().count('export PATH="$HOME/.local/bin:$PATH"'), 1)

    def test_init_keeps_existing_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            bin_dir = home / ".local/bin"
            bin_dir.mkdir(parents=True)
            (bin_dir / "aoc").write_text("another command", encoding="utf-8")
            args = aoc.build_parser().parse_args(["init"])
            with self.assertRaises(aoc.AocError):
                aoc.cmd_init(args, home=home)
            self.assertEqual((bin_dir / "aoc").read_text(), "another command")


class WorkflowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.session_file = self.root / ".config" / "aoc" / "session"
        self.parser = aoc.build_parser()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_auth_saves_clean_token_and_env_precedence(self) -> None:
        args = self.parser.parse_args(["auth", "session=abc123token\n", "--no-verify"])
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("AOC_SESSION", None)
            rc = aoc.cmd_auth(args, repo_root=self.root, session_file=self.session_file)
            self.assertEqual(rc, 0)
            self.assertEqual(self.session_file.read_text(), "abc123token\n")
            mode = stat.S_IMODE(self.session_file.stat().st_mode)
            self.assertEqual(mode, 0o600)
            tok, src = aoc.load_session(repo_root=self.root, session_file=self.session_file)
            self.assertEqual(tok, "abc123token")
            self.assertEqual(src, str(self.session_file))

            os.environ["AOC_SESSION"] = "session=envtoken999"
            tok2, src2 = aoc.load_session(repo_root=self.root, session_file=self.session_file)
            self.assertEqual(tok2, "envtoken999")
            self.assertEqual(src2, "env:AOC_SESSION")

    def test_extract_logged_in_user(self) -> None:
        self.assertEqual(
            aoc.extract_logged_in_user(
                '<header><div class="user">Ammon Taylor <span class="star-count">12*</span></div></header>'
            ),
            "Ammon Taylor 12*",
        )
        self.assertEqual(
            aoc.extract_logged_in_user(
                '<header><div class="user">(anonymous user #123456)</div></header>'
            ),
            "(anonymous user #123456)",
        )
        self.assertIsNone(
            aoc.extract_logged_in_user(
                '<header><nav><ul><li><a href="/auth/login">[Log In]</a></li></ul></nav></header>'
            )
        )

    def test_auth_verify_invalid_and_check(self) -> None:
        logged_in_html = '<header><div class="user">Ammon Taylor <span class="star-count">12*</span></div></header>'
        logged_out_html = '<header><a href="/auth/login">[Log In]</a></header>'

        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("AOC_SESSION", None)

            # Invalid token must raise AocError and NOT write session file
            bad_args = self.parser.parse_args(["auth", "badtok"])
            with mock.patch.object(aoc, "fetch_url", return_value=logged_out_html):
                with self.assertRaises(aoc.AocError):
                    aoc.cmd_auth(bad_args, repo_root=self.root, session_file=self.session_file)
            self.assertFalse(self.session_file.exists())

            # Valid token verifies, prints user, and saves 0600 file
            good_args = self.parser.parse_args(["auth", "goodtok"])
            out = io.StringIO()
            with mock.patch.object(aoc, "fetch_url", return_value=logged_in_html):
                with redirect_stdout(out):
                    rc = aoc.cmd_auth(good_args, repo_root=self.root, session_file=self.session_file)
            self.assertEqual(rc, 0)
            self.assertIn("Logged in as Ammon Taylor 12*", out.getvalue())
            self.assertEqual(self.session_file.read_text(), "goodtok\n")

            # Existing good cookie must NOT be overwritten by a bad cookie
            with mock.patch.object(aoc, "fetch_url", return_value=logged_out_html):
                with self.assertRaises(aoc.AocError):
                    aoc.cmd_auth(bad_args, repo_root=self.root, session_file=self.session_file)
            self.assertEqual(self.session_file.read_text(), "goodtok\n")

            # --check prints logged-in user and source
            check_args = self.parser.parse_args(["auth", "--check"])
            out = io.StringIO()
            with mock.patch.object(aoc, "fetch_url", return_value=logged_in_html):
                with redirect_stdout(out):
                    rc = aoc.cmd_auth(check_args, repo_root=self.root, session_file=self.session_file)
            self.assertEqual(rc, 0)
            self.assertIn("Logged in as Ammon Taylor 12*", out.getvalue())
            self.assertIn(str(self.session_file), out.getvalue())

    def test_pull_repull_force_and_missing_session(self) -> None:
        # 1. Missing session still scaffolds everything except input.txt
        args = self.parser.parse_args(["pull", "2025", "4"])
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("AOC_SESSION", None)
            with mock.patch.object(aoc, "fetch_url", return_value=PART1_HTML) as mocked:
                err_buf = io.StringIO()
                with redirect_stderr(err_buf), redirect_stdout(io.StringIO()):
                    rc = aoc.cmd_pull(
                        args,
                        repo_root=self.root,
                        cwd=self.root,
                        session_file=self.session_file,
                    )
                self.assertEqual(rc, 0)
                mocked.assert_called_once_with(
                    "https://adventofcode.com/2025/day/4", session=None
                )
                self.assertIn("no session configured", err_buf.getvalue())

        pdir = self.root / "2025" / "p4"
        self.assertTrue((pdir / "problem.md").is_file())
        self.assertFalse((pdir / "problem.txt").exists())
        problem_md = (pdir / "problem.md").read_text(encoding="utf-8")
        self.assertNotIn("<b>", problem_md)
        self.assertIn("```\n    [D]    \n", problem_md)
        (span,) = aoc.read_emphasis(pdir / "problem.md")
        self.assertEqual(problem_md.split("\n")[span[0]][span[1] : span[2]], "3")
        self.assertTrue((pdir / "example-input.txt").is_file())
        self.assertTrue((pdir / "p1.py").is_file())
        self.assertTrue((pdir / "p2.py").is_file())
        self.assertFalse((pdir / "input.txt").exists())

        # Customize p1.py, p2.py, and example-input.txt before re-pulling with session
        (pdir / "p1.py").write_text("# custom p1\n", encoding="utf-8")
        (pdir / "p2.py").write_text("# custom p2\n", encoding="utf-8")
        (pdir / "example-input.txt").write_text("custom-ex\n", encoding="utf-8")
        self.session_file.parent.mkdir(parents=True, exist_ok=True)
        self.session_file.write_text("tok123\n", encoding="utf-8")

        def fake_fetch(url: str, session: str | None = None) -> str:
            if url.endswith("/input"):
                return "real-input\n"
            return PART2_HTML

        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("AOC_SESSION", None)
            with mock.patch.object(aoc, "fetch_url", side_effect=fake_fetch) as mocked:
                with redirect_stdout(io.StringIO()):
                    rc = aoc.cmd_pull(
                        args,
                        repo_root=self.root,
                        cwd=pdir,
                        session_file=self.session_file,
                    )
                self.assertEqual(rc, 0)
                self.assertEqual(mocked.call_count, 2)

            self.assertIn("## --- Part Two ---", (pdir / "problem.md").read_text())
            self.assertEqual((pdir / "input.txt").read_text(), "real-input\n")
            self.assertEqual((pdir / "example-input.txt").read_text(), "custom-ex\n")
            self.assertEqual((pdir / "p1.py").read_text(), "# custom p1\n")
            self.assertEqual((pdir / "p2.py").read_text(), "# custom p2\n")

            # Re-pull again without --force should NOT re-fetch /input
            with mock.patch.object(aoc, "fetch_url", side_effect=fake_fetch) as mocked:
                with redirect_stdout(io.StringIO()):
                    rc = aoc.cmd_pull(
                        self.parser.parse_args(["pull"]),
                        repo_root=self.root,
                        cwd=pdir,
                        session_file=self.session_file,
                    )
                self.assertEqual(rc, 0)
                mocked.assert_called_once_with(
                    "https://adventofcode.com/2025/day/4", session="tok123"
                )

            # --force updates input.txt and example-input.txt while preserving code
            force_args = self.parser.parse_args(["pull", "--force"])
            with mock.patch.object(aoc, "fetch_url", side_effect=fake_fetch) as mocked:
                with redirect_stdout(io.StringIO()):
                    rc = aoc.cmd_pull(
                        force_args,
                        repo_root=self.root,
                        cwd=pdir,
                        session_file=self.session_file,
                    )
                self.assertEqual(rc, 0)
                self.assertEqual(mocked.call_count, 2)
            self.assertEqual((pdir / "example-input.txt").read_text(), "10\n20\n")
            self.assertEqual((pdir / "p1.py").read_text(), "# custom p1\n")
            self.assertEqual((pdir / "p2.py").read_text(), "# custom p2\n")

            # --example-index switches example-input.txt
            idx_args = self.parser.parse_args(["pull", "--example-index", "1"])
            with mock.patch.object(aoc, "fetch_url", return_value=PART1_HTML):
                with redirect_stdout(io.StringIO()):
                    rc = aoc.cmd_pull(
                        idx_args,
                        repo_root=self.root,
                        cwd=pdir,
                        session_file=self.session_file,
                    )
                self.assertEqual(rc, 0)
            self.assertEqual((pdir / "example-input.txt").read_text(), "HEADER=1\n")

    def test_run_modes_starter_legacy_and_errors(self) -> None:
        pdir = self.root / "2025" / "p5"
        pdir.mkdir(parents=True)
        (pdir / "example-input.txt").write_text("3\n4\n", encoding="utf-8")
        (pdir / "input.txt").write_text("10\n20\n", encoding="utf-8")
        (pdir / "custom.txt").write_text("7\n8\n", encoding="utf-8")

        template_p1 = aoc.render_solution_template(1).replace(
            "    # TODO: implement part 1\n    return None",
            "    return sum(int(x) for x in data)",
        )
        template_p2 = aoc.render_solution_template(2).replace(
            "    # TODO: implement part 2\n    return None",
            "    return len(data)",
        )
        (pdir / "p1.py").write_text(template_p1, encoding="utf-8")
        (pdir / "p2.py").write_text(template_p2, encoding="utf-8")

        # Direct standalone execution of generated template (default input.txt and arg)
        direct_default = aoc.subprocess.run(
            [sys.executable, str(pdir / "p1.py")],
            cwd=pdir,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("Part 1 (input.txt): 30", direct_default.stdout)

        direct_example = aoc.subprocess.run(
            [sys.executable, str(pdir / "p1.py"), "example-input.txt"],
            cwd=pdir,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("Part 1 (example-input.txt): 7", direct_example.stdout)

        real_run = aoc.subprocess.run

        def capturing_run(*args, **kwargs):
            res = real_run(*args, capture_output=True, text=True, **kwargs)
            sys.stdout.write(res.stdout)
            sys.stderr.write(res.stderr)
            return res

        with mock.patch.object(aoc.subprocess, "run", side_effect=capturing_run):
            # Run -1 -e
            out = io.StringIO()
            with redirect_stdout(out):
                rc = aoc.cmd_run(
                    self.parser.parse_args(["run", "2025", "5", "-1", "-e"]),
                    repo_root=self.root,
                    cwd=self.root,
                )
            self.assertEqual(rc, 0)
            self.assertIn("Part 1 (example-input.txt): 7", out.getvalue())

            # Run -2 (real input)
            out = io.StringIO()
            with redirect_stdout(out):
                rc = aoc.cmd_run(
                    self.parser.parse_args(["run", "-2"]),
                    repo_root=self.root,
                    cwd=pdir,
                )
            self.assertEqual(rc, 0)
            self.assertIn("Part 2 (input.txt): 2", out.getvalue())

            # Run -1 -b (both)
            out = io.StringIO()
            with redirect_stdout(out):
                rc = aoc.cmd_run(
                    self.parser.parse_args(["run", "-1", "-b"]),
                    repo_root=self.root,
                    cwd=pdir,
                )
            self.assertEqual(rc, 0)
            self.assertIn("Part 1 (example-input.txt): 7", out.getvalue())
            self.assertIn("Part 1 (input.txt): 30", out.getvalue())

            # Run -1 -i custom.txt
            out = io.StringIO()
            with redirect_stdout(out):
                rc = aoc.cmd_run(
                    self.parser.parse_args(["run", "-1", "-i", "custom.txt"]),
                    repo_root=self.root,
                    cwd=pdir,
                )
            self.assertEqual(rc, 0)
            self.assertIn("Part 1 (custom.txt): 15", out.getvalue())

            # Run default (both p1.py and p2.py)
            out = io.StringIO()
            with redirect_stdout(out):
                rc = aoc.cmd_run(
                    self.parser.parse_args(["run"]),
                    repo_root=self.root,
                    cwd=pdir,
                )
            self.assertEqual(rc, 0)
            self.assertIn("Part 1 (input.txt): 30", out.getvalue())
            self.assertIn("Part 2 (input.txt): 2", out.getvalue())

            # Missing input.txt error
            (pdir / "input.txt").unlink()
            with self.assertRaises(aoc.AocError) as ctx:
                aoc.cmd_run(
                    self.parser.parse_args(["run", "-1"]),
                    repo_root=self.root,
                    cwd=pdir,
                )
            self.assertIn("Missing", str(ctx.exception))

            # Failing script returns non-zero
            (pdir / "p1.py").write_text("import sys; sys.exit(2)\n", encoding="utf-8")
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                rc = aoc.cmd_run(
                    self.parser.parse_args(["run", "-1", "-e"]),
                    repo_root=self.root,
                    cwd=pdir,
                )
            self.assertEqual(rc, 2)

            # Legacy solution.py support
            legacy_dir = self.root / "2023" / "p1"
            legacy_dir.mkdir(parents=True)
            (legacy_dir / "input.txt").write_text("hi\n", encoding="utf-8")
            (legacy_dir / "solution.py").write_text(
                "print(open('input.txt').read().strip())\n", encoding="utf-8"
            )
            out = io.StringIO()
            with redirect_stdout(out):
                rc = aoc.cmd_run(
                    self.parser.parse_args(["run", "2023", "1"]),
                    repo_root=self.root,
                    cwd=self.root,
                )
            self.assertEqual(rc, 0)
            self.assertIn("hi", out.getvalue())

    def test_problem_and_list_examples(self) -> None:
        pdir = self.root / "2025" / "p7"
        pdir.mkdir(parents=True)
        (pdir / "problem.txt").write_text("--- Day 7 ---\nHello\n", encoding="utf-8")

        out = io.StringIO()
        with mock.patch.object(aoc, "color_enabled", return_value=False):
            with redirect_stdout(out):
                rc = aoc.cmd_problem(
                    self.parser.parse_args(["problem"]),
                    repo_root=self.root,
                    cwd=pdir,
                )
        self.assertEqual(rc, 0)
        self.assertEqual(out.getvalue(), "--- Day 7 ---\nHello\n")

        # problem.md takes precedence over problem.txt and --open invokes editor
        (pdir / "problem.md").write_text("## --- Day 7 ---\n**Bold**\n", encoding="utf-8")
        with mock.patch.dict(os.environ, {"EDITOR": "nvim"}, clear=False):
            with mock.patch.object(
                aoc.subprocess,
                "run",
                return_value=aoc.subprocess.CompletedProcess(["nvim"], 0),
            ) as run_mock:
                rc = aoc.cmd_problem(
                    self.parser.parse_args(["problem", "--open"]),
                    repo_root=self.root,
                    cwd=pdir,
                )
        self.assertEqual(rc, 0)
        run_mock.assert_called_once_with(["nvim", str(pdir / "problem.md")], check=False)
        self.assertEqual(aoc.nvim_plugin_link().resolve(), aoc.NVIM_PROBLEM_LUA.resolve())

        out = io.StringIO()
        with mock.patch.object(aoc, "fetch_url", return_value=PART1_HTML):
            with redirect_stdout(out):
                rc = aoc.cmd_pull(
                    self.parser.parse_args(["pull", "2025", "8", "--list-examples"]),
                    repo_root=self.root,
                    cwd=self.root,
                    session_file=self.session_file,
                )
        self.assertEqual(rc, 0)
        self.assertIn("[1] Part 1", out.getvalue())
        self.assertIn("[2] Part 1", out.getvalue())
        self.assertFalse((self.root / "2025" / "p8").exists())

    def test_copy_p1_respects_modified_p2(self) -> None:
        pdir = self.root / "2025" / "p6"
        pdir.mkdir(parents=True)
        (pdir / "p1.py").write_text("# solved p1\n", encoding="utf-8")
        (pdir / "p2.py").write_text(aoc.render_solution_template(2), encoding="utf-8")

        with redirect_stdout(io.StringIO()):
            rc = aoc.cmd_copy_p1(
                self.parser.parse_args(["copy-p1"]),
                repo_root=self.root,
                cwd=pdir,
            )
        self.assertEqual(rc, 0)
        self.assertEqual((pdir / "p2.py").read_text(), "# solved p1\n")

        # Now p2.py differs from starter template -> refused without --force
        with self.assertRaises(aoc.AocError):
            aoc.cmd_copy_p1(
                self.parser.parse_args(["copy-p1"]),
                repo_root=self.root,
                cwd=pdir,
            )

        (pdir / "p1.py").write_text("# v2 p1\n", encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            rc = aoc.cmd_copy_p1(
                self.parser.parse_args(["copy-p1", "--force"]),
                repo_root=self.root,
                cwd=pdir,
            )
        self.assertEqual(rc, 0)
        self.assertEqual((pdir / "p2.py").read_text(), "# v2 p1\n")

    def test_java_and_go_pull_and_repull_preserves_language(self) -> None:
        # Java scaffold
        java_args = self.parser.parse_args(["pull", "2025", "9", "-l", "java", "--no-input"])
        with mock.patch.object(aoc, "fetch_url", return_value=PART1_HTML):
            with redirect_stdout(io.StringIO()):
                rc = aoc.cmd_pull(
                    java_args,
                    repo_root=self.root,
                    cwd=self.root,
                    session_file=self.session_file,
                )
        self.assertEqual(rc, 0)
        jdir = self.root / "2025" / "p9"
        p1_java = (jdir / "P1.java").read_text(encoding="utf-8")
        p2_java = (jdir / "P2.java").read_text(encoding="utf-8")
        self.assertIn("public class P1", p1_java)
        self.assertIn(".formatted(", p1_java)
        self.assertNotIn('" + ', p1_java)
        self.assertIn("public class P2", p2_java)
        self.assertFalse((jdir / "p1.py").exists())

        # Re-pull without -l must NOT add p1.py
        with mock.patch.object(aoc, "fetch_url", return_value=PART2_HTML):
            with redirect_stdout(io.StringIO()):
                rc = aoc.cmd_pull(
                    self.parser.parse_args(["pull", "--no-input"]),
                    repo_root=self.root,
                    cwd=jdir,
                    session_file=self.session_file,
                )
        self.assertEqual(rc, 0)
        self.assertFalse((jdir / "p1.py").exists())
        self.assertIn("## --- Part Two ---", (jdir / "problem.md").read_text(encoding="utf-8"))

        # Go scaffold
        go_args = self.parser.parse_args(["pull", "2025", "10", "-l", "go", "--no-input"])
        with mock.patch.object(aoc, "fetch_url", return_value=PART1_HTML):
            with redirect_stdout(io.StringIO()):
                rc = aoc.cmd_pull(
                    go_args,
                    repo_root=self.root,
                    cwd=self.root,
                    session_file=self.session_file,
                )
        self.assertEqual(rc, 0)
        gdir = self.root / "2025" / "p10"
        self.assertIn("module aoc/2025/p10", (gdir / "go.mod").read_text(encoding="utf-8"))
        self.assertIn("func solve(", (gdir / "p1" / "main.go").read_text(encoding="utf-8"))
        self.assertIn("Part 2", (gdir / "p2" / "main.go").read_text(encoding="utf-8"))
        self.assertFalse((gdir / "p1.py").exists())

    def test_discover_solutions_and_build_run_command(self) -> None:
        pdir = self.root / "2024" / "p1"
        pdir.mkdir(parents=True)
        (pdir / "Solution.java").write_text("class Solution {}\n", encoding="utf-8")
        (pdir / "solution.go").write_text("package main\n", encoding="utf-8")
        inp = pdir / "input.txt"
        inp.write_text("1\n", encoding="utf-8")

        entries = aoc.discover_solutions(pdir)
        self.assertEqual([(e.lang, e.display_name) for e in entries], [("java", "Solution.java"), ("go", "solution.go")])

        with mock.patch.object(aoc.shutil, "which", return_value="/usr/bin/java"):
            cmd = aoc.build_run_command(entries[0], pdir, inp)
        self.assertEqual(cmd, ["java", "Solution.java", str(inp)])

        with mock.patch.object(aoc.shutil, "which", return_value=None):
            with self.assertRaises(aoc.AocError):
                aoc.build_run_command(entries[0], pdir, inp)
            with self.assertRaises(aoc.AocError):
                aoc.build_run_command(entries[1], pdir, inp)

        gdir = self.root / "2025" / "p11"
        (gdir / "p1").mkdir(parents=True)
        (gdir / "p1" / "main.go").write_text("package main\n", encoding="utf-8")
        go_entries = aoc.discover_solutions(gdir, lang="go")
        self.assertEqual(len(go_entries), 1)
        with mock.patch.object(aoc.shutil, "which", return_value="/usr/bin/go"):
            gcmd = aoc.build_run_command(go_entries[0], gdir, inp)
        self.assertEqual(gcmd, ["go", "run", "./p1", str(inp)])

    def test_copy_p1_java_and_go(self) -> None:
        jdir = self.root / "2025" / "p12"
        jdir.mkdir(parents=True)
        (jdir / "P1.java").write_text("public class P1 { P1 x = new P1(); }\n", encoding="utf-8")
        (jdir / "P2.java").write_text(aoc.render_solution_template(2, "java"), encoding="utf-8")

        with redirect_stdout(io.StringIO()):
            rc = aoc.cmd_copy_p1(
                self.parser.parse_args(["copy-p1"]),
                repo_root=self.root,
                cwd=jdir,
            )
        self.assertEqual(rc, 0)
        self.assertEqual((jdir / "P2.java").read_text(), "public class P2 { P2 x = new P2(); }\n")

        # Edited P2.java is protected without --force
        with self.assertRaises(aoc.AocError):
            aoc.cmd_copy_p1(
                self.parser.parse_args(["copy-p1"]),
                repo_root=self.root,
                cwd=jdir,
            )

        gdir = self.root / "2025" / "p13"
        (gdir / "p1").mkdir(parents=True)
        (gdir / "p2").mkdir(parents=True)
        (gdir / "p1" / "main.go").write_text("// go p1\n", encoding="utf-8")
        (gdir / "p2" / "main.go").write_text(aoc.render_solution_template(2, "go"), encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            rc = aoc.cmd_copy_p1(
                self.parser.parse_args(["copy-p1"]),
                repo_root=self.root,
                cwd=gdir,
            )
        self.assertEqual(rc, 0)
        self.assertEqual((gdir / "p2" / "main.go").read_text(), "// go p1\n")

    def test_choose_item_fzf_and_fallback(self) -> None:
        items = [
            aoc.PickItem("py", "python", "python preview"),
            aoc.PickItem("go", "go", "go preview"),
        ]

        # Mocked fzf: verify args, stdin payload, preview temp file, and selection
        seen: dict[str, object] = {}

        def fake_fzf(cmd, *, input=None, stdout=None, text=None, check=False):
            seen["cmd"] = cmd
            seen["input"] = input
            preview_flag = [c for c in cmd if c.startswith("--preview=")]
            self.assertEqual(len(preview_flag), 1)
            tmpdir_path = preview_flag[0].split("cat ", 1)[1].rsplit("/", 1)[0]
            self.assertEqual((Path(tmpdir_path) / "1.txt").read_text(), "go preview")
            return aoc.subprocess.CompletedProcess(cmd, 0, stdout="1\tgo\n")

        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("AOC_NO_FZF", None)
            with mock.patch.object(aoc.shutil, "which", return_value="/usr/bin/fzf"):
                with mock.patch.object(aoc.subprocess, "run", side_effect=fake_fzf):
                    chosen = aoc.choose_item(items, header="Pick lang")
        self.assertIsNotNone(chosen)
        assert chosen is not None
        self.assertEqual(chosen.value, "go")
        self.assertIn("0\tpython", str(seen["input"]))

        # Cancelled fzf (exit 130) returns None
        with mock.patch.object(aoc.shutil, "which", return_value="/usr/bin/fzf"):
            with mock.patch.object(
                aoc.subprocess,
                "run",
                return_value=aoc.subprocess.CompletedProcess(["fzf"], 130, stdout=""),
            ):
                self.assertIsNone(aoc.choose_item(items, header="Pick lang"))

        # Fallback numbered menu when fzf missing: Enter selects first item
        with mock.patch.object(aoc.shutil, "which", return_value=None):
            with mock.patch("builtins.input", return_value=""):
                with redirect_stdout(io.StringIO()):
                    chosen_default = aoc.choose_item(items, header="Pick lang")
            self.assertIsNotNone(chosen_default)
            assert chosen_default is not None
            self.assertEqual(chosen_default.value, "py")

            # Invalid input retries, then '2' selects second
            with mock.patch("builtins.input", side_effect=["99", "2"]):
                out = io.StringIO()
                with redirect_stdout(out):
                    chosen_two = aoc.choose_item(items, header="Pick lang")
            self.assertIsNotNone(chosen_two)
            assert chosen_two is not None
            self.assertEqual(chosen_two.value, "go")
            self.assertIn("Enter a number between 1 and 2", out.getvalue())

            # 'q' cancels cleanly
            with mock.patch("builtins.input", return_value="q"):
                with redirect_stdout(io.StringIO()):
                    self.assertIsNone(aoc.choose_item(items, header="Pick lang"))

    def test_bare_aoc_non_tty_prints_help(self) -> None:
        out = io.StringIO()
        with mock.patch.object(aoc, "is_interactive", return_value=False):
            with redirect_stdout(out):
                rc = aoc.main([])
        self.assertEqual(rc, 0)
        self.assertIn("usage: aoc", out.getvalue())

    def test_lang_switches_untouched_python_to_go_and_back(self) -> None:
        pdir = self.root / "2021" / "p4"
        pdir.mkdir(parents=True)
        (pdir / "input.txt").write_text("1,2\n", encoding="utf-8")
        (pdir / "p1.py").write_text(aoc.render_solution_template(1, "python"), encoding="utf-8")
        (pdir / "p2.py").write_text(aoc.render_solution_template(2, "python"), encoding="utf-8")
        (pdir / "__pycache__").mkdir()
        (pdir / "__pycache__" / "p1.cpython-313.pyc").write_bytes(b"pyc")

        # Switch Python -> Go (untouched files deleted automatically)
        out = io.StringIO()
        with redirect_stdout(out):
            rc = aoc.cmd_lang(
                self.parser.parse_args(["lang", "2021", "4", "go"]),
                repo_root=self.root,
                cwd=self.root,
            )
        self.assertEqual(rc, 0)
        self.assertFalse((pdir / "p1.py").exists())
        self.assertFalse((pdir / "p2.py").exists())
        self.assertFalse((pdir / "__pycache__").exists())
        self.assertTrue((pdir / "input.txt").is_file())
        self.assertTrue((pdir / "go.mod").is_file())
        self.assertTrue((pdir / "p1" / "main.go").is_file())
        self.assertTrue((pdir / "p2" / "main.go").is_file())

        # Switch Go -> Python from inside pdir (untouched Go files + empty p1/p2 dirs deleted)
        out = io.StringIO()
        with redirect_stdout(out):
            rc = aoc.cmd_lang(
                self.parser.parse_args(["switch", "py"]),
                repo_root=self.root,
                cwd=pdir,
            )
        self.assertEqual(rc, 0)
        self.assertFalse((pdir / "go.mod").exists())
        self.assertFalse((pdir / "p1").exists())
        self.assertFalse((pdir / "p2").exists())
        self.assertTrue((pdir / "p1.py").is_file())
        self.assertTrue((pdir / "p2.py").is_file())

    def test_lang_modified_files_guard_keep_force_and_interactive(self) -> None:
        pdir = self.root / "2021" / "p5"
        pdir.mkdir(parents=True)
        (pdir / "p1.py").write_text("# modified solution\n", encoding="utf-8")
        (pdir / "p2.py").write_text(aoc.render_solution_template(2, "python"), encoding="utf-8")

        # Non-interactive without --force or --keep raises AocError and keeps p1.py
        with mock.patch.object(aoc, "is_interactive", return_value=False):
            with self.assertRaises(aoc.AocError) as ctx:
                aoc.cmd_lang(
                    self.parser.parse_args(["lang", "go", "2021", "5"]),
                    repo_root=self.root,
                    cwd=self.root,
                )
        self.assertIn("p1.py", str(ctx.exception))
        self.assertTrue((pdir / "p1.py").is_file())
        self.assertFalse((pdir / "go.mod").exists())

        # Interactive 'c' cancels without changing files
        with mock.patch.object(aoc, "is_interactive", return_value=True):
            with mock.patch("builtins.input", return_value="c"):
                with redirect_stdout(io.StringIO()):
                    rc = aoc.cmd_lang(
                        self.parser.parse_args(["lang", "go"]),
                        repo_root=self.root,
                        cwd=pdir,
                    )
        self.assertEqual(rc, 0)
        self.assertTrue((pdir / "p1.py").is_file())
        self.assertFalse((pdir / "go.mod").exists())

        # Interactive 'k' (or --keep) keeps Python and adds Go
        with mock.patch.object(aoc, "is_interactive", return_value=True):
            with mock.patch("builtins.input", return_value="k"):
                with redirect_stdout(io.StringIO()):
                    rc = aoc.cmd_lang(
                        self.parser.parse_args(["lang", "go"]),
                        repo_root=self.root,
                        cwd=pdir,
                    )
        self.assertEqual(rc, 0)
        self.assertTrue((pdir / "p1.py").is_file())
        self.assertTrue((pdir / "p1" / "main.go").is_file())

        # Remove Go to reset, then test --keep flag and --force / interactive 'd'
        aoc.remove_language_files(pdir, aoc.ProblemTarget(2021, 5), "go")
        with redirect_stdout(io.StringIO()):
            rc = aoc.cmd_lang(
                self.parser.parse_args(["lang", "-l", "java", "--keep"]),
                repo_root=self.root,
                cwd=pdir,
            )
        self.assertEqual(rc, 0)
        self.assertTrue((pdir / "p1.py").is_file())
        self.assertTrue((pdir / "P1.java").is_file())

        # Interactive 'd' deletes modified p1.py and untouched P1.java/P2.java when switching to Go
        with mock.patch.object(aoc, "is_interactive", return_value=True):
            with mock.patch("builtins.input", return_value="d"):
                with redirect_stdout(io.StringIO()):
                    rc = aoc.cmd_lang(
                        self.parser.parse_args(["lang", "go"]),
                        repo_root=self.root,
                        cwd=pdir,
                    )
        self.assertEqual(rc, 0)
        self.assertFalse((pdir / "p1.py").exists())
        self.assertFalse((pdir / "P1.java").exists())
        self.assertTrue((pdir / "p1" / "main.go").is_file())

        # Modified Go file with --force deletes and switches to Java
        (pdir / "p1" / "main.go").write_text("// modified go\n", encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            rc = aoc.cmd_lang(
                self.parser.parse_args(["switch", "-l", "java", "--force"]),
                repo_root=self.root,
                cwd=pdir,
            )
        self.assertEqual(rc, 0)
        self.assertFalse((pdir / "go.mod").exists())
        self.assertFalse((pdir / "p1").exists())
        self.assertTrue((pdir / "P1.java").is_file())


    def test_submit_verdicts_and_local_check(self) -> None:
        user = '<div class="user">Ammon</div>'
        unsolved = f"<html>{user}<main><article>Part 1</article></main></html>"
        part1_done = f"<html>{user}<main><p>Your puzzle answer was <code>30</code>.</p></main></html>"
        right = "<main><article><p>That's the right answer! <a>[Continue to Part Two]</a></p></article></main>"
        wrong = (
            "<main><article><p>That's not the right answer; your answer is too high. "
            "Please wait one minute before trying again. <a>[Return to Day 5]</a></p></article></main>"
        )
        recent = "<main><article><p>You gave an answer too recently. You have 4m 12s left to wait.</p></article></main>"

        pdir = self.root / "2025" / "p5"
        pdir.mkdir(parents=True)
        (pdir / "input.txt").write_text("10\n20\n", encoding="utf-8")
        (pdir / "p1.py").write_text(
            aoc.render_solution_template(1).replace(
                "    # TODO: implement part 1\n    return None",
                "    print('debug noise')\n    return sum(int(x) for x in data)",
            ),
            encoding="utf-8",
        )
        (pdir / "p2.py").write_text(aoc.render_solution_template(2), encoding="utf-8")

        def run(argv: list[str], page: str, response: str | None = None):
            calls: list[tuple[str, dict | None]] = []

            def fake_fetch(url, session=None, data=None):
                calls.append((url, data))
                return page if data is None else response

            out = io.StringIO()
            with mock.patch.dict(os.environ, {"AOC_SESSION": "tok"}):
                with mock.patch.object(aoc, "fetch_url", side_effect=fake_fetch):
                    with redirect_stdout(out):
                        rc = aoc.cmd_submit(
                            self.parser.parse_args(["submit", "2025", "5", *argv]),
                            repo_root=self.root,
                            cwd=self.root,
                            session_file=self.session_file,
                        )
            return rc, out.getvalue(), calls

        # Next unsolved part is run on input.txt; the last output line is the answer.
        rc, out, calls = run([], unsolved, right)
        self.assertEqual(rc, 0)
        self.assertIn("Correct! 30", out)
        self.assertEqual(
            calls[-1],
            ("https://adventofcode.com/2025/day/5/answer", {"level": "1", "answer": "30"}),
        )

        rc, out, calls = run(["-a", "99"], unsolved, wrong)
        self.assertEqual(rc, 1)
        self.assertIn("Incorrect: 99", out)
        self.assertIn("(too high)", out)
        self.assertIn("Wait one minute", out)

        rc, out, _ = run(["-a", "99"], unsolved, recent)
        self.assertEqual(rc, 2)
        self.assertIn("4m 12s left to wait", out)

        # An already-solved part is judged locally and never posted.
        for answer, expected_rc in (("30", 0), ("31", 1)):
            rc, out, calls = run(["-1", "-a", answer], part1_done)
            self.assertEqual(rc, expected_rc)
            self.assertEqual(len(calls), 1)

        # Unimplemented solution, Part 2 before Part 1, and a logged-out session all refuse.
        for argv, page in ((["-2"], part1_done), (["-2", "-a", "1"], unsolved), (["-a", "1"], "<html></html>")):
            with self.assertRaises(aoc.AocError):
                run(argv, page, right)

        self.assertEqual(aoc.extract_answer("x\nPart 2 (input.txt): abc\n\n"), "abc")
        self.assertEqual(aoc.extract_answer("1924\n"), "1924")
        self.assertIsNone(aoc.extract_answer("Part 1 (input.txt): None\n"))

if __name__ == "__main__":
    unittest.main()
