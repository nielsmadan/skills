# Screenshots for a pull request

Use this handoff only when preparing an authorized GitHub pull request. Ordinary QA
keeps its evidence locally. Capture each changed web or iOS screen or state using
synthetic data, then open and visually inspect every selected PNG. Use the named
`agent-browser` session for web, and the assigned iOS simulator with `agent-device`
or `xcrun simctl io <UDID> screenshot <file>` for iOS. Never substitute a different
device or capture the desktop. If a capture surface or assigned device is unavailable,
report the state that could not be captured.

For example, using the existing QA evidence directory and assigned simulator:

```sh
agent-browser --session qa-profile-1430 screenshot /tmp/qa/example/profile/q1-after.png
xcrun simctl io <ASSIGNED-UDID> screenshot /tmp/qa/example/profile/q2-after.png
```

Continue normal QA on Android and desktop. Their PR screenshot capture is deferred;
put a one-line coverage note in `### Screenshots` identifying any changed states
that could not be captured.

Select a compatible earlier image when it exists: same state, synthetic fixture,
viewport or simulator dimensions, and configuration. Give every screen a short
caption. The helper accepts selected regular PNG files up to 5 MiB each; it validates
them before preparing any remote update. It cannot tell whether data is synthetic or
the image has been visually checked; the author must do both.

Create a JSON file with absolute paths to the selected captures:

```json
[
  {"caption": "Saved profile", "before": "/tmp/qa/example/profile/q1-before.png", "after": "/tmp/qa/example/profile/q1-after.png"},
  {"caption": "Empty search", "after": "/tmp/qa/example/profile/q2-empty.png"}
]
```

From the pull request's source branch, invoke the script installed alongside this
reference, using the repository that contains the PR (for a fork, you need permission to push to that repository):

```sh
python3 <qa-skill-directory>/scripts/pr-screenshots.py prepare --repo OWNER/REPO --pr NUMBER /path/to/selected.json
```

The helper checks the current branch, remotes, PR target and repository visibility.
It prepares an isolated screenshot commit, honors the `commit.gpgsign` setting effective in the isolated Git repository,
and prints a working directory and an exact `git push` command. A configured signer
must be available to the calling session. Set the harness command working directory to the printed directory. Ensure the
following repository-location variables are absent from the push process environment,
then run the printed literal `git push` as its own command under the caller's existing push policy:

```sh
unset GIT_CONFIG GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_OBJECT_DIRECTORY GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_NAMESPACE GIT_PREFIX
```

If the push is denied, use the authorized route for your environment. The helper
requires HTTPS fetch and a single push destination for the same GitHub repository
(HTTPS or GitHub SSH), and rejects checkout remotes
other than the PR's source or target. Resolve ambiguous remotes through your normal
repository configuration before trying again.
Only after it succeeds, run the printed `finalize` command. Finalize checks that the
commit is reachable from the intended screenshot branch and prints a `### Screenshots`
section. Paste it below `## Reviewed` in the PR body. The helper never edits the PR.
If the push or finalization fails, report its diagnostic and do not paste unverified
links. A stale lease means another writer changed the ref: inspect and prepare again,
never force over it. Keep the state file named in the printed finalize command. For a refresh, repeat
`prepare` with `--previous /path/to/publication.json` using that state file. The
new commit is a child of the earlier one so links already in review remain reachable.
After finalizing, copy the state file into retained QA evidence and keep it until
cleanup; it identifies your screenshot branch. Finalization itself must use the
original file beside its temporary Git repository.

Public repositories use raw GitHub image URLs pinned to the full commit SHA. Private
or internal repositories use same-repository GitHub blob images, each linked to its
blob page. Inline display to a signed-in reviewer in a private PR is unverified;
report that gap and check it on the first real private PR. Never move private captures
to a public repository or request a login to work around it.

After the PR closes or merges, its author runs the cleanup preparation:

```sh
python3 <qa-skill-directory>/scripts/pr-screenshots.py cleanup /path/to/publication.json
```

It checks ownership and prints a working directory and an explicit lease-protected
delete command. Clear the same Git location overrides and run the literal `git push`
in that directory under the same push policy as the next step. If delayed, rerun
cleanup and use its fresh command: a closed PR can reopen without its screenshot
ref changing. A changed ref is not deleted. The temporary branch
is no longer needed after review; GitHub controls eventual object and cache retention; image links may stop working
after the branch is deleted.
The helper prints its local temporary directory in the command paths. After completing
or abandoning the handoff, the author may remove those directories they own.
