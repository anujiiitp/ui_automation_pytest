from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class LoginPage:
    username_input = (By.NAME, "username")
    password_input = (By.NAME, "password")
    login_button = (By.CSS_SELECTOR, "button[type='submit']")
    error_message = (By.CSS_SELECTOR, ".oxd-alert-content-text")
    required_messages = (By.CSS_SELECTOR, "span.oxd-input-field-error-message")
    user_menu = (By.CSS_SELECTOR, ".oxd-userdropdown-tab")
    logout_link = (
        By.XPATH,
        "//a[contains(@class,'oxd-userdropdown-link') and normalize-space()='Logout']",
    )

    def __init__(self, driver):
        self.driver = driver

    def wait_until_loaded(self, timeout=15):
        WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located(self.username_input)
        )
        WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located(self.password_input)
        )

    def setUserName(self, username):
        self.wait_until_loaded()
        elem = WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located(self.username_input)
        )
        elem.clear()
        elem.send_keys(username)

    def setPassword(self, password):
        elem = WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located(self.password_input)
        )
        elem.clear()
        elem.send_keys(password)

    def clickLogin(self):
        WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable(self.login_button)
        ).click()

    def clickLogout(self):
        wait = WebDriverWait(self.driver, 15)
        wait.until(EC.element_to_be_clickable(self.user_menu)).click()
        wait.until(EC.element_to_be_clickable(self.logout_link)).click()
        self.wait_until_loaded()

    def login(self, username, password):
        self.setUserName(username)
        self.setPassword(password)
        self.clickLogin()

    def wait_for_login_result(self, timeout=15):
        WebDriverWait(self.driver, timeout).until(
            EC.any_of(
                EC.url_contains("/dashboard/index"),
                EC.visibility_of_element_located(self.error_message),
            )
        )
        return "Pass" if "/dashboard/index" in self.driver.current_url else "Fail"

    def wait_for_error(self, timeout=10):
        return WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located(self.error_message)
        )

    def wait_for_required_messages(self, timeout=10):
        def find_required_messages(driver):
            messages = driver.find_elements(*self.required_messages)
            return messages if len(messages) >= 2 else False

        return WebDriverWait(self.driver, timeout).until(
            find_required_messages
        )
