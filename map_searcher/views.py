from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django_redis import get_redis_connection
from .cache import get_cache, update_cache_keep_ttl
from .redis_keys import (
    generate_disjoint_ranges_no_overlap,
    create_range_keys,
    find_cache_key_for_number,
    RANGES,
)
from .utils import get_rank_by_name, get_maps_by_sr, get_avg_play
from django.contrib import messages
import json


# Create your views here.
def redis_ping(request):
    try:
        r = get_redis_connection("default")
        pong = r.ping()
        return JsonResponse({"redis": "connected", "ping": "pong"})
    except Exception as e:
        return JsonResponse({"redis": "error", "message": str(e)}, status=500)


def user_rank(request):
    username = request.GET.get("username")
    get_rank_by_name(username)
    return render(request, "user_rank.html")


def serialize_beatmap(eb):

    # Если eb.mode — это GameMode, получить числовое значение:
    mode_num = eb.mode.value if hasattr(eb.mode, "value") else int(eb.mode)
    return {
        "beatmap_id": eb.beatmap.id,
        "beatmapset_id": eb.beatmapset_id,
        "difficulty_rating": eb.difficulty_rating,
        "version": eb.version,
        "mode": mode_num,
        "cover_id": eb.cover_url,
        "combo": eb.max_combo,
        "length": eb.total_length,
        "bpm": eb.bpm,
        "ar": eb.ar,
        "cs": eb.cs,
        "od": eb.accuracy,
        "hp": eb.drain,
    }


def scores_json(request):
    scores = get_avg_play("mrekk")
    if scores["accuracy"] < 0.85:
        min_sr = scores["accuracy"] - 0.8
        max_sr = scores["accuracy"] - 0.3
        return JsonResponse(
            {
                "filter": f"{scores['difficulty_rating']}: too hard for you ({scores['accuracy']}%)"
            }
        )
    elif scores["accuracy"] > 0.97:
        min_sr = scores["accuracy"] + 0.9
        max_sr = scores["accuracy"] + 0.4
        return JsonResponse(
            {
                "filter": f"{scores['difficulty_rating']}: too easy for you ({scores['accuracy']}%) (you grinding map leaderbords?)"
            }
        )
    elif scores["accuracy"] > 0.92:
        min_sr = scores["accuracy"] - 0.8
        max_sr = scores["accuracy"] + 0.8
        return JsonResponse(
            {
                "filter": f"{scores['difficulty_rating']} it's comfort level for you ({scores['accuracy']*100:.2f}%)"
            }
        )
    return JsonResponse({"scores": scores})


def cache_test(request):
    username = "MarisaCheese"
    user_rank = get_rank_by_name(username)
    try:
        generate_disjoint_ranges_no_overlap()
        create_range_keys()
        cached = get_cache("mykey")
        get_cache("key")
        if cached is not None:
            data = json.loads(cached)
            key = find_cache_key_for_number(user_rank)
            return JsonResponse({"cached_value": data, "key": key})

        # 2. Если нет в кэше — делаем запрос
        maps = map_json(request, username=username)
        maps_str = maps.content
        maps_bytes = maps_str  # байты
        key = find_cache_key_for_number(user_rank)
        update_cache_keep_ttl(key=key, new_value=maps_str)

        # 4. Декодируем и возвращаем
        data = json.loads(maps_bytes)
        user_rank = get_rank_by_name("MarisaCheese")
        key = find_cache_key_for_number(user_rank)
        return JsonResponse({"cached_value": data, "key": key})

    except Exception as e:
        return JsonResponse({"redis": "error", "message": str(e)}, status=500)


# ________________________________________main_block____________________________________


def map_json(request, username):
    if username != None:
        scores = get_avg_play(username=username)
        min_sr = scores["difficulty_rating"] - 1
        max_sr = scores["difficulty_rating"] + 1
        maps = get_maps_by_sr(min_sr=min_sr, max_sr=max_sr)

        serialized = [serialize_beatmap(m) for m in maps]
        return JsonResponse({"Maps": serialized})
    else:
        maps = get_maps_by_sr()
        serialized = [serialize_beatmap(m) for m in maps]
        return JsonResponse({"Maps": serialized})


def index(request):
    try:
        response = redirect("index")
        # 0. Тест запроса до
        if request.method == "POST":
            try:
                username = request.POST.get("username")  # редирект на GET

                userrank = get_rank_by_name(username)
                key = find_cache_key_for_number(userrank)
                print(userrank)
                print(key)
                response.set_cookie("username", username, max_age=3600 * 24 * 30)
                response.set_cookie("key", key, max_age=3600)
            except Exception as e:
                messages.error(request, "Invalid username. Please try again.")
                return redirect("index")
            return response

        # 2. Если нет в кэше — делаем запрос
        key = request.COOKIES.get("key", None)
        username = request.COOKIES.get("username", None)
        print(username)
        if key != None:
            cached = get_cache(key=key)
            if cached == "empty":
                maps = map_json(request, username=username)
                maps_bytes = maps.content  # байты
                # 3. Сохраняем в кэш
                update_cache_keep_ttl(key=key, new_value=maps_bytes)

        elif username != None:
            userrank = get_rank_by_name(username)
            key = find_cache_key_for_number(userrank)
            response.set_cookie("key", key, max_age=3600)
            return response
        else:
            return render(request, "index.html", {"error": "error"})

        userrank = get_rank_by_name(username)
        key = request.COOKIES.get("key", None)
        cached = get_cache(key)
        if cached != "empty":
            data = json.loads(cached)
            return render(
                request, "index.html", {"cached_value": data, "username": username}
            )

        # 4. Декодируем и возвращаем
        data = json.loads(maps_bytes)

        response = render(
            request, "index.html", {"username": username, "cached_value": data}
        )
        if username is not None and request.method == "POST":
            response.set_cookie("username", username, max_age=3600 * 24 * 30)
        return response
    except Exception as e:
        return JsonResponse(
            {
                "redis": "error",
                "message": str(e),
                "recomendation": "check username please",
            },
            status=500,
        )
