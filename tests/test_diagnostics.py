"""The diagnostics file: useful for a bug report, and safe to attach to a public issue."""

from __future__ import annotations

import json

from homeassistant.core import HomeAssistant

from custom_components.sugarsense.diagnostics import async_get_config_entry_diagnostics

from .conftest import ACCOUNT_REF, SNAPSHOT_URL, TOKEN, envelope, snapshot
from .test_entities import now_ms, setup


async def test_no_name_no_token_no_health_value(hass: HomeAssistant, aioclient_mock, entry) -> None:
    answer = snapshot(now_ms(), value=231, change=-17, tirToday=63, label="Anna", highLimit=187)
    aioclient_mock.post(SNAPSHOT_URL, json=envelope(answer))
    await setup(hass, entry)
    report = await async_get_config_entry_diagnostics(hass, entry)
    shown = report["snapshot"]
    assert shown["state"] == 0
    assert shown["value_mgdl"] == "present"
    assert shown["limits"] == "present"
    assert shown["tir_today"] == "present"
    assert shown["sensor_started_ms"] is None
    assert shown["reading_age_minutes"] == 1
    text = json.dumps(report)
    for secret in ("231", "17.0", "63", "187", "Anna", TOKEN, ACCOUNT_REF):
        assert secret not in text


async def test_before_the_first_answer(hass: HomeAssistant, aioclient_mock, entry) -> None:
    aioclient_mock.post(SNAPSHOT_URL, json=envelope({"state": 3}))
    await setup(hass, entry)
    report = await async_get_config_entry_diagnostics(hass, entry)
    assert report["snapshot"]["value_mgdl"] is None
    assert report["snapshot"]["reading_age_minutes"] is None
