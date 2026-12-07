from users.forms import CustomUserCreationForm, UserProfileForm


def registration_data(**changes):
    data = {
        "username": "new_user",
        "name": "Новый пользователь",
        "email": "new_user@example.com",
        "password1": "StrongPassword123!",
        "password2": "StrongPassword123!",
    }
    data.update(changes)
    return data


def test_registration_form_valid_data(db):
    form = CustomUserCreationForm(data=registration_data())

    assert form.is_valid()


def test_registration_form_rejects_different_passwords(db):
    form = CustomUserCreationForm(
        data=registration_data(password2="AnotherPassword123!")
    )

    assert not form.is_valid()
    assert "password2" in form.errors


def test_registration_form_rejects_weak_password(db):
    form = CustomUserCreationForm(
        data=registration_data(password1="12345678", password2="12345678")
    )

    assert not form.is_valid()


def test_registration_form_rejects_existing_username(user):
    form = CustomUserCreationForm(
        data=registration_data(username=user.username)
    )

    assert not form.is_valid()
    assert "username" in form.errors


def test_registration_form_rejects_existing_email_any_case(user):
    form = CustomUserCreationForm(
        data=registration_data(email=user.email.upper())
    )

    assert not form.is_valid()
    assert "email" in form.errors


def test_registration_form_normalizes_email(db):
    form = CustomUserCreationForm(
        data=registration_data(email="New_User@Example.com")
    )

    assert form.is_valid()
    assert form.cleaned_data["email"] == "new_user@example.com"


def test_profile_form_has_no_username_field(db):
    assert list(UserProfileForm().fields) == ["name", "email"]


def test_profile_form_accepts_own_email(user):
    form = UserProfileForm(
        data={"name": "Новое имя", "email": user.email}, instance=user
    )

    assert form.is_valid()


def test_profile_form_rejects_email_of_another_user(user, another_user):
    form = UserProfileForm(
        data={"name": "Имя", "email": another_user.email}, instance=user
    )

    assert not form.is_valid()
    assert "email" in form.errors
