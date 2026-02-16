import os
import base64
from datetime import datetime

from django.db import models
from django.conf import settings
from django.contrib.auth.models import User
from masterdata.models import Lokasi, Lantai, Group


class Device(models.Model):

    # =========================
    # STATUS & TYPE
    # =========================
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Proses', 'Proses'),
        ('Selesai', 'Selesai'),
        ('Telah Diambil', 'Telah Diambil'),
    ]

    TYPE_CHOICES = [
        ('CPU', 'CPU'),
        ('Laptop', 'Laptop'),
        ('Tablet', 'Tablet'),
    ]

    # =========================
    # DATA PENGGUNA
    # =========================
    nama_pengguna = models.CharField(max_length=150)
    email = models.EmailField()
    nip = models.CharField(max_length=50)

    # =========================
    # DATA DEVICE
    # =========================
    nama_device = models.CharField(max_length=150)
    merek_device = models.CharField(max_length=100)
    type_device = models.CharField(max_length=20, choices=TYPE_CHOICES)
    serial_number = models.CharField(max_length=100)
    mac_address = models.CharField(max_length=100)
    hostname = models.CharField(max_length=100)

    # =========================
    # MASTER DATA
    # =========================
    lokasi = models.ForeignKey(Lokasi, on_delete=models.CASCADE)
    lantai = models.ForeignKey(Lantai, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)

    # =========================
    # STATUS
    # =========================
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    keterangan_status = models.CharField(max_length=200, default='Menunggu Antrian')

    # =========================
    # DATA MASUK (PENGANTAR)
    # =========================
    nama_pengantar = models.CharField(max_length=150)
    no_hp_pengantar = models.CharField(max_length=20)
    foto_id_pengantar = models.ImageField(upload_to='temp/', null=True, blank=True)
    ttd_pengantar = models.TextField(blank=True)

    # =========================
    # DATA KELUAR (PENGAMBIL)
    # =========================
    nama_pengambil = models.CharField(max_length=150, blank=True)
    nama_penyerah = models.CharField(max_length=150, blank=True)
    foto_id_pengambil = models.ImageField(upload_to='temp/', null=True, blank=True)
    ttd_pengambil = models.TextField(blank=True)

    # =========================
    # AUDIT
    # =========================
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ============================================================
    # CUSTOM SAVE METHOD (AUTO FOLDER + AUTO RENAME FILE)
    # ============================================================
    def save(self, *args, **kwargs):

        is_new = self.pk is None
        super().save(*args, **kwargs)  # simpan dulu agar punya ID

        tanggal = datetime.now().strftime("%Y%m%d")
        nama_user_clean = self.nama_pengguna.replace(" ", "_")
        folder_utama = f"{self.id}_{tanggal}_{nama_user_clean}"

        # Tentukan folder Masuk / Keluar
        if self.status == "Telah Diambil":
            folder_status = "Keluar"
        else:
            folder_status = "Masuk"

        full_folder_path = os.path.join(
            settings.MEDIA_ROOT,
            folder_utama,
            folder_status
        )

        os.makedirs(full_folder_path, exist_ok=True)

        update_fields = []

        # =========================
        # SIMPAN FOTO ID
        # =========================
        if self.foto_id_user and hasattr(self.foto_id_user, "file"):

            ext = self.foto_id_user.name.split('.')[-1]

            if self.status == "Telah Diambil":
                nama_clean = self.nama_pengambil.replace(" ", "_")
                new_filename = f"id_card_pengambil_{nama_clean}.{ext}"
            else:
                new_filename = f"id_card_{nama_user_clean}.{ext}"

            new_path = os.path.join(full_folder_path, new_filename)

            with open(new_path, "wb") as f:
                for chunk in self.foto_id_user.chunks():
                    f.write(chunk)

            self.foto_id_user = f"{folder_utama}/{folder_status}/{new_filename}"
            update_fields.append("foto_id_user")

        # =========================
        # SIMPAN TANDA TANGAN
        # =========================
        if self.ttd_pengantar and "base64," in self.ttd_pengantar:

            format, imgstr = self.ttd_pengantar.split(';base64,')
            ext = format.split('/')[-1]

            if self.status == "Telah Diambil":
                nama_clean = self.nama_pengambil.replace(" ", "_")
                nama_ttd = f"ttd_Pengambil_{nama_clean}.{ext}"
            else:
                nama_clean = self.nama_pengantar.replace(" ", "_")
                nama_ttd = f"ttd_Pengantar_{nama_clean}.{ext}"

            ttd_path = os.path.join(full_folder_path, nama_ttd)

            with open(ttd_path, "wb") as f:
                f.write(base64.b64decode(imgstr))

            self.ttd_pengantar = f"{folder_utama}/{folder_status}/{nama_ttd}"
            update_fields.append("ttd_pengantar")

        if update_fields:
            super().save(update_fields=update_fields)

    def __str__(self):
        return f"{self.nama_pengguna} - {self.nama_device}"
