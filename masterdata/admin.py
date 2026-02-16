from django.contrib import admin
from .models import Lokasi, Lantai, Group


class LantaiAdmin(admin.ModelAdmin):
    list_display = ('nama_lantai', 'lokasi')


class GroupAdmin(admin.ModelAdmin):
    list_display = ('nama_group', 'lokasi', 'lantai')

    def formfield_for_foreignkey(self, db_field, request, **kwargs):

        if db_field.name == "lantai":
            if request.GET.get('lokasi'):
                kwargs["queryset"] = Lantai.objects.filter(
                    lokasi_id=request.GET.get('lokasi')
                )

        return super().formfield_for_foreignkey(db_field, request, **kwargs)


admin.site.register(Lokasi)
admin.site.register(Lantai, LantaiAdmin)
admin.site.register(Group, GroupAdmin)
