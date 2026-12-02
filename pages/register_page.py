import re
from playwright.sync_api import Page

class RegisterPage:
    def __init__(self, page: Page):
        self.page = page

    def open(self):
        self.page.goto("register.htm")

    