from django import forms
from .models import Evaluacion, Docente, PlanMejora, PeriodoAcademico, EvaluacionEstudiante, AutoevaluacionDocente
from django.contrib.auth.models import User
from .models import AsignacionEstudiante


class EvaluacionForm(forms.ModelForm):
    class Meta:
        model = Evaluacion
        fields = ['docente', 'periodo', 'etapa', 'puntaje', 'peso', 'porcentaje_avance', 'porcentaje_silabo', 'observaciones']
        widgets = {
            'docente': forms.Select(attrs={'class': 'form-select'}),
            'periodo': forms.Select(attrs={'class': 'form-select'}),
            'etapa': forms.Select(attrs={'class': 'form-select'}),
            'puntaje': forms.NumberInput(attrs={'class': 'form-control'}),
            'peso': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100, 'step': 1}),
            'porcentaje_avance': forms.NumberInput(attrs={'class': 'form-control'}),
            'porcentaje_silabo': forms.NumberInput(attrs={'class': 'form-control'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class DocenteForm(forms.ModelForm):
    class Meta:
        model = Docente
        fields = ['nombre', 'apellido', 'materia', 'programa', 'unidades_didacticas']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'apellido': forms.TextInput(attrs={'class': 'form-control'}),
            'materia': forms.TextInput(attrs={'class': 'form-control'}),
            'programa': forms.TextInput(attrs={'class': 'form-control'}),
            'unidades_didacticas': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class PlanMejoraForm(forms.ModelForm):
    class Meta:
        model = PlanMejora
        fields = ['evaluacion', 'descripcion', 'fecha_compromiso', 'estado']
        widgets = {
            'evaluacion': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'fecha_compromiso': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
        }

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {k: forms.TextInput(attrs={'class': 'form-control'}) for k in ['first_name', 'last_name', 'email']}

# 📸 FOTO 4: Toma captura del formulario EvaluacionEstudianteForm (4 preguntas)
class EvaluacionEstudianteForm(forms.ModelForm):
    class Meta:
        model = EvaluacionEstudiante
        fields = ['claridad', 'dominio', 'puntualidad', 'metodologia', 'comentario']
        widgets = {
            'claridad': forms.Select(attrs={'class': 'form-select'}),
            'dominio': forms.Select(attrs={'class': 'form-select'}),
            'puntualidad': forms.Select(attrs={'class': 'form-select'}),
            'metodologia': forms.Select(attrs={'class': 'form-select'}),
            'comentario': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

# 📸 FOTO 5: Toma captura del formulario AutoevaluacionDocenteForm
class AutoevaluacionDocenteForm(forms.ModelForm):
    class Meta:
        model = AutoevaluacionDocente
        fields = ['puntaje', 'comentario']
        widgets = {
            'puntaje': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 100}),
            'comentario': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }



class AsignacionMultipleForm(forms.Form):
    estudiante = forms.ModelChoiceField(
        queryset=User.objects.filter(groups__name='Estudiante'),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label="Seleccionar Estudiante"
    )
    docentes = forms.ModelMultipleChoiceField(
        queryset=Docente.objects.all(),
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        label="Seleccionar Docentes"
    )
    periodo = forms.ModelChoiceField(
        queryset=PeriodoAcademico.objects.all(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label="Periodo Académico"
    )

    def save(self):
        estudiante = self.cleaned_data['estudiante']
        docentes = self.cleaned_data['docentes']
        periodo = self.cleaned_data['periodo']
        
        for docente in docentes:
            AsignacionEstudiante.objects.get_or_create(
                estudiante=estudiante,
                docente=docente,
                periodo=periodo,
                defaults={'activo': True}
            )
            