import uuid
from playwright.sync_api import Page, expect

from pages.home_page import HomePage
from pages.register_page import RegisterPage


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
