"""Endpoint JSON yang dipanggil oleh JavaScript untuk mengubah data."""

from flask import g, request
from flask.views import MethodView

from contact import Contact


class ContactApi(MethodView):
    """Operasi Create, Update, dan Delete untuk kontak."""

    def post(self):
        contact = Contact.from_form(request.get_json())
        new_id = g.manager.add_contact(contact)
        return {"id": new_id, "message": f"{contact.name} ditambahkan."}, 201

    def put(self, contact_id):
        contact = Contact.from_form(request.get_json(), contact_id)
        g.manager.update_contact(contact)
        return {"message": f"Perubahan {contact.name} disimpan."}

    def delete(self, contact_id):
        contact = g.manager.delete_contact(contact_id)
        return {"message": f"{contact.name} dihapus."}


class SettingsApi(MethodView):
    """Menyimpan profil dan tampilan awal."""

    def put(self):
        data = request.get_json()
        g.settings.update_profile(data.get("user_name"), data.get("user_role"),
                                  data.get("default_view"))
        g.settings.save()
        return {"message": "Pengaturan disimpan."}


class DatabaseApi(MethodView):
    """Membuat database, tabel, dan data contoh dari file SQL."""

    def put(self):
        g.database.initialize()
        return {"message": "Database siap dipakai."}
