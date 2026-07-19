import csv
import re
from datetime import datetime
from django.core.management.base import BaseCommand
from django.conf import settings
from students.models import Student, Mark


def parse_date(raw):
    raw = raw.strip()
    formats = [
        '%Y-%m-%d',   # 2014-03-15
        '%d/%m/%Y',   # 15/03/2014
        '%d-%b-%Y',   # 15-Mar-2014
        '%d-%b-%y',   # 21-Dec-14
        '%d-%m-%Y',   # 27-11-2014
    ]
    for fmt in formats:
        try:
            return datetime.strptime(raw, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unrecognized date format: {raw}")


def clean_name(raw):
    # trim, collapse multiple spaces, title case
    collapsed = re.sub(r'\s+', ' ', raw.strip())
    return collapsed.title()


class Command(BaseCommand):
    help = 'Imports and cleans student marks from students_marks.csv (re-runnable)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            default=str(settings.BASE_DIR / 'data' / 'students_marks.csv'),
            help='Path to the CSV file'
        )

    def handle(self, *args, **options):
        file_path = options['file']

        # Re-runnable: wipe existing data first
        self.stdout.write('Clearing existing Student and Mark records...')
        Mark.objects.all().delete()
        Student.objects.all().delete()

        # Step 1: read all rows, track best mark per (admission_no, subject)
        # best_rows[(admission_no, subject)] = {student fields + marks_obtained}
        best_rows = {}
        student_info = {}  # admission_no -> cleaned student fields

        with open(file_path, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                admission_no = row['admission_no'].strip()
                subject = row['subject'].strip()
                raw_marks = row['marks_obtained'].strip()

                marks_obtained = int(raw_marks) if raw_marks != '' else None

                key = (admission_no, subject)
                if key in best_rows:
                    existing = best_rows[key]
                    # keep higher value; None (absent) loses to any real number
                    if existing is None or (marks_obtained is not None and marks_obtained > existing):
                        best_rows[key] = marks_obtained
                else:
                    best_rows[key] = marks_obtained

                # store cleaned student info (last one wins, they should all match anyway)
                student_info[admission_no] = {
                    'name': clean_name(row['student_name']),
                    'student_class': row['class'].strip(),
                    'section': row['section'].strip(),
                    'dob': parse_date(row['date_of_birth']),
                }

        # Step 2: create Student rows
        students_cache = {}
        for admission_no, info in student_info.items():
            student = Student.objects.create(
                admission_no=admission_no,
                name=info['name'],
                student_class=info['student_class'],
                section=info['section'],
                dob=info['dob'],
            )
            students_cache[admission_no] = student
            self.stdout.write(f'Created student: {student}')

        # Step 3: create Mark rows
        mark_count = 0
        for (admission_no, subject), marks_obtained in best_rows.items():
            Mark.objects.create(
                student=students_cache[admission_no],
                subject=subject,
                marks_obtained=marks_obtained,
            )
            mark_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'Import complete: {len(students_cache)} students, {mark_count} marks.'
        ))