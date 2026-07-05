"""Command-line interface for integration automation tools."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from integration_automation.credential_validator import CredentialValidator
from integration_automation.doc_parser import DocumentationParser
from integration_automation.models import TelegramCommand
from integration_automation.schema_mapper import SchemaMapper


def _run_analyze(args: argparse.Namespace) -> None:
    """Analyze API documentation and generate an integration schema."""
    doc_parser = DocumentationParser.from_file(args.doc_path, args.provider_name)
    schema = doc_parser.build_integration_schema(args.project_name)
    schema = SchemaMapper().enrich_schema(schema)

    output_json = json.dumps(schema.model_dump(), indent=2)

    if args.output:
        args.output.write_text(output_json, encoding="utf-8")
        print(f"Integration schema written to {args.output}")
    else:
        print(output_json)


def _run_validate(args: argparse.Namespace) -> None:
    """Validate integration credentials locally or via management API."""
    command = TelegramCommand(
        project_name=args.project_name,
        user=args.user,
        password=args.password,
    )

    if args.api_url:
        validator = CredentialValidator(management_api_url=args.api_url)
        result = validator.validate(command)
    else:
        validator = CredentialValidator(management_api_url="http://localhost")
        result = validator.validate_local_only(command)

    print(json.dumps(result.model_dump(), indent=2))
    sys.exit(0 if result.valid else 1)


def main(argv: list[str] | None = None) -> None:
    """Entry point with subcommands: analyze, validate."""
    raw_argv = list(argv if argv is not None else sys.argv[1:])

    # Backward compatibility: `cli doc.md --project-name ...` => analyze
    if raw_argv and raw_argv[0] not in {"analyze", "validate", "-h", "--help"}:
        raw_argv = ["analyze", *raw_argv]

    parser = argparse.ArgumentParser(
        description="Integration automation CLI for n8n and Telegram workflows."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analyze API documentation and generate integration schema",
    )
    analyze_parser.add_argument("doc_path", type=Path, help="Path to API documentation file")
    analyze_parser.add_argument(
        "--project-name",
        required=True,
        help="Unique project identifier for the integration",
    )
    analyze_parser.add_argument(
        "--provider-name",
        default=None,
        help="Provider name (defaults to filename stem)",
    )
    analyze_parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output JSON file path (defaults to stdout)",
    )
    analyze_parser.set_defaults(func=_run_analyze)

    validate_parser = subparsers.add_parser(
        "validate",
        help="Validate integration credentials",
    )
    validate_parser.add_argument("--project-name", required=True)
    validate_parser.add_argument("--user", required=True)
    validate_parser.add_argument("--password", required=True)
    validate_parser.add_argument(
        "--api-url",
        default=None,
        help="Management API URL (omit for local-only validation)",
    )
    validate_parser.set_defaults(func=_run_validate)

    args = parser.parse_args(raw_argv)
    args.func(args)


def analyze_docs() -> None:
    """Console script entry point for documentation analysis."""
    main(["analyze", *sys.argv[1:]])


def validate_credentials() -> None:
    """Console script entry point for credential validation."""
    main(["validate", *sys.argv[1:]])


if __name__ == "__main__":
    main()
