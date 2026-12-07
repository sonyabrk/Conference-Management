def test_conference_str(conference):
    assert str(conference) == "PyCon Test"


def test_conference_absolute_url(conference):
    assert conference.get_absolute_url() == f"/conferences/{conference.pk}/"


def test_conference_has_sections(conference, section):
    assert section in conference.sections.all()
