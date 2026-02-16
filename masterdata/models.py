from django.db import models
from smart_selects.db_fields import ChainedForeignKey


class Lokasi(models.Model):
    nama_lokasi = models.CharField(max_length=100)

    def __str__(self):
        return self.nama_lokasi


class Lantai(models.Model):
    lokasi = models.ForeignKey(Lokasi, on_delete=models.CASCADE)

    nomor_urut = models.IntegerField()
    nama_lantai = models.CharField(max_length=50)

    class Meta:
        ordering = ['nomor_urut']

    def __str__(self):
        return f"{self.lokasi.nama_lokasi} - {self.nama_lantai}"



class Group(models.Model):
    lokasi = models.ForeignKey(Lokasi, on_delete=models.CASCADE)

    lantai = ChainedForeignKey(
        Lantai,
        chained_field="lokasi",
        chained_model_field="lokasi",
        show_all=False,
        auto_choose=True,
        sort=True,
        on_delete=models.CASCADE
    )

    nama_group = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.nama_group} ({self.lantai.nama_lantai})"
