"""Lapisan database: konfigurasi, class abstrak, dan koneksi MySQL."""

from abc import ABC, abstractmethod
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import mysql.connector
from mysql.connector import errorcode
from mysql.connector.constants import ClientFlag

DEFAULT_DATABASE = "contact_management"
SQL_FILE = Path(__file__).resolve().parent / "database" / "contact_management.sql"


class DatabaseError(Exception):
    """Kesalahan database dengan pesan yang mudah dimengerti pengguna."""


@dataclass(frozen=True)
class DatabaseConfig:
    """Data koneksi MySQL. Nilai awal cocok untuk instalasi XAMPP."""

    host: str = "127.0.0.1"
    port: int = 3306
    user: str = "root"
    password: str = ""
    database: str = DEFAULT_DATABASE


class BaseDatabase(ABC):
    """Kontrak untuk setiap jenis database.

    ContactManager hanya memakai method di class ini. Karena itu,
    ContactManager tidak perlu tahu detail driver MySQL.
    """

    @abstractmethod
    def connect(self):
        """Buka koneksi."""

    @abstractmethod
    def close(self):
        """Tutup koneksi."""

    @abstractmethod
    def fetch_all(self, query, params=()):
        """Jalankan SELECT dan kembalikan daftar dictionary."""

    @abstractmethod
    def execute(self, query, params=()):
        """Jalankan INSERT, UPDATE, atau DELETE. Kembalikan (rowcount, lastrowid)."""

    @abstractmethod
    def transaction(self):
        """Context manager: semua query berhasil, atau semua dibatalkan."""

    def fetch_one(self, query, params=()):
        rows = self.fetch_all(query, params)
        return rows[0] if rows else None


class Database(BaseDatabase):
    """Koneksi dan operasi database MySQL.

    Setiap permintaan web memakai satu object Database sendiri.
    Koneksi baru terbuka saat query pertama dijalankan.
    """

    def __init__(self, config):
        self.__config = config
        self.__connection = None

    @property
    def config(self):
        return self.__config

    # ---------- Koneksi ----------

    def connect(self):
        self.close()
        self.__connection = self.__open(self.__config.database)

    def close(self):
        if self.__connection is not None:
            try:
                self.__connection.close()
            except mysql.connector.Error:
                pass  # Server sudah memutus koneksi.
            self.__connection = None

    def initialize(self):
        """Buat database, tabel, dan data contoh dari file SQL."""
        self.close()
        try:
            script = SQL_FILE.read_text(encoding="utf-8")
        except OSError as error:
            raise DatabaseError(f"File SQL tidak dapat dibaca: {SQL_FILE}") from error
        script = script.replace(f"`{DEFAULT_DATABASE}`", f"`{self.__config.database}`")
        lines = [line for line in script.splitlines()
                 if not line.strip().startswith("--")]
        statements = [part.strip() for part in "\n".join(lines).split(";")]

        connection = self.__open(database=None)
        try:
            cursor = connection.cursor()
            for statement in filter(None, statements):
                cursor.execute(statement)
            cursor.close()
        except mysql.connector.Error as error:
            raise DatabaseError(self.__explain(error)) from error
        finally:
            connection.close()

    def __open(self, database):
        options = {
            "host": self.__config.host,
            "port": self.__config.port,
            "user": self.__config.user,
            "password": self.__config.password,
            "charset": "utf8mb4",
            # Collation ini ada di MySQL 5.7, MySQL 8, dan MariaDB (XAMPP).
            "collation": "utf8mb4_unicode_ci",
            "autocommit": True,
            "connection_timeout": 5,
            "use_pure": True,
            # UPDATE tanpa perubahan nilai tetap menghitung baris yang cocok.
            "client_flags": [ClientFlag.FOUND_ROWS],
        }
        if database:
            options["database"] = database
        try:
            return mysql.connector.connect(**options)
        except mysql.connector.Error as error:
            raise DatabaseError(self.__explain(error)) from error

    def __ensure_connection(self):
        if self.__connection is None:
            self.connect()

    # ---------- Query ----------

    def fetch_all(self, query, params=()):
        return self.__run(query, params, lambda cursor: cursor.fetchall())

    def execute(self, query, params=()):
        return self.__run(query, params,
                          lambda cursor: (cursor.rowcount, cursor.lastrowid))

    def __run(self, query, params, read_result):
        self.__ensure_connection()
        try:
            cursor = self.__connection.cursor(dictionary=True)
            try:
                cursor.execute(query, params)
                return read_result(cursor)
            finally:
                cursor.close()
        except mysql.connector.Error as error:
            raise DatabaseError(self.__explain(error)) from error

    @contextmanager
    def transaction(self):
        self.__ensure_connection()
        try:
            self.__connection.start_transaction()
            yield
            self.__connection.commit()
        except mysql.connector.Error as error:
            self.__rollback()
            raise DatabaseError(self.__explain(error)) from error
        except BaseException:
            self.__rollback()
            raise

    def __rollback(self):
        try:
            self.__connection.rollback()
        except mysql.connector.Error:
            self.close()  # Koneksi rusak. Server membatalkan transaksi sendiri.

    # ---------- Pesan kesalahan ----------

    def __explain(self, error):
        config = self.__config
        if error.errno in (errorcode.CR_CONN_HOST_ERROR, errorcode.CR_CONNECTION_ERROR,
                           errorcode.CR_UNKNOWN_HOST):
            return (f"Server MySQL di {config.host}:{config.port} tidak merespons. "
                    "Jalankan MySQL, lalu periksa host dan port di config.json.")
        if error.errno in (errorcode.CR_SERVER_GONE_ERROR, errorcode.CR_SERVER_LOST):
            return "Koneksi ke server MySQL terputus. Coba lagi."
        if error.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            return (f"MySQL menolak pengguna '{config.user}'. "
                    "Periksa user dan password di config.json.")
        if error.errno in (errorcode.ER_BAD_DB_ERROR, errorcode.ER_NO_SUCH_TABLE):
            return (f"Database '{config.database}' belum siap. "
                    "Klik tombol Buat Database.")
        return f"Kesalahan MySQL: {error.msg or error}"
