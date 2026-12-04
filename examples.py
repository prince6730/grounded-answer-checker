"""Three small examples: supported, unsupported, and partially grounded."""
from grounded_checker import check

REFERENCE = (
    "The support team is available Monday through Friday, from 9 a.m. to 5 p.m. India Standard Time (IST)."
    "Customers may request a refund within 30 days of purchase. "
    "Refunds are processed to the original payment method. "
    "Digital gift cards are not refundable."
)

CASES = {
    "supported": ("Customers may request a refund within 30 days of purchase.", "supported"),
    "unsupported": ("Our moon is made of cheese.", "unsupported"),
    "mixed": ("Customers may request a refund within 30 days and receive store credit.", "mixed"),
}


def run_examples() -> None:
    for name, (answer, expected) in CASES.items():
        actual = check(REFERENCE, answer)[0].verdict
        assert actual == expected, f"{name}: expected {expected}, got {actual}"
        print(f"PASS {name}: {actual}")


if __name__ == "__main__":
    run_examples()

