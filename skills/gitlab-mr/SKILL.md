---
name: "gitlab-mr"
description: "GitLab merge request operations. ALWAYS use this skill when user wants to: (1) list merge requests, (2) view MR details, (3) create new MRs (including from an issue), (4) approve/merge MRs, (5) checkout MR branches, (6) add notes, threaded comments or resolve discussions, (7) rebase MRs, (8) manage merge dependencies (make one MR wait for another, list or remove blockers, 'blocked by' / 'depends on' MRs)."
version: "1.1.0"
author: "GitLab-Assistant-Skills"
license: "MIT"
allowed-tools: ["Bash", "Read", "Glob", "Grep"]
---

# Merge Request Skill

Merge request operations for GitLab using the `glab` CLI.

## Quick Reference

| Operation | Command | Risk |
|-----------|---------|:----:|
| List MRs | `glab mr list` | - |
| View MR | `glab mr view <id>` | - |
| Create MR | `glab mr create` | ⚠️ |
| Checkout MR | `glab mr checkout <id>` | - |
| Approve MR | `glab mr approve <id>` | ⚠️ |
| Merge MR | `glab mr merge <id>` | ⚠️⚠️ |
| Update MR | `glab mr update <id>` | ⚠️ |
| Close MR | `glab mr close <id>` | ⚠️ |
| Reopen MR | `glab mr reopen <id>` | ⚠️ |
| Delete MR | `glab mr delete <id>` | ⚠️⚠️ |
| Rebase MR | `glab mr rebase <id>` | ⚠️ |
| Create MR for an issue | `glab mr for <issue-id>` | ⚠️ |
| List issues an MR closes | `glab mr issues <id>` | - |
| List discussions | `glab api projects/<path>/merge_requests/<iid>/discussions` | - |
| Resolve discussion | `glab api ... /discussions/<discussion_id> --method PUT -f resolved=true` | ⚠️ |
| Notes shortcut (EXPERIMENTAL) | `glab mr note create\|list\|resolve <id>` | ⚠️ |
| List merge dependencies | `glab api projects/<path>/merge_requests/<iid>/blocks` | - |
| Add merge dependency | `glab api ... /blocks -X POST -F blocking_merge_request_iid=<n>` | ⚠️ |
| Remove merge dependency | `glab api ... /blocks/<block_id> -X DELETE` | ⚠️⚠️ |

**Risk Legend**: - Safe | ⚠️ Caution | ⚠️⚠️ Warning | ⚠️⚠️⚠️ Danger

## When to Use This Skill

**ALWAYS use when:**
- User wants to work with merge requests
- User mentions "MR", "merge request", "pull request", or related terms
- User wants to review, approve, or merge code

**NEVER use when:**
- User wants bulk operations on 10+ MRs (use gitlab-bulk instead)
- User is only searching/filtering MRs (use gitlab-search instead)

## Available Commands

### List Merge Requests

```bash
glab mr list [options]
```

**Options:**
| Flag | Description |
|------|-------------|
| `--assignee=@me` | Filter by assignee (use @me for yourself) |
| `--reviewer=@me` | Filter by reviewer |
| `--author=<username>` | Filter by author |
| `--label=<labels>` | Filter by comma-separated labels |
| `-c, --closed` | Only closed MRs (open MRs are the default) |
| `-M, --merged` | Only merged MRs |
| `-A, --all` | MRs in every state |
| `-d, --draft` / `--not-draft` | Only draft / only non-draft MRs |
| `--search=<text>` | Match text in title and description |
| `--source-branch=<branch>` | Filter by source branch |
| `--target-branch=<branch>` | Filter by target branch |
| `-F, --output=<format>` | `text` or `json` (pair with `--jq`) |
| `-P, --per-page=<n>` | Number of items per page |

**Examples:**
```bash
# List MRs assigned to you
glab mr list --assignee=@me

# List review requests for you
glab mr list --reviewer=@me

# List open MRs with specific label (open is the default)
glab mr list --label=bug

# List merged MRs, or every MR regardless of state
glab mr list --merged
glab mr list --all

# List MRs targeting main branch
glab mr list --target-branch=main
```

### View Merge Request Details

```bash
glab mr view <id> [options]
```

**Options:**
| Flag | Description |
|------|-------------|
| `-w, --web` | Open MR in browser |
| `-c, --comments` | Show MR comments and notes |
| `-s, --system-logs` | Show system activities/logs |

**Examples:**
```bash
# View MR details in terminal
glab mr view 123

# Open MR in browser
glab mr view 123 --web

# View MR with comments
glab mr view 123 --comments
```

### Create Merge Request

```bash
glab mr create [options]
```

**Options:**
| Flag | Description |
|------|-------------|
| `-t, --title=<title>` | MR title |
| `-d, --description=<desc>` | MR description |
| `-b, --target-branch=<branch>` | Target branch (default: default branch) |
| `-f, --fill` | Use commit messages for title/description |
| `--draft` | Create as draft MR |
| `-a, --assignee=<users>` | Comma-separated assignees |
| `-r, --reviewer=<users>` | Comma-separated reviewers |
| `-l, --label=<labels>` | Comma-separated labels |
| `-m, --milestone=<milestone>` | Milestone title |
| `--squash-before-merge` | Squash commits on merge |
| `--remove-source-branch` | Remove source branch on merge |
| `-i, --related-issue=<id>` | Create the MR for an issue (use `--copy-issue-labels` to copy its labels) |
| `--auto-merge` | Merge automatically when all merge checks pass |
| `--merge-after=<date>` | Block merging until `YYYY-MM-DD`, an RFC 3339 timestamp or a relative date like `2w` (GitLab 17.8 or later) |
| `--description-file=<file>` | Read the description from a file (`-` for stdin) |
| `--template=<name>` | Pre-fill the description from `.gitlab/merge_request_templates/` |
| `-w, --web` | Open created MR in browser |
| `-y, --yes` | Skip confirmation prompts |

**Examples:**
```bash
# Create MR with title and description
glab mr create -t "Add new feature" -d "This MR adds..."

# Create MR from commit messages
glab mr create --fill

# Create draft MR
glab mr create --draft -t "WIP: New feature"

# Create MR with reviewers and labels
glab mr create -t "Fix bug" -r "reviewer1,reviewer2" -l "bug,urgent"

# Create MR and open in browser
glab mr create -t "Feature" --web

# Create MR for issue 34 (branch and title come from the issue)
glab mr create --related-issue 34
```

### Create merge request for an issue

```bash
glab mr for <issue-id> [options]
```

Creates a branch and MR from an issue. Aliases: `glab mr new-for`, `glab mr create-for`.

**Options:** `--draft`, `-l, --label`, `--with-labels` (copy the issue's labels), `-a, --assignee`, `-m, --milestone`, `-b, --target-branch`, `--remove-source-branch`.

```bash
# Create MR for issue 34 as a draft
glab mr for 34 --draft
```

### List issues an MR closes

```bash
glab mr issues <id>
```

Shows the issues that close when the MR merges.

### Checkout Merge Request Branch

```bash
glab mr checkout <id> [options]
```

**Shortcut:** `glab co <id>`

**Options:**
| Flag | Description |
|------|-------------|
| `-b, --branch=<name>` | Local branch name |
| `-t, --track` | Set up tracking for the remote branch |

**Examples:**
```bash
# Checkout MR branch
glab mr checkout 123

# Checkout with custom local branch name
glab mr checkout 123 -b my-local-branch

# Shortcut
glab co 123
```

### Approve/Revoke Merge Request

```bash
# Approve MR
glab mr approve <id>

# Revoke approval
glab mr revoke <id>

# View approvers
glab mr approvers <id>

# Approve only if the MR head is the commit you reviewed
glab mr approve <id> --sha <commit-sha>
```

### Merge/Close/Reopen

```bash
# Merge MR
glab mr merge <id> [options]

# Close MR
glab mr close <id>

# Reopen closed MR
glab mr reopen <id>
```

**Merge Options:**
| Flag | Description |
|------|-------------|
| `-s, --squash` | Squash commits |
| `-d, --remove-source-branch` | Delete source branch after merge |
| `--auto-merge` | Merge automatically when all merge checks pass |
| `-r, --rebase` | Rebase commits onto the base branch |
| `--sha=<commit-sha>` | Merge only if the source branch head matches this SHA (guards against unreviewed commits) |
| `--skip-ci` | Add `[ci skip]` to the commit that lands on the target branch |
| `-m, --message=<msg>` | Custom merge commit message |
| `--squash-message=<msg>` | Custom squash commit message |
| `-y, --yes` | Skip confirmation |

**Examples:**
```bash
# Merge with squash
glab mr merge 123 --squash

# Merge and delete source branch
glab mr merge 123 --remove-source-branch

# Auto-merge when all merge checks pass
glab mr merge 123 --auto-merge

# Merge only the commit that was reviewed
glab mr merge 123 --sha <commit-sha>
```

`--auto-merge` is on by default when a pipeline is running; pass `--auto-merge=false` to merge immediately. In a fast-forward project, `--skip-ci` needs `--squash` and cannot be combined with `--rebase`.

An MR with an unmerged merge dependency cannot merge until its blocking MR merges; see [Merge dependencies](#merge-dependencies).

### Update Merge Request

```bash
glab mr update <id> [options]
```

**Options:**
| Flag | Description |
|------|-------------|
| `-t, --title=<title>` | Update title |
| `-d, --description=<desc>` | Update description |
| `-a, --assignee=<users>` | Update assignees |
| `--reviewer=<users>` | Update reviewers (prefix `+` to add, `-` or `!` to remove, otherwise replaces) |
| `-l, --label=<labels>` | Update labels |
| `-u, --unlabel=<labels>` | Remove labels |
| `--target-branch=<branch>` | Change the target branch |
| `--merge-after=<date>` | Block merging until `YYYY-MM-DD` or an RFC 3339 timestamp |
| `--draft` | Mark as draft |
| `-r, --ready` | Mark as ready (remove draft status) |
| `--lock-discussion` | Lock discussion |
| `--unlock-discussion` | Unlock discussion |

**Examples:**
```bash
# Update title
glab mr update 123 -t "New title"

# Add reviewers (keeps existing ones)
glab mr update 123 --reviewer "+user1,+user2"

# Mark as ready (remove draft)
glab mr update 123 --ready

# Add and remove labels
glab mr update 123 -l "approved" --unlabel "needs-review"
```

### Notes and discussions

For threaded comments, prefer the stable `glab api` Discussions route. The [gitlab-discussion](../gitlab-discussion/SKILL.md) skill covers it in full (suggestions, issue threads, bulk resolve). The `glab mr note` subcommands below are a shorter alternative, but glab marks them EXPERIMENTAL.

Use the URL-encoded project path (`my-group%2Fmy-project`) or numeric project ID. The API needs the full discussion `id`, not a prefix.

```bash
# List unresolved threads (id and first line of each); --paginate because the API returns 20 per page
# (with --paginate the jq filter runs once per page, which is fine for this per-thread filter)
glab api "projects/my-group%2Fmy-project/merge_requests/123/discussions" --paginate | \
  jq -r '.[] | select(.notes[0].resolvable == true and .notes[0].resolved == false) | "[\(.id)] \(.notes[0].author.username): \(.notes[0].body | split("\n")[0])"'

# Start a new thread
glab api "projects/my-group%2Fmy-project/merge_requests/123/discussions" --method POST \
  -f body="LGTM!"

# Reply in an existing thread
glab api "projects/my-group%2Fmy-project/merge_requests/123/discussions/<discussion_id>/notes" --method POST \
  -f body="Good point, I'll fix this."

# Resolve (resolved=false reopens)
glab api "projects/my-group%2Fmy-project/merge_requests/123/discussions/<discussion_id>" --method PUT \
  -f resolved=true
```

#### Shortcut: `glab mr note` (EXPERIMENTAL)

glab may change or remove these without notice; fall back to the `glab api` commands above if one fails.

| Subcommand | Purpose |
|------------|---------|
| `glab mr note create` | Add a comment as a new thread; `--reply <discussion-id>` replies, `--file` with `--line` or `--old-line` comments on a diff |
| `glab mr note list` | List discussions; filter with `--state all\|resolved\|unresolved`, `--type all\|general\|diff\|system`, `--file`; `-F json` for scripting |
| `glab mr note resolve` / `reopen` | Resolve or reopen a discussion (discussion ID, 8+ character prefix, or note ID) |
| `glab mr note update` / `delete` | Edit or delete a note by note ID (delete: ⚠️⚠️) |
| `glab mr note draft` | Manage pending review comments that are not yet published |

**Create flags:** `-m, --message`, `--reply`, `--file`, `--line`, `--old-line`, `--internal` (project members only), `--resolvable=false` (does not block "all threads must be resolved"), `--unique` (skip if the same body exists), `--attach`.

```bash
# Add comment
glab mr note create 123 -m "LGTM!"

# Comment on a line of a file
glab mr note create 123 --file main.go --line 42 -m "Needs refactoring"

# List unresolved threads, then resolve one by its 8-character prefix
glab mr note list 123 --state unresolved
glab mr note resolve 123 abc12345

# Reply to a thread, or reopen a resolved one
glab mr note create 123 --reply abc12345 -m "I'll fix it."
glab mr note reopen 123 abc12345
```

### Rebase Merge Request

```bash
glab mr rebase <id>
```

### View Diff

```bash
glab mr diff <id> [options]
```

**Options:**
| Flag | Description |
|------|-------------|
| `--color=<when>` | When to show color: always, never, auto |

### Subscribe/Unsubscribe

```bash
# Subscribe to MR notifications
glab mr subscribe <id>

# Unsubscribe
glab mr unsubscribe <id>
```

### Add to Todo

```bash
glab mr todo <id>
```

### Merge dependencies

A merge dependency makes one MR wait for another: the **blocked MR** cannot merge until its **blocking MR** merges. GitLab's UI calls this "merge request dependencies"; the API calls each relationship a **block** and gives it a `block_id`. `glab mr` has no dependency command, so use `glab api`.

**Requires a Premium or Ultimate project.** GitLab enforces the tier on the blocked MR only: a Premium blocked MR can depend on an MR in a Free project, but a Free project's MR cannot depend on anything. On Free, say so plainly and do not retry; adding a dependency will fail. Adding needs at least the Developer role; removing needs a role that can edit the blocked MR.

Use the URL-encoded project path (`group%2Fproject`) or numeric project ID, and the MR's `iid` (the number after `!`). Sources: GitLab's [merge request dependencies](https://docs.gitlab.com/user/project/merge_requests/dependencies/) page (tier and roles) and [merge requests API](https://docs.gitlab.com/api/merge_requests/) (endpoints and status codes). The `blocking_project_id` path form is documented but untested here, so use the numeric ID.

```bash
# List what blocks MR 13 (each entry has an id, the block_id)
glab api "projects/my-group%2Fmy-project/merge_requests/13/blocks"

# Block MR 13 until MR 12 merges (same project)
glab api "projects/my-group%2Fmy-project/merge_requests/13/blocks" -X POST \
  -F blocking_merge_request_iid=12

# Blocking MR in another project: add its numeric project ID
glab api "projects/my-group%2Fmy-project/merge_requests/13/blocks" -X POST \
  -F blocking_merge_request_iid=5 -F blocking_project_id=<project-id>

# Remove a dependency: use the block_id from the list call, not the MR number
glab api "projects/my-group%2Fmy-project/merge_requests/13/blocks/1" -X DELETE
```

**Responses and errors:**
| Status | Meaning |
|--------|---------|
| `201` | Dependency created |
| `204` | Dependency removed |
| `403` | No permission to read the blocking MR or to update the blocked MR |
| `404` | Blocking MR not found |
| `409` | That dependency already exists |

If you cannot see the blocking MR, a listed block has no `blocking_merge_request` field. Removing a dependency can let the blocked MR merge before its prerequisite lands, so confirm with the person first.

Check whether an MR is held up by a dependency: `glab api "projects/<path>/merge_requests/<iid>"` returns `detailed_merge_status` (`merge_request_blocked` while a dependency is open).

## Common Workflows

### Workflow 1: Review and Approve

```bash
# 1. List MRs assigned for review
glab mr list --reviewer=@me

# 2. View MR details
glab mr view 123

# 3. Checkout to test locally
glab mr checkout 123

# 4. Run tests, review code...

# 5. Approve if good
glab mr approve 123

# 6. Add comment (stable API; see Notes and Discussions)
glab api "projects/my-group%2Fmy-project/merge_requests/123/discussions" --method POST \
  -f body="Reviewed and approved. Great work!"
```

### Workflow 2: Create Feature MR

```bash
# 1. Create branch and make changes
git checkout -b feature/my-feature

# 2. Commit changes
git add . && git commit -m "Add new feature"

# 3. Push branch
git push -u origin feature/my-feature

# 4. Create MR
glab mr create -t "Add new feature" -d "Description..." --draft

# 5. Mark ready when done
glab mr update <id> --ready
```

### Workflow 3: Quick Fix

```bash
# Create MR from current branch with commit info
glab mr create --fill --yes
```

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Authentication failed | Invalid/expired token | Run `glab auth login` |
| MR not found | Invalid ID or no access | Verify ID with `glab mr list` |
| Permission denied | Insufficient rights | Check project permissions |
| Cannot merge | Conflicts, pipeline failed, or an open merge dependency | Resolve conflicts, wait for pipeline, or check `.../blocks` |
| Adding a merge dependency fails on a Free project | Merge dependencies need Premium or Ultimate on the blocked MR's project (GitLab does not document the exact status code returned) | Tell the person it is likely a tier limit; do not retry |
| `409` adding a dependency | The dependency already exists | List `.../blocks` to confirm; nothing to do |
| Removing a dependency fails | Most likely the MR number was used instead of the `block_id` (inferred, not documented) | List `.../blocks` and use the `id` field |
| Branch not found | Source branch deleted | Check if branch exists |

## Related Documentation

- [Safeguards](../shared/docs/SAFEGUARDS.md)
- [Quick Reference](../shared/docs/QUICK_REFERENCE.md)
