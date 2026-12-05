"""Wix upload adapter: documented interface, not a live integration.

The adapter defines the endpoint configuration, the payload schema (a
queue row serialized as JSON), and the expected response handling, plus
a dry-run mode that validates the payload without sending it. The local
queue is the verifiable core. The adapter ships with no credentials, no
account, and no live call enabled by default. Enabling a live call
requires explicit owner configuration and is a post-v1 step, not a
v1 claim.
"""

import json

PAYLOAD_FIELDS = (
    "id",
    "author",
    "journey_step",
    "cycle",
    "kind",
    "body",
    "visibility",
    "seed",
    "profile_version",
    "created_at",
)


class AdapterError(ValueError):
    """Raised when a payload fails validation or a live call is refused."""


def build_payload(item):
    """Serialize a queue row to the adapter payload dict."""
    row = dict(item)
    payload = {field: row.get(field) for field in PAYLOAD_FIELDS}
    return payload


def validate_payload(payload):
    """Return a list of problems with a payload; empty means valid."""
    problems = []
    for field in PAYLOAD_FIELDS:
        if field not in payload or payload[field] in (None, ""):
            problems.append("missing or empty field: " + field)
    if payload.get("visibility") not in ("private", "shared"):
        problems.append("visibility must be private or shared")
    if payload.get("author") != "Zara Star":
        problems.append("author must be Zara Star")
    return problems


def dry_run(item):
    """Validate the payload without sending it. Returns (ok, payload, problems)."""
    payload = build_payload(item)
    problems = validate_payload(payload)
    return (not problems, payload, problems)


def upload(item, endpoint=None, api_key=None):
    """Refuse a live call unless the owner configured an endpoint.

    A live call is not enabled by default and v1 ships no credentials.
    Callers that need a real upload must pass an explicit endpoint and
    key; even then this adapter only validates and reports, because the
    live endpoint configuration is a post-v1 step.
    """
    if endpoint is None or api_key is None:
        raise AdapterError(
            "Live upload is not configured. No endpoint and no credentials "
            "ship with v1. Use dry_run to validate the payload, and connect "
            "a real endpoint only with the owner's explicit configuration."
        )
    payload = build_payload(item)
    problems = validate_payload(payload)
    if problems:
        raise AdapterError("payload invalid: " + "; ".join(problems))
    raise AdapterError(
        "Live upload is a post-v1 step: the payload is valid, but no live "
        "endpoint call is implemented in v1."
    )


def payload_json(item):
    """Return the payload as a JSON string, for inspection and dry runs."""
    payload = build_payload(item)
    problems = validate_payload(payload)
    if problems:
        raise AdapterError("payload invalid: " + "; ".join(problems))
    return json.dumps(payload, indent=2, sort_keys=True)
