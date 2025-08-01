from statistics import mean
from ossapi import  Ossapi, ScoreType
import os
from dotenv import load_dotenv
from .oss_api_patch import ExtendedBeatmap
load_dotenv()

api = Ossapi(os.getenv("OSU_CLIENT_ID"), os.getenv("OSU_SECRET")) #получаем апи

def get_rank_by_name(username): #получаем ранк юзера по его нику
    current_rank = api.user(username, mode='osu').rankHistory.data[-1] #обращается к апи что бы получить ранк игрока
    return (current_rank)

def get_avg_play(username):
    if username != None:
        user_id = api.user(username).id #получаем айди игрока по нику
        best_scores = api.user_scores(user_id, type=ScoreType.BEST, limit=30) # получает 30 сокоров и усредяем
        # sorted_by_date = sorted(best_scores, key=lambda s: s.ended_at, reverse=True)
        scores_info = {
                "difficulty_rating": mean(score.beatmap.difficulty_rating for score in best_scores),
                "accuracy": mean(score.accuracy for score in best_scores)
            }
        
        # print(score.beatmap.accuracy for score in best_scores)
        # print(type(lastscores))
        # print(len(lastscores))
        return scores_info
    else:
        return None


def get_maps_by_sr(
    mode=None,
    genre=None,
    language=None,
    min_sr=0.0,
    max_sr=15.0,
    min_length=0,
    max_length=3600,
    min_bpm=0,
    max_bpm=300,
    min_ar=0.0,
    max_ar=11.0,
    min_od=0.0,
    max_od=11.0,
    min_hp=0.0,
    max_hp=11.0,
    min_cs=0.0,
    max_cs=11.0
):
    map_list = api.search_beatmapsets() #обращаемся к апи за картами
    # print(map_list)
    selected_beatmaps = []
    for beatmapset in map_list.beatmapsets:
        for beatmap in beatmapset.extended_beatmaps: #фильтруем
            if (
                (min_sr <= beatmap.difficulty_rating <= max_sr) and
                (min_length <= beatmap.total_length <= max_length) and
                (min_bpm <= beatmap.bpm <= max_bpm) and
                (min_ar <= beatmap.ar <= max_ar) and
                (min_od <= beatmap.accuracy <= max_od) and
                (min_hp <= beatmap.drain <= max_hp) and
                (min_cs <= beatmap.cs <= max_cs)
            ):
                selected_beatmaps.append(beatmap)

    return selected_beatmaps




# print(get_maps_by_sr(0, 12, 3, 3.1))

# print(get_last_scores("Arkinght"))
# print(get_rank_by_name('Arkinght'))