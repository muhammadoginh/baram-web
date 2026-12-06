from .models import SiteSetting


def site(request):
    """Sediakan `site` (pengaturan) ke semua template."""
    return {"site": SiteSetting.load()}
