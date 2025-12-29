import requests


def get_release(release_id: str) -> list[str]:
    headers = {
        "User-Agent": "MyOSTApp/1.0 ( contact@edstudio.fr )"
    }

    url = f"https://musicbrainz.org/ws/2/release/{release_id}"
    params = {
        "inc": "recordings+artist-credits",
        "fmt": "json"
    }

    r = requests.get(url, headers=headers, params=params)
    data = r.json()

    tracks = []

    for medium in data["media"]:
        for track in medium["tracks"]:
            title = track['recording']["title"]
            artists = []
            for credit in track['artist-credit']:
                artists.append(credit['name'])
            tracks.append(f"{title} - {', '.join(artists)}")

    return tracks
