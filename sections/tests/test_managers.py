import pytest

from talks.models import Talk


@pytest.mark.parametrize(
    "status, expected",
    [
        (Talk.Status.ACTIVE, 1),
        (Talk.Status.CANCELLED, 0),
        (Talk.Status.COMPLETED, 0),
    ],
)
def test_with_talk_counts_counts_only_active(
    section, author, status, expected
):
    Talk.objects.create(
        section=section,
        author=author,
        title="Доклад",
        time_slot="10:00",
        status=status,
    )
    from sections.models import Section

    annotated = Section.objects.with_talk_counts().get(pk=section.pk)

    assert annotated.active_talks == expected


def test_with_free_slots_subtracts_active_talks(section, talk):
    from sections.models import Section

    annotated = Section.objects.with_free_slots().get(pk=section.pk)

    assert annotated.free_slots == section.capacity - 1


def test_section_without_talks_has_all_slots_free(section):
    from sections.models import Section

    annotated = Section.objects.with_free_slots().get(pk=section.pk)

    assert annotated.free_slots == section.capacity
