"""Battery type select of the C4 Air charge settings (fork only).

Kept out of select.py so that upstream changes there merge cleanly.
"""

from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .charge_settings import BATTERY_TYPE_OPTIONS, option_from_slot
from .const import CONF_ALLOW_BATTERY_TYPE, DeviceType, supports_charge_settings
from .helpers import slot_device_info


def battery_type_selects(coordinator, entry) -> list[SelectEntity]:
    """Return one select per slot if the option is on and the model fits."""
    if (
        coordinator.device_type != DeviceType.CHARGER
        or not supports_charge_settings(coordinator.model)
        or not entry.options.get(CONF_ALLOW_BATTERY_TYPE, False)
    ):
        return []
    return [
        ISDTSlotBatteryTypeSelect(coordinator, ch)
        for ch in range(coordinator.channel_count)
    ]


class ISDTSlotBatteryTypeSelect(CoordinatorEntity, SelectEntity):
    """Battery type setting of one charger slot (auto or a fixed chemistry).

    Picking a chemistry keeps the slot's charge current (else the last one
    set in HA, else a safe default) and capacity limit if it fits, and uses
    the chemistry's default cut-off. "Auto" hands the slot back to
    automatic detection.
    """

    _attr_has_entity_name = True
    _attr_translation_key = "battery_type_setting"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:battery-sync"
    _attr_options = BATTERY_TYPE_OPTIONS

    def __init__(self, coordinator, channel: int):
        super().__init__(coordinator)
        self._channel = channel
        address = coordinator.address
        self._attr_unique_id = f"{address}_ch{channel}_battery_type_setting"
        self._attr_device_info = slot_device_info(address, channel + 1, coordinator.model)

    def _slot(self) -> dict | None:
        return self.coordinator.slot_view(self._channel)

    @property
    def available(self) -> bool:
        return self.coordinator.entities_available and option_from_slot(self._slot()) is not None

    @property
    def current_option(self) -> str | None:
        return option_from_slot(self._slot())

    @property
    def extra_state_attributes(self) -> dict | None:
        slot = self._slot()
        if not slot or "battery_type" not in slot:
            return None
        # What the charger reports, for slots shown as auto after it
        # detected a chemistry.
        return {"reported_battery_type": slot.get("battery_type_str")}

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.async_apply_charge_settings(self._channel, option=option)
