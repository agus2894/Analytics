from django.contrib import admin

from .models import RegistroDiario


@admin.register(RegistroDiario)
class RegistroDiarioAdmin(admin.ModelAdmin):
    list_display = (
        'fecha',
        'sector',
        'estado_censo',
        'cantidad_pacientes',
        'creado_por',
        'modificado_por',
        'actualizado_en',
    )
    list_filter = ('sector', 'estado_censo')
    search_fields = ('sector__nombre', 'sector__codigo')
    date_hierarchy = 'fecha'
    ordering = ('-fecha', 'sector__nombre')

    # Los campos de auditoría nunca se editan a mano: se completan solos
    # (fechas) o se asignan automáticamente en save_model() (usuarios).
    readonly_fields = ('creado_en', 'actualizado_en', 'creado_por', 'modificado_por')

    fieldsets = (
        ('Identificación', {
            'fields': ('sector', 'fecha'),
        }),
        ('Censo de pacientes', {
            'fields': ('estado_censo', 'cantidad_pacientes', 'censo_fecha_hora'),
        }),
        ('Auditoría', {
            'fields': ('creado_por', 'creado_en', 'modificado_por', 'actualizado_en'),
        }),
    )

    def save_model(self, request, obj, form, change):
        """Asigna automáticamente el usuario que crea/modifica el registro.

        `creado_por` solo se fija la primera vez (al crear); `modificado_por`
        se actualiza en cada guardado, sea alta o edición.
        """
        if not change:
            obj.creado_por = request.user
        obj.modificado_por = request.user
        super().save_model(request, obj, form, change)
