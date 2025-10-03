"""
git-crypt-guardian: Professional automation and management tool for git-crypt.

This package provides:
- Whole-codebase encryption automation
- Background file watching and auto-staging
- Comprehensive validation and reporting
- Three encryption modes: all, exclude-dirs, include-only
"""

__version__ = "0.1.0"
__author__ = "Kai Taylor"
__license__ = "MIT"

from gitcrypt_guardian.config import Config, EncryptionMode

__all__ = ["Config", "EncryptionMode", "__version__"]
