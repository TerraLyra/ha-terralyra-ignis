"""Per-location mobile controls retain their settings independently."""
from datetime import timedelta
import logging
from types import SimpleNamespace

from homeassistant.core import State
from homeassistant.helpers.entity_platform import EntityPlatform
from pytest_homeassistant_custom_component.common import MockConfigEntry, mock_restore_cache

from custom_components.terralyra_ignis.switch import LocationMobileNotificationSwitch


async def test_location_switch_defaults_restores_and_is_independent(hass):
    entry = MockConfigEntry(domain='terralyra_ignis')
    entry.add_to_hass(hass)
    platform = EntityPlatform(hass=hass, logger=logging.getLogger(__name__), domain='switch',
        platform_name='terralyra_ignis', platform=None, scan_interval=timedelta(seconds=30), entity_namespace=None)
    platform.config_entry = entry
    home = LocationMobileNotificationSwitch(entry, SimpleNamespace(id='home', name='Home'))
    cabin = LocationMobileNotificationSwitch(entry, SimpleNamespace(id='cabin', name='Cabin'))
    await platform.async_add_entities([home, cabin])
    assert home.is_on and cabin.is_on
    assert home.extra_state_attributes['location_id'] == 'home'
    assert home.extra_state_attributes['notification_config_entry_id'] == entry.entry_id
    await home.async_turn_off()
    assert not home.is_on and cabin.is_on
    home_id = home.entity_id
    await platform.async_remove_entity(home_id)
    mock_restore_cache(hass, [State(home_id, 'off')])
    restored = LocationMobileNotificationSwitch(entry, SimpleNamespace(id='home', name='Home renamed'))
    await platform.async_add_entities([restored])
    assert restored.unique_id == home.unique_id
    assert not restored.is_on and cabin.is_on
