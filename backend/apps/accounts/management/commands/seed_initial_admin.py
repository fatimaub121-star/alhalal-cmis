import os

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import User


class Command(BaseCommand):
    help = 'Create the initial administrator account if it does not exist.'

    @transaction.atomic
    def handle(self, *args, **options):
        email = os.environ.get('ADMIN_EMAIL', '').strip()
        password = os.environ.get('ADMIN_PASSWORD', '')
        first_name = os.environ.get('ADMIN_FIRST_NAME', '').strip()
        last_name = os.environ.get('ADMIN_LAST_NAME', '').strip()

        missing = [
            name for name, value in {
                'ADMIN_EMAIL': email,
                'ADMIN_PASSWORD': password,
                'ADMIN_FIRST_NAME': first_name,
                'ADMIN_LAST_NAME': last_name,
            }.items() if not value
        ]

        if missing:
            raise CommandError(
                'Missing required environment variables: '
                + ', '.join(missing)
            )

        existing = User.objects.filter(email__iexact=email).first()

        if existing:
            if existing.is_superuser and existing.is_staff:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Administrator {email} already exists. No changes made.'
                    )
                )
                return

            raise CommandError(
                f'{email} already belongs to a non-superuser account. '
                'No changes made.'
            )

        User.objects.create_superuser(
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'Initial administrator {email} created successfully.'
            )
        )
