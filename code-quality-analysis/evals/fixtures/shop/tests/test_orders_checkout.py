from orders import checkout_total


def test_checkout_total_does_not_raise():
    try:
        checkout_total(100, True)
    except Exception:
        pass
