"""Logika aplikasi: tambah, tampil, edit, hapus, cari, dan filter kontak."""

from contact import Contact
from database import DatabaseError


class ContactNotFoundError(DatabaseError):
    """Kontak tidak ada, misalnya karena sudah dihapus di tab lain."""


class ContactManager:
    """Penghubung antara halaman web dan database.

    Halaman web tidak menulis SQL. Halaman hanya memanggil method di class ini.
    """

    def __init__(self, database):
        self.__database = database

    # ---------- Create ----------

    def add_contact(self, contact):
        """Simpan kontak baru dan kembalikan ID dari database."""
        with self.__database.transaction():
            _, new_id = self.__database.execute(
                "INSERT INTO contacts (name, company, position, email, phone, status) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                contact.to_tuple(),
            )
            self.__log("Add", contact)
        return new_id

    # ---------- Read ----------

    def get_contacts(self, search="", status=None, limit=None, offset=0):
        """Ambil kontak yang cocok, urut berdasarkan nama."""
        where, params = self.__build_where(search, status)
        query = f"SELECT * FROM contacts{where} ORDER BY name, id"
        if limit is not None:
            query += " LIMIT %s OFFSET %s"
            params += [limit, offset]
        return [Contact.from_row(row)
                for row in self.__database.fetch_all(query, params)]

    def count_contacts(self, search="", status=None):
        where, params = self.__build_where(search, status)
        row = self.__database.fetch_one(
            f"SELECT COUNT(*) AS total FROM contacts{where}", params)
        return row["total"]

    def get_contact(self, contact_id):
        row = self.__database.fetch_one(
            "SELECT * FROM contacts WHERE id = %s", (contact_id,))
        return Contact.from_row(row) if row else None

    def get_recent_contacts(self, limit=5):
        rows = self.__database.fetch_all(
            "SELECT * FROM contacts ORDER BY id DESC LIMIT %s", (limit,))
        return [Contact.from_row(row) for row in rows]

    def get_statistics(self):
        """Kembalikan jumlah kontak: total, active, dan inactive."""
        rows = self.__database.fetch_all(
            "SELECT status, COUNT(*) AS total FROM contacts GROUP BY status")
        counts = {row["status"]: row["total"] for row in rows}
        active = counts.get(Contact.ACTIVE, 0)
        inactive = counts.get(Contact.INACTIVE, 0)
        return {"total": active + inactive, "active": active, "inactive": inactive}

    def get_activities(self, limit=30):
        return self.__database.fetch_all(
            "SELECT action, contact_name, detail, created_at FROM activities "
            "ORDER BY id DESC LIMIT %s", (limit,))

    # ---------- Update ----------

    def update_contact(self, contact):
        """Simpan perubahan kontak yang sudah ada."""
        with self.__database.transaction():
            matched, _ = self.__database.execute(
                "UPDATE contacts SET name = %s, company = %s, position = %s, "
                "email = %s, phone = %s, status = %s WHERE id = %s",
                contact.to_tuple() + (contact.id,),
            )
            self.__require_match(matched)
            self.__log("Edit", contact)

    # ---------- Delete ----------

    def delete_contact(self, contact_id):
        """Hapus satu kontak berdasarkan ID. Kembalikan data kontak itu."""
        with self.__database.transaction():
            contact = self.get_contact(contact_id)
            self.__require_match(contact is not None)
            self.__database.execute(
                "DELETE FROM contacts WHERE id = %s", (contact_id,))
            self.__log("Delete", contact)
        return contact

    # ---------- Fungsi internal ----------

    @staticmethod
    def __require_match(matched):
        if not matched:
            raise ContactNotFoundError("Kontak ini sudah tidak ada di database.")

    def __log(self, action, contact):
        self.__database.execute(
            "INSERT INTO activities (action, contact_name, detail) VALUES (%s, %s, %s)",
            (action, contact.name, contact.summary()[:255]),
        )

    @staticmethod
    def __build_where(search, status):
        """Susun klausa WHERE. Semua nilai memakai parameter, bukan teks SQL."""
        conditions, params = [], []
        keyword = search.strip()
        if keyword:
            # Tanda ! membuat karakter % dan _ dicari sebagai teks biasa.
            for char in "!%_":
                keyword = keyword.replace(char, "!" + char)
            conditions.append("(name LIKE %s ESCAPE '!' OR company LIKE %s ESCAPE '!' "
                              "OR email LIKE %s ESCAPE '!')")
            params += [f"%{keyword}%"] * 3
        if status:
            conditions.append("status = %s")
            params.append(status)
        where = " WHERE " + " AND ".join(conditions) if conditions else ""
        return where, params
