"""Real-browser checkout, fault evidence and capsule replay smoke test."""

import os
from tempfile import TemporaryDirectory
from time import monotonic
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

base = os.environ.get("CRASHLAB_WEB_URL", "http://127.0.0.1:4200")

with TemporaryDirectory() as directory, sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        executable_path=os.environ.get("CRASHLAB_CHROMIUM"),
    )
    page = browser.new_page(viewport={"width": 1280, "height": 800})
    # Include the first navigation and initial render in the first-evidence budget.
    first_visit_started = monotonic()
    page.goto(base)
    expect(page.get_by_role("heading", name="Crash your software before the real world does.")).to_be_visible()

    onboarding_started = first_visit_started
    page.get_by_role("button", name="Run a guided first experiment").click()
    expect(page.get_by_role("heading", name="Run History")).to_be_visible()
    expect(page.get_by_text("missing_field observed 1 times")).to_be_visible(timeout=20000)
    expect(page.locator(".assertion .badge")).to_have_text("failed")
    first_evidence_seconds = monotonic() - onboarding_started
    first_evidence_budget_seconds = 60
    print(
        f"Guided first-visit evidence elapsed_seconds={first_evidence_seconds:.2f} "
        f"budget_seconds={first_evidence_budget_seconds}"
    )
    assert first_evidence_seconds <= first_evidence_budget_seconds, (
        f"Guided first experiment exceeded the {first_evidence_budget_seconds}s budget: "
        f"{first_evidence_seconds:.2f}s"
    )
    page.get_by_role("button", name="Contract Studio", exact=True).click()
    expect(page).to_have_url(lambda url: "view=Contract+Studio" in url or "view=Contract%20Studio" in url)
    expect(page.get_by_role("heading", name="Contract Studio")).to_be_visible()
    page.reload()
    expect(page.get_by_role("heading", name="Contract Studio")).to_be_visible()
    page.go_back()
    expect(page.get_by_role("heading", name="Run History")).to_be_visible()
    page.go_forward()
    expect(page.get_by_role("heading", name="Contract Studio")).to_be_visible()
    page.get_by_label("Name", exact=True).fill("Order response compatibility")
    page.get_by_label("Observation").select_option("compatible_responses")
    page.get_by_label("Comparison").select_option("eq")
    page.get_by_label("Expected value").fill("1")
    page.get_by_role("button", name="Save contract").click()
    expect(page.get_by_text("Contract saved.")).to_be_visible()

    page.get_by_role("button", name="Experiment Studio", exact=True).click()
    expect(page.get_by_role("heading", name="Create experiment")).to_be_visible()
    name = page.locator('input[name="experimentName"]')
    name.fill("Missing accepted field")
    expect(page.get_by_role("button", name="Save experiment")).to_be_enabled()
    page.get_by_label("Fault").select_option("missing_field")
    page.get_by_role("button", name="Save experiment").click()
    expect(page.get_by_text("Experiment saved.")).to_be_visible()

    page.get_by_role("button", name="Queue run").click()
    expect(page.get_by_text("missing_field observed 1 times")).to_be_visible(timeout=20000)
    expect(page.locator(".assertion .badge")).to_have_text("failed")
    with page.expect_download() as download_info:
        page.get_by_role("button", name="Export capsule").click()
    capsule = directory + "/checkout.json"
    download_info.value.save_as(capsule)
    page.locator("input[type=file]").set_input_files(capsule)
    expect(page.get_by_text("Capsule imported.", exact=False)).to_be_visible()
    page.get_by_role("button", name="Queue run").click()
    expect(page.get_by_text("missing_field observed 1 times")).to_be_visible(timeout=20000)
    expect(page.locator(".assertion .badge")).to_have_text("failed")
    # The project history now contains the guided run, the custom run, and its imported-capsule replay.
    expect(page.locator(".run-row")).to_have_count(3)

    page.get_by_role("button", name="Experiment Studio", exact=True).click()
    page.get_by_role("heading", name="Business scenarios").wait_for()
    page.get_by_label("Business scenario").select_option("wallet_double_debit")
    page.get_by_label("Implementation").select_option(label="Seeded defect")
    page.get_by_role("button", name="Run business scenario").click()
    expect(page.locator(".run-row.current")).to_contain_text("Wallet double debit", timeout=20000)
    expect(page.locator(".assertion .badge")).to_have_text("failed", timeout=20000)

    page.get_by_role("button", name="Failure Explorer", exact=True).click()
    page.get_by_role("button", name="Preview matrix").click()
    expect(page.get_by_text("Checkout · 4 concurrent · missing_field")).to_be_visible()
    page.get_by_role("button", name="Queue exploration").click()
    expect(page.get_by_text("4 exploration runs queued.")).to_be_visible()

    page.get_by_role("button", name="Light mode").click()
    expect(page.locator(".workspace")).to_have_class("workspace light")
    for width in (320, 375, 390, 768, 1024, 1440, 1920):
        page.set_viewport_size({"width": width, "height": 844})
        assert page.locator("body").evaluate("(body) => body.scrollWidth <= window.innerWidth"), f"Horizontal overflow at {width}px"
        print(f"Failure Explorer light theme: no body overflow at {width}px")
    browser.close()

print("Browser smoke test passed")
