from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class DashboardPage:
    breadcrumb = (By.CSS_SELECTOR, ".oxd-topbar-header-breadcrumb-module")
    main_menu_items = (By.CSS_SELECTOR, "a.oxd-main-menu-item")
    user_menu = (By.CSS_SELECTOR, ".oxd-userdropdown-tab")
    logout_link = (
        By.XPATH,
        "//a[contains(@class,'oxd-userdropdown-link') and normalize-space()='Logout']",
    )

    def __init__(self, driver):
        self.driver = driver

    def wait_for_module(self, module_name, timeout=20):
        return WebDriverWait(self.driver, timeout).until(
            lambda driver: any(
                element.text.strip() == module_name
                for element in driver.find_elements(*self.breadcrumb)
            )
        )

    def open_module(self, module_name, timeout=15):
        menu_item = (
            By.XPATH,
            "//a[contains(@class,'oxd-main-menu-item')]"
            f"[.//span[normalize-space()='{module_name}']]",
        )
        WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable(menu_item)
        ).click()
        self.wait_for_module(module_name)

    def logout(self, timeout=15):
        WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable(self.user_menu)
        ).click()
        WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable(self.logout_link)
        ).click()
