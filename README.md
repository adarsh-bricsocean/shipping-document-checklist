# shipping-document-checklist

Generate an indicative **export shipping document checklist** from two inputs:
the destination country/region and the cargo type. Each checklist item says
which document it is, whether it is `required` or `conditional`, practical
notes, and who issues it.

Built for exporters, freight forwarders, and CHA (customs broker) teams who
want a consistent starting checklist before confirming the final document set
for a shipment.

> **Disclaimer:** This is an indicative checklist only. Verify every document
> with your CHA/customs broker, shipping line, and buyer before shipment.
> Requirements vary by exact commodity, buyer contract, letter of credit,
> carrier, and destination regulations.

## Features

- Base export documents for every shipment: commercial invoice, packing list,
  shipping bill, bill of lading instruction, certificate of origin,
  fumigation/ISPM-15 for wood packaging, and a letter-of-credit note.
- Cargo-specific documents:
  - **Dangerous goods** — IMDG dangerous goods declaration, MSDS/SDS,
    container packing certificate.
  - **Non-hazardous chemicals** (e.g. carbon black) — MSDS/SDS,
    non-hazardous certificate, self-heating test report.
  - **Reefer / perishable** — health/sanitary and phytosanitary
    certificates, reefer temperature instruction.
  - **Food / agricultural** — health certificate, phytosanitary certificate,
    fumigation certificate.
  - **LCL** — house bill of lading instruction, CFS measurement details.
  - **FCL** — verified gross mass (VGM) declaration, container/seal numbers.
- Destination-aware flags: ECTN/BESC/CTN-type cargo tracking certificate for
  relevant African destinations, certificate-of-origin promotion and consular
  legalisation notes where these are commonly required.
- Zero runtime dependencies; Python 3.9+.
- Library API plus a `doc-checklist` CLI with text and JSON output.

Supported cargo types: `general`, `dangerous-goods`, `reefer`, `lcl`, `fcl`,
`chemicals-non-haz`, `food`, `agri`. Aliases such as `dg`, `perishable`, and
`carbon-black` are also accepted.

## Installation

From a local checkout:

```bash
git clone <repository-url>
cd shipping-document-checklist
pip install .
```

For development (includes pytest):

```bash
pip install -e ".[dev]"
python -m pytest
```

## CLI usage

```bash
doc-checklist --destination Cameroon --cargo-type general
```

Output:

```text
Export document checklist - destination: Cameroon, cargo type: general

1. [required] Commercial invoice
   Issued by: Exporter / seller
   Notes: Seller, buyer, description, quantity, value, currency, Incoterm and country of origin; must match the packing list.
2. [required] Packing list
   Issued by: Exporter / seller
   Notes: Packages, gross/net weight and dimensions per package; must reconcile with the commercial invoice.
3. [required] Shipping bill
   Issued by: CHA / customs broker on behalf of exporter
   Notes: Export customs declaration filed at the port of loading (e.g. in India, via ICEGATE through a CHA).
4. [required] Bill of lading instruction (shipping instruction)
   Issued by: Exporter / freight forwarder
   Notes: Shipper/consignee/notify party, marks, description, weights and freight terms exactly as they should print on the B/L.
5. [conditional] Certificate of origin
   Issued by: Chamber of commerce / authorised issuing agency
   Notes: Required when the buyer, an FTA/preferential scheme, or destination customs asks for it.
6. [conditional] Fumigation / ISPM-15 certificate
   Issued by: Accredited fumigation / treatment provider
   Notes: For solid wood packaging (pallets, crates, dunnage): ISPM-15 heat-treatment/fumigation mark and certificate where required.
7. [conditional] Letter of credit documents
   Issued by: Issuing/confirming bank (terms); exporter (documents)
   Notes: If payment is by L/C, every document, wording, date and presentation deadline must comply exactly with the L/C terms; check for discrepancies before shipment.
8. [conditional] ECTN / BESC / CTN cargo tracking certificate
   Issued by: Authorised ECTN agent for the destination
   Notes: This destination commonly requires an Electronic Cargo Tracking Note (or local equivalent) raised before/at loading; confirm the current scheme, agent and deadline, as rules change.

Disclaimer: Indicative checklist only. Verify every document with your CHA/customs broker, shipping line, and buyer before shipment.
```

JSON output (useful for feeding other tools):

```bash
doc-checklist --destination Germany --cargo-type carbon-black --format json
```

```json
{
  "destination": "Germany",
  "cargo_type": "chemicals-non-haz",
  "disclaimer": "Indicative checklist only. Verify every document with your CHA/customs broker, shipping line, and buyer before shipment.",
  "items": [
    {
      "document": "Commercial invoice",
      "requirement": "required",
      "notes": "Seller, buyer, description, quantity, value, currency, Incoterm and country of origin; must match the packing list.",
      "issued_by": "Exporter / seller"
    }
  ]
}
```

(The JSON above is abbreviated to the first item; the real output lists every
checklist item in the same shape.)

## Library usage

```python
from shipping_document_checklist import generate_checklist

for item in generate_checklist("Germany", "carbon-black"):
    if item.requirement == "required":
        print(f"- {item.document} (issued by: {item.issued_by})")
```

Output:

```text
- Commercial invoice (issued by: Exporter / seller)
- Packing list (issued by: Exporter / seller)
- Shipping bill (issued by: CHA / customs broker on behalf of exporter)
- Bill of lading instruction (shipping instruction) (issued by: Exporter / freight forwarder)
- Material safety data sheet (MSDS/SDS) (issued by: Manufacturer / supplier)
- Non-hazardous certificate (issued by: Exporter / manufacturer (carrier format if specified))
```

Other helpers: `checklist_to_dict(destination, cargo_type)` for a
JSON-serialisable dict, `format_checklist_text(...)` for the CLI's text
rendering, and `SUPPORTED_CARGO_TYPES`. See
[`examples/example.py`](examples/example.py) for a runnable example.

## Roadmap

- More destination rules (import permits, pre-shipment inspection schemes,
  additional ECTN/CTN variants) with sources cited per rule.
- Commodity-level rules keyed by HS code chapter.
- Import-side checklists (bill of entry, delivery order, IGM-related steps).
- Optional CSV/Markdown output formats.
- Rule data moved to a versioned data file so non-developers can propose
  corrections easily.

## Contributing

Issues and pull requests are welcome. Document requirements change often, so
corrections are especially valuable — please cite a source (carrier notice,
customs/authority guidance, or similar) for any rule change, and add or
update a test in `tests/test_checklist.py`. Keep examples generic: no real
client, shipment, or credential data.

Run the tests before submitting:

```bash
pip install -e ".[dev]"
python -m pytest
```

## Licence

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 Adarsh Tiwari.
