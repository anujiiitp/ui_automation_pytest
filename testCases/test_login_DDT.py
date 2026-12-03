from pathlib import Path

import pytest
from pageObjects.LoginPage import LoginPage
from utilities import XLUtils
from utilities.readProperties import ReadConfig


class TestDataDriven:
    baseURL = ReadConfig.getApplicationURL()
    path = Path(__file__).resolve().parents[1] / "TestData" / "LoginData.xlsx"

    def test_01_login_data_driven(self, setup):
        setup.get(self.baseURL)
        login_page = LoginPage(setup)

        row_count = XLUtils.getRowCount(self.path, "Sheet1")
        mismatches = []
        for row in range(2, row_count + 1):
            username = XLUtils.readData(self.path, "Sheet1", row, 1)
            password = XLUtils.readData(self.path, "Sheet1", row, 2)
            expected = str(XLUtils.readData(self.path, "Sheet1", row, 3)).strip().casefold()

            if expected not in {"pass", "fail"}:
                pytest.fail(
                    f"Invalid expected result {expected!r} in LoginData.xlsx, "
                    f"Sheet1 row {row}; expected 'Pass' or 'Fail'."
                )

            login_page.login(username or "", password or "")
            actual = login_page.wait_for_login_result()
            if actual.casefold() != expected:
                mismatches.append(
                    f"row {row}: expected {expected!r}, got {actual!r}"
                )

            if actual == "Pass":
                login_page.clickLogout()

        assert not mismatches, "Data-driven login results did not match: " + "; ".join(
            mismatches
        )
