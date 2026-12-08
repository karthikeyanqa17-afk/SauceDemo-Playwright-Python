import json
import re
from pathlib import Path
import pytest
from playwright.sync_api import Page, expect
from pytest_check import check

# test-data/users.json file-ஐ load பண்றது
DATA_FILE = Path(__file__).parent.parent / "test-data" / "users.json"
with open(DATA_FILE, "r", encoding="utf-8") as f:
    users = json.load(f)


@pytest.mark.skip(reason="Login is handled separately")
def test_login_with_first_user_from_json(page: Page):
    # 1. Base URL open பண்றது
    base_url = "https://sauce-demo.myshopify.com/"
    page.goto(base_url)
    with check:
        expect(page).to_have_url(base_url)
    print("1. Navigated to Base URL:", page.url, flush=True)

    # 2. Login link click பண்றது
    login_link = page.get_by_role("link", name="Log In")
    with check:
        expect(login_link).to_be_visible()
    login_link.click()
    print("2. Clicked on Log In link", flush=True)

    # 3. Login page URL soft assertion
    login_url = "https://sauce-demo.myshopify.com/account/login"
    with check:
        expect(page).to_have_url(login_url)
    print("3. Moved to Login Page URL:", page.url, flush=True)

    # 4. JSON file-ல first user (i = 0) மட்டும் எடுத்து login பண்றது
    for i in range(1):
        user = users[i]

        email_input = page.get_by_label("Email Address")
        with check:
            expect(email_input).to_be_visible()
        email_input.fill(user["email"])
        print("4. Email filled:", user["email"], flush=True)

        password_input = page.get_by_label("Password")
        with check:
            expect(password_input).to_be_visible()
        password_input.fill(user["password"])
        print("5. Password filled successfully", flush=True)

        sign_in_btn = page.get_by_role("button", name="Sign In")
        with check:
            expect(sign_in_btn).to_be_enabled()
        sign_in_btn.click()
        print("6. Clicked on Sign In button", flush=True)

    # 5. Login ஆனதுக்கு அப்புறம் Home URL soft assertion
    with check:
        expect(page).to_have_url(base_url)
    print("7. After Login Current URL:", page.url, flush=True)


def test_catalog_sold_out_check_and_purchase(page: Page):
    page.set_default_timeout(30000)

    # --- STEP 1: Home -> Catalog ---
    base_url = "https://sauce-demo.myshopify.com/"
    page.goto(base_url)
    with check:
        expect(page).to_have_url(base_url)
    print("1. Opened Base URL:", page.url, flush=True)

    catalog_link = page.get_by_role("link", name="Catalog")
    with check:
        expect(catalog_link).to_be_visible()
    catalog_link.click()
    print("2. Clicked on Catalog link", flush=True)

    catalog_url = "https://sauce-demo.myshopify.com/collections/all"
    with check:
        expect(page).to_have_url(catalog_url)
    with check:
        expect(page.get_by_role("heading", name="Products")).to_be_visible()
    print("3. Moved to Catalog Page:", page.url, flush=True)

    # --- STEP 2: for loop + if/else (Sold Out vs Available) ---
    product_cards = page.locator("section.product-grid a")
    total_products = product_cards.count()
    print("4. Total Products Found:", total_products, flush=True)

    first_available_index = -1
    selected_product_name = ""

    for i in range(total_products):
        card = product_cards.nth(i)
        name = card.locator("h3").inner_text().strip()
        price = card.locator("h4").inner_text().strip()
        is_sold_out = card.locator(".sold-out").is_visible()

        if is_sold_out:
            print(f"   [SKIP] {i + 1}. {name} ({price}) -> Sold Out", flush=True)
        else:
            print(f"   [AVAILABLE] {i + 1}. {name} ({price})", flush=True)

            # முதல் Available product-ஓட index-ஐ மட்டும் save பண்ணிக்கிறோம்
            if first_available_index == -1:
                first_available_index = i
                selected_product_name = name

    # Available product கிடைச்சதும் அதை click பண்றோம்
    if first_available_index != -1:
        target_card = product_cards.nth(first_available_index)
        with check:
            expect(target_card).to_be_visible()
        target_card.click()
        print(f"5. Clicked Available Product: {selected_product_name}", flush=True)

    # Product Detail Page load ஆச்சானு Soft Assertion
    with check:
        expect(page.get_by_role("heading", name=selected_product_name)).to_be_visible()
    print("6. Navigated to Product Detail Page:", page.url, flush=True)

    # --- STEP 3: Select Size 'M', Add to Cart 4 times (for loop), Go to Cart ---
    size_dropdown = page.get_by_label("Size")
    with check:
        expect(size_dropdown).to_be_visible()
    size_dropdown.select_option("M")
    with check:
        expect(size_dropdown).to_have_value("M")
    print("7. Selected Size: M", flush=True)

    add_to_cart_btn = page.get_by_role("button", name="Add to Cart")
    cart_count = page.locator("#cart-target-desktop")
    quantity_to_add = 4

    for j in range(1, quantity_to_add + 1):
        with check:
            expect(add_to_cart_btn).to_be_enabled()

        with page.expect_response(lambda res: "/cart/add" in res.url and res.status == 200):
            add_to_cart_btn.click()

        with check:
            expect(cart_count).to_have_text(f"({j})", timeout=10000)
        print(f"8.{j}. Added to cart | Current Cart Count:", cart_count.inner_text(), flush=True)

    # Header-ல Check Out link click பண்ணி My Cart page open பண்றது
    check_out_link = page.get_by_role("link", name="Check Out")
    with check:
        expect(check_out_link).to_be_visible()
    check_out_link.click()
    print("9. Clicked Check Out link", flush=True)

    # My Cart page load ஆச்சானு verify பண்றது
    cart_url = "https://sauce-demo.myshopify.com/cart"
    with check:
        expect(page).to_have_url(cart_url)
    with check:
        expect(page.get_by_role("heading", name="My Cart")).to_be_visible()
    print("10. Navigated to My Cart Page:", page.url, flush=True)

    # --- STEP 4: My Cart Page Validation, Price Math, Order Note & Check Out ---
    cart = page.locator("section#cart")  # #drawer duplicate-ஐ avoid பண்ண main cart மட்டும்

    # 1. Product title & size ('M') verify பண்றது
    cart_product_title = cart.locator(".row .info h3 a")
    with check:
        expect(cart_product_title).to_contain_text(selected_product_name)
    with check:
        expect(cart_product_title).to_contain_text("M")
    print("11. Cart Product Verified:", cart_product_title.inner_text().strip(), flush=True)

    # 2. Quantity (4) verify பண்றது
    qty_input = cart.locator('.row input[name="updates[]"]')
    with check:
        expect(qty_input).to_have_value(str(quantity_to_add))
    actual_qty = int(qty_input.input_value())
    print("12. Cart Quantity Verified:", actual_qty, flush=True)

    # 3. Unit Price * Qty = Total Price (Python Math Logic)
    unit_price_text = cart.locator(".row .price").inner_text().strip()
    unit_price = float(unit_price_text.replace("£", ""))
    expected_total = f"{unit_price * actual_qty:.2f}"  # e.g., "180.00"

    row_total = cart.locator(".row .total span")
    grand_total = cart.locator(".cart.total h2")
    with check:
        expect(row_total).to_contain_text(f"£{expected_total}")
    with check:
        expect(grand_total).to_contain_text(f"£{expected_total}")
    print(f"13. Price Math Verified: £{unit_price} x {actual_qty} = £{expected_total}", flush=True)

    # 4. Order Note fill பண்றது
    order_note = page.get_by_placeholder("Add a note to your order...")
    note_text = "Please deliver between 10 AM and 6 PM. Call upon arrival."
    with check:
        expect(order_note).to_be_visible()
    order_note.fill(note_text)
    with check:
        expect(order_note).to_have_value(note_text)
    print("14. Order Note Filled:", note_text, flush=True)

    # 5. Check Out button click பண்ணி Delivery/Payment page-க்கு போறது
    checkout_btn = page.locator("#checkout")
    with check:
        expect(checkout_btn).to_be_enabled()
    checkout_btn.click()
    print("15. Clicked Check Out button on Cart Page", flush=True)

    # 6. Checkout (Delivery) page load ஆச்சானு Soft Assertion
    with check:
        expect(page).to_have_url(re.compile(r"/checkouts/"))
    with check:
        expect(page.get_by_role("heading", name="Delivery")).to_be_visible()
    print("16. Navigated to Checkout Page:", page.url, flush=True)

    # --- STEP 5: Delivery Details, Payment (iFrames) & Pay Now ---

    # 1. Guest checkout-ஆ இருந்தா Email field வரும் - அதை safely handle பண்றது
    contact_email = page.get_by_placeholder("Email or mobile phone number").or_(
        page.get_by_placeholder("Email")
    )
    if contact_email.first.is_visible():
        contact_email.first.fill("karthikeyanqa17@gmail.com")
        print("17. Contact Email Filled", flush=True)

    # 2. Delivery / Shipping Address Details
    country_dropdown = page.get_by_role("combobox", name="Country/Region")
    with check:
        expect(country_dropdown).to_be_visible()
    country_dropdown.select_option("IN")
    print("18. Selected Country: India (IN)", flush=True)

    first_name = page.get_by_placeholder("First name (optional)")
    with check:
        expect(first_name).to_be_visible()
    first_name.fill("Karthik")

    last_name = page.get_by_placeholder("Last name")
    with check:
        expect(last_name).to_be_visible()
    last_name.fill("Keyan")

    address = page.get_by_placeholder("Address")
    with check:
        expect(address).to_be_visible(timeout=10000)
    address.fill("123 Avinashi Road, Peelamedu")

    city = page.get_by_placeholder("City")
    with check:
        expect(city).to_be_visible()
    city.fill("Coimbatore")

    state_dropdown = page.get_by_role("combobox", name="State")
    with check:
        expect(state_dropdown).to_be_visible()
    state_dropdown.select_option("TN")

    pin_code = page.get_by_placeholder("PIN code")
    with check:
        expect(pin_code).to_be_visible()
    pin_code.fill("641004")

    phone = page.get_by_placeholder("Phone (optional)")
    with check:
        expect(phone).to_be_visible()
    phone.fill("9876543210")

    print("19. All Delivery Address Details Filled", flush=True)

    # 3. Payment iFrames
    with check:
        expect(page.get_by_role("heading", name="Pay with credit card")).to_be_visible(timeout=15000)

    # Card Number
    card_number = page.frame_locator('iframe[title="Card number"]').get_by_role("textbox")
    with check:
        expect(card_number).to_be_visible(timeout=15000)
    card_number.click()
    card_number.press_sequentially("1", delay=100)
    print("20. Card Number Typed (Test Card: 1)", flush=True)

    # Expiry Date
    expiry_date = page.frame_locator('iframe[title="Expiration date (MM / YY)"]').get_by_role("textbox")
    with check:
        expect(expiry_date).to_be_visible()
    expiry_date.click()
    expiry_date.press_sequentially("1228", delay=100)
    print("21. Expiry Date Typed (12/28)", flush=True)

    # Security Code
    security_code = page.frame_locator('iframe[title="Security code"]').get_by_role("textbox")
    with check:
        expect(security_code).to_be_visible()
    security_code.click()
    security_code.press_sequentially("123", delay=100)
    print("22. Security Code Typed (123)", flush=True)

    # Name on Card
    name_on_card = page.frame_locator('iframe[title="Name on card"]').get_by_role("textbox")
    with check:
        expect(name_on_card).to_be_visible()
    name_on_card.fill("Karthik Keyan")
    print("23. Name on Card Filled", flush=True)

    # 4. Pay Now Button Click
    pay_now_btn = page.locator("#checkout-pay-button")
    with check:
        expect(pay_now_btn).to_be_enabled(timeout=15000)
    pay_now_btn.click()
    print("24. Clicked Pay Now Button", flush=True)

    # 5. Final Confirmation Check
   # 5. Final Confirmation Check
    with check:
        expect(page).to_have_url(re.compile(r"thank_you|thank-you|orders"), timeout=20000)
    with check:
        expect(page.get_by_text(re.compile(r"Thank you|Confirmation", re.I)).first).to_be_visible(timeout=20000)
    print("25. Final URL after Pay Now:", page.url, flush=True)