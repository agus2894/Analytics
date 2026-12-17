from django.contrib import admin

from .models import Sector


@admin.register(Sector)
class SectorAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'codigo', 'activo', 'fecha_creacion', 'fecha_actualizacion')
    list_filter = ('activo',)
    search_fields = ('nombre', 'codigo')
    ordering = ('nombre',)
    readonly_fields = ('fecha_creacion', 'fecha_actualizacion')
    fields = ('nombre', 'codigo', 'activo', 'fecha_creacion', 'fecha_actualizacion')
