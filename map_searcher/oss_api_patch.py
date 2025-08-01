from ossapi.models import Beatmapset, Beatmap

class ExtendedBeatmap:
    def __init__(self, beatmap: Beatmap, cover_url: str, beatmapset_id: int):
        self.beatmap = beatmap
        self.cover_url = cover_url
        self.beatmapset_id = beatmapset_id
    def __getattr__(self, name):
        return getattr(self.beatmap, name)

Beatmapset.extended_beatmaps = property(lambda self: [] if not self.beatmaps else [ExtendedBeatmap(b, self.covers.cover, self.id) for b in self.beatmaps])

