from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone


class EstadoCenso(models.TextChoices):
    """Estado del censo de pacientes para un registro diario.

    Se modela como un único campo de 3 opciones (en vez de varios booleanos
    independientes) para que nunca puedan coexistir estados contradictorios
    (ej. "realizado" y "desconocido" a la vez).
    """

    REALIZADO = 'REALIZADO', 'Realizado'
    NO_REALIZADO = 'NO_REALIZADO', 'No realizado'
    DESCONOCIDO = 'DESCONOCIDO', 'Desconocido'


class RegistroDiario(models.Model):
    """Registro estadístico agregado de un sector para una fecha dada.

    Un único registro por combinación (sector, fecha). El censo de
    pacientes separa explícitamente "no hay dato" (NO_REALIZADO /
    DESCONOCIDO, con cantidad y hora nulas) de "se censó y dio cero"
    (REALIZADO con cantidad = 0), para que un censo pendiente nunca se
    confunda con un censo en cero.
    """

    sector = models.ForeignKey(
        'sectores.Sector',
        on_delete=models.PROTECT,
        related_name='registros_diarios',
        verbose_name='sector',
        help_text='No se puede eliminar un sector que ya tenga registros asociados.',
    )
    fecha = models.DateField(
        'fecha del registro',
        help_text='Día al que corresponden los indicadores (no la fecha de carga). No puede ser una fecha futura.',
    )

    # --- Censo de pacientes ---
    estado_censo = models.CharField(
        'estado del censo',
        max_length=15,
        choices=EstadoCenso.choices,
        default=EstadoCenso.DESCONOCIDO,
    )
    cantidad_pacientes = models.PositiveIntegerField(
        'cantidad de pacientes',
        null=True,
        blank=True,
        help_text='Obligatorio únicamente si el estado del censo es "Realizado".'
        ' PostgreSQL rechaza valores negativos automáticamente.',
    )
    censo_fecha_hora = models.DateTimeField(
        'fecha y hora del censo',
        null=True,
        blank=True,
        help_text='Momento real en que se observó el censo (puede variar día a'
        ' día). Obligatoria únicamente si el estado es "Realizado".',
    )

    # --- Auditoría ---
    creado_en = models.DateTimeField('creado el', auto_now_add=True)
    actualizado_en = models.DateTimeField('última actualización', auto_now=True)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name='registros_diarios_creados',
        verbose_name='creado por',
    )
    modificado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        editable=False,
        related_name='registros_diarios_modificados',
        verbose_name='modificado por',
    )

    class Meta:
        verbose_name = 'registro diario'
        verbose_name_plural = 'registros diarios'
        ordering = ['-fecha', 'sector__nombre']
        constraints = [
            # Un único registro por sector y fecha, garantizado por la base
            # de datos (no solo por validación de formulario).
            models.UniqueConstraint(
                fields=['sector', 'fecha'],
                name='unico_registro_por_sector_y_fecha',
            ),
            # Si el censo fue "Realizado", cantidad y fecha/hora son
            # obligatorias; si no, ambas deben quedar nulas. Así, un censo
            # no realizado o desconocido nunca puede guardarse como cero.
            models.CheckConstraint(
                name='censo_consistencia_estado',
                check=(
                    Q(
                        estado_censo=EstadoCenso.REALIZADO,
                        cantidad_pacientes__isnull=False,
                        censo_fecha_hora__isnull=False,
                    )
                    | Q(
                        estado_censo__in=[EstadoCenso.NO_REALIZADO, EstadoCenso.DESCONOCIDO],
                        cantidad_pacientes__isnull=True,
                        censo_fecha_hora__isnull=True,
                    )
                ),
            ),
        ]

    def __str__(self):
        return f'{self.sector} — {self.fecha}'

    def clean(self):
        """Replica a nivel de formulario las reglas de negocio del censo.

        Se agrega para que el Django Admin muestre un error claro en el
        formulario; la restricción definitiva (a prueba de cualquier vía de
        escritura) es el CheckConstraint de la base de datos.
        """
        errors = {}

        if self.fecha and self.fecha > timezone.localdate():
            errors.setdefault('fecha', []).append(
                'No se pueden cargar registros con una fecha futura.'
            )

        if self.estado_censo == EstadoCenso.REALIZADO:
            if self.cantidad_pacientes is None:
                errors.setdefault('cantidad_pacientes', []).append(
                    'Obligatoria cuando el estado del censo es "Realizado".'
                )
            if self.censo_fecha_hora is None:
                errors.setdefault('censo_fecha_hora', []).append(
                    'Obligatoria cuando el estado del censo es "Realizado".'
                )
        else:
            if self.cantidad_pacientes is not None:
                errors.setdefault('cantidad_pacientes', []).append(
                    'Debe quedar vacía si el censo no fue realizado o es desconocido.'
                )
            if self.censo_fecha_hora is not None:
                errors.setdefault('censo_fecha_hora', []).append(
                    'Debe quedar vacía si el censo no fue realizado o es desconocido.'
                )

        if errors:
            raise ValidationError(errors)
