"""A song on Spotify more than once keeps its earliest copy; a remix is a different song."""
from playlist_sync import matcher
from playlist_sync.spotify import Track
from playlist_sync.sync import remove_repeats, repeats


def t(tid, title, artist="Nelly"):
    return Track(tid, title, (artist,), 200_000)


def test_song_key_ignores_credits_and_remasters_but_not_versions():
    same = [("Big Poppa", "Big Poppa - 2007 Remaster"),
            ("Young, Wild & Free", "Young, Wild & Free (feat. Bruno Mars)"),
            ("STAY", "STAY (with Justin Bieber)"),
            ("Sweet Dreams (Are Made of This)", "Sweet Dreams (Are Made of This) - 2005 Remaster"),
            ("1999", "1999 - 2019 Remaster"), ("Purple Rain", "Purple Rain - Remastered 2015")]
    for a, b in same:
        assert matcher.song_key(a, "X") == matcher.song_key(b, "X"), (a, b)
    different = [("Hot In Herre", "Hot In Herre - Remix"), ("Tipsy", "Tipsy - Club Mix"),
                 ("I Got Five On It", "I Got Five On It Remix"), ("Hey Ya!", "Hey Ya! - Live"),
                 ("1999", "1999 - Edit")]
    for a, b in different:
        assert matcher.song_key(a, "X") != matcher.song_key(b, "X"), (a, b)
    assert matcher.song_key("Stan", "Eminem") != matcher.song_key("Stan", "Someone Else")


def test_earliest_copy_stays_and_remixes_are_not_repeats():
    tracks = [t("a", "E.I."), t("b", "Hot In Herre"), t("c", "E.I."), t("b", "Hot In Herre"),
              t("d", "Hot In Herre - Remix"), t("e", "Big Poppa - 2007 Remaster", "The Notorious B.I.G."),
              t("f", "Big Poppa", "The Notorious B.I.G.")]
    kept, dupes = repeats(tracks)
    assert [x.id for x in kept] == ["a", "b", "d", "e"]
    assert [(pos, x.id, at) for pos, x, at in dupes] == [(3, "c", 1), (4, "b", 2), (7, "f", 6)]


class FakeSpotify:
    """Spotify's remove takes out every copy of an id; add inserts at a position."""

    def __init__(self, ids):
        self.ids = list(ids)

    def remove_track(self, playlist_id, track_id):
        self.ids = [i for i in self.ids if i != track_id]

    def add_track(self, playlist_id, track_id, position):
        self.ids.insert(position, track_id)


def test_remove_repeats_leaves_each_song_once_in_order():
    tracks = [t("a", "E.I."), t("b", "Hot In Herre"), t("x", "Grillz"), t("c", "E.I."),
              t("b", "Hot In Herre"), t("d", "Hot In Herre - Remix"), t("b", "Hot In Herre")]
    sp = FakeSpotify([x.id for x in tracks])
    kept, dupes = repeats(tracks)
    remove_repeats(sp, "p", kept, dupes)
    assert sp.ids == ["a", "b", "x", "d"]
