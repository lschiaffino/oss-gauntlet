# The ledger

`ledger.json` in the home is the record of every contribution the gauntlet ever prepared,
shipped or dropped. It is one object with an `entries` list. `oss doctor` checks it; `oss
status --json` prints it with the open-PR budget.

```json
{"entries": [
  {"id": "20261218-vshulcz-deja-vu-6787", "type": "pr", "repo": "vshulcz/deja-vu", "issue": 6787,
   "issue_url": "https://github.com/vshulcz/deja-vu/issues/6787", "branch": "fix/6787-...",
   "base": "main", "clone": "work/vshulcz__deja-vu", "title": "...", "needs_cla": false, "score": 9,
   "status": "merged", "created_at": "...", "dir": "contributions/20261218-vshulcz-deja-vu-6787",
   "pr_url": "https://github.com/vshulcz/deja-vu/pull/6801", "shipped_at": "...", "merged_at": "..."}
]}
```

## Fields

From `meta.json`, copied by `oss add`:

| Field | Meaning |
|---|---|
| `id` | `YYYYMMDD-owner-repo-issue`, also the name of the package directory |
| `type` | `pr` (a pull request) or `comment` (a proposal posted on the issue) |
| `repo` | `owner/name` upstream |
| `issue`, `issue_url` | the issue the package answers |
| `branch`, `base`, `clone` | for `pr`: the branch in the clone, the upstream branch it targets, and the clone path relative to the home |
| `title` | the PR title |
| `needs_cla` | the repo asks for a CLA; `ship` reminds you to sign it. `add` clears it when the repo is in `cla_signed` (interests.yaml) and records the matching entry in `cla_signed` |
| `draft` | optional; `true` opens the PR as a draft, for repos whose CONTRIBUTING asks for one (`oss ready <id>` takes it out of draft once CI is green) |
| `score` | the candidate score from the run |

Written by the CLI:

| Field | Written by | Meaning |
|---|---|---|
| `status` | every command | see below |
| `created_at`, `dir` | `add` | when it was registered, and the package directory |
| `pr_url`, `shipped_at`, `last_push` | `ship` | the PR, when it opened, when we last pushed to it (comments older than `last_push` are not new) |
| `ready_at` | `ready` | when a draft PR was marked ready for review |
| `comment_url` | `ship` | the proposal comment of a `comment` package |
| `merged_at`, `closed_at` | `sync`, `stats` | when upstream merged or closed the PR |
| `needs_followup`, `followup_reasons`, `failing_checks`, `base_failing_checks`, `synced_at` | `sync` | why a shipped PR needs attention, and the red checks that also fail on the base branch (not counted) |
| `approved_by` | `sync` | people whose last review verdict on the open PR is an approval |
| `added_by_others` | `sync` | commits other people added to the PR before it was merged ("login: title"), without merges of the base branch and bots |
| `new_labels` | `sync` | labels a person added to the PR since our last push or ack, with their description: shown, not counted as a follow-up |
| `acked_at`, `acked_checks`, `acked_changes`, `acked_conflict`, `ack_note` | `ack` | a flag that was read and needs nothing: `sync` shows the note and ignores comments up to `acked_at`, those checks, the requested changes and the merge conflict, until our next push |
| `fork_deleted` | `cleanup`, `sync` | our fork of the repo was deleted |
| `skip_reason`, `skipped_at` | `skip`, `sync` | why a package was dropped before shipping |

Runs may add a free-text `note` by hand (why something stayed `ready`, for example).

## Statuses

| Status | Meaning | Comes from |
|---|---|---|
| `ready` | passed the gauntlet, not published | `oss add` |
| `shipped` | PR open upstream, waiting for review | `oss ship`, or a pushed follow-up |
| `commented` | proposal comment posted on the issue | `oss ship` of a `comment` |
| `followup-ready` | review changes done in the clone and gauntleted again, reply in `followup.md`, not pushed yet | `oss followup <id>` |
| `merged` | upstream merged the PR | `oss sync` |
| `closed` | upstream closed it without merge (RULES.md then blocklists the repo for 6 months) | `oss sync` |
| `skipped` | never shipped: the issue was taken, or the run gave up on it before the gates. `oss add` takes it back as `ready` | `oss skip`, `oss sync` |
| `dropped` | still red after four gauntlet rounds | set by the run |

```
add -> ready --ship--> shipped --sync--> merged | closed
         |               ^   |
         |               |   +--(review)--> followup-ready --ship--+
         |               +-------------------------------------------+
         +--ship (comment)--> commented
         +--skip / sync recheck--> skipped
```

## What reads it

- **Open-PR budget:** `shipped` and `followup-ready` PRs count against `OSS_MAX_OPEN` (12).
- **One PR per repo:** `ship` refuses a repo that already has one of those open.
- **Cooldown:** `ship` refuses a repo whose last shipped PR is younger than `OSS_COOLDOWN_DAYS`
  (21) unless it was merged.
- **Search:** `oss search` drops repos with a `ready`, `shipped` or `followup-ready` package,
  and repos in cooldown.
- **Reports:** `oss stats` and `oss merged` read `shipped_at`, `merged_at` and `closed_at`.
