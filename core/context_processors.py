from destinations.models import Destination

from .models import SiteSetting


def site(request):
    """Sediakan `site` (pengaturan) ke semua template."""
    return {"site": SiteSetting.load()}


def nav_destinations(request):
    """Daftar destinasi aktif untuk dropdown nav."""
    return {
        "nav_destinations": Destination.objects.filter(is_active=True)
        .only("name", "slug", "flag")
    }
