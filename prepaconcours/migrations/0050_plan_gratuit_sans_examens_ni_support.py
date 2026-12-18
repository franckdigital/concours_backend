from django.db import migrations


def mettre_a_jour(apps, schema_editor):
    apps.get_model('prepaconcours', 'Plan').objects.filter(code='test').update(
        description='Essayez gratuitement les quiz ENA et Fonction Publique pendant 7 jours. '
                    'Examens blancs et support réservés aux plans payants.',
        duree='7_jours',
        examens_blancs_par_mois=0,  # pour le plan test, 0 = aucun (et non illimité)
        support_email=False,
        support_prioritaire=False,
        support_vip=False,
    )


class Migration(migrations.Migration):

    dependencies = [('prepaconcours', '0049_connexion_username_pin')]

    operations = [migrations.RunPython(mettre_a_jour, migrations.RunPython.noop)]
