import pytest

from pageObjects.DashboardPage import DashboardPage
from pageObjects.LoginPage import LoginPage
from utilities.readProperties import ReadConfig


class TestLogin:
    base_url = ReadConfig.getApplicationURL()
    username = ReadConfig.getUsername()
    password = ReadConfig.getPassword()

    def test_login_page_is_displayed(self, setup):
        setup.get(self.base_url)
        login_page = LoginPage(setup)
        login_page.wait_until_loaded()

        assert setup.title == "OrangeHRM"
        assert setup.find_element(*login_page.login_button).is_displayed()

    def test_valid_credentials_open_dashboard(self, setup, test_logger):
        setup.get(self.base_url)
        LoginPage(setup).login(self.username, self.password)
        DashboardPage(setup).wait_for_module("Dashboard")

        test_logger.info("Valid OrangeHRM credentials opened the dashboard")
        assert "/dashboard/index" in setup.current_url

    def test_invalid_password_shows_error(self, setup):
        setup.get(self.base_url)
        LoginPage(setup).login(self.username, "invalid-password")
        error = LoginPage(setup).wait_for_error()

        assert error.text == "Invalid credentials"

    def test_empty_credentials_show_required_messages(self, setup):
        setup.get(self.base_url)
        login_page = LoginPage(setup)
        login_page.login("", "")
        messages = login_page.wait_for_required_messages()

        assert [message.text for message in messages] == ["Required", "Required"]
