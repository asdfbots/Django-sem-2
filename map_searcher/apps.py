from django.apps import AppConfig


class MapSearcherConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'map_searcher'

def ready(self):
    # 
    from . import oss_api_patch