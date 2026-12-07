from sections.models import Section

from .models import Talk


def slot_is_taken(section, time_slot, exclude_pk=None):
    """Есть ли в секции другой активный доклад на это время."""
    talks = Talk.objects.active().filter(
        section=section,
        time_slot=time_slot,
    )
    if exclude_pk is not None:
        talks = talks.exclude(pk=exclude_pk)
    return talks.exists()


def section_is_full(section, exclude_pk=None):
    """Заняты ли все места секции активными докладами."""
    talks = Talk.objects.active().filter(section=section)
    if exclude_pk is not None:
        talks = talks.exclude(pk=exclude_pk)
    return talks.count() >= section.capacity


def find_available_sections(time_slot):
    """Секции, свободные на тайм-слот и имеющие свободные места."""
    busy_ids = (
        Talk.objects.active()
        .for_slot(time_slot)
        .values_list("section_id", flat=True)
    )
    return (
        Section.objects.select_related("conference")
        .with_free_slots()
        .exclude(pk__in=busy_ids)
        .filter(free_slots__gt=0)
        .order_by("name")
    )
