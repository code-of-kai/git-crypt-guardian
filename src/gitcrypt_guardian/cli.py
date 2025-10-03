"""Command-line interface for git-crypt-guardian."""

import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table

from gitcrypt_guardian import __version__
from gitcrypt_guardian.config import Config, EncryptionMode
from gitcrypt_guardian.patterns import PatternProcessor

console = Console()


def error(message: str) -> None:
    """Print error message and exit."""
    console.print(f"[bold red]Error:[/bold red] {message}")
    sys.exit(1)


def success(message: str) -> None:
    """Print success message."""
    console.print(f"[bold green]✓[/bold green] {message}")


def info(message: str) -> None:
    """Print info message."""
    console.print(f"[cyan]ℹ[/cyan] {message}")


def warning(message: str) -> None:
    """Print warning message."""
    console.print(f"[bold yellow]⚠[/bold yellow] {message}")


@click.group()
@click.version_option(version=__version__)
@click.pass_context
def main(ctx: click.Context) -> None:
    """
    git-crypt-guardian: Professional automation for git-crypt.

    Automate whole-codebase encryption with background file watching,
    comprehensive validation, and rich reporting.
    """
    ctx.ensure_object(dict)


@main.command()
@click.option(
    "--mode",
    type=click.Choice(["all", "exclude-dirs", "include-only"]),
    help="Encryption mode",
)
@click.option("--force", is_flag=True, help="Overwrite existing configuration")
@click.pass_context
def init(ctx: click.Context, mode: Optional[str], force: bool) -> None:
    """Initialize git-crypt-guardian in the current repository."""
    repo_path = Path.cwd()

    # Check if git-crypt is installed
    import shutil
    if not shutil.which("git-crypt"):
        error("git-crypt is not installed. Please install it first.")

    # Check if we're in a git repository
    if not (repo_path / ".git").exists():
        error("Not a git repository. Run 'git init' first.")

    # Check if git-crypt is initialized
    if not (repo_path / ".git" / "git-crypt").exists():
        warning("git-crypt is not initialized in this repository.")
        if Confirm.ask("Would you like to initialize git-crypt now?"):
            import subprocess
            result = subprocess.run(["git-crypt", "init"], cwd=repo_path)
            if result.returncode != 0:
                error("Failed to initialize git-crypt")
            success("git-crypt initialized")
        else:
            error("git-crypt must be initialized. Run 'git-crypt init' manually.")

    # Check for existing config
    config_path = repo_path / Config.DEFAULT_CONFIG_NAME
    if config_path.exists() and not force:
        error(
            f"Configuration file already exists: {config_path}\n"
            "Use --force to overwrite."
        )

    # Interactive mode selection if not provided
    if mode is None:
        console.print("\n[bold]Select encryption mode:[/bold]\n")
        console.print("  [cyan]1.[/cyan] all          - Encrypt everything")
        console.print("  [cyan]2.[/cyan] exclude-dirs - Encrypt everything except specified directories")
        console.print("  [cyan]3.[/cyan] include-only - Encrypt only specified directories\n")

        choice = Prompt.ask(
            "Choose mode",
            choices=["1", "2", "3"],
            default="2"
        )

        mode_map = {"1": "all", "2": "exclude-dirs", "3": "include-only"}
        mode = mode_map[choice]

    # Create configuration
    encryption_mode = EncryptionMode(mode)
    config = Config.create_default(encryption_mode, repo_path)

    success(f"Configuration created: {config_path}")
    info(f"Mode: {encryption_mode.value}")

    console.print("\n[bold]Next steps:[/bold]")
    console.print("  1. Edit [cyan].gitcrypt-guardian.yml[/cyan] to customize settings")
    console.print("  2. Run [cyan]git-crypt-guardian validate[/cyan] to check configuration")
    console.print("  3. Run [cyan]git-crypt-guardian apply[/cyan] to generate .gitattributes")


@main.command()
@click.pass_context
def config(ctx: click.Context) -> None:
    """Show current configuration."""
    config_obj = Config()

    if not config_obj.exists():
        error(
            f"Configuration file not found: {config_obj.config_path}\n"
            "Run 'git-crypt-guardian init' first."
        )

    config_obj.load()

    table = Table(title="Configuration", show_header=True, header_style="bold cyan")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="white")

    table.add_row("Config file", str(config_obj.config_path))
    table.add_row("Mode", str(config_obj.mode.value) if config_obj.mode else "Not set")

    if config_obj.mode == EncryptionMode.EXCLUDE_DIRS:
        table.add_row("Exclude patterns", "\n".join(config_obj.exclude_patterns))
    elif config_obj.mode == EncryptionMode.INCLUDE_ONLY:
        table.add_row("Include patterns", "\n".join(config_obj.include_patterns))

    table.add_row("Watch enabled", str(config_obj.watch_enabled))
    table.add_row("Watch debounce (ms)", str(config_obj.watch_debounce_ms))
    table.add_row("Auto-stage", str(config_obj.watch_auto_stage))
    table.add_row("Report format", config_obj.report_format)
    table.add_row("Report output dir", str(config_obj.report_output_dir))
    table.add_row("Verbose reporting", str(config_obj.report_verbose))

    console.print(table)


@main.command()
@click.pass_context
def validate(ctx: click.Context) -> None:
    """Validate configuration and repository setup."""
    info("Validating configuration...")
    repo_path = Path.cwd()

    # Check if git-crypt is installed
    import shutil
    if not shutil.which("git-crypt"):
        error("git-crypt is not installed")

    # Check if we're in a git repository
    if not (repo_path / ".git").exists():
        error("Not a git repository")

    # Check if git-crypt is initialized
    if not (repo_path / ".git" / "git-crypt").exists():
        warning("git-crypt is not initialized in this repository")

    config_obj = Config()
    if not config_obj.exists():
        error(
            f"Configuration file not found: {config_obj.config_path}\n"
            "Run 'git-crypt-guardian init' first."
        )

    try:
        config_obj.load()
        success("Configuration file is valid")
    except Exception as e:
        error(f"Invalid configuration: {e}")

    # Validate patterns
    processor = PatternProcessor(config_obj, repo_path)
    pattern_warnings = processor.validate_patterns()

    if pattern_warnings:
        warning("Pattern validation warnings:")
        for warn in pattern_warnings:
            console.print(f"  • {warn}")
    else:
        success("All patterns are valid")

    success("All validation checks passed")


@main.command()
@click.option("--dry-run", is_flag=True, help="Show what would be done without making changes")
@click.option("--no-backup", is_flag=True, help="Don't backup existing .gitattributes")
@click.pass_context
def apply(ctx: click.Context, dry_run: bool, no_backup: bool) -> None:
    """Apply encryption by generating .gitattributes file."""
    repo_path = Path.cwd()
    config_obj = Config()

    if not config_obj.exists():
        error(
            f"Configuration file not found: {config_obj.config_path}\n"
            "Run 'git-crypt-guardian init' first."
        )

    config_obj.load()
    processor = PatternProcessor(config_obj, repo_path)

    # Generate .gitattributes content
    info("Generating .gitattributes...")
    gitattributes_content = processor.generate_gitattributes()

    if dry_run:
        info("Dry run mode - showing preview without making changes\n")
        console.print(Panel(gitattributes_content, title=".gitattributes Preview", border_style="cyan"))
        return

    # Check if .gitattributes exists
    gitattributes_path = repo_path / ".gitattributes"
    if gitattributes_path.exists():
        if not no_backup:
            backup_path = repo_path / ".gitattributes.backup"
            backup_path.write_text(gitattributes_path.read_text())
            success(f"Backed up existing .gitattributes to {backup_path}")

    # Write .gitattributes
    processor.write_gitattributes(backup=not no_backup)
    success(f"Generated {gitattributes_path}")

    console.print("\n[bold]Next steps:[/bold]")
    console.print("  1. Review the generated [cyan].gitattributes[/cyan] file")
    console.print("  2. Stage your files: [cyan]git add .[/cyan]")
    console.print("  3. Commit: [cyan]git commit -m 'Enable encryption'[/cyan]")
    console.print("\n[yellow]Note:[/yellow] Existing files won't be encrypted until you stage and commit them.")


@main.command()
@click.pass_context
def start(ctx: click.Context) -> None:
    """Start background file watcher daemon."""
    warning("This command is not yet implemented")
    info("Coming in v0.2.0 - Background file watcher")


@main.command()
@click.pass_context
def stop(ctx: click.Context) -> None:
    """Stop background file watcher daemon."""
    warning("This command is not yet implemented")
    info("Coming in v0.2.0 - Background file watcher")


@main.command()
@click.pass_context
def status(ctx: click.Context) -> None:
    """Show encryption status."""
    warning("This command is not yet implemented")
    info("Coming in v0.2.0 - Status reporting")


@main.command()
@click.option("--format", type=click.Choice(["terminal", "json", "markdown"]), default="terminal")
@click.option("--output", type=click.Path(), help="Output file path")
@click.pass_context
def report(ctx: click.Context, format: str, output: Optional[str]) -> None:
    """Generate detailed encryption report."""
    warning("This command is not yet implemented")
    info("Coming in v0.3.0 - Detailed reporting")


if __name__ == "__main__":
    main()
