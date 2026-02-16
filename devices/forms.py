from django import forms
from .models import Device

class DeviceMasukForm(forms.ModelForm):
    class Meta:
        model = Device
        fields = [
            'nama_pengguna',
            'email',
            'nip',
            'nama_device',
            'merek_device',
            'type_device',
            'serial_number',
            'mac_address',
            'hostname',
            'lokasi',
            'lantai',
            'group',
            'nama_pengantar',
            'no_hp_pengantar',
            'foto_id_pengantar',   # ✅ pastikan ini benar
        ]
