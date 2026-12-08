import pytest
from django.conf import settings


@pytest.fixture(autouse=True)
def disable_debug_toolbar(settings):
    settings.MIDDLEWARE = [
        middleware
        for middleware in settings.MIDDLEWARE
        if middleware != "debug_toolbar.middleware.DebugToolbarMiddleware"
    ]