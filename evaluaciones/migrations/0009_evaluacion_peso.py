from django.db import migrations, models
from django.core.validators import MinValueValidator, MaxValueValidator


class Migration(migrations.Migration):
    dependencies = [('evaluaciones', '0008_docente_programa_docente_unidades_didacticas_and_more')]
    operations = [
        migrations.AddField(
            model_name='evaluacion',
            name='peso',
            field=models.IntegerField(default=100, validators=[MinValueValidator(0), MaxValueValidator(100)], verbose_name='Peso (%)', help_text='Importancia de esta evaluación, de 0 a 100%'),
        ),
    ]
