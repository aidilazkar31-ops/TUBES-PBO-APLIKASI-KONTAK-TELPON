"""Halaman Contacts, Activity, dan Settings."""

from flask import request

from base_page import BasePage
from contact import Contact
from database import DatabaseError


class ContactsPage(BasePage):
    """Daftar kontak dengan search, filter, dan pilihan tampilan."""

    TITLE = "Contacts"
    ENDPOINT = "contacts"
    TEMPLATE = "contacts.html"
    PAGE_SIZE = 10

    def get_context(self):
        keyword = request.args.get("q", "").strip()
        status = request.args.get("status")
        if status not in Contact.STATUSES:
            status = None
        view = request.args.get("view")
        if view not in self.settings.VIEWS:
            view = self.settings.default_view

        matched = self.manager.count_contacts(keyword, status)
        page_count = max(1, -(-matched // self.PAGE_SIZE))
        number = request.args.get("page", 1, type=int)
        number = max(1, min(number, page_count))
        offset = (number - 1) * self.PAGE_SIZE
        contacts = self.manager.get_contacts(keyword, status, self.PAGE_SIZE, offset)
        return {
            "contacts": contacts,
            "total": self.manager.count_contacts(),
            "matched": matched,
            "first": offset + 1 if contacts else 0,
            "last": offset + len(contacts),
            "number": number,
            "page_count": page_count,
            "view": view,
            "status": status,
            "keyword": keyword,
            "statuses": Contact.STATUSES,
            # Dipakai oleh tautan filter, tampilan, dan nomor halaman.
            "query": {"q": keyword or None, "status": status,
                      "view": request.args.get("view")},
        }


class ActivityPage(BasePage):
    """Riwayat perubahan kontak, dari yang terbaru."""

    TITLE = "Activity"
    ENDPOINT = "activity"
    TEMPLATE = "activity.html"
    LIMIT = 50

    def get_context(self):
        return {"activities": self.manager.get_activities(self.LIMIT),
                "limit": self.LIMIT}


class SettingsPage(BasePage):
    """Pengaturan profil, tampilan awal, dan status koneksi database."""

    TITLE = "Settings"
    ENDPOINT = "settings"
    TEMPLATE = "settings.html"

    def get_context(self):
        # Halaman ini tetap terbuka walaupun database bermasalah.
        try:
            self.manager.count_contacts()
            database_error = None
        except DatabaseError as error:
            database_error = str(error)
        return {"database_error": database_error}
