# Surface Studio layer warning and Orca Cloud draft Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add the requested layer-count warning and prepare an offline, unpublished Orca Cloud review kit.

**Architecture:** Reuse data-only locale packs and existing warning surfaces. Package an explicit allowlist of built software, draft copy and code-rendered media; preserve publication and printer boundaries.

**Tech Stack:** Python 3.12+, unittest, existing standalone/wheel builder, offline HTML/CSS/SVG and Playwright.

**Spec:** docs/orcacloud/PREPARATION_SPEC.md

## Global Constraints

- Candidate 0.16.6; retain existing Surface Studio brand and 30° vector icon.
- Seven existing warning languages; count can be inaccurate, no assertion that every displayed count is wrong.
- No changed toolpaths, printer API calls, native app control, credentials, tag/release, Cloud writes or publication approval.
- Existing 0.16.5 modal changes remain part of this candidate, with native verification still pending.
- Draft kit is local; Windows-first proposed target, Orca 2.5.1, only OctoPrint upload supported; no universal physical-compatibility claim.

## Review Focus

- Locale fallback or missing translation must not hide the layer-count warning.
- Draft generation must fail on missing inputs/version mismatch and cannot enable publication or use another plugin UUID.
- Explicit input allowlist excludes personal project/profile/G-code files and symlinks outside the repository.
- Images have provenance, real dimensions, readable text and a raster icon below the documented 2 MB limit.
- Cancellation remains local; no new transport or automatic print action.

### Task 1: Warning and reviewable offline publication kit

**Files:**
- Modify: `src/orca_wave_studio/locales/*.json`, `studio_ui.py`, `send_dialog.py`, version files and warning component checks.
- Create: `tests/test_layer_count_warning.py`, `tests/test_orcacloud_draft.py`, `scripts/prepare_orcacloud_draft.py`, `scripts/render_orcacloud_media.cjs`.
- Create: `docs/orcacloud/` copy, metadata, checklist, preview; `assets/orcacloud/` media.

**Interfaces:**
- Consumes existing `warning(key)`, `dialog_html(state)` and versioned `dist/` bundles/wheel.
- Produces locale key `warning_layers` and `prepare(root: Path, output: Path) -> dict` for a no-network draft kit with manifest and SHA256SUMS.

- [ ] **Step 1:** Write warning coverage and draft-package boundary tests. Run each before implementation; expected missing-key/module failure.
- [ ] **Step 2:** Add localized banner/send warning and synchronize candidate versions. Expected existing warning/transport eligibility unchanged.
- [ ] **Step 3:** Write PT/EN copy, metadata and release checklist; render existing vector identity and explicitly labelled component illustrations.
- [ ] **Step 4:** Implement allowlisted draft packaging, version checks and file digests. Expected manifest remains unpublished with no plugin UUID and policy byte-identical.
- [ ] **Step 5:** Run unittest, warning/send/modal/guided component checks, build/import and actual draft generation. Expected all pass; inspect desktop/mobile/media outputs.
- [ ] **Step 6:** Review candidate diff independently; commit and publish a PR only. Expected no release/Cloud publication and explicit native/physical pending gates.
