import json
import requests
from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    help = 'Applies corrections.json entries through the /api/marks/corrections/ endpoint'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            default=str(settings.BASE_DIR / 'data' / 'corrections.json'),
            help='Path to corrections.json'
        )
        parser.add_argument(
            '--url',
            type=str,
            default='http://localhost:8000/api/marks/corrections/',
            help='Corrections endpoint URL'
        )

    def handle(self, *args, **options):
        file_path = options['file']
        url = options['url']

        with open(file_path) as f:
            corrections = json.load(f)

        success_count = 0
        fail_count = 0

        for entry in corrections:
            response = requests.post(url, json=entry)
            if response.status_code == 200:
                success_count += 1
                self.stdout.write(self.style.SUCCESS(
                    f"OK   {entry['admission_no']} {entry['subject']} -> {entry['marks']}"
                ))
            else:
                fail_count += 1
                self.stdout.write(self.style.WARNING(
                    f"FAIL {entry['admission_no']} {entry['subject']} -> {entry['marks']} "
                    f"| {response.status_code}: {response.json().get('error')}"
                ))

        self.stdout.write(self.style.SUCCESS(
            f"\nDone: {success_count} applied, {fail_count} rejected."
        ))