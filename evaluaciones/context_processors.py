from .models import PlanMejora

def notificaciones(request):
    if request.user.is_authenticated:
        pendientes = PlanMejora.objects.filter(estado='PENDIENTE').count()
        is_estudiante = request.user.groups.filter(name='Estudiante').exists()
        is_docente = request.user.groups.filter(name='Docente').exists()
        return {
            'planes_pendientes': pendientes,
            'is_estudiante': is_estudiante,
            'is_docente': is_docente,
        }
    return {'planes_pendientes': 0, 'is_estudiante': False, 'is_docente': False}