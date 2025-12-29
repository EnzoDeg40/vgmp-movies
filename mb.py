import requests
from requests.exceptions import RequestException
from PIL import Image
from io import BytesIO


def get_release_cover(release_id: str) -> str:
    url = f"https://coverartarchive.org/release/{release_id}/front"
    headers = {"User-Agent": "MyOSTApp/1.0 ( contact@edstudio.fr )"}

    try:
        r = requests.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        # L'URL finale de la couverture est dans r.url
        return r.url
    except RequestException as e:
        print(f"Aucune cover trouvée : {e}")
        return ""


def download_cover(release_id: str, output_dir: str="dl") -> str:
    cover_url = get_release_cover(release_id)
    if not cover_url:
        return ""

    try:
        r = requests.get(cover_url, timeout=10)
        r.raise_for_status()
        
        # Ouvrir l'image et la redimensionner
        img = Image.open(BytesIO(r.content))
        img.thumbnail((512, 512), Image.Resampling.LANCZOS)
        
        file_path = f"{output_dir}/{release_id}_cover.jpg"
        img.save(file_path, "JPEG")
        return file_path
    except RequestException as e:
        print(f"Erreur lors du téléchargement de la cover : {e}")
        return ""
    except Exception as e:
        print(f"Erreur lors du traitement de l'image : {e}")
        return ""


def get_release(release_id: str) -> dict[str, list[str]]:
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

    print(f"Album: {data['title']}")
    tracks = []
    for medium in data.get("media", []):
        for track in medium.get("tracks", []):
            title = track['recording']["title"]
            artists = [credit['name'] for credit in track.get('artist-credit', [])]
            tracks.append(f"{title} - {', '.join(artists)}")
    
    return {
        "album_title": data['title'],
        "tracks": tracks,
    }
