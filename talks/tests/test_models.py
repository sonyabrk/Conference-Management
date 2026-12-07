from talks.models import Talk


def test_talk_creation(talk):
    assert talk.pk is not None
    assert talk.status == Talk.Status.ACTIVE
    assert talk.time_slot == "10:00"


def test_talk_relations(talk, section, author):
    assert talk.section == section
    assert talk.author == author
    assert talk in section.talks.all()
    assert talk in author.talks.all()


def test_talk_str(talk):
    assert talk.title in str(talk)
    assert "10:00" in str(talk)


def test_talk_absolute_url(talk):
    assert talk.get_absolute_url() == f"/talks/{talk.pk}/"


def test_talk_cancel_keeps_record(talk):
    talk.cancel()
    talk.refresh_from_db()

    assert talk.status == Talk.Status.CANCELLED


def test_talk_complete_and_restore(talk):
    talk.complete()
    talk.refresh_from_db()
    assert talk.status == Talk.Status.COMPLETED

    talk.restore()
    talk.refresh_from_db()
    assert talk.status == Talk.Status.ACTIVE
