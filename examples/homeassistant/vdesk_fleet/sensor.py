"""Status and latency sensors for the vdesk fleet plugin."""
from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTR_ID, ATTR_NAME, DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add fleet sensors from a config entry."""
    coordinator = hass.data.get(DOMAIN, {}).get("coordinator")
    if coordinator is None:
        return
    entities: list[SensorEntity] = []
    for host in coordinator.hosts:
        entities.append(FleetStatusSensor(coordinator, host))
        entities.append(FleetLatencySensor(coordinator, host))
    async_add_entities(entities, True)


class FleetBaseSensor(CoordinatorEntity, SensorEntity):
    """Base class binding a sensor to its fleet device."""

    _attr_has_entity_name = True

    def __init__(self, coordinator, host: dict, suffix: str, name: str) -> None:
        super().__init__(coordinator)
        self._node_id = host[ATTR_ID]
        self._attr_unique_id = f"{DOMAIN}_{self._node_id}_{suffix}"
        self._attr_name = name
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, self._node_id)},
            name=host[ATTR_NAME],
        )

    @property
    def _data(self) -> dict:
        return (self.coordinator.data or {}).get(self._node_id, {})


class FleetStatusSensor(FleetBaseSensor):
    """Reachability status of a fleet node."""

    def __init__(self, coordinator, host: dict) -> None:
        super().__init__(coordinator, host, "status", "Status")
        self._attr_icon = "mdi:server-network"

    @property
    def native_value(self) -> str | None:
        return self._data.get("status")

    @property
    def icon(self) -> str:
        status = self._data.get("status")
        return {
            "online": "mdi:check-network",
            "degraded": "mdi:alert-network",
            "offline": "mdi:close-network",
            "tracked": "mdi:eye",
        }.get(status, "mdi:help-network")

    @property
    def extra_state_attributes(self) -> dict:
        return {"detail": self._data.get("detail", "")}


class FleetLatencySensor(FleetBaseSensor):
    """Probe latency in milliseconds."""

    _attr_device_class = SensorDeviceClass.DURATION
    _attr_native_unit_of_measurement = UnitOfTime.MILLISECONDS
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:speedometer"

    def __init__(self, coordinator, host: dict) -> None:
        super().__init__(coordinator, host, "latency", "Probe latency")

    @property
    def native_value(self) -> float | None:
        return self._data.get("latency_ms")
