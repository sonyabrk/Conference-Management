from sections.forms import SectionFilterForm, SlotSearchForm


def test_slot_search_form_accepts_valid_time(db):
    form = SlotSearchForm(data={"time_slot": "10:00"})

    assert form.is_valid()


def test_slot_search_form_rejects_invalid_time(db):
    form = SlotSearchForm(data={"time_slot": "25:99"})

    assert not form.is_valid()
    assert "time_slot" in form.errors


def test_filter_form_rejects_negative_min_free(db):
    form = SectionFilterForm(data={"min_free": -1})

    assert not form.is_valid()
    assert "min_free" in form.errors
