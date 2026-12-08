import pytest
import uuid
from playwright.sync_api import Page, expect
from pages.register_page import RegisterPage


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """Default options applied to every browser context."""
    return {
        **browser_context_args,
        "viewport": {"width": 1280, "height": 720},
    }


@pytest.fixture
def fresh_customer(page: Page):
    register_page = RegisterPage(page)
    register_page.open()
    username = str(uuid.uuid4())[:8]
    password = "ABCD1234"
    register_page.register(username, password)
    expect(page.get_by_role("heading", name=f"Welcome {username}")).to_be_visible()
    page.get_by_role("link", name="Log Out").click()
    return {"username": username, "password": password}
