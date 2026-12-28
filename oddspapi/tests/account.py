from ..core.client import OddsPapiClient


def get_account():
    """
    Retrieve OddsPapi account information.
    """

    with OddsPapiClient() as client:
        data = client.get("/account")

    if data is None:
        raise RuntimeError(
            "Failed to retrieve OddsPapi account information."
        )

    return data


def main():
    account = get_account()

    subscriptions = account.get("subscriptions", [])

    active_subscription = next(
        (sub for sub in subscriptions if sub.get("is_active")),
        None
    )

    if active_subscription is None:
        print("No active subscription.")
        return

    bookmakers = active_subscription.get("bookmakers", {})

    print(f"Plan: {active_subscription.get('plan', 'Unknown')}")
    print(f"Active subscription: {active_subscription.get('is_active')}")
    print(f"Number of bookmakers: {len(bookmakers)}")
    print(f"Request limit: {active_subscription.get('request_limit')}")
    print(f"Request count: {active_subscription.get('request_count')}")


if __name__ == "__main__":
    main()