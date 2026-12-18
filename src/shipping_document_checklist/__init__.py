"""Generate indicative export shipping document checklists.

Example:
    >>> from shipping_document_checklist import generate_checklist
    >>> items = generate_checklist("Ghana", "general")
    >>> items[0].document
    'Commercial invoice'
"""

from .core import (
    DISCLAIMER,
    SUPPORTED_CARGO_TYPES,
    ChecklistItem,
    checklist_to_dict,
    format_checklist_text,
    generate_checklist,
    normalise_cargo_type,
)

__all__ = [
    "DISCLAIMER",
    "SUPPORTED_CARGO_TYPES",
    "ChecklistItem",
    "checklist_to_dict",
    "format_checklist_text",
    "generate_checklist",
    "normalise_cargo_type",
]

__version__ = "0.1.0"
