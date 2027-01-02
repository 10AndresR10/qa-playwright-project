import random
import re
import string
import uuid
from playwright.sync_api import Page, expect
import pytest

from pages.home_page import HomePage
from pages.register_page import RegisterPage

REQUIRED_FIELD_ERRORS = [
    "First name is required.",
    "Last name is required.",
    "Address is required.",
    "City is required.",
    "State is required.",
    "Zip Code is required.",
    "Social Security Number is required.",
    "Username is required.",
    "Password is required.",
    "Password confirmation is required.",
]


def test_register_new_customer(page: Page):
    home = HomePage(page)
    home.open()
    page.get_by_role("link", name="Register").click()
    registration = RegisterPage(page)
    user = str(uuid.uuid4())[:8]
    password = "ABCD1234"
    registration.register(user, password)
    expect(page.get_by_role("heading", name=f"Welcome {user}")).to_be_visible()
    expect(page.get_by_text("Your account was created successfully. You are now logged in.", exact=True)).to_be_visible()
    expect(page.get_by_role("link", name="Log Out")).to_be_visible()


def test_empty_form_shows_required_errors(page: Page):
    home = HomePage(page)
    home.open()
    page.get_by_role("link", name="Register").click()
    page.get_by_role("button", name="Register").click()
    for message in REQUIRED_FIELD_ERRORS:
        expect(page.get_by_text(message, exact=True)).to_be_visible()


def test_password_confirmation_mismatch(page: Page):
    home = HomePage(page)
    home.open()
    page.get_by_role("link", name="Register").click()
    username = str(uuid.uuid4())[:8]
    password = "ABCD1234"
    wrong_password = "Different1!"
    register_page = RegisterPage(page)
    register_page.register(username, password, confirm_password=wrong_password)
    expect(page.get_by_text("Passwords did not match.", exact=True)).to_be_visible()


def test_username_already_taken(page: Page, fresh_customer):
    user = fresh_customer["username"]
    password = fresh_customer["password"]
    home = HomePage(page)
    home.open()
    page.get_by_role("link", name="Register").click()
    register_page = RegisterPage(page)
    register_page.register(user, password)
    expect(page.get_by_text("This username already exists.", exact=True)).to_be_visible()


def test_new_user_one_account(page: Page):
    page.goto("admin.htm")
    initial_balance = float(page.locator("#initialBalance").input_value())
    home = HomePage(page)
    home.open()
    page.get_by_role("link", name="Register").click()
    user = str(uuid.uuid4())[:8]
    password = "ABCD1234"
    register_page = RegisterPage(page)
    register_page.register(user, password)
    page.get_by_role("link", name="Accounts Overview").click()
    expect(page.locator("#accountTable tbody a")).to_have_count(1)
    first_account_balance = page.locator("#accountTable tbody tr").first.locator("td").nth(1)   
    expect(first_account_balance).to_have_text(f"${initial_balance:,.2f}")


def test_input_phone_optional(page: Page):
    home = HomePage(page)
    home.open()
    page.get_by_role("link", name="Register").click()
    page.get_by_role("button", name="Register").click()
    expect(page.get_by_text("First name is required.", exact=True)).to_be_visible()
    expect(page.get_by_text(re.compile(r"phone.*required", re.IGNORECASE))).not_to_be_visible()  
    register_page = RegisterPage(page)
    user = str(uuid.uuid4())[:8]
    password = "ABCD1234"
    register_page.register(user, password, phoneNumber="")
    expect(page.get_by_role("heading", name=f"Welcome {user}")).to_be_visible()
    expect(page.get_by_text("Your account was created successfully. You are now logged in.", exact=True)).to_be_visible()


@pytest.mark.xfail(reason="BUG_02: accented characters in names return HTTP 400 at registration")
def test_names_with_accented_characters(page: Page):
    home = HomePage(page)
    home.open()
    page.get_by_role("link", name="Register").click()
    user = str(uuid.uuid4())[:8]
    password = "ABCD1234"
    register_page = RegisterPage(page)
    register_page.register(user, password, phoneNumber="72738382", firstname="José", lastname="Ñúñez")
    expect(page.get_by_text("Your account was created successfully. You are now logged in.")).to_be_visible()
    expect(page.locator("#leftPanel .smallText")).to_have_text("Welcome José Ñúñez")


@pytest.mark.parametrize("Username, Password, expected_result",
    [
        pytest.param(" "*4, "ABCD1234", "Username is required.",
                     marks=pytest.mark.xfail(reason="BUG_03: username with only spaces is accepted at registration")),
        ("".join(random.choices(string.ascii_lowercase, k=255)), "ABCD1234", "This username already exists."),
        (str(uuid.uuid4())[:8], "a", f"Welcome")
    ])
def test_invalid_registration_input(page: Page, Username, Password, expected_result):
    home = HomePage(page)
    home.open()
    page.get_by_role("link", name="Register").click()
    registerpage = RegisterPage(page)
    registerpage.register(username=Username, password=Password)
    expect(page.get_by_text(expected_result, exact=True)).to_be_visible()
