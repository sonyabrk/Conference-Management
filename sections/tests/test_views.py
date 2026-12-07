from django.urls import reverse

from sections.models import Section


def test_sections_list_opens(client, section):
    response = client.get(reverse("sections:list"))

    assert response.status_code == 200
    assert section in response.context["sections"]


def test_sections_search_by_name(client, section, conference):
    Section.objects.create(name="Дизайн", conference=conference, capacity=3)

    response = client.get(reverse("sections:list"), {"q": "Диз"})

    names = [item.name for item in response.context["sections"]]
    assert names == ["Дизайн"]


def test_sections_search_by_capacity(client, section, conference):
    Section.objects.create(name="Дизайн", conference=conference, capacity=3)

    response = client.get(reverse("sections:list"), {"q": "3"})

    names = [item.name for item in response.context["sections"]]
    assert names == ["Дизайн"]


def test_sections_filter_by_min_free(client, section, talk, conference):
    Section.objects.create(name="Малая", conference=conference, capacity=2)

    response = client.get(reverse("sections:list"), {"min_free": 4})

    names = [item.name for item in response.context["sections"]]
    assert names == [section.name]


def test_sections_sorted_by_capacity_desc(client, section, conference):
    Section.objects.create(name="Малая", conference=conference, capacity=2)

    response = client.get(
        reverse("sections:list"),
        {"sort": "capacity", "direction": "desc"},
    )

    capacities = [item.capacity for item in response.context["sections"]]
    assert capacities == [5, 2]


def test_invalid_section_filter_shows_error(client, db):
    response = client.get(reverse("sections:list"), {"sort": "x"})

    assert response.status_code == 200
    assert response.context["error"]


def test_section_detail_by_slug(client, section, talk):
    response = client.get(section.get_absolute_url())

    assert response.status_code == 200
    assert response.context["section"] == section
    assert response.context["section"].free_slots == section.capacity - 1
    assert talk in response.context["talks"]
    assert response.context["title"] == f"Секция: {section.name}"


def test_missing_section_returns_404(client, db):
    response = client.get(
        reverse("sections:detail", kwargs={"slug": "net-takoj-999"})
    )

    assert response.status_code == 404


def test_available_excludes_busy_section(client, section, talk):
    response = client.get(
        reverse("sections:available"), {"time_slot": "10:00"}
    )

    assert response.status_code == 200
    assert section not in response.context["sections"]


def test_available_includes_section_for_other_slot(client, section, talk):
    response = client.get(
        reverse("sections:available"), {"time_slot": "11:00"}
    )

    assert section in response.context["sections"]


def test_available_with_invalid_slot_shows_nothing(client, db):
    response = client.get(
        reverse("sections:available"), {"time_slot": "25:99"}
    )

    assert response.status_code == 200
    assert not response.context["searched"]


def test_anonymous_cannot_create_section(client, db):
    response = client.get(reverse("sections:create"))

    assert response.status_code == 302
    assert response.url.startswith("/users/login/")


def test_authenticated_user_creates_section(authenticated_client, conference):
    response = authenticated_client.post(
        reverse("sections:create"),
        {"name": "Новая", "conference": conference.pk, "capacity": 7},
    )

    created = Section.objects.get(name="Новая")
    assert response.status_code == 302
    assert response.url == created.get_absolute_url()
