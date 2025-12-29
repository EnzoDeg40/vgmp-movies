import requests
from requests.exceptions import RequestException

def get_release(release_id: str) -> list[str]:
    headers = {"User-Agent": "MyOSTApp/1.0 ( contact@edstudio.fr )"}
    url = f"https://musicbrainz.org/ws/2/release/{release_id}"
    params = {"inc": "recordings+artist-credits", "fmt": "json"}

    try:
        r = requests.get(url, headers=headers, params=params, timeout=10)
        r.raise_for_status() # raises an exception if status != 200
        
        data = r.json()
    except RequestException as e:
        print(f"Erreur lors de la requête : {e}")
        return []

    tracks = []
    for medium in data.get("media", []):
        for track in medium.get("tracks", []):
            title = track['recording']["title"]
            artists = [credit['name'] for credit in track.get('artist-credit', [])]
            tracks.append(f"{title} - {', '.join(artists)}")
    return tracks
