# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.1/howto/static-files/

from project.settings.environment import BASE_DIR

STATICFILES_DIRS = [BASE_DIR / "base_static"]

STATIC_URL = "static/"
STATIC_ROOT = (
    BASE_DIR / "static"  # where django will store all the static files of the project
)

MEDIA_URL = "media/"
MEDIA_ROOT = (
    BASE_DIR / "media"  # where django will store all the static files of the project
)
