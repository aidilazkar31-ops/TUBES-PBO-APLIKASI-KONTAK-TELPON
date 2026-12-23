"""Class abstrak untuk semua halaman web."""

from abc import ABC, abstractmethod

from flask import g, render_template
from flask.views import View

from database import DatabaseError


class BasePage(View, ABC):
    """Kerangka halaman. Setiap halaman turunan hanya menyiapkan datanya."""

    TITLE = ""
    ENDPOINT = ""
    TEMPLATE = ""

    @property
    def manager(self):
        return g.manager

    @property
    def settings(self):
        return g.settings

    @abstractmethod
    def get_context(self):
        """Kembalikan dictionary berisi data untuk template."""

    def dispatch_request(self):
        """Flask memanggil method ini saat pengguna membuka halaman."""
        try:
            context = self.get_context()
        except DatabaseError as error:
            return render_template("error.html", page=self, message=str(error)), 503
        return render_template(self.TEMPLATE, page=self, **context)
