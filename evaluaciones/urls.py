from django.urls import path
from .views import *
from .views import ( AsignarDocentesView)

urlpatterns = [
    path('', EvaluacionListView.as_view(), name='evaluacion_list'),
    path('nueva/', EvaluacionCreateView.as_view(), name='evaluacion_create'),
    path('<int:pk>/editar/', EvaluacionUpdateView.as_view(), name='evaluacion_update'),
    path('<int:pk>/eliminar/', EvaluacionDeleteView.as_view(), name='evaluacion_delete'),
    path('docentes/nuevo/', DocenteCreateView.as_view(), name='docente_create'),
    path('reporte/pdf/', ReporteEvaluacionesPDF.as_view(), name='reporte_pdf'),
    path('reporte/pdf/<int:pk>/', ReporteIndividualPDF.as_view(), name='reporte_pdf_individual'),
    path('reporte/excel/', ReporteEvaluacionesExcel.as_view(), name='reporte_excel'),
    path('reporte/excel/<int:pk>/', ReporteIndividualExcel.as_view(), name='reporte_excel_individual'),
    path('plan/nuevo/', PlanMejoraCreateView.as_view(), name='plan_create'),
    path('planes/', PlanMejoraListView.as_view(), name='plan_list'),
    path('perfil/', PerfilUpdateView.as_view(), name='perfil'),
    path('perfil/password/', CambiarPasswordView.as_view(), name='password_change'),
    path('estudiante/', ListaDocentesEstudianteView.as_view(), name='lista_docentes_estudiante'),
    path('estudiante/evaluar/<int:pk>/', EvaluacionEstudianteCreateView.as_view(), name='evaluacion_estudiante'),
    path('docente/dashboard/', DashboardDocenteView.as_view(), name='dashboard_docente'),
    path('docente/autoevaluacion/', AutoevaluacionDocenteCreateView.as_view(), name='autoevaluacion_docente'),
     path('asignar-docentes/', AsignarDocentesView.as_view(), name='asignar_docentes'),
]