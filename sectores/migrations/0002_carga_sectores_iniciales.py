# Generated manually: carga idempotente de los sectores iniciales.
from django.db import migrations


SECTORES_INICIALES = [
    {'codigo': 'UTI_UCO', 'nombre': 'UTI / UCO'},
    {'codigo': 'UTIM', 'nombre': 'UTIM'},
]


def crear_sectores_iniciales(apps, schema_editor):
    """Crea los sectores iniciales si no existen todavía.

    Usa get_or_create por `codigo` para no duplicar sectores ya cargados ni
    sobrescribir modificaciones que el administrador haya realizado luego
    (por ejemplo, si cambió el `nombre` o desactivó el sector).
    """
    Sector = apps.get_model('sectores', 'Sector')
    for datos in SECTORES_INICIALES:
        Sector.objects.get_or_create(
            codigo=datos['codigo'],
            defaults={'nombre': datos['nombre']},
        )


class Migration(migrations.Migration):

    dependencies = [
        ('sectores', '0001_initial'),
    ]

    operations = [
        # Reversión intencionalmente sin efecto (RunPython.noop): revertir
        # esta migración no debe borrar sectores que ya podrían tener
        # registros o modificaciones asociadas.
        migrations.RunPython(crear_sectores_iniciales, reverse_code=migrations.RunPython.noop),
    ]
