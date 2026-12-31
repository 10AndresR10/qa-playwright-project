from playwright.sync_api import Page


class RegisterPage:
    def __init__(self, page: Page):
        self.page = page

    def open(self):
        self.page.goto("register.htm")

    def register(self, username, password, confirm_password=None, phoneNumber="3019999999", firstname="Test", lastname="User"):
        self.page.locator("input[id='customer.firstName']").fill(firstname)
        self.page.locator("input[id='customer.lastName']").fill(lastname)
        self.page.locator("input[id='customer.address.street']").fill("Steet false 123")
        self.page.locator("input[id='customer.address.city']").fill("Sprinfield")
        self.page.locator("input[id='customer.address.state']").fill("Hawaii")
        self.page.locator("input[id='customer.address.zipCode']").fill("101101")
        self.page.locator("input[id='customer.phoneNumber']").fill(phoneNumber)
        self.page.locator("input[id='customer.ssn']").fill("1234")
        self.page.locator("input[id='customer.username']").fill(username)
        self.page.locator("input[id='customer.password']").fill(password)
        if confirm_password is None:
            confirm_password = password
        self.page.locator("input[id='repeatedPassword']").fill(confirm_password)
        self.page.locator("input[value='Register']").click()
