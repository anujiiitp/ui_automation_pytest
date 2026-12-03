import hashlib
import os
from pathlib import Path

import pytest
from selenium import webdriver

from utilities.customLogger import LogGen
from utilities.screenRecorder import ScreenRecorder, recording_path


def _report_cache_key(report_path):
    normalized_path = str(Path(report_path).resolve()).casefold()
    report_id = hashlib.sha256(normalized_path.encode("utf-8")).hexdigest()
    return f"html_report/{report_id}"


def _html_report_plugin(config):
    return next(
        (
            plugin
            for plugin in config.pluginmanager.get_plugins()
            if hasattr(plugin, "_report_path") and hasattr(plugin, "_report")
        ),
        None,
    )


# Fixture to generate logger per test and attach to node
@pytest.fixture
def test_logger(request):
    test_name = request.node.name
    logger = LogGen.loggen(test_name)
    request.node._logger = logger  # Attach logger to node
    yield logger
    logger.info(f"********* Finished Test: {test_name} ***********")

# Add custom CLI option
def pytest_addoption(parser):
    parser.addoption("--browser", action="store", default="chrome")
    parser.addoption(
        "--no-record-video",
        action="store_true",
        default=False,
        help="Disable per-test screen recording",
    )
    parser.addoption(
        "--reset-html-report",
        action="store_true",
        default=False,
        help="Start a new cumulative HTML report instead of appending prior runs",
    )

# Keep the default report location independent of the directory pytest is run from.
@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    if config.getoption("htmlpath") is None:
        project_root = Path(__file__).resolve().parent.parent
        reports_dir = project_root / "Reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        config.option.htmlpath = str(reports_dir / "report.html")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_sessionstart(session):
    config = session.config
    html_report = _html_report_plugin(config)
    if html_report is not None:
        cache_key = _report_cache_key(html_report._report_path)
        state = (
            None
            if config.getoption("--reset-html-report")
            else config.cache.get(cache_key, None)
        )

        config._cumulative_report_cache_key = cache_key
        config._cumulative_report_duration = 0
        if state is not None:
            if state.get("version") != 1:
                raise ValueError("Unsupported cached HTML report state version")

            report_data = html_report._report
            report_data.data["tests"].update(state["tests"])
            report_data._outcomes = state["outcomes"]
            config._cumulative_report_duration = state["total_duration"]

    yield


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_sessionfinish(session, exitstatus):
    yield

    config = session.config
    cache_key = getattr(config, "_cumulative_report_cache_key", None)
    if cache_key is None:
        return

    html_report = _html_report_plugin(config)
    if html_report is None:
        return

    report_data = html_report._report
    report_data.total_duration += config._cumulative_report_duration
    state = {
        "version": 1,
        "tests": dict(report_data.data["tests"]),
        "outcomes": report_data.outcomes,
        "total_duration": report_data.total_duration,
    }
    config.cache.set(cache_key, state)

    html_report._generate_report()


# WebDriver fixture with logger integration
@pytest.fixture(name='setup', scope='function')
def setup(request, test_logger):
    logger = test_logger
    logger.info(f"********* Starting Test: {request.node.name} ***********")

    browser = request.config.getoption("--browser").lower()

    if browser == "chrome":
        driver = webdriver.Chrome()
    elif browser == "firefox":
        driver = webdriver.Firefox()
    elif browser == "edge":
        driver = webdriver.Edge()
    else:
        raise ValueError(f"Unsupported browser: {browser}")

    recorder = None
    request.node.driver = driver  # Attach driver to node
    try:
        driver.maximize_window()

        if not request.config.getoption("--no-record-video"):
            project_root = Path(__file__).resolve().parent.parent
            video_path = recording_path(project_root / "Recordings", request.node.name)
            recorder = ScreenRecorder(video_path)
            recorder.start()
            logger.info(f"Screen recording started: {video_path}")

        yield driver
    finally:
        try:
            if recorder is not None:
                recorder.stop()
                logger.info(f"Screen recording saved: {video_path}")
        finally:
            driver.quit()

# Hook to capture test results and take screenshot on failure
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()

    logger = getattr(item, "_logger", None)
    if rep.when == 'call' and logger:
        if rep.failed:
            testcase_name = item.name
            logger.error(f"*************** {testcase_name} FAILED *********************")

            driver = getattr(item, 'driver', None)

            if driver:
                project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                screenshot_dir = os.path.join(project_root, 'tempdirectory')
                os.makedirs(screenshot_dir, exist_ok=True)

                screenshot_path = os.path.join(screenshot_dir, f"{testcase_name}.png")
                if os.path.exists(screenshot_path):
                    os.remove(screenshot_path)

                driver.save_screenshot(screenshot_path)
        else:
            logger.info(f"*************** {item.name} {rep.outcome.upper()} *********************")


# Optionally remove some metadata
@pytest.hookimpl(optionalhook=True)
def pytest_metadata(metadata):
    metadata.pop("Plugins", None)
    metadata.pop("Python", None)
