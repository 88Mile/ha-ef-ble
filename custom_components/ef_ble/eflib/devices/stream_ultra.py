from ..props import pb_field
from ..props.transforms import pround
from . import stream_ac, stream_pro

pb = stream_ac.pb


class Device(stream_pro.Device):
    """STREAM Ultra"""

    SN_PREFIX = (b"BK11", b"ES11", b"BK61")

    pv_power_2 = pb_field(pb.pow_get_pv2, pround(2))
    pv_power_4 = pb_field(pb.pow_get_pv4, pround(2))

    # Seen in a BLE capture of a STREAM Ultra X (BK61): SoH 100, design and full
    # energy 3840 on a 3.84 kWh unit, so both are Wh
    state_of_health = pb_field(pb.cms_batt_soh)
    battery_full_energy = pb_field(pb.cms_batt_full_energy)
    battery_design_energy = pb_field(pb.bms_design_cap)
    min_cell_temperature = pb_field(pb.bms_min_cell_temp)
    min_mos_temperature = pb_field(pb.bms_min_mos_temp)
    max_mos_temperature = pb_field(pb.bms_max_mos_temp)
    battery_heating = pb_field(pb.bms_batt_heating)
    wifi_rssi = pb_field(pb.module_wifi_rssi, pround(0))

    # Not a field group: the first input's fields carry no index
    # (`plug_in_info_pv_vol`), so no single pattern names all four
    pv_voltage_1 = pb_field(pb.plug_in_info_pv_vol, pround(1))
    pv_current_1 = pb_field(pb.plug_in_info_pv_amp, pround(2))
    pv_voltage_2 = pb_field(pb.plug_in_info_pv2_vol, pround(1))
    pv_current_2 = pb_field(pb.plug_in_info_pv2_amp, pround(2))
    pv_voltage_3 = pb_field(pb.plug_in_info_pv3_vol, pround(1))
    pv_current_3 = pb_field(pb.plug_in_info_pv3_amp, pround(2))
    pv_voltage_4 = pb_field(pb.plug_in_info_pv4_vol, pround(1))
    pv_current_4 = pb_field(pb.plug_in_info_pv4_amp, pround(2))

    @property
    def device(self):
        model = ""
        match self._sn[:4]:
            case "BK61":
                model = "X"
        return f"STREAM Ultra {model}".strip()
