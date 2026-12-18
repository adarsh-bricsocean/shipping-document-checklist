import json

import pytest

from shipping_document_checklist import (
    SUPPORTED_CARGO_TYPES,
    checklist_to_dict,
    format_checklist_text,
    generate_checklist,
    normalise_cargo_type,
)
from shipping_document_checklist.cli import main


def documents(destination, cargo_type="general"):
    return [item.document for item in generate_checklist(destination, cargo_type)]


def test_base_documents_always_present():
    docs = documents("Germany")
    for expected in (
        "Commercial invoice",
        "Packing list",
        "Shipping bill",
        "Bill of lading instruction (shipping instruction)",
        "Certificate of origin",
        "Fumigation / ISPM-15 certificate",
        "Letter of credit documents",
    ):
        assert expected in docs


def test_every_item_has_required_fields():
    for item in generate_checklist("Germany", "general"):
        assert item.document
        assert item.requirement in {"required", "conditional"}
        assert item.notes
        assert item.issued_by


def test_dangerous_goods_adds_imdg_declaration_and_msds():
    docs = documents("Germany", "dangerous-goods")
    assert "Dangerous goods declaration (IMDG)" in docs
    assert "Material safety data sheet (MSDS/SDS)" in docs


def test_carbon_black_alias_adds_non_haz_documents():
    docs = documents("Germany", "carbon-black")
    assert "Non-hazardous certificate" in docs
    assert "Self-heating test report" in docs
    assert "Material safety data sheet (MSDS/SDS)" in docs
    # Non-haz cargo must not be given a DG declaration.
    assert "Dangerous goods declaration (IMDG)" not in docs


def test_reefer_adds_temperature_instruction():
    docs = documents("Netherlands", "perishable")
    assert "Reefer booking / temperature instruction" in docs
    assert "Phytosanitary certificate" in docs


def test_food_and_agri_certificates():
    assert "Health certificate" in documents("UAE", "food")
    assert "Phytosanitary certificate" in documents("UAE", "agri")


def test_lcl_and_fcl_specific_items():
    assert "House bill of lading instruction" in documents("Singapore", "lcl")
    assert "Verified gross mass (VGM) declaration" in documents("Singapore", "fcl")


def test_ectn_flag_for_relevant_african_destination():
    assert any("ECTN" in doc for doc in documents("Cameroon"))
    assert any("ECTN" in doc for doc in documents("angola"))
    assert not any("ECTN" in doc for doc in documents("Germany"))


def test_certificate_of_origin_promoted_for_uae():
    items = {i.document: i for i in generate_checklist("UAE")}
    assert items["Certificate of origin"].requirement == "required"
    assert "Consular legalisation / attestation" in items


def test_certificate_of_origin_conditional_by_default():
    items = {i.document: i for i in generate_checklist("Germany")}
    assert items["Certificate of origin"].requirement == "conditional"


def test_aliases_normalise():
    assert normalise_cargo_type("DG") == "dangerous-goods"
    assert normalise_cargo_type("carbon black") == "chemicals-non-haz"
    assert normalise_cargo_type(" Reefer ") == "reefer"
    assert "general" in SUPPORTED_CARGO_TYPES


def test_unknown_cargo_type_raises():
    with pytest.raises(ValueError, match="Unknown cargo type"):
        generate_checklist("Germany", "live-animals")


def test_empty_destination_raises():
    with pytest.raises(ValueError):
        generate_checklist("  ")


def test_dict_output_is_json_serialisable_with_disclaimer():
    payload = checklist_to_dict("Cameroon", "general")
    encoded = json.dumps(payload)
    assert "Indicative checklist only" in encoded
    assert payload["destination"] == "Cameroon"
    assert payload["cargo_type"] == "general"
    assert payload["items"][0]["document"] == "Commercial invoice"


def test_text_format_contains_disclaimer():
    text = format_checklist_text("Germany", "fcl")
    assert "Export document checklist" in text
    assert "Disclaimer:" in text
    assert "[required] Commercial invoice" in text


def test_cli_text_output(capsys):
    assert main(["--destination", "Cameroon", "--cargo-type", "general"]) == 0
    out = capsys.readouterr().out
    assert "Commercial invoice" in out
    assert "ECTN" in out


def test_cli_json_output(capsys):
    assert main(["--destination", "Germany", "--cargo-type", "dg", "--format", "json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["cargo_type"] == "dangerous-goods"
    assert any("IMDG" in item["document"] for item in payload["items"])


def test_cli_unknown_cargo_type_returns_error(capsys):
    assert main(["--destination", "Germany", "--cargo-type", "nope"]) == 2
    assert "Unknown cargo type" in capsys.readouterr().err
