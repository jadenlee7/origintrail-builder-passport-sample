#!/usr/bin/env python3
"""Build a privacy-aware OriginTrail Builder Passport JSON-LD bundle.

This reference implementation turns an existing DKG certificate UAL into three
linked Knowledge Assets:

1. a pseudonymous builder or organization passport;
2. a project record; and
3. an immutable milestone/evidence record.

It deliberately does not hold a blockchain private key or publish by itself.
The generated JSON-LD can be reviewed and then published with the DKG Node
Essentials plugin through the Agent UI or any authorized MCP client.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
from typing import Any


SCHEMA_CONTEXT = {"@vocab": "https://schema.org/"}
ASSET_FILES = (
    "01-builder-passport.jsonld",
    "02-project.jsonld",
    "03-milestone.jsonld",
)

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?<!\d)(?:\+?82[- .]?)?0?1[016789][- .]?\d{3,4}[- .]?\d{4}(?!\d)")
_WALLET_RE = re.compile(r"^0x[a-fA-F0-9]{40}$")
_SHA256_RE = re.compile(r"^[a-fA-F0-9]{64}$")
_UAL_RE = re.compile(r"^did:dkg:[^\s]+$")
_IRI_RE = re.compile(r"^(?:https?://|urn:|did:)[^\s]+$")
_PII_WORDS = ("telegram", "username", "phone number", "email address")


class SpecError(ValueError):
    """Raised when the input or generated public graph is unsafe or malformed."""


def _require_text(value: Any, field: str) -> str:
    text = str(value or "").strip()
    if not text:
        raise SpecError(f"{field} is required")
    return text


def _require_iri(value: Any, field: str) -> str:
    text = _require_text(value, field)
    if not _IRI_RE.fullmatch(text):
        raise SpecError(f"{field} must be an https://, urn:, or did: IRI")
    return text


def _string_values(value: Any):
    if isinstance(value, dict):
        for child in value.values():
            yield from _string_values(child)
    elif isinstance(value, list):
        for child in value:
            yield from _string_values(child)
    elif isinstance(value, str):
        yield value


def _owned_named_nodes(value: Any) -> list[str]:
    """Return named nodes that carry content, excluding reference-only {'@id': ...}."""
    found = []
    if isinstance(value, dict):
        if value.get("@id") and set(value) != {"@id"}:
            found.append(str(value["@id"]))
        for child in value.values():
            found.extend(_owned_named_nodes(child))
    elif isinstance(value, list):
        for child in value:
            found.extend(_owned_named_nodes(child))
    return found


def validate_spec(spec: dict) -> dict:
    """Validate and normalize the portable input contract."""
    if not isinstance(spec, dict):
        raise SpecError("input must be a JSON object")
    actor = spec.get("actor") or {}
    certificate = spec.get("certificate") or {}
    project = spec.get("project") or {}
    milestone = spec.get("milestone") or {}

    actor_type = _require_text(actor.get("type"), "actor.type")
    if actor_type not in {"Person", "Organization"}:
        raise SpecError("actor.type must be Person or Organization")
    _require_iri(actor.get("id"), "actor.id")
    _require_text(actor.get("public_label"), "actor.public_label")

    ual = _require_text(certificate.get("ual"), "certificate.ual")
    if not _UAL_RE.fullmatch(ual):
        raise SpecError("certificate.ual must start with did:dkg:")
    _require_text(certificate.get("name"), "certificate.name")

    skills = actor.get("skills") or []
    if not isinstance(skills, list) or not skills or any(not str(x).strip() for x in skills):
        raise SpecError("actor.skills must contain at least one non-empty skill")

    _require_iri(project.get("id"), "project.id")
    _require_text(project.get("name"), "project.name")
    _require_text(project.get("description"), "project.description")
    _require_text(project.get("version"), "project.version")

    _require_iri(milestone.get("id"), "milestone.id")
    _require_text(milestone.get("name"), "milestone.name")
    _require_text(milestone.get("description"), "milestone.description")
    published = _require_text(milestone.get("date_published"), "milestone.date_published")
    try:
        dt.date.fromisoformat(published)
    except ValueError as exc:
        raise SpecError("milestone.date_published must be YYYY-MM-DD") from exc
    _require_iri(milestone.get("evidence_url"), "milestone.evidence_url")
    if not _SHA256_RE.fullmatch(_require_text(milestone.get("evidence_sha256"),
                                              "milestone.evidence_sha256")):
        raise SpecError("milestone.evidence_sha256 must be a 64-character hex digest")

    privacy = str(spec.get("privacy") or "private").strip().lower()
    if privacy not in {"private", "public"}:
        raise SpecError("privacy must be private or public")
    if privacy == "public" and spec.get("public_consent") is not True:
        raise SpecError("public publishing requires public_consent=true")
    public_wallet = str(actor.get("public_wallet") or "").strip()
    if public_wallet:
        if not _WALLET_RE.fullmatch(public_wallet):
            raise SpecError("actor.public_wallet must be a valid EVM address")
        if actor.get("public_wallet_consent") is not True:
            raise SpecError("including a wallet requires actor.public_wallet_consent=true")
    return spec


def build_assets(spec: dict) -> list[dict]:
    """Return three single-root JSON-LD Knowledge Assets in dependency order."""
    validate_spec(spec)
    actor = spec["actor"]
    certificate = spec["certificate"]
    project = spec["project"]
    milestone = spec["milestone"]

    passport = {
        "@context": SCHEMA_CONTEXT,
        "@id": actor["id"],
        "@type": actor["type"],
        "name": actor["public_label"],
        "description": actor.get("description") or (
            "Pseudonymous builder profile backed by an OriginTrail DKG learning credential."
        ),
        "knowsAbout": [str(item).strip() for item in actor["skills"]],
        "hasCredential": {"@id": certificate["ual"]},
    }
    if actor.get("profile_url"):
        passport["sameAs"] = _require_iri(actor["profile_url"], "actor.profile_url")
    if actor.get("public_wallet"):
        passport["identifier"] = actor["public_wallet"]

    project_asset = {
        "@context": SCHEMA_CONTEXT,
        "@id": project["id"],
        "@type": "SoftwareSourceCode",
        "name": project["name"],
        "description": project["description"],
        "version": project["version"],
        "creator": {"@id": actor["id"]},
        "isBasedOn": {"@id": certificate["ual"]},
        "keywords": [str(item).strip() for item in project.get("keywords") or []],
    }
    optional_project = {
        "codeRepository": project.get("code_repository"),
        "license": project.get("license"),
        "programmingLanguage": project.get("programming_languages") or [],
        "applicationCategory": project.get("application_category"),
    }
    for key, value in optional_project.items():
        if value:
            project_asset[key] = value

    milestone_asset = {
        "@context": SCHEMA_CONTEXT,
        "@id": milestone["id"],
        "@type": "CreativeWork",
        "name": milestone["name"],
        "description": milestone["description"],
        "datePublished": milestone["date_published"],
        "creator": {"@id": actor["id"]},
        "isPartOf": {"@id": project["id"]},
        "mentions": {"@id": certificate["ual"]},
        "associatedMedia": {
            "@type": "DataDownload",
            "contentUrl": milestone["evidence_url"],
            "sha256": milestone["evidence_sha256"].lower(),
        },
    }
    if milestone.get("status"):
        milestone_asset["creativeWorkStatus"] = str(milestone["status"])

    assets = [passport, project_asset, milestone_asset]
    for asset in assets:
        validate_asset(asset)
    if str(spec.get("privacy") or "private").lower() == "public":
        assert_public_safe(assets, allow_wallet=bool(actor.get("public_wallet_consent")))
    return assets


def validate_asset(asset: dict) -> None:
    """Enforce the one-content-root pattern that is safe to reuse across KAs."""
    if asset.get("@context") != SCHEMA_CONTEXT:
        raise SpecError("asset must use the offline schema.org @vocab context")
    root_id = _require_iri(asset.get("@id"), "asset.@id")
    owned = _owned_named_nodes(asset)
    if owned != [root_id]:
        raise SpecError(f"asset must own exactly one named root; found {owned}")


def assert_public_safe(assets: list[dict], allow_wallet: bool = False) -> None:
    """Fail closed on common direct identifiers before a public DKG publish."""
    values = list(_string_values(assets))
    blob = " ".join(values)
    lowered = blob.lower()
    if _EMAIL_RE.search(blob) or _PHONE_RE.search(blob):
        raise SpecError("public bundle contains an email address or phone number")
    for token in _PII_WORDS:
        if token in lowered:
            raise SpecError(f"public bundle contains possible PII token: {token}")
    if not allow_wallet and any(_WALLET_RE.fullmatch(value) for value in values):
        raise SpecError("public bundle contains a wallet without explicit wallet consent")


def bundle_digest(assets: list[dict]) -> str:
    canonical = json.dumps(assets, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def build_manifest(spec: dict, assets: list[dict]) -> dict:
    privacy = str(spec.get("privacy") or "private").lower()
    return {
        "schemaVersion": "origintrail-korea-builder-passport-v1",
        "privacy": privacy,
        "bundleSha256": bundle_digest(assets),
        "publishOrder": [
            {"file": filename, "rootEntity": asset["@id"]}
            for filename, asset in zip(ASSET_FILES, assets)
        ],
        "tool": {
            "name": "DKG Knowledge Asset create",
            "inputs": {"content": "JSON-LD string", "privacy": privacy},
        },
        "warning": (
            "Review every file before publishing. Public content is replicated across the DKG; "
            "private content stays on the node while registration material is public."
        ),
    }


def build_publish_prompts(spec: dict, assets: list[dict]) -> str:
    privacy = str(spec.get("privacy") or "private").lower()
    lines = [
        "# DKG Node Agent publish prompts",
        "",
        "Review the JSON-LD before every publish. Run these in order because later assets reference earlier roots.",
        "",
    ]
    for index, (filename, asset) in enumerate(zip(ASSET_FILES, assets), start=1):
        content = json.dumps(asset, ensure_ascii=False, indent=2)
        lines.extend([
            f"## {index}. {filename}",
            "",
            f"Create this Knowledge Asset on the DKG with privacy set to `{privacy}`:",
            "",
            "```json",
            content,
            "```",
            "",
            "Save the returned UAL before continuing.",
            "",
        ])
    return "\n".join(lines).rstrip() + "\n"


def write_bundle(spec: dict, output_dir: Path) -> dict:
    assets = build_assets(spec)
    output_dir.mkdir(parents=True, exist_ok=True)
    for filename, asset in zip(ASSET_FILES, assets):
        (output_dir / filename).write_text(
            json.dumps(asset, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    manifest = build_manifest(spec, assets)
    (output_dir / "publish-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output_dir / "publish-prompts.md").write_text(
        build_publish_prompts(spec, assets), encoding="utf-8")
    return manifest


def load_spec(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SpecError(f"could not read input JSON: {exc}") from exc


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build", "validate", "print"))
    parser.add_argument("--input", default="sample-input.json", type=Path)
    parser.add_argument("--out", default="generated", type=Path)
    args = parser.parse_args(argv)
    try:
        spec = load_spec(args.input)
        assets = build_assets(spec)
        if args.command == "validate":
            print(f"OK: 3 assets, bundle sha256={bundle_digest(assets)}")
        elif args.command == "print":
            print(json.dumps(assets, ensure_ascii=False, indent=2))
        else:
            manifest = write_bundle(spec, args.out)
            print(f"Wrote {len(assets)} assets to {args.out} ({manifest['privacy']})")
            print(f"Bundle sha256: {manifest['bundleSha256']}")
    except SpecError as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
