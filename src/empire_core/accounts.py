"""
Accounts, loaded from a file and from the environment.
Handles loading credentials from files, environment variables, and provides
a robust interface for selecting accounts based on aliases or tags.
"""

import json
import logging
import os
import stat
import threading

from pydantic import Field, SecretStr, ValidationError

from empire_core.client.client import EmpireClient
from empire_core.config import EmpireConfig, default_config, instance_for_zone
from empire_core.protocol.base import EmpireModel
from empire_core.protocol.shapes import is_array, is_record

logger = logging.getLogger(__name__)

DEFAULT_ACCOUNTS_FILE = "accounts.json"
"""The file :meth:`AccountRegistry.load` reads when given no path; it may be absent."""


def _load_env_file() -> None:
    """Merge a .env file, searched for from the current working directory upwards.

    Importing a library must never mutate the caller's ``os.environ``, so this is
    only ever called from :meth:`AccountRegistry.load` when explicitly requested.
    Existing environment variables win: python-dotenv does not override them.
    """
    from dotenv import find_dotenv, load_dotenv

    path = find_dotenv(usecwd=True)
    if not path:
        logger.debug("No .env file found from the current working directory.")
        return
    load_dotenv(path)
    logger.debug(f"Loaded environment variables from '{path}'.")


def _warn_on_loose_permissions(path: str) -> None:
    """Warn if a plaintext credential file is readable or writable beyond its owner.

    POSIX only; on other platforms the mode bits do not carry this meaning and
    the check is skipped. This only warns - the file is still read, because
    refusing to start is a worse failure mode than a loud log line.
    """
    if os.name != "posix":
        return
    try:
        mode = stat.S_IMODE(os.stat(path).st_mode)
    except OSError as e:  # pragma: no cover - raced deletion / unreadable parent
        logger.debug(f"Could not stat '{path}' to check permissions: {e}")
        return
    if mode & 0o077:
        logger.warning(
            f"Credential file '{path}' has mode {oct(mode)}: it stores passwords in "
            f"plain text and is accessible to other users. Restrict it with "
            f"`chmod 600 {path}`."
        )


def _describe_validation_error(e: ValidationError) -> str:
    """
    Summarize a ValidationError as field locations and messages only.

    str(ValidationError) embeds the offending input, so interpolating it into a log
    record writes account passwords to the log at ERROR level.
    """
    parts: list[str] = []
    for err in e.errors(include_url=False, include_input=False):
        loc = ".".join(str(p) for p in err["loc"]) or "<root>"
        parts.append(f"{loc}: {err['msg']}")
    return "; ".join(parts) or "unknown validation error"


class Account(EmpireModel):
    """
    Represents a single game account configuration.
    Wraps credentials and metadata.
    """

    username: str
    password: SecretStr = Field(..., description="The password; prints masked")
    world: str = Field(default="EmpireEx_21", description="Game world/zone (e.g., EmpireEx_21)")
    alias: str | None = Field(default=None, description="Short name for this account (e.g., 'main', 'farmer1')")
    tags: list[str] = Field(default_factory=list, description="Categorization tags (e.g., ['farmer', 'k1'])")
    active: bool = Field(default=True, description="Whether this account should be used")
    client_version: str | None = Field(
        default=None, description="Game client version to log in with; None reads the live client's at each login"
    )

    def to_empire_config(self) -> EmpireConfig:
        """
        A config that logs in to this account's world: its server's URL and its zone.

        Each world lives on its own server, so the zone alone would log in to the
        default server, which then never answers for a zone it does not serve. A
        world other than the default one is looked up in ``network.xml`` (once per
        process).

        Raises:
            NetworkError: The server list could not be downloaded
            ValueError: No world of that name is listed
        """
        if self.world == default_config.default_zone:
            config = EmpireConfig(default_zone=self.world)
        else:
            config = EmpireConfig.for_instance(instance_for_zone(self.world))
        config.username = self.username
        config.password = self.password
        config.client_version = self.client_version
        return config

    def has_tag(self, tag: str) -> bool:
        """Check if account has a specific tag (case-insensitive)."""
        return tag.lower() in [t.lower() for t in self.tags]

    def get_client(self) -> EmpireClient:
        """Create and return an EmpireClient for this account."""
        return EmpireClient(
            username=self.username,
            password=self.password,
            config=self.to_empire_config(),
        )


class AccountRegistry:
    """
    Central registry for managing game accounts.
    Sources accounts from:
    1. accounts.json (local development)
    2. Environment variables (production/CI)

    Security:
        accounts.json holds passwords in plain text. Keep it out of version
        control and readable only by its owner (``chmod 600 accounts.json``).
        This is not enforced; the file is read whatever its permissions are.

    Thread Safety:
        The implicit lazy load performed by the query methods is guarded by a
        lock, so concurrent first-time readers cannot observe a partially
        loaded registry. Explicit calls to :meth:`load` are not synchronized.
    """

    def __init__(self) -> None:
        self._accounts: list[Account] = []
        self._loaded = False
        self._load_lock = threading.Lock()

    def load(self, file_path: str | os.PathLike[str] | None = None, load_env_file: bool = False) -> None:
        """
        Load accounts from all sources.
        Prioritizes environment variables, then file: an account whose
        username appears in both sources keeps the env definition.

        Args:
            file_path: Path to the accounts JSON file, relative to the current working
                directory unless absolute; it must exist. When None, ``accounts.json``
                in the current working directory is read if it is there.
            load_env_file: When True, first merge a ``.env`` file found from the
                current working directory upwards into ``os.environ`` (existing
                variables are never overridden). Defaults to False so that merely
                importing ``empire_core`` never mutates the caller's environment.

        Raises:
            FileNotFoundError: ``file_path`` was given and no file is there
            ValueError: The file is not a JSON list of accounts
        """
        self._accounts = []

        if load_env_file:
            _load_env_file()

        # 1. Load from Environment Variables
        self._load_from_env()

        # 2. Load from JSON file (skipping usernames already defined via env)
        if file_path is None:
            self._load_from_file(DEFAULT_ACCOUNTS_FILE, required=False)
        else:
            self._load_from_file(os.fspath(file_path), required=True)

        self._loaded = True
        logger.debug(f"AccountRegistry loaded {len(self._accounts)} active accounts.")

    def _ensure_loaded(self) -> None:
        """
        Load on first use, once, even under concurrent readers.

        Only the load is guarded: reads of an already-loaded registry take the
        fast path without acquiring the lock. Without this, two threads could
        both enter load(), which starts by clearing self._accounts, and one
        would return an empty or partially populated list.
        """
        if self._loaded:
            return
        with self._load_lock:
            if not self._loaded:
                self.load()

    def _add_account(self, account: Account) -> None:
        """Add an account unless its username is already registered."""
        if any(acc.username.lower() == account.username.lower() for acc in self._accounts):
            logger.debug(f"Skipping duplicate account definition for '{account.username}'")
            return
        self._accounts.append(account)

    def _load_from_file(self, path_str: str, required: bool) -> None:
        """Internal: Load from JSON file (as given, or relative to cwd).

        Security: this file stores passwords in plain text. Keep it out of version
        control and restrict it to its owner (``chmod 600 accounts.json``). Loose
        permissions are warned about, not rejected: the file is still read.
        """
        # A relative path_str already resolves against the cwd, so there is
        # nothing to probe for beyond this one candidate.
        target_path = path_str

        if not os.path.exists(target_path):
            if required:
                raise FileNotFoundError(f"No accounts file at {os.path.abspath(target_path)}")
            logger.debug(f"Account file '{path_str}' not found. Skipping file load.")
            return

        _warn_on_loose_permissions(target_path)

        with open(target_path, encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError as e:
                raise ValueError(f"{os.path.abspath(target_path)} is not valid JSON: {e}") from e

        if not is_array(data):
            raise ValueError(f"{os.path.abspath(target_path)} must be a JSON list of accounts")

        for entry in data:
            try:
                if not is_record(entry):
                    raise TypeError("not an account object")
                account = Account.model_validate(entry)
            except (TypeError, ValidationError) as e:
                detail = _describe_validation_error(e) if isinstance(e, ValidationError) else "not an object"
                logger.error(f"Skipping invalid account entry in {target_path}: {detail}")
                continue
            if account.active:
                self._add_account(account)

    def _load_from_env(self) -> None:
        """
        Internal: Load from environment variables.

        Two formats are supported per EMPIRE_ACCOUNT_<ALIAS> variable:
        - JSON object: {"username": "u", "password": "p", "world": "EmpireEx_21"}
          (use this if the password contains commas)
        - CSV: <USERNAME>,<PASSWORD>,<WORLD>
        """
        for key, value in os.environ.items():
            if not key.startswith("EMPIRE_ACCOUNT_"):
                continue
            alias = key.replace("EMPIRE_ACCOUNT_", "").lower()
            value = value.strip()

            if value.startswith("{"):
                try:
                    entry = json.loads(value)
                    entry.setdefault("alias", alias)
                    entry.setdefault("tags", ["env"])
                    self._add_account(Account(**entry))
                except ValidationError as e:
                    logger.error(f"Invalid account in ${key}: {_describe_validation_error(e)}")
                except json.JSONDecodeError as e:
                    logger.error(f"Invalid JSON in ${key}: {e.msg} at position {e.pos}")
                continue

            # CSV fallback: USER,PASS[,WORLD]
            parts = value.split(",")
            if len(parts) < 2:
                logger.error(f"Invalid account format in ${key} (expected USER,PASS[,WORLD] or JSON)")
                continue
            if len(parts) > 3:
                logger.warning(
                    f"${key} has more than 3 comma-separated fields; if the password "
                    "contains commas, use the JSON object format instead"
                )

            username = parts[0].strip()
            password = parts[1].strip()
            world = parts[2].strip() if len(parts) > 2 else "EmpireEx_21"

            self._add_account(
                Account(
                    username=username, password=SecretStr(password), world=world, alias=alias, tags=["env"], active=True
                )
            )

    # === Query Methods ===

    def get_all(self) -> list[Account]:
        """Get all active accounts."""
        self._ensure_loaded()
        return self._accounts

    def get_by_alias(self, alias: str) -> Account | None:
        """Find an account by its alias."""
        self._ensure_loaded()
        for acc in self._accounts:
            if acc.alias and acc.alias.lower() == alias.lower():
                return acc
        return None

    def get_by_username(self, username: str) -> Account | None:
        """Find an account by username."""
        self._ensure_loaded()
        for acc in self._accounts:
            if acc.username.lower() == username.lower():
                return acc
        return None

    def get_by_tag(self, tag: str) -> list[Account]:
        """Get all accounts with a specific tag."""
        self._ensure_loaded()
        return [acc for acc in self._accounts if acc.has_tag(tag)]

    def get_default(self) -> Account | None:
        """Get the first available account (default)."""
        self._ensure_loaded()
        if self._accounts:
            return self._accounts[0]
        return None


account_registry = AccountRegistry()
"""The shared registry, loaded from the environment and ``accounts.json`` on first use."""

__all__ = ["Account", "AccountRegistry", "account_registry"]
