"""test-gen-service CLI."""

from __future__ import annotations

from pathlib import Path

import click

from .generate import generate_jest, generate_pytest


@click.group()
def cli() -> None:
    """Generate pytest / jest tests for a codebase."""


@cli.command()
@click.argument("src_path", type=click.Path(exists=True, path_type=Path))
@click.option("--out", type=click.Path(path_type=Path), required=True)
def pytest_for(src_path: Path, out: Path) -> None:
    """Generate pytest tests for a Python file."""
    text = src_path.read_text(encoding="utf-8")
    tests = generate_pytest(source_text=text, source_path=str(src_path))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(tests, encoding="utf-8")
    click.echo(f"wrote {out}")


@cli.command()
@click.argument("src_path", type=click.Path(exists=True, path_type=Path))
@click.option("--out", type=click.Path(path_type=Path), required=True)
def jest_for(src_path: Path, out: Path) -> None:
    """Generate jest tests for a TS/JS file."""
    text = src_path.read_text(encoding="utf-8")
    tests = generate_jest(source_text=text, source_path=str(src_path))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(tests, encoding="utf-8")
    click.echo(f"wrote {out}")


if __name__ == "__main__":
    cli()
