from django.test import TestCase

# Create your tests here.

from decimal import Decimal
from .models import Evaluacion, Docente
from .forms import EvaluacionForm


class PonderadoTests(TestCase):
    def setUp(self):
        self.docente = Docente.objects.create(nombre='Prueba', apellido='Docente', materia='Contabilidad')

    def test_peso_independiente_del_avance(self):
        ev = Evaluacion.objects.create(docente=self.docente, puntaje=95, peso=40, porcentaje_avance=50)
        self.assertEqual(ev.puntaje_ponderado, Decimal('38'))
        ev.porcentaje_avance = 100
        self.assertEqual(ev.puntaje_ponderado, Decimal('38'))

    def test_validacion_peso(self):
        data = {'docente': self.docente.pk, 'etapa': 'EN_PROCESO', 'puntaje': 75, 'peso': 101, 'porcentaje_avance': 50, 'porcentaje_silabo': 100}
        self.assertIn('peso', EvaluacionForm(data=data).errors)
        data['peso'] = 35
        self.assertTrue(EvaluacionForm(data=data).is_valid())

    def test_default_y_peso_cero(self):
        ev = Evaluacion(docente=self.docente, puntaje=80)
        self.assertEqual(ev.puntaje_ponderado, Decimal('80'))
        ev.peso = 0
        self.assertEqual(ev.puntaje_ponderado, Decimal('0'))
