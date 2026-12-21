"""Computer-Use Set-of-Mark (SoM) episode 0-100 analog quality, efficiency, and screen-hygiene scorer."""

from __future__ import annotations

import os
import re
from typing import Any

from .core import (
    canonical_jcs_bytes,
    jcs_sha256_hex,
    load_trace_scorer_grid,
    load_traces,
)

_RAW_SECRET_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9_-]+"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9_]+"),
    re.compile(r"\bAKIA[0-9A-Z]+"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._\-~+/]+=*"),
)


def score_computer_use_episode(
    entries_or_path: list[dict[str, Any]] | str | os.PathLike[str],
    *,
    usable_floor_0_100: float | None = None,
    source_ref: str = "som://episode",
    grid: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Score a Computer-Use SoM episode on 0..100 confidence, efficiency, and screen hygiene with JCS receipt."""
    cfg = load_trace_scorer_grid(grid)
    full_scale = float(cfg["full_scale_0_100"])
    round_digits = int(cfg["round_digits"])
    default_floor = float(cfg["default_usable_confidence_0_100"])
    floor_val = default_floor if usable_floor_0_100 is None else float(usable_floor_0_100)
    clamped_floor = round(max(0.0, min(full_scale, floor_val)), round_digits)

    if isinstance(entries_or_path, (str, os.PathLike)):
        entries = load_traces(os.fspath(entries_or_path))
    else:
        entries = list(entries_or_path)

    step_confs: list[float] = []
    action_sigs: list[tuple[Any, Any, Any]] = []
    redaction_hits = 0
    untrusted_hits = 0
    raw_secret_hits = 0
    handoff_count = 0

    redaction_tok = str(cfg["cu_redaction_token"])
    untrusted_tok = str(cfg["cu_untrusted_token"])

    for item in entries:
        if not isinstance(item, dict):
            continue
        raw_conf = float(item.get("step_confidence_0_100", full_scale))
        step_confs.append(max(0.0, min(full_scale, raw_conf)))

        action_sigs.append((item.get("verb", ""), item.get("som_mark_id"), item.get("url", "")))
        if item.get("handoff_state") == "human_handoff_required":
            handoff_count += 1

        surface_blob = canonical_jcs_bytes(
            {
                "url": item.get("url", ""),
                "target_label": item.get("target_label", ""),
                "args": item.get("args", {}),
                "observation": item.get("observation", ""),
            }
        ).decode("utf-8")

        if redaction_tok in surface_blob:
            redaction_hits += 1
        if untrusted_tok in surface_blob:
            untrusted_hits += 1
        for rx in _RAW_SECRET_PATTERNS:
            if rx.search(surface_blob):
                raw_secret_hits += 1
                break

    step_count = len(step_confs)
    if step_count > 0:
        mean_step_conf = sum(step_confs) / step_count
        unique_actions = len(set(action_sigs))
        dup_action_rate = 1.0 - (unique_actions / step_count)
        efficiency = full_scale * (1.0 - dup_action_rate)
    else:
        mean_step_conf = 0.0
        dup_action_rate = 0.0
        efficiency = 0.0

    hygiene_penalty = (
        redaction_hits * float(cfg["cu_redaction_hygiene_penalty_0_100"])
        + untrusted_hits * float(cfg["cu_untrusted_hygiene_penalty_0_100"])
        + raw_secret_hits * float(cfg["cu_raw_secret_hygiene_penalty_0_100"])
    )
    hygiene = max(0.0, min(full_scale, full_scale - hygiene_penalty)) if step_count > 0 else 0.0

    blended = (
        float(cfg["cu_step_confidence_weight"]) * mean_step_conf
        + float(cfg["cu_efficiency_weight"]) * efficiency
        + float(cfg["cu_screen_hygiene_weight"]) * hygiene
    )
    if raw_secret_hits > 0:
        # Unredacted credential exposure caps overall episode quality by screen hygiene
        blended = min(blended, hygiene)

    quality_conf = round(max(0.0, min(full_scale, blended)), round_digits)
    is_handoff = handoff_count > 0
    usable_at_floor = (
        step_count > 0
        and (not is_handoff)
        and raw_secret_hits == 0
        and quality_conf >= clamped_floor
    )
    if is_handoff:
        manifold_band = "human_handoff_required"
    elif usable_at_floor:
        manifold_band = "usable_primary"
    else:
        manifold_band = "retained_subfloor_manifold"

    body: dict[str, Any] = {
        "schema": str(cfg["cu_receipt_schema_id"]),
        "source_ref": str(source_ref),
        "step_count": step_count,
        "usable_floor_0_100": clamped_floor,
        "quality_confidence_0_100": quality_conf,
        "mean_step_confidence_0_100": round(mean_step_conf, round_digits),
        "efficiency_score_0_100": round(efficiency, round_digits),
        "screen_hygiene_0_100": round(hygiene, round_digits),
        "duplicate_action_rate_0_100": round(dup_action_rate * full_scale, round_digits),
        "redaction_event_count": redaction_hits,
        "untrusted_injection_marker_count": untrusted_hits,
        "unredacted_secret_leak_count": raw_secret_hits,
        "handoff_step_count": handoff_count,
        "usable_at_floor": usable_at_floor,
        "manifold_band": manifold_band,
    }
    digest = "sha256:" + jcs_sha256_hex(body)
    return {**body, "receipt_sha256": digest}
