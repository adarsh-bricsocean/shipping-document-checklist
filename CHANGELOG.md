# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-19

### Added

- Initial release.
- `generate_checklist(destination, cargo_type)` library API returning
  structured `ChecklistItem` entries (document, requirement, notes, issuer).
- Cargo types: general, dangerous goods, reefer/perishable, LCL, FCL,
  non-hazardous chemicals (e.g. carbon black), food, and agricultural cargo,
  with common aliases.
- Destination-aware flags: ECTN/BESC/CTN-type certificate for relevant
  African destinations, certificate-of-origin promotion and consular
  legalisation notes where commonly required.
- `doc-checklist` CLI with `--destination`, `--cargo-type` and
  `--format text|json`.
