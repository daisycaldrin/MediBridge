

from django.db import migrations


def create_demo_facilities(apps, schema_editor):
    Facility = apps.get_model('facilities', 'Facility')

    facilities = [
        {
            'name': 'MediBridge Demo General Hospital',
            'facility_type': 'hospital',
            'registration_number': 'MB-DEMO-001',
            'county': 'Nakuru',
            'town': 'Nakuru',
            'address': 'Demo Address, Nakuru',
            'phone_number': '0700000001',
            'email': 'demo.hospital@medibridge.test',
        },
        {
            'name': 'MediBridge Demo Health Centre',
            'facility_type': 'health_centre',
            'registration_number': 'MB-DEMO-002',
            'county': 'Nakuru',
            'town': 'Naivasha',
            'address': 'Demo Address, Naivasha',
            'phone_number': '0700000002',
            'email': 'demo.centre@medibridge.test',
        },
    ]

    for facility in facilities:
        Facility.objects.get_or_create(
            registration_number=facility['registration_number'],
            defaults=facility,
        )


def remove_demo_facilities(apps, schema_editor):
    Facility = apps.get_model('facilities', 'Facility')
    Facility.objects.filter(
        registration_number__in=['MB-DEMO-001', 'MB-DEMO-002']
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('facilities', '0002_facility_facility_name_not_empty_and_more'),
    ]

    operations = [
        migrations.RunPython(
            create_demo_facilities,
            remove_demo_facilities,
        ),
    ]
