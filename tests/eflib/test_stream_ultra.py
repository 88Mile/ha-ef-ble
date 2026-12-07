import pytest
from pytest_mock import MockerFixture

from custom_components.ef_ble.eflib.devices import stream_ac, stream_ultra
from custom_components.ef_ble.eflib.packet import Packet
from custom_components.ef_ble.eflib.pb import bk_series_pb2


@pytest.fixture
def device(mocker: MockerFixture):
    ble_dev = mocker.Mock()
    ble_dev.address = "AA:BB:CC:DD:EE:FF"
    adv_data = mocker.MagicMock()
    device = stream_ultra.Device(ble_dev, adv_data, "BK61XXXXXXXXX001")
    device._conn = mocker.AsyncMock()
    return device


def _display_property_packet(**fields) -> Packet:
    payload = bk_series_pb2.DisplayPropertyUpload(**fields).SerializeToString()
    return Packet(0x02, 0x21, 0xFE, 0x15, payload, 0x01, 0x01, 0x03)


async def test_reports_battery_health_and_temperatures(device):
    """Values follow the shape of an Ultra X capture: SoH and energy in Wh"""
    packet = _display_property_packet(
        cms_batt_soh=100.0,
        cms_batt_full_energy=3840,
        bms_design_cap=3840,
        bms_min_cell_temp=17,
        bms_max_cell_temp=20,
        bms_min_mos_temp=31,
        bms_max_mos_temp=32,
        bms_batt_heating=True,
        module_wifi_rssi=-61.4,
    )

    assert await device.data_parse(packet)

    assert device.state_of_health == 100.0
    assert device.battery_full_energy == 3840
    assert device.battery_design_energy == 3840
    assert device.min_cell_temperature == 17
    assert device.cell_temperature == 20
    assert device.min_mos_temperature == 31
    assert device.max_mos_temperature == 32
    assert device.battery_heating is True
    assert device.wifi_rssi == -61


async def test_reports_voltage_and_current_of_all_four_pv_inputs(device):
    packet = _display_property_packet(
        plug_in_info_pv_vol=41.23,
        plug_in_info_pv_amp=2.346,
        plug_in_info_pv2_vol=40.0,
        plug_in_info_pv2_amp=1.0,
        plug_in_info_pv3_vol=39.5,
        plug_in_info_pv3_amp=0.5,
        plug_in_info_pv4_vol=38.06,
        plug_in_info_pv4_amp=0.25,
    )

    assert await device.data_parse(packet)

    assert device.pv_voltage_1 == 41.2
    assert device.pv_current_1 == 2.35
    assert device.pv_voltage_2 == 40.0
    assert device.pv_current_2 == 1.0
    assert device.pv_voltage_3 == 39.5
    assert device.pv_current_3 == 0.5
    assert device.pv_voltage_4 == 38.1
    assert device.pv_current_4 == 0.25


def test_stream_ac_does_not_gain_the_ultra_fields():
    """Only the Ultra has been captured, so the shared base must stay unchanged"""
    for name in ("state_of_health", "battery_full_energy", "pv_voltage_1"):
        assert not hasattr(stream_ac.Device, name)
