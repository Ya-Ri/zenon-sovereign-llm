"""vdesk Fleet custom integration for Home Assistant.

Creates real device-registry entries for the vdesk.space fleet and exposes
low-bandwidth status/latency sensors via a YAML-configured plugin.
"""
from __future__ import annotations

import asyncio
import logging
import uuid
from datetime import timedelta
from types import MappingProxyType

import aiohttp
import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .const import (
    AREA_NAME,
    ATTR_CONFIGURATION_URL,
    ATTR_HOST,
    ATTR_ID,
    ATTR_KIND,
    ATTR_MANUFACTURER,
    ATTR_MODEL,
    ATTR_NAME,
    ATTR_PATH,
    ATTR_PORT,
    ATTR_SCAN_INTERVAL,
    ATTR_URL,
    ATTR_VERIFY_SSL,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["sensor"]

HOST_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_ID): cv.string,
        vol.Required(ATTR_NAME): cv.string,
        vol.Optional(ATTR_KIND, default="http"): vol.In(["http", "tcp", "static"]),
        vol.Optional(ATTR_HOST): cv.string,
        vol.Optional(ATTR_PORT): vol.All(vol.Coerce(int), vol.Range(min=1, max=65535)),
        vol.Optional(ATTR_URL): cv.string,
        vol.Optional(ATTR_PATH, default="/"): cv.string,
        vol.Optional(ATTR_VERIFY_SSL, default=True): cv.boolean,
        vol.Optional(ATTR_MANUFACTURER, default="vdesk.space"): cv.string,
        vol.Optional(ATTR_MODEL, default="Fleet node"): cv.string,
        vol.Optional(ATTR_CONFIGURATION_URL): cv.string,
    }
)

CONFIG_SCHEMA = vol.Schema(
    {
        vol.Optional(DOMAIN): vol.Schema(
            {
                vol.Required("hosts"): [HOST_SCHEMA],
                vol.Optional(ATTR_SCAN_INTERVAL, default=5): vol.All(
                    vol.Coerce(int), vol.Range(min=1, max=1440)
                ),
            }
        )
    },
    extra=vol.ALLOW_EXTRA,
)


class FleetCoordinator(DataUpdateCoordinator):
    """Poll fleet nodes with tiny HTTP/TCP checks."""

    def __init__(self, hass: HomeAssistant, hosts: list[dict], minutes: int) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name="vdesk fleet",
            update_interval=timedelta(minutes=minutes),
        )
        self.hosts = hosts

    async def _async_update_data(self) -> dict:
        results = await asyncio.gather(
            *(self._check_node(host) for host in self.hosts), return_exceptions=True
        )
        return {
            host[ATTR_ID]: result if not isinstance(result, Exception) else {
                "status": "offline",
                "latency_ms": None,
                "detail": type(result).__name__,
            }
            for host, result in zip(self.hosts, results)
        }

    async def _check_node(self, host: dict) -> dict:
        kind = host.get(ATTR_KIND, "http")
        node_id = host[ATTR_ID]
        if kind == "static":
            return {"status": "tracked", "latency_ms": None, "detail": "operator-tracked"}

        loop = asyncio.get_running_loop()
        start = loop.time()
        try:
            if kind == "http":
                url = host.get(ATTR_URL)
                if not url:
                    scheme = "https" if host.get(ATTR_PORT) == 443 else "http"
                    hostpart = host.get(ATTR_HOST, "")
                    port = host.get(ATTR_PORT)
                    if port:
                        hostpart = f"{hostpart}:{port}"
                    url = f"{scheme}://{hostpart}{host.get(ATTR_PATH, '/')}"
                session = async_get_clientsession(
                    self.hass, verify_ssl=host.get(ATTR_VERIFY_SSL, True)
                )
                timeout = aiohttp.ClientTimeout(total=4)
                async with session.get(url, timeout=timeout) as resp:
                    code = resp.status
                ok = 200 <= code < 400
                return {
                    "status": "online" if ok else "degraded",
                    "latency_ms": round((loop.time() - start) * 1000, 1),
                    "detail": f"HTTP {code}",
                }

            target_host = host.get(ATTR_HOST)
            target_port = host.get(ATTR_PORT)
            if not target_host or not target_port:
                return {"status": "degraded", "latency_ms": None, "detail": "missing host/port"}
            _, writer = await asyncio.wait_for(
                asyncio.open_connection(target_host, target_port), timeout=4
            )
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass
            return {
                "status": "online",
                "latency_ms": round((loop.time() - start) * 1000, 1),
                "detail": f"TCP {target_port}",
            }
        except Exception as exc:
            return {
                "status": "offline",
                "latency_ms": round((loop.time() - start) * 1000, 1),
                "detail": f"{type(exc).__name__}: {node_id}",
            }


async def _async_import_entry(hass: HomeAssistant, conf: dict) -> None:
    """Create the config entry off the bootstrap path to avoid a setup deadlock."""
    existing = next(
        (entry for entry in hass.config_entries.async_entries(DOMAIN)
         if entry.unique_id == DOMAIN),
        None,
    )
    if existing is not None:
        # Keep the imported entry in sync with YAML across restarts without
        # deleting and recreating devices.
        if dict(existing.data) != conf:
            hass.config_entries.async_update_entry(existing, data=conf)
        return

    now = dt_util.utcnow()
    entry = ConfigEntry(
        version=1,
        minor_version=1,
        domain=DOMAIN,
        title="vdesk Fleet",
        data=conf,
        source="import",
        unique_id=DOMAIN,
        entry_id=str(uuid.uuid4()),
        created_at=now,
        modified_at=now,
        options={},
        discovery_keys=MappingProxyType({}),
        subentries_data=(),
    )
    await hass.config_entries.async_add(entry)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Read YAML and schedule import into a real config entry."""
    conf = config.get(DOMAIN)
    if not conf:
        return True
    hass.data.setdefault(DOMAIN, {})["config"] = conf
    hass.async_create_task(_async_import_entry(hass, conf))
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up the coordinator, devices, and sensors from a config entry."""
    conf = entry.data or hass.data.get(DOMAIN, {}).get("config", {})
    hosts = conf.get("hosts", [])
    coordinator = FleetCoordinator(hass, hosts, conf.get(ATTR_SCAN_INTERVAL, 5))
    await coordinator.async_refresh()
    hass.data.setdefault(DOMAIN, {})["coordinator"] = coordinator

    area = ar.async_get(hass).async_get_or_create(name=AREA_NAME)

    dev_reg = dr.async_get(hass)
    for host in hosts:
        device = dev_reg.async_get_or_create(
            config_entry_id=entry.entry_id,
            identifiers={(DOMAIN, host[ATTR_ID])},
            name=host[ATTR_NAME],
            manufacturer=host.get(ATTR_MANUFACTURER),
            model=host.get(ATTR_MODEL),
            configuration_url=host.get(ATTR_CONFIGURATION_URL),
        )
        dev_reg.async_update_device(device.id, area_id=area.id)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    _LOGGER.info("vdesk fleet loaded: %s nodes in area %s", len(hosts), AREA_NAME)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload the config entry and its sensor platform."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
