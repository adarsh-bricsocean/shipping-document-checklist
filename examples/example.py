"""Example: build checklists for two generic shipments.

Run from the repository root after installing the package
(``pip install -e .``), or with ``PYTHONPATH=src``:

    python examples/example.py
"""

from shipping_document_checklist import format_checklist_text, generate_checklist


def main() -> None:
    # 1. Plain-text checklist for general cargo to an ECTN destination.
    print(format_checklist_text("Cameroon", "general"))
    print()

    # 2. Structured access for non-hazardous chemical cargo.
    print("Non-hazardous chemical cargo to Germany - required documents:")
    for item in generate_checklist("Germany", "carbon-black"):
        if item.requirement == "required":
            print(f"- {item.document} (issued by: {item.issued_by})")


if __name__ == "__main__":
    main()
