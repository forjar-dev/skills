#!/usr/bin/env bash
# Deterministic checks for the skills: limits, references, counts and versions.
# No dependencies, no network. Run it before a PR: bash scripts/check-skills.sh
# Each failure says what to do; the exit status is 1 if any check fails.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

fails=0
fail() { echo "FAIL [$1] $2"; fails=$((fails + 1)); }

skills=()
for d in skills/*/; do skills+=("$(basename "$d")"); done
n=${#skills[@]}

# Names that start with `forjar-` but are not skills (the plugin and the organization).
not_skills=" forjar-dev forjar-skills "

# 1. SKILL.md has at most 140 lines.
for s in "${skills[@]}"; do
  lines=$(wc -l < "skills/$s/SKILL.md")
  [ "$lines" -le 140 ] || fail 1 "skills/$s/SKILL.md has $lines lines (max 140): cut prose; never move a rule a grader checks to resources/."
done

# 2. The description has at most 45 words; 3. name equals the directory.
for s in "${skills[@]}"; do
  f="skills/$s/SKILL.md"
  desc=$(sed -n '2,/^---$/{s/^description: //p}' "$f" | sed 's/^"//; s/"$//')
  words=$(printf '%s' "$desc" | wc -w)
  [ "$words" -le 45 ] || fail 2 "$f description has $words words (max 45): shorten it, keeping the trigger words."
  name=$(sed -n '2,/^---$/{s/^name: //p}' "$f")
  [ "$name" = "$s" ] || fail 3 "$f has name '$name' but its directory is '$s': make them equal."
done

# 4. Every resources/<file>.md cited in a skill exists, in its own skill or under its prefix.
for f in skills/*/SKILL.md skills/*/resources/*.md; do
  own=$(echo "$f" | cut -d/ -f2)
  while IFS= read -r ref; do
    if [[ "$ref" == forjar-*/resources/* ]]; then target="skills/$ref"; else target="skills/$own/$ref"; fi
    [ -f "$target" ] || fail 4 "$f cites '$ref' but $target does not exist: fix the path or create the file."
  done < <(grep -oE '(forjar-[a-z-]+/)?resources/[A-Za-z0-9_.-]+\.md' "$f" | sort -u)
done
for f in README.md AGENTS-snippet.md PHILOSOPHY.md FILOSOFIA.md; do
  while IFS= read -r ref; do
    [ -f "skills/$ref" ] || fail 4 "$f cites '$ref' but skills/$ref does not exist: fix the path or create the file."
  done < <(grep -oE 'forjar-[a-z-]+/resources/[A-Za-z0-9_.-]+\.md' "$f" | sort -u)
done

# 5. Every forjar-<name> cited is a skill directory.
while IFS= read -r hit; do
  file=${hit%%:*}; name=${hit#*:}
  name=${name%-}
  [[ "$not_skills" == *" $name "* ]] && continue
  [ -d "skills/$name" ] || fail 5 "$file names '$name' but skills/$name does not exist: fix the name or add it to not_skills in this script if it is not a skill."
done < <(grep -roE 'forjar-[a-z]+(-[a-z]+)*' skills README.md AGENTS-snippet.md PHILOSOPHY.md FILOSOFIA.md | sort -u)

# 6. The number of skills is the same everywhere it is written.
en=(zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty)
es=(cero una dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte)
rows() { grep -c '^| `forjar-' "$1"; }
for f in README.md PHILOSOPHY.md FILOSOFIA.md; do
  r=$(rows "$f")
  [ "$r" -eq "$n" ] || fail 6 "$f has $r skill rows but skills/ has $n: add or remove the row."
done
word_en=${en[$n]:-}; word_es=${es[$n]:-}
[ -n "$word_en" ] || fail 6 "this script has no word for $n skills: extend the en and es lists."
if [ -n "$word_en" ]; then
  grep -qiw "$word_en" .claude-plugin/plugin.json || fail 6 ".claude-plugin/plugin.json does not say '$word_en' skills: update its description."
  grep -qiw "$word_en" .claude-plugin/marketplace.json || fail 6 ".claude-plugin/marketplace.json does not say '$word_en' skills: update its description."
  sed -n 5p PHILOSOPHY.md | grep -qiw "$word_en" || fail 6 "PHILOSOPHY.md:5 does not say '$word_en': update the count."
  sed -n 5p FILOSOFIA.md | grep -qiw "$word_es" || fail 6 "FILOSOFIA.md:5 does not say '$word_es': update the count."
fi

# 7. The same version in both manifests.
v_plugin=$(sed -n 's/.*"version": *"\([^"]*\)".*/\1/p' .claude-plugin/plugin.json)
v_market=$(sed -n 's/.*"version": *"\([^"]*\)".*/\1/p' .claude-plugin/marketplace.json)
[ -n "$v_plugin" ] && [ "$v_plugin" = "$v_market" ] || fail 7 "plugin.json says '$v_plugin' and marketplace.json says '$v_market': set the same version in both."

# 8. PHILOSOPHY.md and FILOSOFIA.md keep the same shape.
l_en=$(wc -l < PHILOSOPHY.md); l_es=$(wc -l < FILOSOFIA.md)
[ "$l_en" -eq "$l_es" ] || fail 8 "PHILOSOPHY.md has $l_en lines and FILOSOFIA.md $l_es: make the same change in both."
h_en=$(grep -oE '^#+ [0-9]+\.' PHILOSOPHY.md | tr '\n' ' '); h_es=$(grep -oE '^#+ [0-9]+\.' FILOSOFIA.md | tr '\n' ' ')
[ "$h_en" = "$h_es" ] || fail 8 "PHILOSOPHY.md and FILOSOFIA.md have different numbered headings: align them."

# 9. Every skill has a trigger case whose grader expects it to load (its input_match accepts the skill).
expected=" $(python3 - "${skills[@]}" <<'PY'
import re, sys, glob
out = set()
for g in glob.glob("evals/trigger-*/graders/*.md"):
    fm = open(g).read().split("---")[1]
    m = re.search(r"^input_match:\s*'(.*)'\s*$", fm, re.M)
    if re.search(r"^max:", fm, re.M) or not m:
        continue
    rx = re.compile(m.group(1).replace("''", "'"))
    out.update(s for s in sys.argv[1:] if rx.search('{"skill":"%s"}' % s))
print(" ".join(sorted(out)))
PY
) "
for s in "${skills[@]}"; do
  [[ "$expected" == *" $s "* ]] || fail 9 "no evals/trigger-* grader expects $s to load: add a case with a tool_used Skill grader for it."
done

# 10. Hexagonal-only vocabulary does not leak into non-hexagonal SKILL.md bodies or AGENTS-snippet.md outside hexagonal rows/sections, nor into the non-hexagonal pattern blocks.
while IFS= read -r leak; do
  [ -n "$leak" ] && fail 10 "$leak"
done < <(python3 - <<'PY'
import re
from pathlib import Path

HEX_VOCAB = re.compile(r"\b(?:AggregateRoot|fromPrimitives|toPrimitives|UnitOfWork|Object Mothers?|Mock[A-Z]\w*)\b|Mock\*|\bcompose\.ts\b")
HEX_SCOPE = re.compile(r"\b(?:hexagonal|degree\s*3)\b", re.I)
# Modular modules with real aggregates are allowed to mention Object Mothers in the modular row.
MODULAR_MOTHERS = re.compile(r"`modular`.*Object Mothers?|Object Mothers?.*`modular`", re.I)

def check_file(path: Path, allow_heading_rx: re.Pattern) -> None:
    in_hex_section = False
    hex_level = 0
    in_modular_section = False
    modular_level = 0
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        hm = re.match(r"^(#+)\s+(.*)$", line)
        if hm:
            level, title = len(hm.group(1)), hm.group(2)
            if allow_heading_rx.search(title):
                in_hex_section = True
                hex_level = level
            elif in_hex_section and level <= hex_level:
                in_hex_section = False
            if re.search(r"\bmodular\b", title, re.I):
                in_modular_section = True
                modular_level = level
            elif in_modular_section and level <= modular_level:
                in_modular_section = False
        if in_hex_section or HEX_SCOPE.search(line):
            continue
        m = HEX_VOCAB.search(line)
        if not m:
            continue
        if m.group(0).startswith("Object Mother") and (MODULAR_MOTHERS.search(line) or (in_modular_section and "aggregate" in line.lower())):
            continue
        print(f"{path}:{lineno} uses hexagonal-only term '{m.group(0)}' outside a hexagonal row or section: scope it to hexagonal or move it to forjar-hexagonal-architecture.")

for skill_md in sorted(Path("skills").glob("*/SKILL.md")):
    if skill_md.parent.name == "forjar-hexagonal-architecture":
        continue
    check_file(skill_md, HEX_SCOPE)

check_file(Path("AGENTS-snippet.md"), re.compile(r"^hexagonal$", re.I))
check_file(Path("skills/forjar-workflow/resources/pattern-blocks.md"), re.compile(r"^hexagonal$", re.I))
PY
)

# 11. The release notes for the manifest version exist (the check enforces the notes file).
notes="docs/releases/v$v_plugin.md"
[ -n "$v_plugin" ] && [ -f "$notes" ] || fail 11 "$notes does not exist: write the release notes for version '$v_plugin' before bumping the manifest."

if [ "$fails" -gt 0 ]; then echo "$fails check(s) failed."; exit 1; fi
echo "ok: $n skills, all checks passed."
