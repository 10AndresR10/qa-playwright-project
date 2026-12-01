import re
from playwright.sync_api import Page


class HomePage:
    def __init__(self, page: Page):
        self.page = page
        self.get_started_link = page.get_by_role("link", name="Get started")

    def open(self):
        self.page.goto("index.htm")

    def login(self, username, password):
        username_input = self.page.locator("input[name='username']")
        username_input.fill(username)
        password_input = self.page.locator("input[name='password']")
        password_input.fill(password)
        login_button = self.page.get_by_role("button", name=re.compile("LOG IN", re.IGNORECASE))
        login_button.click()
        return username, password
