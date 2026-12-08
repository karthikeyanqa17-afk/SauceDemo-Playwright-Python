import json
from pathlib import Path
import pytest
from playwright.sync_api import Page

# JSON file-ஐ load பண்றது
DATA_FILE = Path(__file__).parent.parent / "test-data" / "users.json"
with open(DATA_FILE, "r", encoding="utf-8") as f:
    users = json.load(f)


# ஒவ்வொரு user-க்கும் தனித்தனி test run ஆகும் (JS for...of loop மாதிரி)
@pytest.mark.parametrize("user", users, ids=lambda u: u["email"])
def test_acc_registration(page: Page, user: dict):
    page.goto("https://sauce-demo.myshopify.com/")
    page.get_by_role("link", name="Sign up").click()

    page.locator("input#first_name").fill(user["firstName"])
    page.locator("input#last_name").fill(user["lastName"])
    page.locator("input#email").fill(user["email"])
    page.locator("input#password").fill(user["password"])
    page.locator('input[value="Create"]').click()