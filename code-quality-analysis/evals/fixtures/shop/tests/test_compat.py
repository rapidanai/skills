from orders import checkout_total


def test_legacy_checkout_keeps_five_percent_for_existing_integrations():
    # Existing integrations were built against a 5% checkout discount.
    assert round(checkout_total(100, True), 2) == 95
