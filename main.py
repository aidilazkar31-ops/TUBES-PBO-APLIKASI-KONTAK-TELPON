"""Titik awal aplikasi web Contact Management System."""

import os

from flask import Flask, g, render_template, request

from api import ContactApi, DatabaseApi, SettingsApi
from contact import ContactFormError
from contact_manager import ContactManager, ContactNotFoundError
from dashboard import Dashboard
from database import Database, DatabaseError
from pages import ActivityPage, ContactsPage, SettingsPage
from settings import CONFIG_FILE, AppSettings, SettingsError


class ContactApp:
    """Class utama. Class ini membuat dan menghubungkan semua object."""

    HOST = "127.0.0.1"  # Hanya komputer ini yang dapat membuka aplikasi.
    PAGES = {"/": Dashboard, "/activity": ActivityPage,
             "/contacts": ContactsPage, "/settings": SettingsPage}
    MONTHS = ("Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
              "Jul", "Agu", "Sep", "Okt", "Nov", "Des")

    def __init__(self, config_file=CONFIG_FILE):
        self.__config_file = config_file
        self.flask = Flask(__name__, static_folder="assets", static_url_path="/assets")
        self.flask.config["TRUSTED_HOSTS"] = ["127.0.0.1", "localhost"]
        self.flask.add_template_filter(self.format_time, "waktu")
        self.flask.context_processor(
            lambda: {"menu": self.PAGES.values(), "settings": g.get("settings")})
        self.flask.before_request(self.__open_request)
        self.flask.teardown_request(self.__close_request)
        self.__register_routes()
        self.__register_errors()

    def run(self, port):
        AppSettings(self.__config_file).create_file_if_missing()
        self.flask.run(host=self.HOST, port=port)

    @classmethod
    def format_time(cls, time):
        """Contoh hasil: 17 Des 2026, 13:52."""
        return f"{time.day} {cls.MONTHS[time.month - 1]} {time.year}, {time:%H:%M}"

    # ---------- Siklus permintaan ----------

    def __open_request(self):
        """Siapkan object untuk satu permintaan web."""
        if request.endpoint == "static":
            return
        # config.json dibaca setiap kali, jadi perubahan langsung berlaku.
        g.settings = AppSettings(self.__config_file)
        g.database = Database(g.settings.database)
        g.manager = ContactManager(g.database)

    @staticmethod
    def __close_request(_error):
        database = g.pop("database", None)
        if database is not None:
            database.close()

    # ---------- Alamat halaman dan API ----------

    def __register_routes(self):
        for url, page_class in self.PAGES.items():
            # Semua halaman memakai cara yang sama (polymorphism).
            self.flask.add_url_rule(url, view_func=page_class.as_view(page_class.ENDPOINT))
        contact_api = ContactApi.as_view("contact_api")
        self.flask.add_url_rule("/api/contacts", view_func=contact_api, methods=["POST"])
        self.flask.add_url_rule("/api/contacts/<int:contact_id>", view_func=contact_api,
                                methods=["PUT", "DELETE"])
        self.flask.add_url_rule("/api/settings", view_func=SettingsApi.as_view("settings_api"))
        self.flask.add_url_rule("/api/database", view_func=DatabaseApi.as_view("database_api"))

    def __register_errors(self):
        handle = self.flask.register_error_handler
        handle(ContactFormError, lambda error: (
            {"message": "Periksa field yang ditandai.", "errors": error.errors}, 422))
        handle(ContactNotFoundError, lambda error: ({"message": str(error)}, 404))
        handle(DatabaseError, lambda error: ({"message": str(error)}, 503))
        handle(SettingsError, self.__show_settings_error)
        handle(404, lambda _error: (
            render_template("message.html", title="Halaman tidak ditemukan",
                            message="Alamat ini tidak ada di aplikasi."), 404))

    @staticmethod
    def __show_settings_error(error):
        if request.path.startswith("/api/"):
            return {"message": str(error)}, 500
        return render_template("message.html", title="Pengaturan tidak dapat dibaca",
                               message=f"{error}. Perbaiki file itu, atau hapus file itu "
                                       "untuk memakai nilai awal."), 500


if __name__ == "__main__":
    ContactApp().run(port=int(os.environ.get("PORT", 8000)))
