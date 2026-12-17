from django.db import models


class Sector(models.Model):
    """Catálogo de sectores hospitalarios (p. ej. UTI/UCO, UTIM).

    Es la base de la que dependerán los registros diarios, indicadores y
    pases en etapas posteriores. No incluye todavía ninguna relación con
    esos módulos.
    """

    nombre = models.CharField(
        'nombre',
        max_length=100,
        blank=False,
        help_text='Nombre visible del sector (ej.: "UTI / UCO").',
    )
    codigo = models.CharField(
        'código',
        max_length=30,
        unique=True,
        blank=False,
        help_text='Código corto y único del sector (ej.: "UTI_UCO").',
    )
    activo = models.BooleanField(
        'activo',
        default=True,
        help_text='Un sector inactivo conserva su historial, pero deja de'
        ' estar disponible para nuevas cargas.',
    )
    fecha_creacion = models.DateTimeField('fecha de creación', auto_now_add=True)
    fecha_actualizacion = models.DateTimeField('última actualización', auto_now=True)

    class Meta:
        verbose_name = 'sector'
        verbose_name_plural = 'sectores'
        ordering = ['nombre']

    def __str__(self):
        return f'{self.nombre} ({self.codigo})'
