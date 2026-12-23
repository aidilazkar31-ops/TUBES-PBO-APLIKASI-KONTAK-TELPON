"""Pengaturan aplikasi yang disimpan di file config.json."""

import json
from dataclasses import asdict, fields
from pathlib import Path

from database import DatabaseConfig

CONFIG_FILE = Path(__file__).resolve().parent / "config.json"


class SettingsError(Exception):
    """File config.json tidak dapat dibaca atau disimpan."""


class AppSettings:
    """Baca dan simpan pengaturan aplikasi."""

    VIEWS = {"list": "Daftar", "grid": "Kartu"}
    MAX_LENGTH = 60

    def __init__(self, path=CONFIG_FILE):
        self.__path = Path(path)
        self.user_name = "Admin"
        self.user_role = "Administrator"
        self.default_view = "list"
        self.database = DatabaseConfig()
        self.__load()

    @property
    def initials(self):
        words = self.user_name.split()
        return "".join(word[0] for word in words[:1] + words[1:][-1:]).upper()

    def update_profile(self, user_name, user_role, default_view):
        """Ganti profil dan tampilan. Isian kosong kembali ke nilai awal."""
        self.user_name = self.__clean(user_name) or "Admin"
        self.user_role = self.__clean(user_role) or "Administrator"
        if default_view in self.VIEWS:
            self.default_view = default_view

    def create_file_if_missing(self):
        """Buat config.json agar pengguna dapat mengisi data koneksi MySQL."""
        if not self.__path.exists():
            self.save()

    def save(self):
        data = {
            "user_name": self.user_name,
            "user_role": self.user_role,
            "default_view": self.default_view,
            "database": asdict(self.database),
        }
        try:
            self.__path.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                                   encoding="utf-8")
        except OSError as error:
            raise SettingsError(f"config.json tidak dapat disimpan: {error}") from error

    def __clean(self, value):
        return " ".join(str(value or "").split())[:self.MAX_LENGTH]

    def __load(self):
        if not self.__path.exists():
            return
        try:
            # utf-8-sig juga menerima file yang disimpan oleh Notepad.
            data = json.loads(self.__path.read_text(encoding="utf-8-sig"))
            self.update_profile(data.get("user_name"), data.get("user_role"),
                                data.get("default_view"))
            known = {field.name for field in fields(DatabaseConfig)}
            saved = {key: value for key, value in data.get("database", {}).items()
                     if key in known}
            saved["port"] = int(saved.get("port", DatabaseConfig.port))
            self.database = DatabaseConfig(**saved)
        except (OSError, ValueError, TypeError, AttributeError) as error:
            raise SettingsError(f"Isi config.json salah: {error}") from error
