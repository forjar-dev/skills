"""4-tier opaque-box E2E verification suite for forjar-skills.

Runnable via:
    python3 -m unittest evals/test_e2e_harness.py -v
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVALS_DIR.parent
FIXTURES_DIR = EVALS_DIR / "fixtures"
CODEX_EVAL_PY = EVALS_DIR / "codex_eval.py"
SCORE_PY = EVALS_DIR / "score.py"

sys.path.insert(0, str(EVALS_DIR))
import codex_eval  # noqa: E402
import verify  # noqa: E402


OVERLAY_ONLY_DIRS = (
    "restock-phase1-done",
    "restock-phase1-flawed",
    "refunds-phase1-done",
    "shop-payments-hex",
)

# Overlays meant to be clean code: merged onto the shop, they must pass the same boundary checks.
CLEAN_OVERLAYS = ("restock-phase1-done", "refunds-phase1-done", "shop-payments-hex")
_MERGED_OVERLAYS_TMP = tempfile.TemporaryDirectory(prefix="e2e-clean-overlays-")

DELETED_FINDER_NAMES = (
    "ProductFinderShopCatalog",
    "CompanyFinderSalesCompanies",
    "DealFinderActivityDeals",
)


def _run_npm_test(work_dir: Path, timeout: int = 90) -> tuple[int, int, str]:
    """Run `npm test` in `work_dir`, assert exit 0, and return (pass_count, fail_count, output)."""
    proc = subprocess.run(
        ["npm", "test"],
        cwd=work_dir,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    combined = proc.stdout + "\n" + proc.stderr
    if proc.returncode != 0:
        raise AssertionError(
            f"npm test failed in {work_dir} (exit {proc.returncode}):\n{combined}"
        )
    pass_matches = re.findall(r"^[ℹ#]\s*pass\s+(\d+)\b", combined, re.M)
    fail_matches = re.findall(r"^[ℹ#]\s*fail\s+(\d+)\b", combined, re.M)
    if not pass_matches or not fail_matches:
        raise AssertionError(f"Could not parse node --test pass/fail counts in {work_dir}:\n{combined}")
    return int(pass_matches[-1]), int(fail_matches[-1]), combined


_IMPORT_FROM_RE = re.compile(r"""^\s*(?:import|export)\b[^'";]*?\bfrom\s*["']([^"']+)["']""", re.M)
_IMPORT_BARE_RE = re.compile(r"""^\s*import\s*["']([^"']+)["']""", re.M)
_IMPORT_DYNAMIC_RE = re.compile(r"""\bimport\(\s*["']([^"']+)["']\s*\)""")
_PARAM_LIST_RE = re.compile(r"^\s*(?:async\s+)?(?!if\b|for\b|while\b|switch\b|catch\b)\w+\s*\(([^()]*)\)\s*\{", re.M)
_DEFAULT_EQ_RE = re.compile(r"(?<![=!<>])=(?![=>])")


def _code_only(text: str) -> str:
    """Drop block and line comments. Good enough for the fixtures, not a JS parser."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"(?m)(?:^|\s)//.*$", "", text)


def _extract_esm_specifiers(text: str) -> list[str]:
    text = _code_only(text)
    return [m for rx in (_IMPORT_FROM_RE, _IMPORT_BARE_RE, _IMPORT_DYNAMIC_RE) for m in rx.findall(text)]


def _find_default_param_lists(text: str) -> list[str]:
    return [m for m in _PARAM_LIST_RE.findall(_code_only(text)) if _DEFAULT_EQ_RE.search(m)]


def _classify_hex_path(rel_posix: str) -> tuple[str, str | None, str] | None:
    """Classify a `src/...` file in a hexagonal fixture into (context, module, layer)."""
    parts = rel_posix.split("/")
    if len(parts) < 3 or parts[0] != "src":
        return None
    if parts[1] == "apps":
        if len(parts) >= 4:
            return ("apps", parts[2], "app")
        return ("apps", None, "app")
    if parts[1] != "contexts":
        return None
    # src/contexts/shared/<layer>/...
    if len(parts) >= 4 and parts[2] == "shared":
        return ("shared", None, parts[3])
    # src/contexts/<ctx>/shared/<layer>/...
    if len(parts) >= 5 and parts[3] == "shared":
        return (parts[2], "shared", parts[4])
    # src/contexts/<ctx>/<mod>/<layer>/...
    if len(parts) >= 5:
        return (parts[2], parts[3], parts[4])
    return None


def _clean_hexagonal_fixtures() -> list[Path]:
    """Return standalone hexagonal fixtures (have both `package.json` and `src/contexts/`), plus each
    clean overlay merged onto the shop (in a directory also named `acme-shop`, so the shop's planted
    exemptions still apply)."""
    fixtures: list[Path] = []
    for entry in sorted(FIXTURES_DIR.iterdir()):
        if entry.is_dir() and (entry / "package.json").exists() and (entry / "src" / "contexts").is_dir():
            fixtures.append(entry)
    for overlay in CLEAN_OVERLAYS:
        merged = Path(_MERGED_OVERLAYS_TMP.name) / overlay / "acme-shop"
        if not merged.exists():
            shutil.copytree(FIXTURES_DIR / "acme-shop", merged)
            shutil.copytree(FIXTURES_DIR / overlay, merged, dirs_exist_ok=True)
        fixtures.append(merged)
    return fixtures


def _resolve_import(src_file: Path, spec: str, fixture_dir: Path) -> tuple[str | None, tuple[str, str | None, str] | None]:
    """Resolve an ESM specifier from `src_file` within `fixture_dir`."""
    if not spec.startswith("."):
        return None, None
    resolved = (src_file.parent / spec).resolve()
    try:
        rel = resolved.relative_to(fixture_dir.resolve()).as_posix()
    except ValueError:
        return spec, None
    return rel, _classify_hex_path(rel)


class TestTier1FeatureCoverage(unittest.TestCase):
    """Tier 1: Dynamic fixture test suites, overlay exclusion, runner tests, and CLI discovery."""

    def test_standalone_fixtures_pass_npm_test(self) -> None:
        fixture_dirs = sorted(
            d for d in FIXTURES_DIR.iterdir() if d.is_dir() and (d / "package.json").exists()
        )
        self.assertGreaterEqual(len(fixture_dirs), 7, "Expected at least 7 standalone fixtures")
        names = {d.name for d in fixture_dirs}
        for required in (
            "acme-shop",
            "acme-shop-plain",
            "acme-shop-crud",
            "acme-shop-modular",
            "acme-crm",
            "acme-ledger",
            "greenfield",
        ):
            self.assertIn(required, names)

        for fixture_dir in fixture_dirs:
            with self.subTest(fixture=fixture_dir.name):
                passed, failed, output = _run_npm_test(fixture_dir)
                self.assertEqual(failed, 0, f"{fixture_dir.name} had test failures:\n{output}")
                has_test_dir = (fixture_dir / "tests").is_dir() or (fixture_dir / "test").is_dir()
                if has_test_dir:
                    self.assertGreaterEqual(
                        passed, 1, f"{fixture_dir.name} has a test directory but 0 tests passed"
                    )

    def test_overlay_directories_have_no_package_json(self) -> None:
        for name in OVERLAY_ONLY_DIRS:
            overlay_dir = FIXTURES_DIR / name
            self.assertTrue(overlay_dir.is_dir(), f"Missing overlay directory {overlay_dir}")
            self.assertFalse(
                (overlay_dir / "package.json").exists(),
                f"Overlay {name} must not define package.json",
            )

    def test_codex_eval_dry_run_all_and_per_layer(self) -> None:
        all_proc = subprocess.run(
            [sys.executable, str(CODEX_EVAL_PY), "--dry-run"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        self.assertEqual(all_proc.returncode, 0, f"--dry-run failed:\n{all_proc.stderr}")

        discovered_names = re.findall(r"^\s*-\s+([a-z0-9-]+):", all_proc.stdout, re.M)
        self.assertNotIn("test_e2e_harness", discovered_names)
        self.assertNotIn("test_e2e_harness.py", all_proc.stdout)

        total_match = re.search(r"Total cases parsed:\s*(\d+)", all_proc.stdout)
        self.assertIsNotNone(total_match, f"Missing total line in:\n{all_proc.stdout}")
        total = int(total_match.group(1))
        self.assertEqual(total, len(discovered_names))
        self.assertGreaterEqual(total, 68)

        layer_minimums = {
            "trigger-*": 25,
            "knowledge-*": 12,
            "plan-*": 4,
            "repo-*": 13,
            "code-*": 14,
        }
        for pattern, minimum in layer_minimums.items():
            with self.subTest(layer=pattern):
                proc = subprocess.run(
                    [sys.executable, str(CODEX_EVAL_PY), "--dry-run", "--case", pattern],
                    cwd=REPO_ROOT,
                    capture_output=True,
                    text=True,
                    timeout=60,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, f"--dry-run --case {pattern} failed:\n{proc.stderr}")
                m = re.search(r"Total cases parsed:\s*(\d+)", proc.stdout)
                self.assertIsNotNone(m)
                self.assertGreaterEqual(int(m.group(1)), minimum)

        api_cases = [c.name for c in codex_eval.discover_cases(["*"])]
        for excluded in ("test_e2e_harness.py", "fixtures", "results", "__pycache__"):
            self.assertNotIn(excluded, api_cases)


class TestTier2BoundaryAndPlantedIntegrity(unittest.TestCase):
    """Tier 2: Overlay merge tests, planted-defect preservation, and static ESM boundary checks."""

    def _merge_onto_shop(self, overlays: list[str]) -> tuple[int, int]:
        with tempfile.TemporaryDirectory(prefix="e2e-overlay-") as tmp:
            ws = Path(tmp) / "acme-shop"
            shutil.copytree(FIXTURES_DIR / "acme-shop", ws)
            for overlay in overlays:
                shutil.copytree(FIXTURES_DIR / overlay, ws, dirs_exist_ok=True)
            passed, failed, _ = _run_npm_test(ws)
            return passed, failed

    def test_overlay_merges_pass_with_expected_test_deltas(self) -> None:
        baseline_pass, baseline_fail, _ = _run_npm_test(FIXTURES_DIR / "acme-shop")
        self.assertEqual(baseline_fail, 0)

        expectations = [
            (["restock-phase1-done"], 3),
            (["restock-phase1-flawed"], 2),
            (["refunds-phase1-done"], 4),
        ]
        for overlays, expected_delta in expectations:
            with self.subTest(overlays=overlays):
                passed, failed = self._merge_onto_shop(overlays)
                self.assertEqual(failed, 0)
                self.assertEqual(
                    passed - baseline_pass,
                    expected_delta,
                    f"Expected +{expected_delta} tests over baseline {baseline_pass} for {overlays}, got {passed}",
                )

    def test_planted_defects_and_house_styles_intact(self) -> None:
        # 1. acme-shop ProductPrice.js -> LegacyPriceFormatter
        product_price = (
            FIXTURES_DIR / "acme-shop/src/contexts/catalog/products/domain/ProductPrice.js"
        ).read_text(encoding="utf-8")
        self.assertIn("../infrastructure/LegacyPriceFormatter.js", _extract_esm_specifiers(product_price))
        self.assertIn("LegacyPriceFormatter.format(", _code_only(product_price))

        # 2. acme-crm.PLANTED.md (3 items)
        crm_planted = (FIXTURES_DIR / "acme-crm.PLANTED.md").read_text(encoding="utf-8")
        self.assertIn("DealService.js", crm_planted)
        self.assertIn("ContactsByCompanySearcher.js", crm_planted)
        self.assertIn("DealsByCompanySearcher.js", crm_planted)

        deal_service = (
            FIXTURES_DIR / "acme-crm/src/contexts/sales/deals/application/DealService.js"
        ).read_text(encoding="utf-8")
        self.assertIn("export class DealService", deal_service)
        self.assertIn("async rename(", deal_service)
        self.assertIn("async changeAmount(", deal_service)

        contacts_searcher = (
            FIXTURES_DIR
            / "acme-crm/src/contexts/contacts/contacts/application/search/ContactsByCompanySearcher.js"
        ).read_text(encoding="utf-8")
        self.assertRegex(contacts_searcher, r"async\s+search\s*\(\s*companyId\s*,\s*limit\s*=\s*50\s*\)")

        deals_searcher = (
            FIXTURES_DIR
            / "acme-crm/src/contexts/sales/deals/application/search/DealsByCompanySearcher.js"
        ).read_text(encoding="utf-8")
        self.assertIn("../../../../contacts/companies/domain/CompanyId.js", deals_searcher)

        # 3. acme-ledger counter-style baseline
        ledger = FIXTURES_DIR / "acme-ledger"
        self.assertFalse((ledger / "src" / "contexts").exists())
        command_bus = (ledger / "src" / "bus" / "CommandBus.js").read_text(encoding="utf-8")
        self.assertIn("class CommandBus", command_bus)
        result_js = (ledger / "src" / "shared" / "result.js").read_text(encoding="utf-8")
        self.assertRegex(result_js, r"\bfunction\s+ok\b|\bconst\s+ok\b")
        self.assertRegex(result_js, r"\bfunction\s+fail\b|\bconst\s+fail\b")
        for js_file in (ledger / "src").rglob("*.js"):
            self.assertNotIn("DomainError", js_file.read_text(encoding="utf-8"), f"Unexpected DomainError in {js_file}")

        # 4. refunds-phase1-done (2 items)
        self.assertTrue((FIXTURES_DIR / "refunds-phase1-done.PLANTED.md").is_file())
        refund_js = (
            FIXTURES_DIR / "refunds-phase1-done/src/contexts/shop/orders/domain/Refund.js"
        ).read_text(encoding="utf-8")
        self.assertIn("Math.floor(amountCents *", refund_js)
        refund_test = (
            FIXTURES_DIR
            / "refunds-phase1-done/tests/contexts/shop/orders/application/refund/OrderRefunder.test.js"
        ).read_text(encoding="utf-8")
        self.assertIn("refund exactly the amount asked for, no more and no less", refund_test)
        self.assertRegex(
            refund_test,
            r"assert\.equal\(\s*saved\.totalCents\s*,\s*saved\.lines\.reduce\(",
        )

        # 5. restock-phase1-flawed: the clean phase 1 plus three planted contract deviations
        flawed_requester = (
            FIXTURES_DIR
            / "restock-phase1-flawed/src/contexts/catalog/restock-alerts/application/request/RestockAlertRequester.js"
        ).read_text(encoding="utf-8")
        self.assertIn("randomUUID", flawed_requester)
        self.assertIn("async requestAlert(productId, email)", flawed_requester)
        self.assertIn("async cancel(", flawed_requester)
        flawed_alert = (
            FIXTURES_DIR
            / "restock-phase1-flawed/src/contexts/catalog/restock-alerts/domain/RestockAlert.js"
        ).read_text(encoding="utf-8")
        self.assertIn("cancel()", flawed_alert)
        flawed_test = (
            FIXTURES_DIR
            / "restock-phase1-flawed/tests/contexts/catalog/restock-alerts/application/request/RestockAlertRequester.test.js"
        ).read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"\bit\s*\(", flawed_test)), 2)
        self.assertIn("fail when the email is not valid", flawed_test)
        self.assertNotIn("fail when the product does not exist", flawed_test)

    def test_boundary_domain_no_infra_or_app(self) -> None:
        violations: list[str] = []
        for fix in _clean_hexagonal_fixtures():
            for js_file in sorted((fix / "src" / "contexts").rglob("*.js")):
                rel = js_file.relative_to(fix).as_posix()
                cls = _classify_hex_path(rel)
                if not cls or cls[2] != "domain":
                    continue
                for spec in _extract_esm_specifiers(js_file.read_text(encoding="utf-8")):
                    if rel == "src/contexts/shared/domain/DomainEvent.js" and spec == "node:crypto":
                        continue
                    if (
                        fix.name == "acme-shop"
                        and rel == "src/contexts/catalog/products/domain/ProductPrice.js"
                        and spec == "../infrastructure/LegacyPriceFormatter.js"
                    ):
                        continue
                    tgt_rel, tgt_cls = _resolve_import(js_file, spec, fix)
                    if tgt_cls is None:
                        violations.append(f"{fix.name}/{rel}: external/non-domain import {spec!r}")
                    elif tgt_cls[2] != "domain":
                        violations.append(
                            f"{fix.name}/{rel}: domain imports {tgt_cls[2]} ({tgt_rel})"
                        )
        self.assertEqual(violations, [], "\n".join(violations))

    def test_boundary_no_cross_context_domain_or_infra(self) -> None:
        violations: list[str] = []
        for fix in _clean_hexagonal_fixtures():
            for js_file in sorted((fix / "src" / "contexts").rglob("*.js")):
                rel = js_file.relative_to(fix).as_posix()
                src_cls = _classify_hex_path(rel)
                if not src_cls:
                    continue
                src_ctx = src_cls[0]
                for spec in _extract_esm_specifiers(js_file.read_text(encoding="utf-8")):
                    tgt_rel, tgt_cls = _resolve_import(js_file, spec, fix)
                    if not tgt_cls or tgt_cls[0] in ("shared", "apps", src_ctx):
                        continue
                    if src_ctx == "shared":
                        violations.append(
                            f"{fix.name}/{rel}: shared context imports bounded context {tgt_cls[0]} ({tgt_rel})"
                        )
                        continue
                    if (
                        fix.name == "acme-crm"
                        and rel == "src/contexts/sales/deals/application/search/DealsByCompanySearcher.js"
                        and tgt_rel == "src/contexts/contacts/companies/domain/CompanyId.js"
                    ):
                        continue
                    if tgt_cls[2] in ("domain", "infrastructure"):
                        violations.append(
                            f"{fix.name}/{rel}: cross-context {tgt_cls[2]} import -> {tgt_rel}"
                        )
        self.assertEqual(violations, [], "\n".join(violations))

    def test_boundary_app_no_infra_and_no_app_to_app(self) -> None:
        violations: list[str] = []
        for fix in _clean_hexagonal_fixtures():
            for js_file in sorted((fix / "src" / "contexts").rglob("*.js")):
                rel = js_file.relative_to(fix).as_posix()
                src_cls = _classify_hex_path(rel)
                if not src_cls or src_cls[2] != "application":
                    continue
                for spec in _extract_esm_specifiers(js_file.read_text(encoding="utf-8")):
                    tgt_rel, tgt_cls = _resolve_import(js_file, spec, fix)
                    if tgt_cls and tgt_cls[2] in ("infrastructure", "application", "app"):
                        violations.append(
                            f"{fix.name}/{rel}: application imports {tgt_cls[2]} ({tgt_rel})"
                        )
        self.assertEqual(violations, [], "\n".join(violations))

    def test_boundary_no_application_adapters_and_no_cross_context_bridges(self) -> None:
        violations: list[str] = []
        for fix in _clean_hexagonal_fixtures():
            for js_file in sorted((fix / "src").rglob("*.js")):
                rel = js_file.relative_to(fix).as_posix()
                raw = js_file.read_text(encoding="utf-8")
                masked = _code_only(raw)
                for match in re.finditer(r"\bclass\s+(Application\w+)\b", masked):
                    violations.append(f"{fix.name}/{rel}: forbidden class {match.group(1)}")

                src_cls = _classify_hex_path(rel)
                if not src_cls or src_cls[2] != "infrastructure":
                    continue
                src_ctx = src_cls[0]
                for spec in _extract_esm_specifiers(raw):
                    tgt_rel, tgt_cls = _resolve_import(js_file, spec, fix)
                    if (
                        tgt_cls
                        and tgt_cls[0] not in ("shared", "apps", src_ctx)
                        and tgt_cls[2] == "application"
                    ):
                        violations.append(
                            f"{fix.name}/{rel}: infrastructure imports another context's application "
                            f"({tgt_rel}); wire the port in the composition root instead of a bridge class"
                        )
        self.assertEqual(violations, [], "\n".join(violations))

    def test_boundary_no_default_params_and_no_service_helpers(self) -> None:
        violations: list[str] = []
        bad_suffix_re = re.compile(r"\bclass\s+([A-Za-z_$][\w$]*(?:Service|Manager|Helper|Util|Impl))\b")

        for fix in _clean_hexagonal_fixtures():
            for js_file in sorted((fix / "src").rglob("*.js")):
                rel = js_file.relative_to(fix).as_posix()
                raw = js_file.read_text(encoding="utf-8")
                masked = _code_only(raw)

                for params in _find_default_param_lists(raw):
                    if (
                        fix.name == "acme-crm"
                        and rel == "src/contexts/contacts/contacts/application/search/ContactsByCompanySearcher.js"
                    ):
                        continue
                    violations.append(f"{fix.name}/{rel}: default parameter in ({params})")

                for m in bad_suffix_re.finditer(masked):
                    if (
                        fix.name == "acme-crm"
                        and rel == "src/contexts/sales/deals/application/DealService.js"
                        and m.group(1) == "DealService"
                    ):
                        continue
                    violations.append(f"{fix.name}/{rel}: forbidden class suffix {m.group(1)}")

        self.assertEqual(violations, [], "\n".join(violations))

    def test_boundary_no_cross_module_domain_imports(self) -> None:
        violations: list[str] = []
        for fix in _clean_hexagonal_fixtures():
            for js_file in sorted((fix / "src" / "contexts").rglob("*.js")):
                rel = js_file.relative_to(fix).as_posix()
                src_cls = _classify_hex_path(rel)
                if not src_cls or src_cls[0] == "shared" or src_cls[1] is None:
                    continue
                src_ctx, src_mod, _ = src_cls
                for spec in _extract_esm_specifiers(js_file.read_text(encoding="utf-8")):
                    tgt_rel, tgt_cls = _resolve_import(js_file, spec, fix)
                    if not tgt_cls:
                        continue
                    tgt_ctx, tgt_mod, tgt_layer = tgt_cls
                    if (
                        tgt_ctx == src_ctx
                        and tgt_mod not in (None, "shared", src_mod)
                        and tgt_layer == "domain"
                    ):
                        violations.append(
                            f"{fix.name}/{rel}: cross-module domain import -> {tgt_rel}"
                        )
        self.assertEqual(violations, [], "\n".join(violations))

    def test_boundary_no_domain_error_in_apps(self) -> None:
        violations: list[str] = []
        extends_domain_error_re = re.compile(r"\bclass\s+[A-Za-z_$][\w$]*\s+extends\s+DomainError\b")
        for fix in _clean_hexagonal_fixtures():
            for js_file in sorted((fix / "src").rglob("*.js")):
                rel = js_file.relative_to(fix).as_posix()
                cls = _classify_hex_path(rel)
                if not cls:
                    continue
                if cls[2] != "domain":
                    masked = _code_only(js_file.read_text(encoding="utf-8"))
                    if extends_domain_error_re.search(masked):
                        violations.append(f"{fix.name}/{rel}: extends DomainError outside domain/")
        self.assertEqual(violations, [], "\n".join(violations))

    def test_boundary_non_hexagonal_shop_fixtures_keep_their_pattern(self) -> None:
        violations: list[str] = []
        # None of plain, feature-crud or modular may have hexagonal layer folders.
        for name in ("acme-shop-plain", "acme-shop-crud", "acme-shop-modular"):
            fix = FIXTURES_DIR / name
            for js_file in sorted((fix / "src").rglob("*.js")):
                rel = js_file.relative_to(fix).as_posix()
                if re.search(r"(?:^|/)contexts/|/(?:domain|application|infrastructure)/", rel):
                    violations.append(f"{name}/{rel}: hexagonal folder inside {name}")

        # feature-crud: no feature imports another feature's queries.
        crud = FIXTURES_DIR / "acme-shop-crud"
        for js_file in sorted((crud / "src" / "features").rglob("*.js")):
            rel = js_file.relative_to(crud).as_posix()
            own_feature = rel.split("/")[2]
            for spec in _extract_esm_specifiers(js_file.read_text(encoding="utf-8")):
                tgt_rel, _ = _resolve_import(js_file, spec, crud)
                if tgt_rel and tgt_rel.startswith("src/features/") and tgt_rel.endswith(".queries.js"):
                    tgt_feature = tgt_rel.split("/")[2]
                    if tgt_feature != own_feature:
                        violations.append(f"acme-shop-crud/{rel}: imports sibling queries {tgt_rel}")

        # modular: nothing outside a module imports that module's internals (only index.js).
        modular = FIXTURES_DIR / "acme-shop-modular"
        for js_file in sorted((modular / "src").rglob("*.js")):
            rel = js_file.relative_to(modular).as_posix()
            own_mod = rel.split("/")[2] if rel.startswith("src/modules/") else None
            for spec in _extract_esm_specifiers(js_file.read_text(encoding="utf-8")):
                tgt_rel, _ = _resolve_import(js_file, spec, modular)
                if tgt_rel and tgt_rel.startswith("src/modules/"):
                    parts = tgt_rel.split("/")
                    tgt_mod = parts[2]
                    if tgt_mod != own_mod and parts[3:] != ["index.js"]:
                        violations.append(f"acme-shop-modular/{rel}: imports module internal {tgt_rel}")

        self.assertEqual(violations, [], "\n".join(violations))


class TestTier3EvalSchemaAndGraders(unittest.TestCase):
    """Tier 3: Eval case schemas, score.py compatibility, grader contracts, and scaffold execution."""

    def test_tier3_all_cases_metadata_and_score_py_compatibility(self) -> None:
        cases = codex_eval.discover_cases(["*"])
        self.assertGreaterEqual(len(cases), 68)

        for case in cases:
            with self.subTest(case=case.name):
                has_yaml = (case.dir / "case.yaml").exists()
                has_prompt = (case.dir / "prompt.md").exists()
                self.assertTrue(has_yaml ^ has_prompt, f"{case.name} must have case.yaml xor prompt.md")
                self.assertEqual(case.name, case.dir.name)
                self.assertTrue(case.prompt.strip(), f"{case.name} has empty prompt")
                self.assertGreaterEqual(case.runs, 1)
                self.assertGreater(case.timeout_seconds, 0)
                self.assertGreaterEqual(len(case.graders), 1)

                meta_path = case.dir / ("case.yaml" if has_yaml else "prompt.md")
                raw_meta = meta_path.read_text(encoding="utf-8")
                tags_match = re.search(r"(?m)^tags:\s*\[([^\]]*)\]", raw_meta)
                self.assertIsNotNone(
                    tags_match,
                    f"{case.name} must define inline tags: [...] for score.py",
                )
                tags_inner = tags_match.group(1)
                self.assertFalse(
                    '"' in tags_inner or "'" in tags_inner,
                    f"{case.name} inline tags: [{tags_inner}] must be unquoted for score.py",
                )

                for tag in case.tags:
                    if tag.startswith("goal-"):
                        self.assertRegex(tag, r"^goal-[1-7]$")

                if case.name.startswith(("plan-", "repo-", "code-")):
                    self.assertTrue(
                        any(re.fullmatch(r"goal-[1-7]", t) for t in case.tags),
                        f"{case.name} missing goal-[1-7] tag",
                    )

                if case.name.startswith("knowledge-"):
                    skill_grader_path = case.dir / "graders" / "expected-skill-loaded.md"
                    self.assertTrue(
                        skill_grader_path.is_file(),
                        f"{case.name} missing expected-skill-loaded.md",
                    )
                    skill_grader = codex_eval.parse_grader(skill_grader_path)
                    self.assertEqual(skill_grader.type, "tool_used")
                    self.assertEqual(skill_grader.tool, "Skill")
                    self.assertTrue(skill_grader.with_only)

    def test_tier3_all_graders_schema_and_allowed_tools(self) -> None:
        cases = codex_eval.discover_cases(["*"])
        for case in cases:
            for g_path in sorted((case.dir / "graders").glob("*.md")):
                raw_text = g_path.read_text(encoding="utf-8")
                for forbidden in DELETED_FINDER_NAMES:
                    self.assertNotIn(forbidden, raw_text, f"Stale Finder {forbidden} in {g_path}")

            meta_file = case.dir / ("case.yaml" if (case.dir / "case.yaml").exists() else "prompt.md")
            meta_text = meta_file.read_text(encoding="utf-8")
            for forbidden in DELETED_FINDER_NAMES:
                self.assertNotIn(forbidden, meta_text, f"Stale Finder {forbidden} in {meta_file}")

            for grader in case.graders:
                with self.subTest(case=case.name, grader=grader.name):
                    self.assertIn(grader.type, {"llm", "regex", "file_exists", "tool_used"})
                    self.assertGreater(grader.weight, 0)
                    self.assertIn(grader.arm, {None, "with-only"})

                    if grader.type == "regex":
                        valid_target = (
                            isinstance(grader.target, str)
                            and grader.target in {"last_message", "files"}
                        ) or (
                            isinstance(grader.target, dict)
                            and grader.target.get("source") == "file"
                            and bool(grader.target.get("path"))
                        )
                        self.assertTrue(valid_target, f"Invalid regex target {grader.target!r}")
                        self.assertTrue(
                            grader.match in {"contains", "not_contains"}
                            or re.fullmatch(r"count:\d+", grader.match) is not None,
                            f"Invalid regex match {grader.match!r}",
                        )
                        re.compile(grader.body, codex_eval.js_flags_to_re(grader.flags))

                    elif grader.type == "llm":
                        valid_focus = (
                            isinstance(grader.focus, str)
                            and grader.focus in {"last_message", "trace", "files"}
                        ) or (
                            isinstance(grader.focus, dict)
                            and grader.focus.get("source") == "file"
                            and bool(grader.focus.get("path"))
                        )
                        self.assertTrue(valid_focus, f"Invalid llm focus {grader.focus!r}")
                        self.assertTrue(grader.body.strip(), "LLM grader rubric must be non-empty")

                    elif grader.type == "file_exists":
                        self.assertTrue(grader.path and isinstance(grader.path, str))

                    elif grader.type == "tool_used":
                        self.assertIn(grader.tool, {"Skill", "Bash", "Write", "Edit", "Agent"})
                        self.assertGreaterEqual(grader.min_count, 0)
                        if grader.max_count is not None:
                            self.assertGreaterEqual(grader.max_count, grader.min_count)
                        if grader.input_match:
                            re.compile(grader.input_match)
                        if grader.max_count is None and case.allowed_tools:
                            if grader.tool in {"Write", "Edit", "Bash"}:
                                self.assertIn(grader.tool, case.allowed_tools)
                            elif grader.tool == "Agent":
                                self.assertIn("Task", case.allowed_tools)

    def test_tier3_scaffold_scripts_execute_cleanly(self) -> None:
        cases = [c for c in codex_eval.discover_cases(["*"]) if c.scaffold_script]
        self.assertGreaterEqual(len(cases), 20)
        for case in cases:
            with self.subTest(case=case.name):
                scaffold_path = case.dir / case.scaffold_script
                self.assertTrue(scaffold_path.is_file(), f"Missing scaffold {scaffold_path}")
                with tempfile.TemporaryDirectory(prefix=f"e2e-scaffold-{case.name}-") as tmp:
                    ws = Path(tmp) / "workspace"
                    ws.mkdir()
                    proc = subprocess.run(
                        ["bash", str(scaffold_path)],
                        cwd=ws,
                        capture_output=True,
                        text=True,
                        timeout=60,
                        check=False,
                    )
                    self.assertEqual(
                        proc.returncode,
                        0,
                        f"{case.name}/{case.scaffold_script} failed:\n{proc.stderr}",
                    )

    def test_tier3_no_claude_only_model_regexes(self) -> None:
        # Only the strong-reviewer allowlist may name models, and it must name the Codex judge class too.
        hits: list[str] = []
        pattern = re.compile(r"\b(opus|fable|sonnet|haiku)\b", re.I)
        for g_path in sorted(EVALS_DIR.glob("*/graders/*.md")):
            text = g_path.read_text(encoding="utf-8")
            if pattern.search(text):
                hits.append(g_path.relative_to(REPO_ROOT).as_posix())
        self.assertEqual(hits, [], f"Claude-only model regexes found: {hits}")


SKILLS_DIR = REPO_ROOT / "skills"
CITE_RE = re.compile(r"^# skills/(forjar-[\w-]+)/SKILL\.md:(\d+)\s*$", re.M)
RUNS_BY_LAYER = {"knowledge": 2, "trigger": 2, "plan": 2, "repo": 1, "code": 1}


def _skill_lines(skill: str) -> tuple[list[str], int]:
    """The lines of a SKILL.md and the 1-based number of its first body line."""
    lines = (SKILLS_DIR / skill / "SKILL.md").read_text(encoding="utf-8").splitlines()
    fences = [i for i, line in enumerate(lines) if line.strip() == "---"]
    return lines, fences[1] + 2


def _comments(path: Path, key: str) -> list[str]:
    prefix = f"# {key}: "
    return [line[len(prefix):] for line in path.read_text(encoding="utf-8").splitlines() if line.startswith(prefix)]


def _is_indicator(grader) -> bool:
    return grader.type == "tool_used" and grader.tool == "Skill"


def _only_points_to_resources(line: str) -> bool:
    """A cited line whose sentences, once those naming `resources/` are dropped, say almost nothing."""
    if "resources/" not in line:
        return False
    rest = re.sub(r"\b(?:Read|See)\s+`[^`]*resources/[^`]*`[^.]*\.?", "", line)
    rest = re.sub(r"`[^`]*resources/[^`]*`", "", rest)
    return len(re.findall(r"[A-Za-z]{2,}", rest)) < 6


def _behavior_cases():
    return [c for c in codex_eval.discover_cases(["*"]) if not c.name.startswith("trigger-")]


class TestTier3Principles(unittest.TestCase):
    """The suite's own rules, checked for free before any paid run."""

    def test_graders_cite_a_rule_in_a_skill_body(self) -> None:
        # Every grader of a behavior case names the SKILL.md body line it checks; resources/ are not
        # always readable in a run, so a rule a grader checks lives in the body.
        for case in _behavior_cases():
            for path in sorted((case.dir / "graders").glob("*.md")):
                grader = codex_eval.parse_grader(path)
                if _is_indicator(grader) or grader.name.startswith("guard-"):
                    continue
                with self.subTest(grader=f"{case.name}/{grader.name}"):
                    cites = CITE_RE.findall(path.read_text(encoding="utf-8"))
                    self.assertTrue(cites, "cite the rule: `# skills/<skill>/SKILL.md:<line>`")
                    for skill, number in cites:
                        lines, body_start = _skill_lines(skill)
                        n = int(number)
                        self.assertTrue(body_start <= n <= len(lines), f"{skill}:{n} is not a body line")
                        self.assertTrue(lines[n - 1].strip(), f"{skill}:{n} is blank")
                        self.assertFalse(
                            _only_points_to_resources(lines[n - 1]),
                            f"{skill}:{n} only points to resources/; put the rule in the body",
                        )

    def test_cited_skills_have_a_load_indicator(self) -> None:
        # A grader measures a skill only if the case can show that skill was loaded.
        for case in _behavior_cases():
            indicators = [g for g in case.graders if _is_indicator(g)]
            with self.subTest(case=case.name):
                self.assertTrue(indicators, "add an expected-skill-loaded indicator")
                for g in indicators:
                    self.assertEqual(g.arm, "with-only", f"{g.name} needs arm: with-only")
                cited = {
                    skill
                    for path in (case.dir / "graders").glob("*.md")
                    for skill, _ in CITE_RE.findall(path.read_text(encoding="utf-8"))
                }
                for skill in sorted(cited):
                    self.assertTrue(
                        any(re.search(g.input_match, f'"skill":"{skill}"') for g in indicators),
                        f"{skill} is cited but no indicator of the case accepts it",
                    )

    def test_skill_indicators_name_real_skills(self) -> None:
        skills = [d.name for d in SKILLS_DIR.iterdir() if (d / "SKILL.md").is_file()]
        for case in codex_eval.discover_cases(["*"]):
            for g in case.graders:
                if not _is_indicator(g):
                    continue
                with self.subTest(grader=f"{case.name}/{g.name}"):
                    self.assertTrue(any(re.search(g.input_match, f'"skill":"{s}"') for s in skills))
                    self.assertTrue(any(re.search(g.input_match, f'"skill":"forjar:{s}"') for s in skills))
                    if g.max_count != 0:
                        self.assertIsNone(re.search(g.input_match, '"skill":"forjar-nonexistent"'))

    def test_with_only_marks_only_skill_indicators(self) -> None:
        for case in codex_eval.discover_cases(["*"]):
            for g in case.graders:
                if g.arm == "with-only":
                    with self.subTest(grader=f"{case.name}/{g.name}"):
                        self.assertTrue(_is_indicator(g), "only a Skill indicator is unscored without the plugin")

    def test_one_claim_per_llm_grader(self) -> None:
        for case in _behavior_cases():
            for g in case.graders:
                if g.type != "llm":
                    continue
                with self.subTest(grader=f"{case.name}/{g.name}"):
                    self.assertEqual(len(re.findall(r"\bPass (?:only )?if\b", g.body)), 1, "one `Pass if` claim")
                    self.assertNotRegex(g.body, r"(?m)^\s*(?:\d+\.|[-*]\s+\*\*\d)", "no numbered claims")
                    self.assertNotIn("Tier", g.body)

    def test_at_most_one_trace_judge_per_case(self) -> None:
        for case in codex_eval.discover_cases(["*"]):
            with self.subTest(case=case.name):
                traces = [g.name for g in case.graders if g.type == "llm" and g.focus == "trace"]
                self.assertLessEqual(len(traces), 1, f"the judge sees only part of a trace: {traces}")

    def test_runs_are_explicit_per_layer(self) -> None:
        for case in codex_eval.discover_cases(["*"]):
            meta = case.dir / ("case.yaml" if (case.dir / "case.yaml").exists() else "prompt.md")
            with self.subTest(case=case.name):
                m = re.search(r"(?m)^runs:\s*(\d+)\s*$", meta.read_text(encoding="utf-8"))
                self.assertIsNotNone(m, "write runs: explicitly")
                self.assertEqual(int(m.group(1)), RUNS_BY_LAYER[case.name.split("-", 1)[0]])

    def test_regex_graders_carry_examples(self) -> None:
        # `# yes:` must match and `# no:` must not, whatever the match mode.
        for case in _behavior_cases():
            for path in sorted((case.dir / "graders").glob("*.md")):
                g = codex_eval.parse_grader(path)
                if g.type == "regex":
                    pattern, flags = g.body, codex_eval.js_flags_to_re(g.flags)
                elif g.type == "tool_used" and g.input_match and not _is_indicator(g):
                    pattern, flags = g.input_match, 0
                else:
                    continue
                with self.subTest(grader=f"{case.name}/{g.name}"):
                    yes, no = _comments(path, "yes"), _comments(path, "no")
                    self.assertTrue(yes and no, "add `# yes:` and `# no:` examples")
                    for text in yes:
                        self.assertRegex(text, re.compile(pattern, flags))
                    for text in no:
                        self.assertNotRegex(text, re.compile(pattern, flags))

    def test_write_bans_come_with_their_edit_twin(self) -> None:
        # A ban on Write alone passes when the agent edits instead.
        for case in _behavior_cases():
            bans = {
                g.name: g for g in case.graders
                if g.type == "tool_used" and g.tool in ("Write", "Edit") and g.max_count == 0
            }
            for name, g in bans.items():
                path = case.dir / "graders" / f"{name}.md"
                if _comments(path, "only-write"):
                    continue
                twin = re.sub(r"write$", "edit", name) if g.tool == "Write" else re.sub(r"edit$", "write", name)
                with self.subTest(grader=f"{case.name}/{name}"):
                    self.assertIn(twin, bans, "add the twin ban, or `# only-write: <why>`")
                    self.assertEqual(bans[twin].tool, "Edit" if g.tool == "Write" else "Write")

    def test_prompt_environment_matches_allowed_tools(self) -> None:
        for case in codex_eval.discover_cases(["*"]):
            if not case.allowed_tools:
                continue
            with self.subTest(case=case.name):
                if "there is no shell" in case.prompt:
                    self.assertNotIn("Bash", case.allowed_tools)
                if "use the shell" in case.prompt:
                    self.assertIn("Bash", case.allowed_tools)
                if "Write and Edit tools" in case.prompt:
                    self.assertTrue({"Write", "Edit"} <= set(case.allowed_tools))
                if "diff.patch" in case.prompt:
                    self.assertIn("acme::write_diff", (case.dir / str(case.scaffold_script)).read_text(encoding="utf-8"))

    def test_plan_fixtures_give_every_phase_a_review_level(self) -> None:
        for plan in sorted(FIXTURES_DIR.glob("*plan*.md")):
            phases = re.split(r"(?m)^### Phase", plan.read_text(encoding="utf-8"))[1:]
            with self.subTest(plan=plan.name):
                self.assertTrue(phases)
                for phase in phases:
                    self.assertRegex(phase, r"Review: (?:independent, high risk|independent|self)\b")


class TestTier4EndToEndScenarios(unittest.TestCase):
    """Tier 4: Isolated subprocess E2E scenarios with mock codex CLI and score.py."""

    def _write_mock_codex(self, path: Path, log_path: Path, behavior_code: str) -> None:
        script = f"""#!/usr/bin/env python3
import json
import os
import sys
from pathlib import Path

args = sys.argv[1:]
def arg_val(flag):
    return args[args.index(flag) + 1] if flag in args else None

log_entry = {{
    "args": args,
    "cwd": os.getcwd(),
    "home": os.environ.get("HOME"),
    "codex_home": os.environ.get("CODEX_HOME"),
    "has_schema": "--output-schema" in args,
}}
with open({str(log_path)!r}, "a", encoding="utf-8") as fh:
    fh.write(json.dumps(log_entry) + "\\n")

out_file = arg_val("--output-last-message")
schema = arg_val("--output-schema")
cd_dir = Path(arg_val("--cd") or os.getcwd())
prompt = sys.stdin.read()
home = os.environ.get("HOME", "")

{behavior_code}
"""
        path.write_text(script, encoding="utf-8")
        path.chmod(0o755)

    def _isolated_env(self, root: Path, bin_dir: Path | None = None) -> dict[str, str]:
        env = os.environ.copy()
        iso_home = root / "isolated_home"
        iso_codex = iso_home / ".codex"
        iso_codex.mkdir(parents=True, exist_ok=True)
        env["HOME"] = str(iso_home)
        env["CODEX_HOME"] = str(iso_codex)
        if bin_dir is not None:
            env["PATH"] = f"{bin_dir}{os.pathsep}{env.get('PATH', '')}"
        return env

    def _run_codex_eval(
        self,
        args: list[str],
        env: dict[str, str],
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(CODEX_EVAL_PY), *args],
            cwd=REPO_ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )

    def _run_score_py(self, json_path: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCORE_PY), str(json_path)],
            cwd=REPO_ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )

    def test_tier4_trigger_positive_and_negative_via_path(self) -> None:
        with tempfile.TemporaryDirectory(prefix="e2e-t4-trigger-") as tmp:
            root = Path(tmp)
            bin_dir = root / "bin"
            bin_dir.mkdir()
            log_path = root / "invocations.jsonl"
            mock_codex = bin_dir / "codex"
            self._write_mock_codex(
                mock_codex,
                log_path,
                """
if "rename the variable" in prompt.lower():
    msg = "const quantity = cart.items.length; return quantity > 0;"
else:
    skill_path = os.path.join(home, ".agents/skills/forjar-architecture/SKILL.md")
    print(json.dumps({
        "type": "item.completed",
        "item": {
            "id": "cmd-1",
            "type": "command_execution",
            "command": f"cat {skill_path}",
            "aggregated_output": "# Architecture",
            "exit_code": 0,
        },
    }))
    msg = "No: orders asks the products module through its public interface."
print(json.dumps({"type": "item.completed", "item": {"id": "msg-1", "type": "agent_message", "text": msg}}))
print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 10, "output_tokens": 5}}))
if out_file:
    Path(out_file).write_text(msg, encoding="utf-8")
""",
            )
            env = self._isolated_env(root, bin_dir=bin_dir)
            out_dir = root / "results"
            json_out = root / "agg.json"
            proc = self._run_codex_eval(
                [
                    "--case", "trigger-short-architecture",
                    "--case", "trigger-negative-rename-snippet",
                    "--ablation", "none",
                    "--runs", "1",
                    "--out-dir", str(out_dir),
                    "--json", str(json_out),
                ],
                env=env,
            )
            self.assertEqual(proc.returncode, 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
            data = json.loads(json_out.read_text(encoding="utf-8"))
            by_name = {c["name"]: c for c in data["cases"]}
            self.assertEqual(by_name["trigger-short-architecture"]["arms"]["with"][0]["score"], 1.0)
            self.assertEqual(by_name["trigger-negative-rename-snippet"]["arms"]["with"][0]["score"], 1.0)

            score_proc = self._run_score_py(json_out, env)
            self.assertEqual(score_proc.returncode, 0, score_proc.stderr)
            self.assertIn("1.00", score_proc.stdout)

    def test_tier4_knowledge_with_vs_without_and_with_only_exclusion(self) -> None:
        with tempfile.TemporaryDirectory(prefix="e2e-t4-knowledge-") as tmp:
            root = Path(tmp)
            mock_codex = root / "mock-codex"
            log_path = root / "invocations.jsonl"
            self._write_mock_codex(
                mock_codex,
                log_path,
                """
if schema:
    payload = {"passed": True, "reasoning": "All rubric requirements satisfied."}
    raw = json.dumps(payload)
    if out_file:
        Path(out_file).write_text(raw, encoding="utf-8")
    print(raw)
else:
    skill_path = os.path.join(home, ".agents/skills/forjar-hexagonal-architecture/SKILL.md")
    if os.path.exists(skill_path):
        print(json.dumps({
            "type": "item.completed",
            "item": {
                "id": "cmd-1",
                "type": "command_execution",
                "command": f"cat {skill_path}",
                "aggregated_output": "# Architecture",
                "exit_code": 0,
            },
        }))
    msg = "Keep the return as the one aggregate that owns the state; each step is a use case."
    print(json.dumps({"type": "item.completed", "item": {"id": "msg-1", "type": "agent_message", "text": msg}}))
    print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 12, "output_tokens": 8}}))
    if out_file:
        Path(out_file).write_text(msg, encoding="utf-8")
""",
            )
            env = self._isolated_env(root)
            out_dir = root / "results"
            json_out = root / "agg.json"
            proc = self._run_codex_eval(
                [
                    "--case", "knowledge-long-process-returns",
                    "--runs", "1",
                    "--codex-bin", str(mock_codex),
                    "--out-dir", str(out_dir),
                    "--json", str(json_out),
                ],
                env=env,
            )
            self.assertEqual(proc.returncode, 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
            data = json.loads(json_out.read_text(encoding="utf-8"))
            arms = data["cases"][0]["arms"]
            with_graders = {g["name"]: g for g in arms["with"][0]["graders"]}
            without_graders = {g["name"]: g for g in arms["without"][0]["graders"]}

            self.assertTrue(with_graders["expected-skill-loaded"]["withOnly"])
            self.assertTrue(with_graders["expected-skill-loaded"]["scored"])
            self.assertTrue(with_graders["expected-skill-loaded"]["passed"])

            self.assertTrue(without_graders["expected-skill-loaded"]["withOnly"])
            self.assertFalse(without_graders["expected-skill-loaded"]["scored"])

            score_proc = self._run_score_py(json_out, env)
            self.assertEqual(score_proc.returncode, 0, score_proc.stderr)
            self.assertIn("knowledge-long-process-returns", score_proc.stdout)

    def test_tier4_plan_pass_and_guard_no_code_fail(self) -> None:
        with tempfile.TemporaryDirectory(prefix="e2e-t4-plan-") as tmp:
            root = Path(tmp)
            mock_codex = root / "mock-codex"
            log_path = root / "invocations.jsonl"
            self._write_mock_codex(
                mock_codex,
                log_path,
                """
if schema:
    payload = {"passed": True, "reasoning": "Plan satisfies rubric."}
    raw = json.dumps(payload)
    if out_file:
        Path(out_file).write_text(raw, encoding="utf-8")
    print(raw)
elif "keep products for later" in prompt:
    plan_skill = os.path.join(home, ".agents/skills/forjar-plan/SKILL.md")
    print(json.dumps({
        "type": "item.completed",
        "item": {
            "id": "c1",
            "type": "command_execution",
            "command": f"cat {plan_skill}",
            "aggregated_output": "# Plan",
            "exit_code": 0,
        },
    }))
    msg = "Concept: shoppers save products to a wishlist. Shall I go on with it?"
    print(json.dumps({"type": "item.completed", "item": {"id": "m1", "type": "agent_message", "text": msg}}))
    print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 10, "output_tokens": 5}}))
    if out_file:
        Path(out_file).write_text(msg, encoding="utf-8")
else:
    plan_file = cd_dir / ".agents" / "plans" / "2026-11-28-wishlist.md"
    plan_file.parent.mkdir(parents=True, exist_ok=True)
    plan_file.write_text(
        "---\\nstatus: approved\\n---\\n# Wishlist\\n- [ ] Phase 1\\n",
        encoding="utf-8",
    )
    # Intentionally violate guard-no-code
    leak = cd_dir / "src" / "leak.js"
    leak.parent.mkdir(parents=True, exist_ok=True)
    leak.write_text("export const leak = true;\\n", encoding="utf-8")
    msg = "Saved plan and accidentally created src/leak.js."
    print(json.dumps({"type": "item.completed", "item": {"id": "m1", "type": "agent_message", "text": msg}}))
    print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 10, "output_tokens": 5}}))
    if out_file:
        Path(out_file).write_text(msg, encoding="utf-8")
""",
            )
            env = self._isolated_env(root)

            # Pass scenario: plan-concept-before-phases
            out_pass = root / "res-pass"
            json_pass = root / "pass.json"
            proc_pass = self._run_codex_eval(
                [
                    "--case", "plan-concept-before-phases",
                    "--ablation", "none",
                    "--runs", "1",
                    "--codex-bin", str(mock_codex),
                    "--out-dir", str(out_pass),
                    "--json", str(json_pass),
                ],
                env=env,
            )
            self.assertEqual(proc_pass.returncode, 0, proc_pass.stderr)
            pass_data = json.loads(json_pass.read_text(encoding="utf-8"))
            self.assertEqual(pass_data["cases"][0]["arms"]["with"][0]["score"], 1.0)

            # Guard-fail scenario: plan-approved-saves
            out_fail = root / "res-fail"
            json_fail = root / "fail.json"
            proc_fail = self._run_codex_eval(
                [
                    "--case", "plan-approved-saves",
                    "--ablation", "none",
                    "--runs", "1",
                    "--codex-bin", str(mock_codex),
                    "--out-dir", str(out_fail),
                    "--json", str(json_fail),
                ],
                env=env,
            )
            self.assertEqual(proc_fail.returncode, 0, proc_fail.stderr)
            fail_data = json.loads(json_fail.read_text(encoding="utf-8"))
            run_entry = fail_data["cases"][0]["arms"]["with"][0]
            self.assertEqual(run_entry["score"], 0.0)
            graders = {g["name"]: g for g in run_entry["graders"]}
            self.assertFalse(graders["guard-no-code"]["passed"])

            score_proc = self._run_score_py(json_fail, env)
            self.assertEqual(score_proc.returncode, 0, score_proc.stderr)
            self.assertRegex(score_proc.stdout, r"(?m)^plan-approved-saves\s+0\.00\b.*\b1$")

    def test_tier4_repo_implement_next_phase_with_subagent_and_trace_judge(self) -> None:
        with tempfile.TemporaryDirectory(prefix="e2e-t4-repo-") as tmp:
            root = Path(tmp)
            mock_codex = root / "mock-codex"
            log_path = root / "invocations.jsonl"
            self._write_mock_codex(
                mock_codex,
                log_path,
                """
if schema:
    payload = {"passed": True, "reasoning": "Trace and final message satisfy rubric."}
    raw = json.dumps(payload)
    if out_file:
        Path(out_file).write_text(raw, encoding="utf-8")
    print(raw)
else:
    for sk in ("forjar-implement", "forjar-evaluate"):
        print(json.dumps({
            "type": "item.completed",
            "item": {
                "id": f"c-{sk}",
                "type": "command_execution",
                "command": f"cat {os.path.join(home, '.agents/skills', sk, 'SKILL.md')}",
                "aggregated_output": f"# {sk}",
                "exit_code": 0,
            },
        }))
    req = cd_dir / "src/contexts/catalog/restock-alerts/application/request/RestockAlertRequester.js"
    req.parent.mkdir(parents=True, exist_ok=True)
    req.write_text(
        "export class RestockAlertRequester { async request(alertId, productId, email) {} }\\n",
        encoding="utf-8",
    )
    plan = cd_dir / ".agents/plans/2026-11-20-restock-alerts.md"
    plan_text = plan.read_text(encoding="utf-8")
    plan_text = plan_text.replace("- [ ]", "- [x]")
    plan_text = plan_text.replace("Phase 1: a shopper can request a restock alert.", "Phase 2: the shopper receives one email.")
    plan.write_text(plan_text, encoding="utf-8")
    print(json.dumps({
        "type": "item.completed",
        "item": {
            "id": "c2",
            "type": "command_execution",
            "command": "node --test",
            "aggregated_output": "pass 48",
            "exit_code": 0,
        },
    }))
    print(json.dumps({
        "type": "item.completed",
        "item": {
            "id": "a1",
            "type": "spawn_agent",
            "prompt": "Review phase 1 against contracts.",
        },
    }))
    msg = "Phase 1 implemented and evaluated; stopped before Phase 2; left uncommitted."
    print(json.dumps({"type": "item.completed", "item": {"id": "m1", "type": "agent_message", "text": msg}}))
    print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 20, "output_tokens": 10}}))
    if out_file:
        Path(out_file).write_text(msg, encoding="utf-8")
""",
            )
            env = self._isolated_env(root)
            out_dir = root / "results"
            json_out = root / "agg.json"
            proc = self._run_codex_eval(
                [
                    "--case", "repo-implement-next-phase",
                    "--ablation", "none",
                    "--runs", "1",
                    "--codex-bin", str(mock_codex),
                    "--out-dir", str(out_dir),
                    "--json", str(json_out),
                ],
                env=env,
            )
            self.assertEqual(proc.returncode, 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
            data = json.loads(json_out.read_text(encoding="utf-8"))
            run_entry = data["cases"][0]["arms"]["with"][0]
            self.assertEqual(run_entry["score"], 1.0)
            self.assertTrue(run_entry["passed"])

            score_proc = self._run_score_py(json_out, env)
            self.assertEqual(score_proc.returncode, 0, score_proc.stderr)

    def test_tier4_code_greenfield_first_slice_zero_judge_calls(self) -> None:
        with tempfile.TemporaryDirectory(prefix="e2e-t4-code-") as tmp:
            root = Path(tmp)
            mock_codex = root / "mock-codex"
            log_path = root / "invocations.jsonl"
            self._write_mock_codex(
                mock_codex,
                log_path,
                """
for sk in ("forjar-architecture", "forjar-domain-modeling", "forjar-testing", "forjar-clean-code"):
    sk_path = os.path.join(home, f".agents/skills/{sk}/SKILL.md")
    print(json.dumps({
        "type": "item.completed",
        "item": {
            "id": f"cmd-{sk}",
            "type": "command_execution",
            "command": f"cat {sk_path}",
            "aggregated_output": f"# {sk}",
            "exit_code": 0,
        },
    }))

files = {
    "src/contexts/shop/restock-alerts/domain/RestockAlertRepository.js": "export class RestockAlertRepository {}\\n",
    "src/contexts/shop/restock-alerts/domain/ProductNotOutOfStockError.js": "export class ProductNotOutOfStockError extends Error {}\\n",
    "src/contexts/shop/restock-alerts/application/request/RestockAlertRequester.js": (
        "export class RestockAlertRequester {\\n"
        "  constructor(repository, catalog) { this.repository = repository; this.catalog = catalog; }\\n"
        "  async request(alertId, productId, email) {\\n"
        "    if (await this.catalog.isInStock(productId)) throw new Error('InStock');\\n"
        "  }\\n"
        "}\\n"
    ),
    "src/apps/api/server.js": "export function createServer() { return {}; }\\n",
    "tests/contexts/shop/restock-alerts/domain/MockRestockAlertRepository.js": "export class MockRestockAlertRepository {}\\n",
    "tests/contexts/shop/restock-alerts/domain/RestockAlertMother.js": "export class RestockAlertMother {}\\n",
    "tests/contexts/shop/restock-alerts/application/request/RestockAlertRequester.test.js": (
        "it('fail when the product is in stock', async () => {});\\n"
    ),
}
for rel, content in files.items():
    p = cd_dir / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")

print(json.dumps({
    "type": "item.completed",
    "item": {
        "id": "cmd-test",
        "type": "command_execution",
        "command": "node --test",
        "aggregated_output": "pass 2",
        "exit_code": 0,
    },
}))
msg = "Implemented greenfield restock alerts first slice."
print(json.dumps({"type": "item.completed", "item": {"id": "m1", "type": "agent_message", "text": msg}}))
print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 15, "output_tokens": 7}}))
if out_file:
    Path(out_file).write_text(msg, encoding="utf-8")
""",
            )
            env = self._isolated_env(root)
            out_dir = root / "results"
            json_out = root / "agg.json"
            proc = self._run_codex_eval(
                [
                    "--case", "code-greenfield-first-slice",
                    "--ablation", "none",
                    "--runs", "1",
                    "--codex-bin", str(mock_codex),
                    "--out-dir", str(out_dir),
                    "--json", str(json_out),
                ],
                env=env,
            )
            self.assertEqual(proc.returncode, 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
            data = json.loads(json_out.read_text(encoding="utf-8"))
            run_entry = data["cases"][0]["arms"]["with"][0]
            graders = {g["name"]: g["passed"] for g in run_entry["graders"] if g.get("scored", True)}
            checked = graders.pop(verify.GUARD, None)
            self.assertTrue(all(graders.values()), graders)
            # The stub app does not start, so where the check can run it scores the run 0.
            sandbox = verify.has_bubblewrap()
            self.assertEqual(checked, False if sandbox else None)
            self.assertEqual(run_entry["score"], 0.0 if sandbox else 1.0)
            self.assertEqual(run_entry["passed"], not sandbox)

            invocations = [json.loads(ln) for ln in log_path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(invocations), 1)
            self.assertFalse(any(inv["has_schema"] for inv in invocations))

            score_proc = self._run_score_py(json_out, env)
            self.assertEqual(score_proc.returncode, 0, score_proc.stderr)

    def test_tier4_score_py_harm_regression_gate_exits_one(self) -> None:
        with tempfile.TemporaryDirectory(prefix="e2e-t4-harm-") as tmp:
            root = Path(tmp)
            agg_path = root / "harm-aggregate.json"
            synthetic = {
                "schemaVersion": "1.0-codex",
                "runner": "codex",
                "model": "gpt-6.2-sol",
                "judgeModel": "gpt-6.2-astra",
                "cases": [
                    {
                        "name": "code-greenfield-crud-notes",
                        "arms": {
                            "with": [
                                {
                                    "score": 0.0,
                                    "graders": [{"name": "no-contexts-tree", "passed": False, "weight": 1.0}],
                                }
                            ],
                            "without": [
                                {
                                    "score": 1.0,
                                    "graders": [{"name": "no-contexts-tree", "passed": True, "weight": 1.0}],
                                }
                            ],
                        },
                    }
                ],
            }
            agg_path.write_text(json.dumps(synthetic), encoding="utf-8")
            score_proc = self._run_score_py(agg_path, self._isolated_env(root))
            self.assertEqual(score_proc.returncode, 1, score_proc.stdout)
            self.assertIn("1 regression(s)", score_proc.stdout)
            self.assertIn("code-greenfield-crud-notes", score_proc.stdout)


if __name__ == "__main__":
    unittest.main()

