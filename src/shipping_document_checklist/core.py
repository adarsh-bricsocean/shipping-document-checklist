"""Core checklist logic for export shipping documents.

This module is deliberately dependency-free and data-driven. It produces an
*indicative* checklist only: real requirements depend on the exact commodity,
buyer contract, letter of credit, carrier, and destination regulations, and
must be verified with the CHA (customs broker), shipping line, and buyer.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

DISCLAIMER = (
    "Indicative checklist only. Verify every document with your CHA/customs "
    "broker, shipping line, and buyer before shipment."
)

# Canonical cargo types and the aliases accepted for each.
CARGO_TYPE_ALIASES: dict[str, str] = {
    "general": "general",
    "general-cargo": "general",
    "dangerous-goods": "dangerous-goods",
    "dangerous_goods": "dangerous-goods",
    "dg": "dangerous-goods",
    "hazardous": "dangerous-goods",
    "reefer": "reefer",
    "perishable": "reefer",
    "perishables": "reefer",
    "refrigerated": "reefer",
    "lcl": "lcl",
    "less-than-container-load": "lcl",
    "fcl": "fcl",
    "full-container-load": "fcl",
    "chemicals-non-haz": "chemicals-non-haz",
    "chemicals_non_haz": "chemicals-non-haz",
    "non-haz-chemicals": "chemicals-non-haz",
    "carbon-black": "chemicals-non-haz",
    "carbon_black": "chemicals-non-haz",
    "food": "food",
    "agri": "agri",
    "agricultural": "agri",
    "agriculture": "agri",
}

SUPPORTED_CARGO_TYPES: tuple[str, ...] = tuple(sorted(set(CARGO_TYPE_ALIASES.values())))

# Destinations where an ECTN / BESC / CTN-type cargo tracking certificate is
# commonly required (names normalised to lower case). Rules change and some
# schemes have been suspended in the past, hence "conditional" below.
ECTN_DESTINATIONS: frozenset[str] = frozenset(
    {
        "angola",
        "benin",
        "burkina faso",
        "cameroon",
        "central african republic",
        "chad",
        "congo",
        "republic of congo",
        "democratic republic of congo",
        "dr congo",
        "drc",
        "equatorial guinea",
        "gabon",
        "guinea",
        "ivory coast",
        "cote d'ivoire",
        "côte d'ivoire",
        "liberia",
        "mali",
        "niger",
        "senegal",
        "sierra leone",
        "togo",
    }
)

# Destinations/regions where a preferential or non-preferential certificate of
# origin is commonly asked for by buyers or customs.
CERTIFICATE_OF_ORIGIN_DESTINATIONS: frozenset[str] = frozenset(
    {
        "uae",
        "united arab emirates",
        "saudi arabia",
        "qatar",
        "kuwait",
        "oman",
        "bahrain",
        "egypt",
        "turkey",
        "türkiye",
        "vietnam",
        "indonesia",
        "malaysia",
        "thailand",
        "south korea",
        "korea",
        "japan",
        "australia",
        "chile",
        "peru",
    }
)

# Regions where consular legalisation / attestation is sometimes requested.
LEGALISATION_DESTINATIONS: frozenset[str] = frozenset(
    {
        "uae",
        "united arab emirates",
        "saudi arabia",
        "qatar",
        "kuwait",
        "egypt",
        "libya",
        "algeria",
    }
)


@dataclass(frozen=True)
class ChecklistItem:
    """One document on a checklist."""

    document: str
    requirement: str  # "required" or "conditional"
    notes: str
    issued_by: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


def normalise_cargo_type(cargo_type: str) -> str:
    """Return the canonical cargo type, raising ValueError if unknown."""
    key = cargo_type.strip().lower().replace(" ", "-")
    try:
        return CARGO_TYPE_ALIASES[key]
    except KeyError:
        supported = ", ".join(SUPPORTED_CARGO_TYPES)
        raise ValueError(
            f"Unknown cargo type {cargo_type!r}. Supported: {supported}"
        ) from None


def _normalise_destination(destination: str) -> str:
    if not destination or not destination.strip():
        raise ValueError("destination must not be empty")
    return destination.strip().lower()


def _base_items() -> list[ChecklistItem]:
    return [
        ChecklistItem(
            document="Commercial invoice",
            requirement="required",
            notes="Seller, buyer, description, quantity, value, currency, "
            "Incoterm and country of origin; must match the packing list.",
            issued_by="Exporter / seller",
        ),
        ChecklistItem(
            document="Packing list",
            requirement="required",
            notes="Packages, gross/net weight and dimensions per package; "
            "must reconcile with the commercial invoice.",
            issued_by="Exporter / seller",
        ),
        ChecklistItem(
            document="Shipping bill",
            requirement="required",
            notes="Export customs declaration filed at the port of loading "
            "(e.g. in India, via ICEGATE through a CHA).",
            issued_by="CHA / customs broker on behalf of exporter",
        ),
        ChecklistItem(
            document="Bill of lading instruction (shipping instruction)",
            requirement="required",
            notes="Shipper/consignee/notify party, marks, description, "
            "weights and freight terms exactly as they should print on the B/L.",
            issued_by="Exporter / freight forwarder",
        ),
        ChecklistItem(
            document="Certificate of origin",
            requirement="conditional",
            notes="Required when the buyer, an FTA/preferential scheme, or "
            "destination customs asks for it.",
            issued_by="Chamber of commerce / authorised issuing agency",
        ),
        ChecklistItem(
            document="Fumigation / ISPM-15 certificate",
            requirement="conditional",
            notes="For solid wood packaging (pallets, crates, dunnage): "
            "ISPM-15 heat-treatment/fumigation mark and certificate where required.",
            issued_by="Accredited fumigation / treatment provider",
        ),
        ChecklistItem(
            document="Letter of credit documents",
            requirement="conditional",
            notes="If payment is by L/C, every document, wording, date and "
            "presentation deadline must comply exactly with the L/C terms; "
            "check for discrepancies before shipment.",
            issued_by="Issuing/confirming bank (terms); exporter (documents)",
        ),
    ]


def _cargo_items(cargo_type: str) -> list[ChecklistItem]:
    if cargo_type == "dangerous-goods":
        return [
            ChecklistItem(
                document="Dangerous goods declaration (IMDG)",
                requirement="required",
                notes="UN number, proper shipping name, class/division, "
                "packing group and emergency contact, per the IMDG Code.",
                issued_by="Shipper / exporter (signed)",
            ),
            ChecklistItem(
                document="Material safety data sheet (MSDS/SDS)",
                requirement="required",
                notes="Current SDS for each dangerous substance; carriers "
                "usually require it before accepting the booking.",
                issued_by="Manufacturer / supplier",
            ),
            ChecklistItem(
                document="Container packing certificate",
                requirement="conditional",
                notes="For containerised DG, certifying the load was packed, "
                "marked, labelled and placarded per IMDG; often combined "
                "with the DG declaration.",
                issued_by="Person responsible for packing the container",
            ),
        ]
    if cargo_type == "chemicals-non-haz":
        return [
            ChecklistItem(
                document="Material safety data sheet (MSDS/SDS)",
                requirement="required",
                notes="Shows composition and hazard profile; carriers use it "
                "to confirm the cargo is genuinely non-hazardous.",
                issued_by="Manufacturer / supplier",
            ),
            ChecklistItem(
                document="Non-hazardous certificate",
                requirement="required",
                notes="Declaration that the cargo (e.g. carbon black) is "
                "non-hazardous / not restricted under the IMDG Code; some "
                "carriers insist on their own format.",
                issued_by="Exporter / manufacturer (carrier format if specified)",
            ),
            ChecklistItem(
                document="Self-heating test report",
                requirement="conditional",
                notes="For carbon-black-like and similar cargoes, carriers "
                "may ask for a self-heating (e.g. UN N.4) test report to "
                "rule out Class 4.2 before accepting the booking.",
                issued_by="Accredited testing laboratory",
            ),
        ]
    if cargo_type == "reefer":
        return [
            ChecklistItem(
                document="Health / sanitary certificate",
                requirement="conditional",
                notes="For food and animal/plant products, as required by "
                "the destination authority.",
                issued_by="Competent government authority at origin",
            ),
            ChecklistItem(
                document="Phytosanitary certificate",
                requirement="conditional",
                notes="For fresh produce and plant material; confirms the "
                "consignment was inspected and is free of regulated pests.",
                issued_by="Plant quarantine authority at origin",
            ),
            ChecklistItem(
                document="Reefer booking / temperature instruction",
                requirement="required",
                notes="Set-point temperature, ventilation, humidity and "
                "pre-cooling requirements stated on the booking and B/L instruction.",
                issued_by="Exporter / freight forwarder",
            ),
        ]
    if cargo_type in {"food", "agri"}:
        return [
            ChecklistItem(
                document="Health certificate",
                requirement="required" if cargo_type == "food" else "conditional",
                notes="For food products, certifying fitness for human "
                "consumption where the destination requires it.",
                issued_by="Competent food-safety / government authority",
            ),
            ChecklistItem(
                document="Phytosanitary certificate",
                requirement="required" if cargo_type == "agri" else "conditional",
                notes="For agricultural and plant products; confirms "
                "inspection and freedom from regulated pests/diseases.",
                issued_by="Plant quarantine authority at origin",
            ),
            ChecklistItem(
                document="Fumigation certificate",
                requirement="conditional",
                notes="Where the destination requires treatment of the "
                "commodity or its packaging before shipment.",
                issued_by="Accredited fumigation provider",
            ),
        ]
    if cargo_type == "lcl":
        return [
            ChecklistItem(
                document="House bill of lading instruction",
                requirement="required",
                notes="LCL cargo usually moves on a forwarder's house B/L; "
                "confirm shipper/consignee details for the HBL and the "
                "master B/L separately.",
                issued_by="Exporter / freight forwarder (NVOCC)",
            ),
            ChecklistItem(
                document="Cargo measurement / CFS receipt details",
                requirement="conditional",
                notes="Verified weight and CBM from the container freight "
                "station, used for freight and the packing list.",
                issued_by="Container freight station (CFS)",
            ),
        ]
    if cargo_type == "fcl":
        return [
            ChecklistItem(
                document="Verified gross mass (VGM) declaration",
                requirement="required",
                notes="SOLAS VGM for each container, submitted to the carrier/"
                "terminal before the VGM cut-off.",
                issued_by="Shipper (or authorised third party)",
            ),
            ChecklistItem(
                document="Container and seal numbers",
                requirement="required",
                notes="Recorded on the packing list / B/L instruction and "
                "checked against the equipment interchange receipt.",
                issued_by="Exporter / transporter / terminal",
            ),
        ]
    return []  # general cargo: base items only


def _destination_items(destination_key: str) -> list[ChecklistItem]:
    items: list[ChecklistItem] = []
    if destination_key in ECTN_DESTINATIONS:
        items.append(
            ChecklistItem(
                document="ECTN / BESC / CTN cargo tracking certificate",
                requirement="conditional",
                notes="This destination commonly requires an Electronic Cargo "
                "Tracking Note (or local equivalent) raised before/at loading; "
                "confirm the current scheme, agent and deadline, as rules change.",
                issued_by="Authorised ECTN agent for the destination",
            )
        )
    if destination_key in LEGALISATION_DESTINATIONS:
        items.append(
            ChecklistItem(
                document="Consular legalisation / attestation",
                requirement="conditional",
                notes="Some buyers/authorities in this destination ask for "
                "invoice and certificate of origin to be legalised by the "
                "destination consulate; confirm before dispatching originals.",
                issued_by="Destination consulate / embassy",
            )
        )
    return items


def generate_checklist(destination: str, cargo_type: str = "general") -> list[ChecklistItem]:
    """Generate an indicative export document checklist.

    Args:
        destination: Destination country or region, e.g. ``"Ghana"``,
            ``"UAE"`` or ``"Germany"``.
        cargo_type: One of :data:`SUPPORTED_CARGO_TYPES` (aliases such as
            ``"dg"``, ``"perishable"`` and ``"carbon-black"`` are accepted).

    Returns:
        A list of :class:`ChecklistItem`, base documents first.
    """
    canonical = normalise_cargo_type(cargo_type)
    destination_key = _normalise_destination(destination)

    items = _base_items()

    # Promote the certificate of origin where it is commonly required.
    if destination_key in CERTIFICATE_OF_ORIGIN_DESTINATIONS:
        items = [
            ChecklistItem(
                document=item.document,
                requirement="required",
                notes=item.notes
                + " Commonly required for this destination; confirm with the buyer.",
                issued_by=item.issued_by,
            )
            if item.document == "Certificate of origin"
            else item
            for item in items
        ]

    items.extend(_cargo_items(canonical))
    items.extend(_destination_items(destination_key))
    return items


def checklist_to_dict(destination: str, cargo_type: str = "general") -> dict:
    """Return the checklist as a JSON-serialisable dict, with disclaimer."""
    canonical = normalise_cargo_type(cargo_type)
    _normalise_destination(destination)
    return {
        "destination": destination.strip(),
        "cargo_type": canonical,
        "disclaimer": DISCLAIMER,
        "items": [item.to_dict() for item in generate_checklist(destination, canonical)],
    }


def format_checklist_text(destination: str, cargo_type: str = "general") -> str:
    """Render the checklist as plain text (used by the CLI)."""
    canonical = normalise_cargo_type(cargo_type)
    lines = [
        f"Export document checklist - destination: {destination.strip()}, "
        f"cargo type: {canonical}",
        "",
    ]
    for index, item in enumerate(generate_checklist(destination, canonical), start=1):
        lines.append(f"{index}. [{item.requirement}] {item.document}")
        lines.append(f"   Issued by: {item.issued_by}")
        lines.append(f"   Notes: {item.notes}")
    lines.append("")
    lines.append(f"Disclaimer: {DISCLAIMER}")
    return "\n".join(lines)
