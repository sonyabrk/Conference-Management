from authors.models import Author


def test_author_str(author):
    assert str(author) == author.name


def test_author_linked_to_user(author, user):
    assert user.author_profile == author


def test_for_user_creates_profile_once(another_user):
    first = Author.objects.for_user(another_user)
    second = Author.objects.for_user(another_user)

    assert first.pk == second.pk
    assert first.name == another_user.name


def test_with_talk_counts_counts_only_active(author, talk, cancelled_talk):
    annotated = Author.objects.with_talk_counts().get(pk=author.pk)

    assert annotated.active_talks == 1
