# Branching and publishing

`dev` is the integration branch. `main` is the version people install. Both are public; `dev` may be ahead between releases.

## The rule

Commit small changes to `dev`, or use a short-lived branch targeting it. Never commit directly to `main`. Publish by merging a `dev` → `main` pull request. CI must pass before either kind of merge. The `tests` check runs the installer suite, private-content guard, and both eval validators.

## Feature branches

```sh
git switch -c voice-workshop/field-lessons dev
# work, commit
git push origin voice-workshop/field-lessons
gh pr create --base dev
```

Delete the feature branch after merging it into `dev`.

## What protects `main`

The `main` ruleset applies to everyone, including admins:

- Require a pull request, a passing `tests` check, an up-to-date branch, and resolved conversations.
- Allow merge commits only. Block force pushes and branch deletion.
- Do not require a review approval: a solo maintainer cannot approve their own PR.

The `dev` ruleset blocks force pushes and deletion.

## Accounts

- `lucsedirae` has write access for pushes, pull requests, and reviews.
- `rapidanai` owns the repo. Use it for manual merges and ruleset changes.

Agents do not need admin access to push branches and open PRs against `dev`.

## Applying the rulesets

Run as `rapidanai`:

```sh
gh auth switch            # to rapidanai
./scripts/protect-branches.sh
```

The script creates or updates rulesets by name. For manual setup, use **Settings → Rules → Rulesets**. Do not add **Restrict updates** without a bypass actor: it blocks merges as well as direct pushes.
