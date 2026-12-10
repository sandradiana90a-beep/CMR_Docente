from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db.models import Avg
from django.contrib.auth.mixins import LoginRequiredMixin  
from django.views import View
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.contrib import messages
from django.contrib.auth.views import LoginView, PasswordChangeView
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
import openpyxl
from openpyxl.styles import Font
from .models import (Evaluacion, Docente, PlanMejora, PeriodoAcademico, 
                     EvaluacionEstudiante, AutoevaluacionDocente, AsignacionEstudiante)
from django.contrib.auth.models import User 
from .forms import (EvaluacionForm, DocenteForm, PlanMejoraForm, UserUpdateForm, 
                    EvaluacionEstudianteForm, AutoevaluacionDocenteForm, 
                    AsignacionMultipleForm)

# --- VISTA DE LOGIN PERSONALIZADA ---
class CustomLoginView(LoginView):
    template_name = 'evaluaciones/login.html'
    def get_success_url(self):
        user = self.request.user
        if user.groups.filter(name='Estudiante').exists():
            return reverse_lazy('lista_docentes_estudiante')
        elif user.groups.filter(name='Docente').exists():
            return reverse_lazy('dashboard_docente')
        return reverse_lazy('evaluacion_list')

# --- VISTAS DE EVALUACIÓN (ADMIN) ---
class EvaluacionListView(LoginRequiredMixin, ListView):
    model = Evaluacion
    template_name = 'evaluaciones/evaluacion_list.html'
    context_object_name = 'evaluaciones'
    paginate_by = 5 

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.groups.filter(name='Estudiante').exists():
                return redirect('lista_docentes_estudiante')
            elif request.user.groups.filter(name='Docente').exists():
                return redirect('dashboard_docente')
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        query = self.request.GET.get('q', '')
        if query:
            return Evaluacion.objects.filter(docente__nombre__icontains=query) | Evaluacion.objects.filter(docente__apellido__icontains=query) | Evaluacion.objects.filter(docente__materia__icontains=query)
        return Evaluacion.objects.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        qs = self.get_queryset()
        context['total_evaluaciones'] = qs.count()
        context['puntaje_promedio'] = qs.aggregate(prom=Avg('puntaje'))['prom'] or 0
        context['avance_promedio'] = qs.aggregate(prom=Avg('porcentaje_avance'))['prom'] or 0
        peso_total = sum(ev.peso for ev in qs)
        context['promedio_ponderado'] = (sum(ev.puntaje_ponderado for ev in qs) * 100 / peso_total) if peso_total else None
        context['query'] = self.request.GET.get('q', '')
        return context

class EvaluacionCreateView(LoginRequiredMixin, CreateView):
    model = Evaluacion
    form_class = EvaluacionForm
    template_name = 'evaluaciones/evaluacion_form.html'
    success_url = reverse_lazy('evaluacion_list')

class EvaluacionUpdateView(LoginRequiredMixin, UpdateView):
    model = Evaluacion
    form_class = EvaluacionForm
    template_name = 'evaluaciones/evaluacion_form.html'
    success_url = reverse_lazy('evaluacion_list')

class EvaluacionDeleteView(LoginRequiredMixin, DeleteView):
    model = Evaluacion
    template_name = 'evaluaciones/evaluacion_confirm_delete.html'
    success_url = reverse_lazy('evaluacion_list')

class DocenteCreateView(LoginRequiredMixin, CreateView):
    model = Docente
    form_class = DocenteForm
    template_name = 'evaluaciones/docente_form.html'
    success_url = reverse_lazy('evaluacion_list')

# --- VISTAS DE REPORTES PDF/EXCEL ---
class ReporteEvaluacionesPDF(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="reporte_evaluaciones.pdf"'
        p = canvas.Canvas(response, pagesize=letter)
        p.setFont("Helvetica-Bold", 16); p.drawString(180, 750, "CRM de Gestión del Desempeño Docente")
        p.setFont("Helvetica-Bold", 12); p.drawString(240, 730, "Reporte de Evaluaciones")
        p.setFont("Helvetica-Bold", 10)
        p.drawString(35, 690, "Docente"); p.drawString(170, 690, "Materia"); p.drawString(305, 690, "Etapa")
        p.drawString(390, 690, "Puntaje"); p.drawString(445, 690, "Avance"); p.drawString(500, 690, "Peso"); p.drawString(545, 690, "Pond.")
        p.setStrokeColor(colors.grey); p.line(35, 685, 580, 685)
        y = 660; p.setFont("Helvetica", 9)
        for ev in Evaluacion.objects.all():
            p.drawString(35, y, f"{ev.docente.nombre} {ev.docente.apellido}"[:25]); p.drawString(170, y, ev.docente.materia[:24])
            p.drawString(305, y, ev.get_etapa_display()); p.drawString(390, y, str(ev.puntaje)); p.drawString(445, y, f"{ev.porcentaje_avance}%"); p.drawString(500, y, f"{ev.peso}%"); p.drawString(545, y, f"{ev.puntaje_ponderado:.2f}")
            y -= 20
        p.showPage(); p.save()
        return response

class ReporteIndividualPDF(LoginRequiredMixin, View):
    def get(self, request, pk, *args, **kwargs):
        evaluacion = Evaluacion.objects.get(pk=pk)
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="evaluacion_{evaluacion.docente.apellido}.pdf"'
        p = canvas.Canvas(response, pagesize=letter)
        p.setFont("Helvetica-Bold", 16); p.drawString(150, 750, "CRM de Gestión del Desempeño Docente")
        p.setFont("Helvetica-Bold", 14); p.drawString(200, 720, "Ficha de Evaluación Individual")
        p.setFont("Helvetica-Bold", 12); p.drawString(50, 670, "Datos del Docente:")
        p.setFont("Helvetica", 11)
        p.drawString(50, 650, f"Nombre: {evaluacion.docente.nombre} {evaluacion.docente.apellido}"); p.drawString(50, 630, f"Materia: {evaluacion.docente.materia}")
        p.setFont("Helvetica-Bold", 12); p.drawString(50, 590, "Resultados:")
        p.setFont("Helvetica", 11)
        p.drawString(50, 570, f"Etapa: {evaluacion.get_etapa_display()}"); p.drawString(50, 550, f"Puntaje: {evaluacion.puntaje}")
        p.drawString(50, 530, f"Avance: {evaluacion.porcentaje_avance}%"); p.drawString(50, 510, f"Peso: {evaluacion.peso}%"); p.drawString(50, 490, f"Ponderado: {evaluacion.puntaje_ponderado:.2f}")
        p.showPage(); p.save()
        return response

class ReporteEvaluacionesExcel(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="reporte_evaluaciones.xlsx"'
        wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Evaluaciones"
        ws.append(['Docente', 'Materia', 'Etapa', 'Puntaje', 'Avance (%)', 'Peso (%)', 'Ponderado'])
        for cell in ws[1]: cell.font = Font(bold=True)
        for ev in Evaluacion.objects.all():
            ws.append([f"{ev.docente.nombre} {ev.docente.apellido}", ev.docente.materia, ev.get_etapa_display(), ev.puntaje, ev.porcentaje_avance, ev.peso, ev.puntaje_ponderado])
        for col in ws.columns:
            length = max(len(str(c.value)) for c in col); ws.column_dimensions[col[0].column_letter].width = length + 5
        wb.save(response)
        return response

class ReporteIndividualExcel(LoginRequiredMixin, View):
    def get(self, request, pk, *args, **kwargs):
        evaluacion = Evaluacion.objects.get(pk=pk)
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="evaluacion_{evaluacion.docente.apellido}.xlsx"'
        wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Ficha"
        ws.append(['DATOS DEL DOCENTE']); ws.append(['Nombre:', f"{evaluacion.docente.nombre} {evaluacion.docente.apellido}"])
        ws.append(['Materia:', evaluacion.docente.materia]); ws.append(['RESULTADOS'])
        ws.append(['Etapa:', evaluacion.get_etapa_display()]); ws.append(['Puntaje:', evaluacion.puntaje])
        ws.append(['Avance (%):', evaluacion.porcentaje_avance]); ws.append(['Peso (%):', evaluacion.peso]); ws.append(['Ponderado:', evaluacion.puntaje_ponderado])
        for row in ws.iter_rows(min_row=1, max_row=6):
            for cell in row:
                if cell.value and (str(cell.value).isupper() or str(cell.value).endswith(':')): cell.font = Font(bold=True)
        ws.column_dimensions['A'].width = 20; ws.column_dimensions['B'].width = 40
        wb.save(response)
        return response

# --- VISTAS DE PLANES DE MEJORA ---
class PlanMejoraCreateView(LoginRequiredMixin, CreateView):
    model = PlanMejora
    form_class = PlanMejoraForm
    template_name = 'evaluaciones/plan_mejora_form.html'
    success_url = reverse_lazy('evaluacion_list')

class PlanMejoraListView(LoginRequiredMixin, ListView):
    model = PlanMejora
    template_name = 'evaluaciones/plan_mejora_list.html'
    context_object_name = 'planes'
    paginate_by = 5 
    def get_queryset(self):
        qs = super().get_queryset()
        estado = self.request.GET.get('estado')
        return qs.filter(estado=estado) if estado else qs

# --- VISTAS DE PERFIL (MODIFICADA) ---
class PerfilUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = UserUpdateForm
    template_name = 'evaluaciones/perfil.html'
    success_url = reverse_lazy('perfil')

    def get_object(self):
        return self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Verificamos el rol
        context['is_docente'] = user.groups.filter(name='Docente').exists()
        context['is_estudiante'] = user.groups.filter(name='Estudiante').exists()
        
        # Si es docente, traemos su información extra
        if context['is_docente']:
            context['docente_info'] = Docente.objects.filter(nombre=user.first_name).first()
            context['periodo_actual'] = PeriodoAcademico.objects.order_by('-fecha_inicio').first()
            
        return context

class CambiarPasswordView(LoginRequiredMixin, PasswordChangeView):
    template_name = 'evaluaciones/password_change.html'
    success_url = reverse_lazy('perfil')

# --- VISTAS DE ESTUDIANTE ---


class ListaDocentesEstudianteView(LoginRequiredMixin, ListView):
    model = Docente
    template_name = 'evaluaciones/lista_docentes_estudiante.html'
    context_object_name = 'docentes'
    def dispatch(self, request, *args, **kwargs):
        if not request.user.groups.filter(name='Estudiante').exists() and not request.user.is_superuser:
            return redirect('evaluacion_list')
        return super().dispatch(request, *args, **kwargs)
    def get_queryset(self):
        asignaciones = AsignacionEstudiante.objects.filter(estudiante=self.request.user, activo=True).values_list('docente', flat=True)
        return Docente.objects.filter(id__in=asignaciones)
class EvaluacionEstudianteCreateView(LoginRequiredMixin, CreateView):
    model = EvaluacionEstudiante
    form_class = EvaluacionEstudianteForm
    template_name = 'evaluaciones/evaluacion_estudiante_form.html'
    success_url = reverse_lazy('lista_docentes_estudiante')
    def dispatch(self, request, *args, **kwargs):
        if not request.user.groups.filter(name='Estudiante').exists() and not request.user.is_superuser:
            return redirect('evaluacion_list')
        return super().dispatch(request, *args, **kwargs)
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['docente'] = Docente.objects.get(pk=self.kwargs['pk'])
        return context
    def form_valid(self, form):
        form.instance.estudiante = self.request.user
        form.instance.docente = Docente.objects.get(pk=self.kwargs['pk'])
        return super().form_valid(form)

# --- VISTAS DE DOCENTE ---

class DashboardDocenteView(LoginRequiredMixin, ListView):
    model = Evaluacion
    template_name = 'evaluaciones/dashboard_docente.html'
    context_object_name = 'evaluaciones'
    def dispatch(self, request, *args, **kwargs):
        if not request.user.groups.filter(name='Docente').exists() and not request.user.is_superuser:
            return redirect('evaluacion_list')
        return super().dispatch(request, *args, **kwargs)
    def get_queryset(self):
        return Evaluacion.objects.filter(docente__nombre=self.request.user.first_name)
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['autoevaluaciones'] = AutoevaluacionDocente.objects.filter(docente__nombre=self.request.user.first_name)
        return context

class AutoevaluacionDocenteCreateView(LoginRequiredMixin, CreateView):
    model = AutoevaluacionDocente
    form_class = AutoevaluacionDocenteForm
    template_name = 'evaluaciones/autoevaluacion_docente.html'
    success_url = reverse_lazy('dashboard_docente')
    def dispatch(self, request, *args, **kwargs):
        if not request.user.groups.filter(name='Docente').exists() and not request.user.is_superuser:
            return redirect('evaluacion_list')
        return super().dispatch(request, *args, **kwargs)
    def form_valid(self, form):
        form.instance.docente = Docente.objects.filter(nombre=self.request.user.first_name).first()
        return super().form_valid(form)

# --- VISTA DE ASIGNACIÓN MASIVA ---
class AsignarDocentesView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        form = AsignacionMultipleForm()
        return render(request, 'evaluaciones/asignar_docentes.html', {'form': form})

    def post(self, request, *args, **kwargs):
        form = AsignacionMultipleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "¡Docentes asignados exitosamente!")
            return redirect('asignar_docentes')
        return render(request, 'evaluaciones/asignar_docentes.html', {'form': form})