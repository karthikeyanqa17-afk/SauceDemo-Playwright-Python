# Sauce Demo Shopify — Playwright E2E & Data-Driven Automation (Python)

End-to-End (E2E) and Data-Driven test automation suite built with **Playwright, Pytest & Python** for the [Sauce Demo Shopify](https://sauce-demo.myshopify.com/) store, covering Account Registration, Catalog filtering, Cart validation, and Checkout payment.

## Automated Test Flows

### 1. Data-Driven Account Registration (`tests/test_acc_registration.py`)
- Reads multiple user records from `test-data/users.json` using `pathlib` and `json`.
- Dynamically executes individual test cases per user via `@pytest.mark.parametrize`.

### 2. E2E Catalog to Payment Flow (`tests/test_signin_and_purchase.py`)
1. **Home → Catalog:** Navigates to `/collections/all` and validates page load.
2. **Sold Out Filtering (`for` + `if/else`):** Loops through all catalog products, skips **Sold Out** items, and selects the first available product (`Black heels`).
3. **Product Detail & Cart Loop:** Selects size `M`, adds the item **4 times** synchronized with `/cart/add` network responses (`page.expect_response`), and verifies live cart count updates.
4. **My Cart Validation:** Scopes locators to `section#cart` (avoiding duplicate `#drawer` DOM elements), verifies quantity, validates `Unit Price × Quantity = Total Price` dynamically, adds an order note, and proceeds to Checkout.
5. **Delivery & Payment (PCI iFrames):** Fills shipping details using accessible locators (`get_by_role`, `get_by_placeholder`), handles Shopify PCI payment `<iframe>` fields via `frame_locator` + `press_sequentially()`, and completes checkout using Shopify's Bogus Test Gateway.

## Key Playwright & Python Practices Used
- **Soft Assertions (`pytest-check`)** with real-time step-by-step console logging (`print(..., flush=True)`)
- **Data-Driven Testing:** JSON test data + `@pytest.mark.parametrize`
- **Network Synchronization:** `with page.expect_response(...)` to prevent AJAX race conditions
- **iFrame Handling:** `page.frame_locator()` and realistic typing (`press_sequentially`) for masked card inputs
- **Centralized Configuration (`pytest.ini`):** Pre-configured `--base-url`, `--headed`, `--slowmo`, `--browser chromium`, `--screenshot only-on-failure`, `--tracing retain-on-failure`, and Allure reporting
- **CI/CD Integration:** Automated test execution via GitHub Actions

## Tech Stack
- **Playwright** (`pytest-playwright`)
- **Pytest** & **pytest-check**
- **Python 3**
- **Allure Pytest**
- **GitHub Actions**

## Project Structure
```text
SauceDemoPython/
├── .github/
│   └── workflows/
│       └── playwright.yml
├── test-data/
│   └── users.json
├── tests/
│   ├── test_acc_registration.py
│   └── test_signin_and_purchase.py
├── pytest.ini
├── requirements.txt
└── README.md