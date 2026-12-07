import pytest

from sections.models import Section


def test_section_creation(section, conference):
    assert section.pk is not None
    assert section.conference == conference
    assert section.capacity == 5


def test_section_str(section):
    assert str(section) == "Тестовая секция"


def test_section_slug_is_generated(section):
    assert section.slug.endswith(f"-{section.pk}")
    assert section.get_absolute_url() == f"/sections/{section.slug}/"


def test_slug_is_stable_after_rename(section):
    old_slug = section.slug
    section.name = "Другое название"
    section.save()
    section.refresh_from_db()

    assert section.slug == old_slug


def test_slug_is_unique_for_same_name(conference):
    first = Section.objects.create(
        name="Одинаковая", conference=conference, capacity=3
    )
    second = Section.objects.create(
        name="Одинаковая", conference=conference, capacity=3
    )

    assert first.slug != second.slug


@pytest.mark.parametrize(
    "capacity, expected",
    [(5, False), (19, False), (20, True), (35, True)],
)
def test_is_large_generated_field(conference, capacity, expected):
    section = Section.objects.create(
        name="Проверка", conference=conference, capacity=capacity
    )
    section.refresh_from_db()

    assert section.is_large == expected
