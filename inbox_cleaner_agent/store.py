from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import json
import base64
import os
from cryptography.fernet import Fernet


SECURE_DIR = Path(os.environ.get("INBOX_AGENT_SECURE_DIR", "/workspace/.secure_store"))
SECURE_DIR.mkdir(parents=True, exist_ok=True)

KEY_PATH = SECURE_DIR / ".key"
def _get_fernet() -> Optional[Fernet]:
    try:
        if not KEY_PATH.exists():
            KEY_PATH.write_bytes(Fernet.generate_key())
        key = KEY_PATH.read_bytes()
        return Fernet(key)
    except Exception:
        return None


@dataclass
class SecureStore:
    base_dir: Path

    @staticmethod
    def default() -> "SecureStore":
        return SecureStore(base_dir=SECURE_DIR)

    def _path(self, name: str) -> Path:
        return self.base_dir / name

    def write_secret(self, name: str, value: str) -> None:
        data = value.encode("utf-8")
        f = _get_fernet()
        if f is not None:
            token = f.encrypt(data)
            self._path(name).write_bytes(token)
            return
        # Fallback obfuscation if crypto unavailable
        encoded = base64.urlsafe_b64encode(data)
        self._path(name).write_bytes(encoded)

    def read_secret(self, name: str) -> Optional[str]:
        p = self._path(name)
        if not p.exists():
            return None
        raw = p.read_bytes()
        # Try decrypt
        f = _get_fernet()
        if f is not None:
            try:
                decoded = f.decrypt(raw)
                return decoded.decode("utf-8")
            except Exception:
                pass
        # Fallback decode
        try:
            decoded = base64.urlsafe_b64decode(raw)
            return decoded.decode("utf-8")
        except Exception:
            return None
