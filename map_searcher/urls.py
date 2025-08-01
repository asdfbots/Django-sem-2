from django.contrib import admin
from django.urls import path
from .views import redis_ping, user_rank, map_json, scores_json, cache_test, index
from .cookies import set_cookie

urlpatterns = [path('', index, name = "index"),
                path('redis-check/', redis_ping),
               path('user_rank/', user_rank, name='user_rank'),
               path('map/', map_json, name='map'),
               path('score_json/', scores_json, name='scores_json'),
               path('cookie/', set_cookie, name = "set_cookie"),
               path('cache/', cache_test, name="cachetest")]