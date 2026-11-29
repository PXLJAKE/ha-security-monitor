"""Connection monitoring can be switched off, e.g. on a Raspberry Pi."""

from unittest.mock import patch

from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component

DOMAIN = "security_monitor"


async def test_switch_off_connection_monitoring(hass: HomeAssistant, hass_ws_client, hass_admin_user):
    assert await async_setup_component(hass, "http", {})
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    await hass.config_entries.flow.async_configure(result["flow_id"], {})
    await hass.async_block_till_done()
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    assert entry.runtime_data.tracer._active

    # Options form shows the current value (on by default)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] == "form" and result["step_id"] == "init"
    schema = result["data_schema"].schema
    assert next(k for k in schema if k == "monitor_connections").default() is True

    # Switching it off reloads the entry without the scan and the tracer
    with patch("custom_components.security_monitor.coordinator._scan") as scan:
        result = await hass.config_entries.options.async_configure(
            result["flow_id"], {"monitor_connections": False}
        )
        assert result["type"] == "create_entry"
        await hass.async_block_till_done()
        entry = hass.config_entries.async_entries(DOMAIN)[0]
        await entry.runtime_data.network.async_refresh()
        scan.assert_not_called()

    assert entry.options == {"monitor_connections": False}
    assert not entry.runtime_data.tracer._active
    assert hass.states.get("sensor.security_monitor_outbound_connections").state == STATE_UNAVAILABLE
    # Login sensors keep working
    assert hass.states.get("sensor.security_monitor_failed_logins_24h").state == "0"

    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": f"{DOMAIN}/overview"})
    msg = await client.receive_json()
    assert msg["success"]
    assert msg["result"]["network"]["disabled"] is True
    assert msg["result"]["network"]["connections"] == []
