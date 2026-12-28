"""Diagnostics: what a bug report needs, without the session, any identity or any health value."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from .const import VERSION
from .coordinator import SugarSenseConfigEntry

# A report is often attached to a public issue: these say only whether they are there. A NEW field of
# SugarSenseData is hidden too until it is named in SHOWN.
SHOWN = {"state", "is_mmol", "paused_everything"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: SugarSenseConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for one paired account."""
    coordinator = entry.runtime_data
    data = None
    if coordinator.data is not None:
        raw = asdict(coordinator.data)
        taken = raw.pop("reading_ms")
        data = {
            key: value if key in SHOWN else (None if value is None else "present")
            for key, value in raw.items()
        }
        data["reading_age_minutes"] = (
            round((dt_util.utcnow().timestamp() * 1000 - taken) / 60_000) if taken else None
        )
    return {
        "integration_version": VERSION,
        "last_update_success": coordinator.last_update_success,
        "update_interval_seconds": coordinator.update_interval.total_seconds()
        if coordinator.update_interval
        else None,
        "fresh": coordinator.fresh,
        "snapshot": data,
    }
