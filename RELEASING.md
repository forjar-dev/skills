# Releasing

## The rule

The version in `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`, the tag `vX.Y.Z` and the GitHub release always name the same version. A version that exists in one of them and not in the others is a broken release. `scripts/check-skills.sh` already enforces that the two manifests match, and the check enforces the notes file: `docs/releases/vX.Y.Z.md` must exist for the manifest version. The tag and the release are on you.

## Checklist

1. **Bump the manifests.** Set the same `version` in `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`, and update the skill count wherever the check requires it. Add `docs/releases/vX.Y.Z.md`, the notes for this version.
2. **Open a PR to `main`.** Run `bash scripts/check-skills.sh` and `uv run --with pytest pytest evals/` before you open it. CI runs the same checks.
3. **Only the maintainer merges the PR; no auto-merge.** `scripts/check-skills.sh` enforces that the notes file exists.
4. **Tag the merge commit.** Tag the commit that `main` has after the merge, not a branch tip:
   ```bash
   git fetch origin main
   git tag -a vX.Y.Z origin/main -m "vX.Y.Z"
   git push origin vX.Y.Z
   ```
5. **Create the GitHub release from that tag**, with the notes file:
   ```bash
   gh release create vX.Y.Z --verify-tag --title "vX.Y.Z" --notes-file docs/releases/vX.Y.Z.md
   ```
6. **Check the external indexes:** skills.sh and Cult of Claude. Optional: the Claude directory listing, only once the plugin is submitted there (it is not today).
7. **Run the checks in the next section.**

## Skill names

No skill is renamed unless, in the same release, the manifests, the README table and the external indexes change with it. The release notes list every rename with its old and new name. The plugin `name` (`forjar-skills`) is an immutable slug once published: change a label with `displayName`, not `name`.

## After the release

Run these from a clone with `origin` set to `forjar-dev/skills`. Replace `X.Y.Z`.

```bash
# The release exists, points at the tag and is not a draft.
gh release view vX.Y.Z -R forjar-dev/skills --json tagName,isDraft,isPrerelease,url

# The tag exists on the remote.
git ls-remote --tags origin vX.Y.Z

# The manifest at the tag says the same version as the tag.
test "$(git show vX.Y.Z:.claude-plugin/plugin.json | sed -n 's/.*"version": *"\([^"]*\)".*/\1/p')" = "X.Y.Z" && echo "manifest ok"
test "$(git show vX.Y.Z:.claude-plugin/marketplace.json | sed -n 's/.*"version": *"\([^"]*\)".*/\1/p' | head -1)" = "X.Y.Z" && echo "marketplace ok"

# The skill names at the tag are the ones the README lists.
diff <(git ls-tree --name-only vX.Y.Z skills/ | xargs -n1 basename | sort) \
     <(grep -oE '^\| `forjar-[a-z-]+`' README.md | tr -d '|` ' | sort) && echo "skill names ok"

# skills.sh: every name it shows exists at the tag (stale names are listed in the next section).
curl -sL -A "Mozilla/5.0" https://skills.sh/forjar-dev/skills | grep -oE '(forjar|erxonxi)-[a-z-]+' | sort -u
```

Cult of Claude and the Claude directory need a browser or a login. Check them by hand: Cult of Claude's listing for each skill folder must carry the same name as the folder. The developer portal at `claude.ai/directory/manage` (only if the plugin is listed there) shows the tracked branch or tag, the version live and its status.

### Stale names in external indexes

skills.sh builds its leaderboard from anonymous `npx skills add` installs, keyed by repository and skill name, so a renamed skill keeps its old entry with its old install count. Nothing in this repo removes those entries. Cult of Claude crawls public GitHub every few hours. Neither is cleaned by a release; they catch up as the new names are installed or crawled. If a stale name stays after a release, contact the index's maintainers with the name and the commit that removed it.
