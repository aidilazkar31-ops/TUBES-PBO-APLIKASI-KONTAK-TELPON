"""Model data: class abstrak Person dan class turunannya, Contact."""

import re
from abc import ABC, abstractmethod


class ValidationError(Exception):
    """Kesalahan saat nilai sebuah field tidak valid."""


class ContactFormError(Exception):
    """Kumpulan kesalahan form: {nama field: pesan}."""

    def __init__(self, errors):
        super().__init__("Form kontak belum benar.")
        self.errors = errors


class Person(ABC):
    """Abstraksi data dasar seseorang.

    Class ini tidak dapat dibuat menjadi object secara langsung.
    Setiap class turunan wajib mengisi method summary().
    """

    _EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s.]+(\.[^@\s.]+)+$")
    _PHONE_PATTERN = re.compile(r"^\+?[\d\s().-]+$")

    def __init__(self, name, email, phone):
        # Penugasan ini melewati setter, sehingga nilai selalu diperiksa.
        self.name = name
        self.email = email
        self.phone = phone

    @staticmethod
    def _clean_text(value, label, max_length, required=False):
        text = " ".join(str(value or "").split())
        if required and not text:
            raise ValidationError(f"{label} wajib diisi.")
        if len(text) > max_length:
            raise ValidationError(f"{label} maksimal {max_length} karakter.")
        return text

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        self.__name = self._clean_text(value, "Nama", 100, required=True)

    @property
    def email(self):
        return self.__email

    @email.setter
    def email(self, value):
        email = self._clean_text(value, "Email", 150, required=True)
        if not self._EMAIL_PATTERN.match(email):
            raise ValidationError("Format email salah. Contoh: nama@email.com")
        self.__email = email

    @property
    def phone(self):
        return self.__phone

    @phone.setter
    def phone(self, value):
        phone = self._clean_text(value, "Nomor telepon", 30, required=True)
        digit_count = sum(char.isdigit() for char in phone)
        if not self._PHONE_PATTERN.match(phone) or not 6 <= digit_count <= 15:
            raise ValidationError("Isi 6 sampai 15 angka. Contoh: 0812-3456-7890")
        self.__phone = phone

    @property
    def initials(self):
        """Satu atau dua huruf awal nama untuk avatar."""
        words = self.name.split()
        letters = words[0][0] + (words[-1][0] if len(words) > 1 else "")
        return letters.upper()

    @abstractmethod
    def summary(self):
        """Kembalikan ringkasan singkat orang ini."""


class Contact(Person):
    """Satu kontak. Satu object Contact mewakili satu baris tabel contacts."""

    ACTIVE = "Active"
    INACTIVE = "Inactive"
    STATUSES = (ACTIVE, INACTIVE)
    FIELDS = ("name", "company", "position", "email", "phone", "status")

    def __init__(self, name, company, position, email, phone,
                 status=ACTIVE, contact_id=None):
        super().__init__(name, email, phone)
        self.company = company
        self.position = position
        self.status = status
        self.__id = contact_id

    @classmethod
    def from_row(cls, row):
        """Buat object Contact dari satu baris hasil query (dictionary)."""
        return cls(
            name=row["name"],
            company=row["company"],
            position=row["position"],
            email=row["email"],
            phone=row["phone"],
            status=row["status"],
            contact_id=row["id"],
        )

    @classmethod
    def from_form(cls, data, contact_id=None):
        """Buat object Contact dari isian form.

        Method ini memeriksa semua field, sehingga pengguna melihat
        seluruh kesalahan sekaligus.
        """
        contact = cls.__new__(cls)
        errors = {}
        for field in cls.FIELDS:
            try:
                setattr(contact, field, data.get(field))
            except ValidationError as error:
                errors[field] = str(error)
        if errors:
            raise ContactFormError(errors)
        contact.__id = contact_id
        return contact

    @property
    def id(self):
        """ID dari database. Nilai ini hanya dapat dibaca."""
        return self.__id

    @property
    def company(self):
        return self.__company

    @company.setter
    def company(self, value):
        self.__company = self._clean_text(value, "Perusahaan", 100)

    @property
    def position(self):
        return self.__position

    @position.setter
    def position(self, value):
        self.__position = self._clean_text(value, "Jabatan", 100)

    @property
    def status(self):
        return self.__status

    @status.setter
    def status(self, value):
        if value not in self.STATUSES:
            raise ValidationError("Status harus Active atau Inactive.")
        self.__status = value

    @property
    def is_active(self):
        return self.status == self.ACTIVE

    def summary(self):
        parts = [part for part in (self.position, self.company) if part]
        return " - ".join(parts) or self.email

    def to_tuple(self):
        """Nilai kolom dengan urutan yang sama dengan query INSERT dan UPDATE."""
        return tuple(getattr(self, field) for field in self.FIELDS)

    def to_dict(self):
        """Data kontak untuk JavaScript."""
        return {"id": self.id, **dict(zip(self.FIELDS, self.to_tuple()))}
