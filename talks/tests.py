from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from authors.models import Author
from conferences.models import Conference
from sections.models import Section

from .models import Talk
from .utils import find_available_sections

User = get_user_model()
PASSWORD = "pass12345"


class BaseTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            "ivanov", "ivanov@example.com", PASSWORD, name="Иванов И.И."
        )
        cls.other = User.objects.create_user(
            "petrov", "petrov@example.com", PASSWORD, name="Петров П.П."
        )
        cls.conference = Conference.objects.create(name="PyConf")
        cls.section = Section.objects.create(
            name="Бэкенд", conference=cls.conference, capacity=2
        )
        cls.author = Author.objects.create(
            name="Иванов И.И.", user=cls.user
        )
        cls.other_author = Author.objects.create(
            name="Петров П.П.", user=cls.other
        )

    def setUp(self):
        self.client.force_login(self.user)

    def make_talk(
        self, time_slot="10:00", status=Talk.Status.ACTIVE, author=None
    ):
        return Talk.objects.create(
            section=self.section,
            author=author or self.author,
            title="Доклад",
            time_slot=time_slot,
            status=status,
        )

    def post_data(self, time_slot="10:00"):
        return {
            "section": self.section.pk,
            "title": "Новый доклад",
            "time_slot": time_slot,
        }


class ModelTests(BaseTestCase):
    def test_slug_and_url(self):
        self.assertTrue(self.section.slug.endswith(f"-{self.section.pk}"))
        self.assertEqual(
            self.section.get_absolute_url(),
            f"/sections/{self.section.slug}/",
        )

    def test_generated_is_large(self):
        big = Section.objects.create(
            name="Большая", conference=self.conference, capacity=30
        )
        big.refresh_from_db()
        self.section.refresh_from_db()
        self.assertTrue(big.is_large)
        self.assertFalse(self.section.is_large)

    def test_manager_statuses(self):
        self.make_talk("09:00")
        self.make_talk("10:00", Talk.Status.CANCELLED)
        self.make_talk("11:00", Talk.Status.COMPLETED)
        self.assertEqual(Talk.objects.active().count(), 1)
        self.assertEqual(Talk.objects.cancelled().count(), 1)
        self.assertEqual(Talk.objects.completed().count(), 1)

    def test_author_for_user_creates_profile_once(self):
        newbie = User.objects.create_user(
            "newbie", "n@example.com", PASSWORD, name="Новый"
        )
        first = Author.objects.for_user(newbie)
        second = Author.objects.for_user(newbie)
        self.assertEqual(first.pk, second.pk)
        self.assertEqual(first.name, "Новый")


class AvailabilityTests(BaseTestCase):
    def test_active_talk_blocks_slot(self):
        self.make_talk("10:00")
        self.assertNotIn(self.section, find_available_sections("10:00"))
        self.assertIn(self.section, find_available_sections("11:00"))

    def test_cancelled_and_completed_do_not_block(self):
        self.make_talk("10:00", Talk.Status.CANCELLED)
        self.make_talk("10:00", Talk.Status.COMPLETED)
        self.assertIn(self.section, find_available_sections("10:00"))

    def test_full_section_is_not_available(self):
        self.make_talk("09:00")
        self.make_talk("10:00")
        self.assertNotIn(self.section, find_available_sections("12:00"))


class CreateUpdateTests(BaseTestCase):
    def test_create_assigns_current_author(self):
        response = self.client.post(
            reverse("talks:create"), self.post_data()
        )
        self.assertRedirects(response, reverse("talks:list"))
        self.assertEqual(Talk.objects.get().author, self.author)

    def test_create_makes_profile_for_user_without_author(self):
        newbie = User.objects.create_user(
            "newbie", "n@example.com", PASSWORD, name="Новый"
        )
        self.client.force_login(newbie)
        self.client.post(reverse("talks:create"), self.post_data())
        self.assertTrue(Author.objects.filter(user=newbie).exists())
        self.assertEqual(Talk.objects.get().author.user, newbie)

    def test_create_on_busy_slot_is_rejected(self):
        self.make_talk("10:00")
        response = self.client.post(
            reverse("talks:create"), self.post_data("10:00")
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].non_field_errors())
        self.assertEqual(Talk.objects.count(), 1)

    def test_create_with_bad_slot_is_rejected(self):
        response = self.client.post(
            reverse("talks:create"), self.post_data("25:99")
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("time_slot", response.context["form"].errors)

    def test_update_does_not_conflict_with_itself(self):
        talk = self.make_talk("10:00")
        response = self.client.post(
            reverse("talks:update", args=[talk.pk]), self.post_data("10:00")
        )
        self.assertRedirects(response, reverse("talks:list"))

    def test_update_conflict_with_other_talk(self):
        talk = self.make_talk("10:00")
        self.make_talk("11:00")
        response = self.client.post(
            reverse("talks:update", args=[talk.pk]), self.post_data("11:00")
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].non_field_errors())

    def test_cancelled_talk_cannot_be_edited(self):
        talk = self.make_talk(status=Talk.Status.CANCELLED)
        response = self.client.get(reverse("talks:update", args=[talk.pk]))
        self.assertEqual(response.status_code, 404)


class AccessTests(BaseTestCase):
    def test_anonymous_is_redirected_to_login(self):
        talk = self.make_talk()
        self.client.logout()
        login = reverse("users:login")
        for name in ("list", "create"):
            url = reverse(f"talks:{name}")
            self.assertRedirects(
                self.client.get(url), f"{login}?next={url}"
            )
        for name in ("detail", "update"):
            url = reverse(f"talks:{name}", args=[talk.pk])
            self.assertRedirects(
                self.client.get(url), f"{login}?next={url}"
            )
        cancel = reverse("talks:cancel", args=[talk.pk])
        self.assertRedirects(
            self.client.post(cancel), f"{login}?next={cancel}"
        )

    def test_list_shows_only_own_talks(self):
        self.make_talk("10:00")
        self.make_talk("11:00", author=self.other_author)
        response = self.client.get(reverse("talks:list"))
        self.assertEqual(response.context["total_talks"], 1)

    def test_foreign_talk_is_not_available(self):
        foreign = self.make_talk("11:00", author=self.other_author)
        for name in ("detail", "update"):
            url = reverse(f"talks:{name}", args=[foreign.pk])
            self.assertEqual(self.client.get(url).status_code, 404)

    def test_foreign_talk_cannot_be_cancelled(self):
        foreign = self.make_talk("11:00", author=self.other_author)
        url = reverse("talks:cancel", args=[foreign.pk])
        self.assertEqual(self.client.post(url).status_code, 404)
        foreign.refresh_from_db()
        self.assertEqual(foreign.status, Talk.Status.ACTIVE)

    def test_own_talk_can_be_cancelled_only_by_post(self):
        talk = self.make_talk()
        url = reverse("talks:cancel", args=[talk.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url)
        talk.refresh_from_db()
        self.assertEqual(talk.status, Talk.Status.CANCELLED)

    def test_public_pages_are_open_for_anonymous(self):
        self.client.logout()
        for url in (
            reverse("homepage:index"),
            reverse("sections:list"),
            reverse("talks:statistics"),
            self.section.get_absolute_url(),
        ):
            self.assertEqual(self.client.get(url).status_code, 200)


class ViewTests(BaseTestCase):
    def test_missing_talk_returns_404(self):
        response = self.client.get(reverse("talks:detail", args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_invalid_filter_does_not_break_list(self):
        response = self.client.get(reverse("talks:list"), {"sort": "x"})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["error"])

    def test_pagination_and_total(self):
        big = Section.objects.create(
            name="Большая", conference=self.conference, capacity=20
        )
        for i in range(7):
            Talk.objects.create(
                section=big,
                author=self.author,
                title=f"Доклад {i}",
                time_slot=f"{8 + i:02d}:00",
            )
        url = reverse("talks:list")
        first = self.client.get(url)
        self.assertEqual(len(first.context["talks"]), 5)
        self.assertEqual(first.context["total_talks"], 7)
        second = self.client.get(url, {"page": 2})
        self.assertEqual(len(second.context["talks"]), 2)
        self.assertEqual(self.client.get(url, {"page": 99}).status_code, 404)

    def test_titles_come_from_mixin(self):
        talk = self.make_talk()
        response = self.client.get(reverse("talks:list"))
        self.assertEqual(response.context["title"], "Мои доклады")
        detail = self.client.get(reverse("talks:detail", args=[talk.pk]))
        self.assertEqual(detail.context["title"], f"Доклад № {talk.pk}")

    def test_section_detail_by_slug(self):
        response = self.client.get(self.section.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["section"], self.section)

    def test_context_processor(self):
        response = self.client.get(reverse("sections:list"))
        self.assertEqual(response.context["sections_count"], 1)
        self.assertEqual(response.context["site_name"], "Конференции")
