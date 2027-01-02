import re
from playwright.sync_api import Page, expect
import pytest


from pages.home_page import HomePage


def test_homepage_has_title(page: Page):
    home = HomePage(page)
    home.open()
    expect(page).to_have_title(re.compile("ParaBank"))


def test_homepage_has_text(page: Page):
    home = HomePage(page)
    home.open()
    expect(page.get_by_text("Customer Login")).to_be_visible()


def test_login_successful(page: Page, fresh_customer):
    home = HomePage(page)
    home.open()
    user = fresh_customer["username"]
    password = fresh_customer["password"]
    home.login(user, password)
    expect(page.get_by_text("Welcome Test User", exact=True)).to_be_visible()
    expect(page.get_by_role("heading", name="Accounts Overview")).to_be_visible()
    

@pytest.mark.xfail(reason="BUG_04: wrong password logs in instead of showing an error")
def test_login_wrong_password(page: Page, fresh_customer):
    home = HomePage(page)
    home.open()
    user = fresh_customer["username"]
    home.login(user, "XYZ1234")
    expect(page.get_by_role("heading", name="Error!")).to_be_visible()
    expect(page.get_by_text("The username and password could not be verified.", exact=True)).to_be_visible()


def test_logout_successful(page: Page, fresh_customer):
    home = HomePage(page)
    home.open()
    user = fresh_customer["username"]
    password = fresh_customer["password"]
    home.login(user, password)
    expect(page.get_by_role("heading", name="Accounts Overview")).to_be_visible()
    page.get_by_role("link", name="Log Out").click()
    expect(page.get_by_role("heading", name="Customer Login")).to_be_visible()
    expect(page.get_by_role("heading", name="Accounts Overview")).not_to_be_visible()
    expect(page.get_by_role("link", name="Log Out")).not_to_be_visible()


@pytest.mark.parametrize(
    "username, password, error",
    [
        pytest.param("no_such_user_xyz", "ABCD1234", "The username and password could not be verified.",
                     marks=pytest.mark.xfail(reason="BUG_04: unknown username logs in instead of showing an error")),
        ("", "", "Please enter a username and password."),
    ],
    ids=["unknown username", "empty fields"],
)
def test_login_wrong_credentials(page: Page, username, password, error):
    home = HomePage(page)
    home.open()
    home.login(username, password)
    expect(page.get_by_role("heading", name="Error!")).to_be_visible()
    expect(page.get_by_text(error, exact=True)).to_be_visible()


def test_account_pages_blocked_after_logout(page: Page, fresh_customer):
    home = HomePage(page)
    home.open()
    username = fresh_customer["username"]
    password = fresh_customer["password"]
    home.login(username, password)
    expect(page.get_by_role("heading", name="Accounts Overview")).to_be_visible()
    page.get_by_role("link", name="Log Out").click()
    page.goto("overview.htm")
    # No account data
    expect(page.get_by_role("heading", name="Accounts Overview")).not_to_be_visible()
    expect(page.get_by_role("heading", name="Account Services")).not_to_be_visible()
    # Asked to log in
    expect(page.get_by_role("heading", name="Customer Login")).to_be_visible()


@pytest.mark.xfail(reason="BUG_04: password in the wrong letter case logs in")
def test_password_case_sensitive(page: Page, fresh_customer, make_password):
    home = HomePage(page)
    home.open()
    username = fresh_customer["username"]
    password = make_password()
    sensitive_password = password["sensitive_password"]
    home.login(username, sensitive_password)
    expect(page.get_by_role("heading", name="Error!")).to_be_visible()
    expect(page.get_by_text("The username and password could not be verified.", exact=True)).to_be_visible()


@pytest.mark.xfail(reason="BUG_01: username with spaces is not trimmed at login")
def test_username_with_spaces(page: Page, fresh_customer):
    home = HomePage(page)
    home.open()
    user = fresh_customer["username"]
    spaces = "  "
    user = spaces + user + spaces
    password = fresh_customer["password"]
    home.login(user, password)
    expect(page.get_by_role("heading", name="Accounts Overview")).to_be_visible()
    expect(page.get_by_text("Welcome Test User", exact=True)).to_be_visible()
