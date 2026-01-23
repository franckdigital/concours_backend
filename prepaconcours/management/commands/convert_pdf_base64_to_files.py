from django.core.management.base import BaseCommand
from prepaconcours.models import LeconCoursFP
import base64
import os
from django.conf import settings
from django.utils.text import slugify


class Command(BaseCommand):
    help = 'Convertit les PDF base64 en fichiers uploadés'

    def handle(self, *args, **options):
        lecons = LeconCoursFP.objects.filter(pdf_base64__isnull=False).exclude(pdf_base64='')
        
        self.stdout.write(f'Trouvé {lecons.count()} leçons avec PDF base64')
        
        for lecon in lecons:
            try:
                # Extraire les données base64
                base64_data = lecon.pdf_base64
                if 'base64,' in base64_data:
                    base64_data = base64_data.split('base64,')[1]
                
                # Décoder le base64
                pdf_data = base64.b64decode(base64_data)
                
                # Créer le nom de fichier
                safe_slug = slugify(lecon.titre) or f"lecon-{lecon.id}"
                filename = f"{lecon.id}-{safe_slug}.pdf"
                
                # Créer le dossier si nécessaire
                upload_dir = os.path.join(settings.MEDIA_ROOT, 'cours_fp', 'pdf')
                os.makedirs(upload_dir, exist_ok=True)
                
                # Sauvegarder le fichier
                file_path = os.path.join(upload_dir, filename)
                with open(file_path, 'wb') as f:
                    f.write(pdf_data)
                
                # Mettre à jour l'URL du PDF avec le domaine complet
                # Google Docs Viewer a besoin d'une URL publique complète
                base_url = "https://api-concours.numerix.digital"
                lecon.pdf_url = f"{base_url}{settings.MEDIA_URL}cours_fp/pdf/{filename}"
                lecon.save()
                
                self.stdout.write(self.style.SUCCESS(f'✓ Converti: {lecon.titre}'))
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'✗ Erreur pour {lecon.titre}: {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS(f'\nConversion terminée!'))
