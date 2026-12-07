import pytest

from talks.forms import TalkForm
from talks.models import Talk


def form_data(section, time_slot="12:00", title="Новый доклад"):
    return {"section": section.pk, "title": title, "time_slot": time_slot}


def test_talk_form_valid_data(section):
    form = TalkForm(data=form_data(section))

    assert form.is_valid()
    assert form.cleaned_data["section"] == section
    assert form.cleaned_data["time_slot"] == "12:00"


def test_talk_form_has_no_author_field(db):
    assert "author" not in TalkForm().fields


def test_talk_form_normalizes_short_time(section):
    form = TalkForm(data=form_data(section, "9:00"))

    assert form.is_valid()
    assert form.cleaned_data["time_slot"] == "09:00"


@pytest.mark.parametrize("bad_slot", ["25:99", "abc", "10-00", "24:00"])
def test_talk_form_rejects_invalid_time(section, bad_slot):
    form = TalkForm(data=form_data(section, bad_slot))

    assert not form.is_valid()
    assert "time_slot" in form.errors


def test_talk_form_rejects_occupied_slot(talk):
    form = TalkForm(data=form_data(talk.section, "10:00"))

    assert not form.is_valid()
    assert form.non_field_errors()


def test_talk_form_rejects_full_section(section, author):
    for hour in range(8, 13):
        Talk.objects.create(
            section=section,
            author=author,
            title=f"Доклад {hour}",
            time_slot=f"{hour:02d}:00",
        )

    form = TalkForm(data=form_data(section, "14:00"))

    assert not form.is_valid()
    assert form.non_field_errors()


def test_talk_form_accepts_slot_of_cancelled_talk(cancelled_talk):
    form = TalkForm(data=form_data(cancelled_talk.section, "10:00"))

    assert form.is_valid()


def test_talk_form_accepts_slot_of_completed_talk(completed_talk):
    form = TalkForm(data=form_data(completed_talk.section, "10:00"))

    assert form.is_valid()


def test_talk_form_accepts_current_talk_data(talk):
    form = TalkForm(
        data=form_data(talk.section, "10:00", talk.title),
        instance=talk,
    )

    assert form.is_valid()


def test_talk_form_rejects_slot_of_another_talk(talk, another_talk):
    form = TalkForm(
        data=form_data(talk.section, "11:00", talk.title),
        instance=talk,
    )

    assert not form.is_valid()
    assert form.non_field_errors()


def test_section_choice_label_contains_conference(section):
    field = TalkForm().fields["section"]

    assert field.label_from_instance(section) == "PyCon Test — Тестовая секция"
