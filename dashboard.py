"""Halaman Dashboard: statistik kontak dan data terbaru."""

from base_page import BasePage


class Dashboard(BasePage):
    """Mengatur tampilan dashboard dan statistik."""

    TITLE = "Dashboard"
    ENDPOINT = "dashboard"
    TEMPLATE = "dashboard.html"
    RECENT_LIMIT = 5

    def get_context(self):
        statistics = self.manager.get_statistics()
        return {
            "statistics": statistics,
            "active_percent": self.__percent(statistics["active"], statistics["total"]),
            "recent_contacts": self.manager.get_recent_contacts(self.RECENT_LIMIT),
            "activities": self.manager.get_activities(self.RECENT_LIMIT),
        }

    @staticmethod
    def __percent(part, total):
        return round(part * 100 / total) if total else 0
