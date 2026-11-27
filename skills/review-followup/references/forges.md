# Fetching review threads

Pick the source that is available. State which one you used and what it could
not show.

## GitHub (verified with `gh` 2.103 against a public PR)

```bash
python3 scripts/review_threads.py                      # PR of the current branch
python3 scripts/review_threads.py --repo OWNER/NAME --pr 123
python3 scripts/review_threads.py --include-resolved   # also show resolved threads
python3 scripts/review_threads.py --json               # normalized JSON
```

Per thread it shows: open or resolved, current or outdated (GitHub's own
`isOutdated`), `path:line`, every comment with author and URL. `OUTDATED` means
the diff hunk changed after the comment, not that the concern is gone: read the
code. It also lists review summaries with a body (`CHANGES_REQUESTED` and
`COMMENTED`). Not included: general PR conversation comments; get them with
`gh pr view <n> --comments` when the user refers to them.

Exit 2 with `COULD NOT FETCH` means `gh` is missing, not logged in, or the PR
was not found. Fall back to pasted text and mark thread state UNVERIFIED.

## GitLab (UNVERIFIED here: not exercised against a live instance)

`glab` is installed on this machine, but no GitLab MR was queried while
writing this skill. The documented REST endpoint is the starting point:

```bash
glab mr view <iid> --output json            # head sha: diff_refs.head_sha
glab api "projects/:fullpath/merge_requests/<iid>/discussions" --paginate
```

In the discussions JSON, a thread is `notes[]` with `resolvable`, `resolved`,
and for diff notes `position.new_path` / `position.new_line`. If a position is
`null` or the line no longer exists, treat the thread as possibly outdated and
read the current code. Check the field names against the actual response
before relying on them, and say if you could not.

## Pasted or exported comments

Ask for the file path and line of each comment if they are missing. Without
thread state you cannot tell resolved from open; list that as UNVERIFIED rather
than guessing.
