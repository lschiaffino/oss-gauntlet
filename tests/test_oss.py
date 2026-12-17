"""Tests for bin/oss. gh is replaced by a fake on PATH that answers from a rule table."""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OSS = os.path.join(ROOT, "bin", "oss")

FAKE_GH = textwrap.dedent("""\
    #!/usr/bin/env python3
    import json, os, sys
    args = " ".join(sys.argv[1:])
    with open(os.environ["FAKE_GH_LOG"], "a") as f:
        f.write(args + "\\n")
    with open(os.environ["FAKE_GH_RULES"]) as f:
        rules = json.load(f)
    for prefix, out, code in rules:
        if args.startswith(prefix):
            sys.stdout.write(out)
            if code:
                sys.stderr.write(out)
            sys.exit(code)
    sys.stderr.write("fake gh: no rule for: " + args)
    sys.exit(1)
""")


class OssTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = self.tmp.name
        bindir = os.path.join(self.home, "fakebin")
        os.makedirs(bindir)
        gh = os.path.join(bindir, "gh")
        with open(gh, "w") as f:
            f.write(FAKE_GH)
        os.chmod(gh, 0o755)
        self.rules_path = os.path.join(self.home, "rules.json")
        self.log_path = os.path.join(self.home, "gh.log")
        self.rules([])
        inherited = {k: v for k, v in os.environ.items() if not k.startswith("OSS_")}
        self.env = dict(inherited, PATH=bindir + os.pathsep + os.environ["PATH"], OSS_HOME=self.home,
                        OSS_GH_USER="me", FAKE_GH_RULES=self.rules_path, FAKE_GH_LOG=self.log_path)

    def tearDown(self):
        self.tmp.cleanup()

    def rules(self, rules):
        with open(self.rules_path, "w") as f:
            json.dump(rules, f)

    def gh_calls(self):
        if not os.path.exists(self.log_path):
            return []
        with open(self.log_path) as f:
            return f.read().splitlines()

    def oss(self, *args, ok=True, answer=None):
        r = subprocess.run([sys.executable, OSS, *args], env=self.env, text=True, capture_output=True,
                           input=answer)
        if ok:
            self.assertEqual(r.returncode, 0, r.stderr)
        return r

    def ledger(self):
        with open(os.path.join(self.home, "ledger.json")) as f:
            return json.load(f)

    def write_ledger(self, entries):
        with open(os.path.join(self.home, "ledger.json"), "w") as f:
            json.dump({"entries": entries}, f)

    def package(self, cid, repo="o/r", gauntlet=True, **meta):
        d = os.path.join(self.home, "contributions", cid)
        os.makedirs(d)
        m = {"id": cid, "type": "pr", "repo": repo, "branch": "fix/1", "base": "main", "title": "Fix", **meta}
        with open(os.path.join(d, "meta.json"), "w") as f:
            json.dump(m, f)
        if gauntlet:
            with open(os.path.join(d, "gauntlet.md"), "w") as f:
                f.write("all green\n")
        return os.path.join(d, "meta.json")


class AddAndStatus(OssTest):
    def test_add_registers_a_ready_package(self):
        self.oss("add", self.package("a"))
        e = self.ledger()["entries"][0]
        self.assertEqual((e["id"], e["status"], e["dir"]), ("a", "ready", os.path.join("contributions", "a")))

    def test_add_refuses_a_duplicate_id(self):
        path = self.package("a")
        self.oss("add", path)
        r = self.oss("add", path, ok=False)
        self.assertIn("already in the ledger", r.stderr)
        self.assertEqual(len(self.ledger()["entries"]), 1)

    def test_add_refuses_meta_without_required_keys(self):
        path = os.path.join(self.home, "meta.json")
        with open(path, "w") as f:
            json.dump({"id": "a"}, f)
        r = self.oss("add", path, ok=False)
        self.assertIn("missing type, repo", r.stderr)

    def test_status_counts_open_prs_against_the_budget(self):
        self.write_ledger([{"id": "a", "type": "pr", "repo": "o/r", "status": "shipped", "pr_url": "u"},
                           {"id": "b", "type": "pr", "repo": "o/s", "status": "merged", "pr_url": "v"}])
        self.assertIn("open PRs: 1/3", self.oss("status").stdout)

    def test_skip_records_the_reason(self):
        self.oss("add", self.package("a"))
        self.oss("skip", "a", "claimed by someone else")
        e = self.ledger()["entries"][0]
        self.assertEqual((e["status"], e["skip_reason"]), ("skipped", "claimed by someone else"))


class ShipGuards(OssTest):
    def test_ship_refuses_without_gauntlet_evidence(self):
        self.oss("add", self.package("a", gauntlet=False))
        r = self.oss("ship", "a", "--yes", ok=False)
        self.assertIn("gauntlet.md is missing", r.stderr)
        self.assertEqual(self.gh_calls(), [])

    def test_ship_refuses_when_the_open_pr_budget_is_spent(self):
        self.write_ledger([{"id": f"x{i}", "type": "pr", "repo": f"o/x{i}", "status": "shipped", "pr_url": "u"}
                           for i in range(3)])
        self.oss("add", self.package("a"))
        r = self.oss("ship", "a", "--yes", ok=False)
        self.assertIn("3 PRs are already waiting", r.stderr)
        self.assertEqual(self.gh_calls(), [])

    def test_ship_refuses_a_second_open_pr_in_one_repo(self):
        self.write_ledger([{"id": "x", "type": "pr", "repo": "o/r", "status": "shipped", "pr_url": "old"}])
        self.oss("add", self.package("a"))
        r = self.oss("ship", "a", "--yes", ok=False)
        self.assertIn("a PR is already open in o/r: old", r.stderr)

    def write_interests(self, text):
        with open(os.path.join(self.home, "interests.yaml"), "w") as f:
            f.write(textwrap.dedent(text))

    def test_ship_refuses_a_blocklisted_repo(self):
        self.write_interests("""\
            topics:
              x:
                seed_repos: [o/r]
            blocklist:
              - repo: other/one
                since: 2026-01-01
                reason: bans the "good first issue" label for agents
              - repo: O/R   # case differs on purpose
                since: 2026-01-02
                reason: "AI policy: no agents"
            languages_preferred: [Go]
            """)
        self.oss("add", self.package("a"))
        r = self.oss("ship", "a", "--yes", ok=False)
        self.assertIn("o/r is in the blocklist: AI policy: no agents", r.stderr)
        self.assertEqual(self.gh_calls(), [])
        self.write_ledger([])
        self.oss("add", self.package("b", repo="other/one"))
        r = self.oss("ship", "b", "--yes", ok=False)
        self.assertIn('bans the "good first issue" label for agents', r.stderr)

    def test_ship_refuses_a_blocklisted_repo_comment_too(self):
        with open(os.path.join(self.home, "interests.json"), "w") as f:
            json.dump({"blocklist": [{"repo": "o/r"}]}, f)
        self.oss("add", self.package("a", type="comment", issue=7, issue_url="u"))
        r = self.oss("ship", "a", "--yes", ok=False)
        self.assertIn("o/r is in the blocklist: no reason given", r.stderr)

    def test_a_repo_only_named_outside_the_blocklist_can_ship(self):
        self.write_interests("""\
            topics:
              x:
                seed_repos: [o/r]
            blocklist: []
            """)
        self.oss("add", self.package("a"))
        r = self.oss("ship", "a", ok=False, answer="n\n")
        self.assertIn("cancelled", r.stderr)

    def test_ship_refuses_a_repo_in_cooldown_after_an_unmerged_pr(self):
        recent = (datetime.now(timezone.utc) - timedelta(days=5)).isoformat(timespec="seconds")
        self.write_ledger([{"id": "x", "type": "pr", "repo": "o/r", "status": "closed", "pr_url": "old",
                            "shipped_at": recent}])
        self.oss("add", self.package("a"))
        r = self.oss("ship", "a", "--yes", ok=False)
        self.assertIn("o/r is in cooldown until", r.stderr)
        self.assertEqual(self.gh_calls(), [])

    def test_cooldown_is_lifted_when_the_last_pr_was_merged(self):
        recent = (datetime.now(timezone.utc) - timedelta(days=5)).isoformat(timespec="seconds")
        older = (datetime.now(timezone.utc) - timedelta(days=9)).isoformat(timespec="seconds")
        self.write_ledger([{"id": "x", "type": "pr", "repo": "o/r", "status": "closed", "pr_url": "u1",
                            "shipped_at": older},
                           {"id": "y", "type": "pr", "repo": "o/r", "status": "merged", "pr_url": "u2",
                            "shipped_at": recent}])
        self.oss("add", self.package("a"))
        r = self.oss("ship", "a", ok=False, answer="n\n")
        self.assertNotIn("cooldown", r.stderr)
        self.assertIn("cancelled", r.stderr)

    def test_cooldown_ends_after_the_configured_days(self):
        old = (datetime.now(timezone.utc) - timedelta(days=5)).isoformat(timespec="seconds")
        self.write_ledger([{"id": "x", "type": "pr", "repo": "o/r", "status": "closed", "pr_url": "u",
                            "shipped_at": old}])
        self.oss("add", self.package("a"))
        self.env["OSS_COOLDOWN_DAYS"] = "4"
        r = self.oss("ship", "a", ok=False, answer="n\n")
        self.assertNotIn("cooldown", r.stderr)
        self.assertIn("cancelled", r.stderr)

    def test_ship_refuses_a_package_that_is_not_ready(self):
        self.write_ledger([{"id": "a", "type": "pr", "repo": "o/r", "status": "merged", "dir": "x"}])
        r = self.oss("ship", "a", "--yes", ok=False)
        self.assertIn("nothing to publish", r.stderr)

    def test_ship_posts_a_proposal_comment(self):
        path = self.package("a", type="comment", issue=7, issue_url="https://github.com/o/r/issues/7")
        with open(os.path.join(os.path.dirname(path), "comment.md"), "w") as f:
            f.write("Would a PR be welcome?\n")
        self.oss("add", path)
        self.rules([["issue comment 7 -R o/r", "https://github.com/o/r/issues/7#issuecomment-1\n", 0]])
        self.oss("ship", "a", "--yes")
        e = self.ledger()["entries"][0]
        self.assertEqual((e["status"], e["comment_url"]), ("commented", "https://github.com/o/r/issues/7#issuecomment-1"))


class Sync(OssTest):
    def pr(self, state, comments=(), reviews=(), checks=(), decision=""):
        return json.dumps({"state": state, "mergedAt": None, "reviewDecision": decision, "comments": list(comments),
                           "reviews": list(reviews), "statusCheckRollup": list(checks)})

    def test_sync_marks_merged_and_closed(self):
        self.write_ledger([{"id": "a", "type": "pr", "repo": "o/r", "status": "shipped", "pr_url": "A"},
                           {"id": "b", "type": "pr", "repo": "o/s", "status": "shipped", "pr_url": "B"}])
        self.rules([["pr view A", self.pr("MERGED"), 0], ["pr view B", self.pr("CLOSED"), 0],
                    ["api repos/", "", 0]])
        self.oss("sync")
        self.assertEqual([e["status"] for e in self.ledger()["entries"]], ["merged", "closed"])

    def test_sync_flags_new_review_comments_from_others(self):
        self.write_ledger([{"id": "a", "type": "pr", "repo": "o/r", "status": "shipped", "pr_url": "A",
                            "last_push": "2026-01-02T00:00:00+00:00"}])
        comments = [{"author": {"login": "me"}, "createdAt": "2026-01-03T00:00:00Z"},
                    {"author": {"login": "maintainer"}, "createdAt": "2026-01-01T00:00:00Z"}]
        self.rules([["pr view A", self.pr("OPEN", comments=comments), 0]])
        self.oss("sync")
        self.assertFalse(self.ledger()["entries"][0]["needs_followup"])

        comments.append({"author": {"login": "maintainer"}, "createdAt": "2026-01-04T00:00:00Z"})
        self.rules([["pr view A", self.pr("OPEN", comments=comments), 0]])
        self.assertIn("needs follow-up", self.oss("sync").stdout)

    def test_sync_flags_failing_checks(self):
        self.write_ledger([{"id": "a", "type": "pr", "repo": "o/r", "status": "shipped", "pr_url": "A"}])
        checks = [{"name": "test", "conclusion": "FAILURE"}, {"name": "lint", "conclusion": "SUCCESS"}]
        self.rules([["pr view A", self.pr("OPEN", checks=checks), 0]])
        self.oss("sync")
        e = self.ledger()["entries"][0]
        self.assertEqual((e["needs_followup"], e["failing_checks"]), (True, ["test"]))


class Cleanup(OssTest):
    def test_deletes_the_fork_once_everything_in_the_repo_is_merged(self):
        self.write_ledger([{"id": "a", "type": "pr", "repo": "o/r", "status": "merged", "pr_url": "A"}])
        self.rules([["api repos/o/r/forks", "me/r\n", 0], ["api repos/me/r", "true\to/r\n", 0],
                    ["pr list -R o/r", "0\n", 0], ["repo delete me/r --yes", "", 0]])
        self.assertIn("deleted fork me/r", self.oss("cleanup").stdout)
        self.assertTrue(self.ledger()["entries"][0]["fork_deleted"])

    def test_keeps_the_fork_while_a_pr_in_that_repo_is_open(self):
        self.write_ledger([{"id": "a", "type": "pr", "repo": "o/r", "status": "merged", "pr_url": "A"},
                           {"id": "b", "type": "pr", "repo": "o/r", "status": "shipped", "pr_url": "B"}])
        self.oss("cleanup")
        self.assertEqual(self.gh_calls(), [])

    def test_keeps_a_repo_that_is_not_a_fork_of_the_upstream(self):
        self.write_ledger([{"id": "a", "type": "pr", "repo": "o/r", "status": "merged", "pr_url": "A"}])
        self.rules([["api repos/o/r/forks", "me/r\n", 0], ["api repos/me/r", "true\tother/r\n", 0]])
        self.assertIn("not a fork of o/r", self.oss("cleanup").stdout)
        self.assertNotIn("repo delete me/r --yes", self.gh_calls())

    def test_keeps_the_fork_when_a_pr_opened_by_hand_is_still_open(self):
        self.write_ledger([{"id": "a", "type": "pr", "repo": "o/r", "status": "merged", "pr_url": "A"}])
        self.rules([["api repos/o/r/forks", "me/r\n", 0], ["api repos/me/r", "true\to/r\n", 0],
                    ["pr list -R o/r", "1\n", 0]])
        self.assertIn("PRs still open", self.oss("cleanup").stdout)

    def test_stops_and_names_the_missing_scope(self):
        self.write_ledger([{"id": "a", "type": "pr", "repo": "o/r", "status": "merged", "pr_url": "A"},
                           {"id": "b", "type": "pr", "repo": "o/s", "status": "merged", "pr_url": "B"}])
        self.rules([["api repos/o/r/forks", "me/r\n", 0], ["api repos/me/r", "true\to/r\n", 0],
                    ["pr list -R o/r", "0\n", 0], ["repo delete", 'needs the "delete_repo" scope', 1]])
        out = self.oss("cleanup").stdout
        self.assertIn("gh auth refresh -h github.com -s delete_repo", out)
        self.assertFalse(any("o/s" in c for c in self.gh_calls()))

    def test_does_not_ask_github_again_once_the_fork_is_gone(self):
        self.write_ledger([{"id": "a", "type": "pr", "repo": "o/r", "status": "merged", "pr_url": "A",
                            "fork_deleted": True}])
        self.oss("cleanup")
        self.assertEqual(self.gh_calls(), [])


if __name__ == "__main__":
    unittest.main()
