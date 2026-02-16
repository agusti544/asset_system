from django.core.management.base import BaseCommand
from masterdata.models import Lokasi, Lantai, Group


class Command(BaseCommand):
    help = 'Seed master data (Lokasi, Lantai, Group)'

    def handle(self, *args, **kwargs):

        # Buat Lokasi
        wm1, _ = Lokasi.objects.get_or_create(nama_lokasi="Wisma Mandiri 1")
        wm2, _ = Lokasi.objects.get_or_create(nama_lokasi="Wisma Mandiri 2")

        # =========================
        # Lantai WM1 (1–11)
        # =========================
        for i in range(1, 12):
            Lantai.objects.get_or_create(
                lokasi=wm1,
                nama_lantai=str(i),
                defaults={'nomor_urut': i}
            )

        # =========================
        # Lantai WM2 (B1 + 1–26)
        # =========================
        Lantai.objects.get_or_create(
            lokasi=wm2,
            nama_lantai="B1",
            defaults={'nomor_urut': 0}
        )

        for i in range(1, 27):
            Lantai.objects.get_or_create(
                lokasi=wm2,
                nama_lantai=str(i),
                defaults={'nomor_urut': i}
            )

        # =========================
        # Group khusus WM2 Lt 1
        # =========================
        lantai_wm2_lt1 = Lantai.objects.get(
            lokasi=wm2,
            nama_lantai="1"
        )

        Group.objects.get_or_create(
            lokasi=wm2,
            lantai=lantai_wm2_lt1,
            nama_group="Treasury"
        )

        Group.objects.get_or_create(
            lokasi=wm2,
            lantai=lantai_wm2_lt1,
            nama_group="B1 Security"
        )

        self.stdout.write(self.style.SUCCESS('Master data berhasil dibuat!'))
