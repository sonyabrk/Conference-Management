import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from authors.models import Author
from conferences.models import Conference
from sections.models import Section
from talks.models import Talk


class Command(BaseCommand):
    help = "Импорт данных консольной версии (data/*.json) в базу Django."

    def add_arguments(self, parser):
        parser.add_argument("--data-dir", default="data")

    def read_json(self, path):
        try:
            with open(path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            self.stdout.write(f"Файл {path} не прочитан, пропускаем.")
            return []
        return data if isinstance(data, list) else []

    def handle(self, *args, **options):
        data_dir = Path(options["data_dir"])
        with transaction.atomic():
            conferences = self.import_conferences(
                data_dir / "conferences.json"
            )
            sections = self.import_sections(data_dir / "sections.json")
            talks = self.import_talks(data_dir / "talks.json")
        self.stdout.write(
            f"Импортировано: конференций {conferences}, "
            f"секций {sections}, докладов {talks}."
        )

    def import_conferences(self, path):
        count = 0
        for item in self.read_json(path):
            Conference.objects.update_or_create(
                pk=item["id"],
                defaults={"name": item["name"]},
            )
            count += 1
        return count

    def import_sections(self, path):
        count = 0
        for item in self.read_json(path):
            if not Conference.objects.filter(
                pk=item["conference_id"]
            ).exists():
                self.stdout.write(f"Секция {item['id']} пропущена.")
                continue
            Section.objects.update_or_create(
                pk=item["id"],
                defaults={
                    "name": item["name"],
                    "conference_id": item["conference_id"],
                    "capacity": item["capacity"],
                },
            )
            count += 1
        return count

    def import_talks(self, path):
        authors = {}
        count = 0
        for item in self.read_json(path):
            if not Section.objects.filter(pk=item["section_id"]).exists():
                self.stdout.write(f"Доклад {item['id']} пропущен.")
                continue
            name = item["author"].strip()
            if name not in authors:
                authors[name], _ = Author.objects.get_or_create(name=name)
            status = (
                Talk.Status.CANCELLED
                if item.get("is_cancelled")
                else Talk.Status.ACTIVE
            )
            Talk.objects.update_or_create(
                pk=item["id"],
                defaults={
                    "section_id": item["section_id"],
                    "author": authors[name],
                    "title": item["title"],
                    "time_slot": item["time_slot"],
                    "status": status,
                },
            )
            count += 1
        return count
