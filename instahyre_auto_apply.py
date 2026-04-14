import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    NoSuchElementException,
    ElementClickInterceptedException,
    TimeoutException,
    StaleElementReferenceException,
    InvalidSessionIdException,
    WebDriverException,
)

# Persistent profile so you don't have to log in every time
CHROME_PROFILE_DIR = os.path.join(os.path.expanduser("~"), "instahyre_chrome_profile")

URL = "https://www.instahyre.com/candidate/opportunities/?company_size=0&job_type=0&search=true&skills=.NET"


def create_driver():
    """Create a new Chrome driver with persistent profile."""
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument(f"--user-data-dir={CHROME_PROFILE_DIR}")
    options.add_experimental_option("detach", True)
    # Prevent Chrome from crashing on heavy pages
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-sandbox")
    return webdriver.Chrome(options=options)


def is_session_alive(driver):
    """Check if the browser session is still alive."""
    try:
        _ = driver.current_url
        return True
    except Exception:
        return False


def wait_and_click(driver, by, value, timeout=15):
    """Wait for an element to be clickable, scroll to it, then click."""
    element = WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable((by, value))
    )
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", element)
    time.sleep(0.5)
    try:
        element.click()
    except ElementClickInterceptedException:
        driver.execute_script("arguments[0].click();", element)
    return element


def handle_bulk_apply_modal(driver):
    """Handle the 'Want to apply to other similar jobs?' modal — click Apply."""
    try:
        bulk_apply_btn = WebDriverWait(driver, 3).until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, ".candidate-apply-all-modal button.btn.btn-success, .application-modal .candidate-apply-all-modal button.btn")
            )
        )
        print("    Bulk apply modal detected! Clicking 'Apply' ...")
        try:
            bulk_apply_btn.click()
        except ElementClickInterceptedException:
            driver.execute_script("arguments[0].click();", bulk_apply_btn)
        time.sleep(3)  # page reloads after bulk apply
    except (TimeoutException, NoSuchElementException):
        pass


def close_modal_if_open(driver):
    """Try closing any open modal so the next card is accessible."""
    try:
        # Try multiple close selectors
        for selector in [
            ".application-modal .close",
            ".modal .close",
            ".candidate-apply-all-modal .close",
            "button.close",
        ]:
            try:
                close_btn = driver.find_element(By.CSS_SELECTOR, selector)
                driver.execute_script("arguments[0].click();", close_btn)
                time.sleep(0.5)
                return
            except NoSuchElementException:
                continue
    except (InvalidSessionIdException, WebDriverException):
        pass


def run():
    driver = create_driver()
    driver.get(URL)

    # Wait for the page to load and detect login status
    print("Waiting for the page to load...")
    time.sleep(5)

    # Check if login is needed
    max_login_wait = 300
    waited = 0
    while waited < max_login_wait:
        try:
            driver.find_element(By.CSS_SELECTOR, ".employer-row, #interested-btn, .opportunity-action-links")
            print("Logged in! Job listings detected.")
            break
        except NoSuchElementException:
            if waited == 0:
                print("=" * 60)
                print("  Not logged in yet. Please log in in the browser.")
                print("  The script will auto-detect login and continue...")
                print("=" * 60)
            time.sleep(5)
            waited += 5
    else:
        print("Timed out waiting for login. Exiting.")
        driver.quit()
        return

    time.sleep(3)

    applied_count = 0
    no_button_retries = 0
    crash_retries = 0

    while True:
        # Check if browser is still alive; restart if crashed
        if not is_session_alive(driver):
            crash_retries += 1
            if crash_retries > 5:
                print("Too many crashes. Stopping.")
                break
            print(f"  Browser crashed! Restarting... (attempt {crash_retries}/5)")
            time.sleep(3)
            try:
                driver.quit()
            except Exception:
                pass
            driver = create_driver()
            driver.get(URL)
            time.sleep(5)
            continue

        crash_retries = 0  # reset on successful iteration

        try:
            # Make sure we're on the listings page
            if "opportunities" not in driver.current_url:
                print("  Navigating back to job listings...")
                driver.get(URL)
                time.sleep(3)

            # Dismiss any leftover modals / overlays
            close_modal_if_open(driver)
            time.sleep(0.5)

            # Always grab the FIRST available "View" button
            view_buttons = driver.find_elements(By.ID, "interested-btn")
            if not view_buttons:
                view_buttons = driver.find_elements(
                    By.CSS_SELECTOR, ".opportunity-action-links button.btn-success"
                )

            if not view_buttons:
                no_button_retries += 1
                if no_button_retries >= 5:
                    try:
                        next_link = driver.find_element(By.LINK_TEXT, "Next")
                        print("No more buttons on this page. Going to next page ...")
                        next_link.click()
                        no_button_retries = 0
                        time.sleep(3)
                        continue
                    except NoSuchElementException:
                        print("No more jobs and no next page. Done!")
                        break
                if no_button_retries == 3:
                    # Refresh the page to reload buttons
                    print("  No buttons found, refreshing page...")
                    driver.get(URL)
                    time.sleep(3)
                    continue
                print(f"  No View buttons found, retrying... ({no_button_retries}/5)")
                time.sleep(3)
                continue

            no_button_retries = 0
            btn = view_buttons[0]

            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)
            time.sleep(0.5)

            # 1. Click "View »"
            print(f"  [{applied_count + 1}] Clicking 'View' ...")
            try:
                btn.click()
            except ElementClickInterceptedException:
                driver.execute_script("arguments[0].click();", btn)

            # 2. Click "Apply" in the modal
            try:
                apply_btn = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable(
                        (By.CSS_SELECTOR, "button.btn.btn-lg.btn-primary.new-btn")
                    )
                )
                print(f"  [{applied_count + 1}] Clicking 'Apply' ...")
                try:
                    apply_btn.click()
                except ElementClickInterceptedException:
                    driver.execute_script("arguments[0].click();", apply_btn)
                applied_count += 1
                print(f"  Applied! (total so far: {applied_count})")
            except TimeoutException:
                print(f"  Apply button not found, skipping.")
                close_modal_if_open(driver)
                time.sleep(0.5)
                continue

            time.sleep(1)

            # 3. Handle bulk apply modal if it appears
            handle_bulk_apply_modal(driver)

            # 4. Close any remaining modal
            close_modal_if_open(driver)
            time.sleep(0.5)

        except (InvalidSessionIdException, WebDriverException) as e:
            print(f"  Session error: {type(e).__name__}. Will restart browser...")
            continue
        except StaleElementReferenceException:
            print("  Stale element, retrying...")
            continue
        except Exception as e:
            print(f"  Error: {e}")
            try:
                close_modal_if_open(driver)
            except Exception:
                pass
            time.sleep(1)
            continue

    print(f"\nDone! Total applications submitted: {applied_count}")


if __name__ == "__main__":
    run()
