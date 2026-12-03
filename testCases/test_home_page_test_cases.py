from pageObjects.DashboardPage import DashboardPage
from pageObjects.LoginPage import LoginPage
from utilities.readProperties import ReadConfig


class TestDashboard:
    base_url = ReadConfig.getApplicationURL()
    username = ReadConfig.getUsername()
    password = ReadConfig.getPassword()
    dashboard_url = f"{base_url.rstrip('/')}/web/index.php/dashboard/index"

    def _login(self, driver):
        driver.get(self.base_url)
        LoginPage(driver).login(self.username, self.password)
        dashboard = DashboardPage(driver)
        dashboard.wait_for_module("Dashboard")
        return dashboard

    def test_dashboard_is_displayed_after_login(self, setup):
        self._login(setup)

        assert setup.find_element(*DashboardPage.main_menu_items).is_displayed()
        assert setup.current_url.rstrip("/").endswith("/dashboard/index")

    def test_logout_returns_to_login_page(self, setup):
        dashboard = self._login(setup)
        dashboard.logout()
        LoginPage(setup).wait_until_loaded()

        assert "/auth/login" in setup.current_url

    def test_dashboard_requires_authentication(self, setup):
        setup.get(self.dashboard_url)
        LoginPage(setup).wait_until_loaded()

        assert "/auth/login" in setup.current_url
