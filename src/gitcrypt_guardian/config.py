"""Configuration management for git-crypt-guardian."""

import os
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml


class EncryptionMode(str, Enum):
    """Encryption modes supported by git-crypt-guardian."""

    ALL = "all"  # Encrypt everything
    EXCLUDE_DIRS = "exclude-dirs"  # Encrypt everything except specified dirs
    INCLUDE_ONLY = "include-only"  # Encrypt only specified dirs


class Config:
    """Configuration manager for git-crypt-guardian."""

    DEFAULT_CONFIG_NAME = ".gitcrypt-guardian.yml"
    CONFIG_VERSION = 1

    def __init__(self, config_path: Optional[Path] = None) -> None:
        """Initialize configuration.

        Args:
            config_path: Path to configuration file. If None, uses default name in cwd.
        """
        if config_path is None:
            config_path = Path.cwd() / self.DEFAULT_CONFIG_NAME
        self.config_path = Path(config_path)
        self._data: Dict[str, Any] = {}

        if self.config_path.exists():
            self.load()

    def load(self) -> None:
        """Load configuration from YAML file."""
        with open(self.config_path, "r") as f:
            self._data = yaml.safe_load(f) or {}
        self._validate()

    def save(self) -> None:
        """Save configuration to YAML file."""
        self._validate()
        with open(self.config_path, "w") as f:
            yaml.dump(self._data, f, default_flow_style=False, sort_keys=False)

    def _validate(self) -> None:
        """Validate configuration structure and values."""
        if not self._data:
            return

        # Check version
        version = self._data.get("version")
        if version != self.CONFIG_VERSION:
            raise ValueError(
                f"Config version {version} not supported. Expected {self.CONFIG_VERSION}"
            )

        # Check mode
        mode = self._data.get("mode")
        if mode and mode not in [m.value for m in EncryptionMode]:
            raise ValueError(f"Invalid mode: {mode}")

        # Validate mode-specific fields
        if mode == EncryptionMode.EXCLUDE_DIRS.value:
            if "exclude" not in self._data:
                raise ValueError("exclude-dirs mode requires 'exclude' field")
        elif mode == EncryptionMode.INCLUDE_ONLY.value:
            if "include" not in self._data:
                raise ValueError("include-only mode requires 'include' field")

    @property
    def mode(self) -> Optional[EncryptionMode]:
        """Get encryption mode."""
        mode_str = self._data.get("mode")
        return EncryptionMode(mode_str) if mode_str else None

    @mode.setter
    def mode(self, value: EncryptionMode) -> None:
        """Set encryption mode."""
        self._data["mode"] = value.value

    @property
    def exclude_patterns(self) -> List[str]:
        """Get exclusion patterns (for exclude-dirs mode)."""
        return self._data.get("exclude", [])

    @exclude_patterns.setter
    def exclude_patterns(self, patterns: List[str]) -> None:
        """Set exclusion patterns."""
        self._data["exclude"] = patterns

    @property
    def include_patterns(self) -> List[str]:
        """Get inclusion patterns (for include-only mode)."""
        return self._data.get("include", [])

    @include_patterns.setter
    def include_patterns(self, patterns: List[str]) -> None:
        """Set inclusion patterns."""
        self._data["include"] = patterns

    @property
    def watch_enabled(self) -> bool:
        """Check if file watching is enabled."""
        return self._data.get("watch", {}).get("enabled", False)

    @property
    def watch_debounce_ms(self) -> int:
        """Get watch debounce time in milliseconds."""
        return self._data.get("watch", {}).get("debounce_ms", 500)

    @property
    def watch_auto_stage(self) -> bool:
        """Check if auto-staging is enabled."""
        return self._data.get("watch", {}).get("auto_stage", True)

    @property
    def report_format(self) -> str:
        """Get report output format."""
        return self._data.get("report", {}).get("format", "terminal")

    @property
    def report_output_dir(self) -> Path:
        """Get report output directory."""
        output_dir = self._data.get("report", {}).get("output_dir", ".gitcrypt-reports")
        return Path(output_dir)

    @property
    def report_verbose(self) -> bool:
        """Check if verbose reporting is enabled."""
        return self._data.get("report", {}).get("verbose", True)

    def exists(self) -> bool:
        """Check if configuration file exists."""
        return self.config_path.exists()

    @classmethod
    def create_default(cls, mode: EncryptionMode, repo_path: Optional[Path] = None) -> "Config":
        """Create a default configuration file.

        Args:
            mode: Encryption mode to use
            repo_path: Repository path. If None, uses current directory.

        Returns:
            Config instance with default settings
        """
        if repo_path is None:
            repo_path = Path.cwd()

        config_path = repo_path / cls.DEFAULT_CONFIG_NAME
        config = cls(config_path)

        config._data = {
            "version": cls.CONFIG_VERSION,
            "mode": mode.value,
            "watch": {
                "enabled": True,
                "debounce_ms": 500,
                "auto_stage": True,
            },
            "report": {
                "format": "both",
                "output_dir": ".gitcrypt-reports",
                "verbose": True,
            },
        }

        # Add mode-specific defaults
        if mode == EncryptionMode.EXCLUDE_DIRS:
            config._data["exclude"] = [
                ".git",
                "__pycache__",
                "*.pyc",
                ".pytest_cache",
                "node_modules",
                "_build",
            ]
        elif mode == EncryptionMode.INCLUDE_ONLY:
            config._data["include"] = [
                "src/",
                "lib/",
            ]

        config.save()
        return config

    def __repr__(self) -> str:
        """String representation."""
        return f"Config(path={self.config_path}, mode={self.mode})"
