import pytest

from talks.models import Talk


def test_active_returns_active_talks(talk):
    assert talk in Talk.objects.active()


def test_active_excludes_cancelled_talks(cancelled_talk):
    assert cancelled_talk not in Talk.objects.active()


def test_active_excludes_completed_talks(completed_talk):
    assert completed_talk not in Talk.objects.active()


def test_cancelled_returns_cancelled_talks(cancelled_talk):
    assert cancelled_talk in Talk.objects.cancelled()


def test_completed_returns_completed_talks(completed_talk):
    assert completed_talk in Talk.objects.completed()


def test_for_slot_returns_talks_for_selected_slot(talk):
    assert talk in Talk.objects.for_slot(talk.time_slot)


def test_for_slot_excludes_other_slots(talk):
    assert talk not in Talk.objects.for_slot("23:30")


def test_active_talk_occupies_slot(talk):
    occupied = Talk.objects.active().for_slot(talk.time_slot).filter(
        section=talk.section
    )

    assert occupied.exists()


@pytest.mark.parametrize(
    "fixture_name", ["cancelled_talk", "completed_talk"]
)
def test_inactive_talk_does_not_occupy_slot(request, fixture_name):
    inactive = request.getfixturevalue(fixture_name)
    occupied = Talk.objects.active().for_slot(inactive.time_slot).filter(
        section=inactive.section
    )

    assert not occupied.exists()


@pytest.mark.parametrize(
    "method, status",
    [
        ("active", Talk.Status.ACTIVE),
        ("cancelled", Talk.Status.CANCELLED),
        ("completed", Talk.Status.COMPLETED),
    ],
)
def test_manager_methods_return_only_their_status(
    talk, cancelled_talk, completed_talk, method, status
):
    result = getattr(Talk.objects, method)()

    assert result.count() == 1
    assert all(item.status == status for item in result)
