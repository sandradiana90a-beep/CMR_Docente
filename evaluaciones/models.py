from decimal import Decimal
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.contrib.auth.models import User

class PeriodoAcademico(models.Model):
    nombre = models.CharField(max_length=50, help_text="Ej. 2026-I")
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    def __str__(self):
        return self.nombre

class Docente(models.Model):
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    materia = models.CharField(max_length=100)
    programa = models.CharField(max_length=200, blank=True, null=True, help_text="Ej. Desarrollo de Sistemas de Información")
    unidades_didacticas = models.IntegerField(default=0, help_text="Cantidad de unidades didácticas")
    def __str__(self):
      return f"{self.nombre} {self.apellido} - {self.materia}"

class Evaluacion(models.Model):
    ETAPAS = [('EN_PROCESO', 'En Proceso'), ('CULMINADA', 'Culminada'), ('OBSERVADA', 'Observada')]
    docente = models.ForeignKey(Docente, on_delete=models.CASCADE)
    periodo = models.ForeignKey(PeriodoAcademico, on_delete=models.SET_NULL, null=True, blank=True)
    etapa = models.CharField(max_length=20, choices=ETAPAS, default='EN_PROCESO')
    puntaje = models.DecimalField(max_digits=5, decimal_places=2, help_text="Puntaje de 0 a 100")
    peso = models.IntegerField(default=100, validators=[MinValueValidator(0), MaxValueValidator(100)], verbose_name="Peso (%)", help_text="Importancia de esta evaluación, de 0 a 100%")
    porcentaje_avance = models.IntegerField(default=0, help_text="Porcentaje de cumplimiento")
    #  (Sílabo y Observaciones)
    porcentaje_silabo = models.IntegerField(default=100, help_text="% de cumplimiento del sílabo (RF-DD07)")
    observaciones = models.TextField(blank=True, null=True, help_text="Retroalimentación para el docente")
    fecha_evaluacion = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"Evaluación de {self.docente.nombre} - {self.etapa}"
    
    @property
    def puntaje_ponderado(self):
        return (Decimal(str(self.puntaje)) * Decimal(self.peso)) / Decimal(100)

class PlanMejora(models.Model):
    ESTADOS = [('PENDIENTE', 'Pendiente'), ('EN_PROCESO', 'En Proceso'), ('COMPLETADO', 'Completado')]
    evaluacion = models.ForeignKey(Evaluacion, on_delete=models.CASCADE, related_name='planes')
    descripcion = models.TextField(help_text="Actividades y compromisos de mejora")
    fecha_compromiso = models.DateField(help_text="Fecha límite para cumplir el plan")
    estado = models.CharField(max_length=20, choices=ESTADOS, default='PENDIENTE')
    def __str__(self):
        return f"Plan de {self.evaluacion.docente.nombre} - {self.estado}"

# 📸 FOTO 2: Toma captura del modelo EvaluacionEstudiante completo (Cuestionario)
class EvaluacionEstudiante(models.Model):
    PUNTUACIONES = [(1,'1 - Muy Malo'),(2,'2 - Malo'),(3,'3 - Regular'),(4,'4 - Bueno'),(5,'5 - Excelente')]
    estudiante = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    docente = models.ForeignKey(Docente, on_delete=models.CASCADE)
    claridad = models.IntegerField(choices=PUNTUACIONES, default=5, verbose_name="Claridad al explicar")
    dominio = models.IntegerField(choices=PUNTUACIONES, default=5, verbose_name="Dominio del tema")
    puntualidad = models.IntegerField(choices=PUNTUACIONES, default=5, verbose_name="Puntualidad")
    metodologia = models.IntegerField(choices=PUNTUACIONES, default=5, verbose_name="Metodología de enseñanza")
    comentario = models.TextField(blank=True, null=True, help_text="Comentario opcional")
    fecha = models.DateField(auto_now_add=True)
    def __str__(self):
        return f"Evaluación de {self.docente.nombre} por {self.estudiante.username if self.estudiante else 'Anónimo'}"

# 📸 FOTO 3: Toma captura del modelo AutoevaluacionDocente (RF-DD10)
class AutoevaluacionDocente(models.Model):
    docente = models.ForeignKey(Docente, on_delete=models.CASCADE)
    puntaje = models.IntegerField(help_text="Puntaje de autoevaluación (1-100)")
    comentario = models.TextField(blank=True, null=True, help_text="Reflexión personal del docente")
    fecha = models.DateField(auto_now_add=True)
    def __str__(self):
        return f"Autoevaluación de {self.docente.nombre} - {self.puntaje}"


class AsignacionEstudiante(models.Model):
    estudiante = models.ForeignKey(User, on_delete=models.CASCADE)
    docente = models.ForeignKey(Docente, on_delete=models.CASCADE)
    periodo = models.ForeignKey(PeriodoAcademico, on_delete=models.SET_NULL, null=True, blank=True)
    activo = models.BooleanField(default=True)
    fecha_asignacion = models.DateField(auto_now_add=True)

    class Meta:
        unique_together = ['estudiante', 'docente', 'periodo']
        verbose_name = 'Asignación de Estudiante'
        verbose_name_plural = 'Asignaciones de Estudiantes'

    def __str__(self):
        return f"{self.estudiante.get_full_name()} → {self.docente.nombre} {self.docente.apellido}"