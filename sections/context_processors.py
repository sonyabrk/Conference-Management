from .models import Section


def section_context(request):
    return {
        "site_name": "Конференции",
        "sections_count": Section.objects.count(),
    }
