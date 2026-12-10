from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from evaluaciones.models import Docente

class Command(BaseCommand):
    help = 'Crea los grupos y usuarios de prueba del sistema (Docentes, Estudiantes, Coordinadores)'

    def handle(self, *args, **kwargs):
        # 1. Creamos los grupos si no existen
        grupos = ['Administrador', 'Coordinador', 'Docente', 'Estudiante']
        for nombre_grupo in grupos:
            group, created = Group.objects.get_or_create(name=nombre_grupo)
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Grupo creado: {nombre_grupo}'))
            else:
                self.stdout.write(self.style.WARNING(f'- El grupo ya existía: {nombre_grupo}'))

        # 2. Lista de usuarios con sus nombres reales y roles
        usuarios_data = [
            # Estudiantes
            {'username': 'Tony_quispe', 'first_name': 'Tony', 'last_name': 'Quispe', 'email': 'juan.quispe@iestp.edu.pe', 'password': 'estudiante123', 'grupo': 'Estudiante'},
            {'username': 'maria_lopez', 'first_name': 'María', 'last_name': 'López', 'email': 'maria.lopez@iestp.edu.pe', 'password': 'estudiante123', 'grupo': 'Estudiante'},
            
            # Docentes (estos también se crean como instancia en el modelo Docente)
            {'username': 'prof_carlos', 'first_name': 'Carlos', 'last_name': 'Torres Meza', 'email': 'carlos.torres@iestp.edu.pe', 'password': 'docente123', 'grupo': 'Docente', 'materia': 'Desarrollo e Implementación de Sistemas Empresariales'},
            {'username': 'prof_elizabeth', 'first_name': 'Elizabeth', 'last_name': 'Quispe Vásquez', 'email': 'elizabeth.quispe@iestp.edu.pe', 'password': 'docente123', 'grupo': 'Docente', 'materia': 'Comportamiento Ético'},
            
            # Coordinador
            {'username': 'coord_diana', 'first_name': 'Diana', 'last_name': 'Susy Ramírez', 'email': 'diana.susy@iestp.edu.pe', 'password': 'coordinador123', 'grupo': 'Coordinador'},
        ]

        # 3. Creamos los usuarios y les asignamos su rol
        for data in usuarios_data:
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                    'email': data['email'],
                }
            )
            
            if created:
                user.set_password(data['password'])
                user.save()
                self.stdout.write(self.style.SUCCESS(f'✓ Usuario creado: {data["first_name"]} {data["last_name"]} ({data["username"]})'))
            else:
                self.stdout.write(self.style.WARNING(f'- El usuario ya existía: {data["username"]}'))

            # Asignar al grupo correspondiente
            grupo = Group.objects.get(name=data['grupo'])
            user.groups.add(grupo)

            # Si es docente, crear su instancia en el modelo Docente (para que aparezca en el formulario de evaluación)
            if data['grupo'] == 'Docente':
                Docente.objects.get_or_create(
                    nombre=data['first_name'],
                    apellido=data['last_name'],
                    defaults={'materia': data.get('materia', 'Sin asignar')}
                )

        self.stdout.write(self.style.SUCCESS('\nProceso completado. Usuarios y roles configurados correctamente.'))