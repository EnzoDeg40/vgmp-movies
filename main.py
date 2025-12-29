import mb
import rich
import yt
import db
import api
from time import sleep
from tqdm import tqdm
import random
import os


music_id = "42cb9592-ef2b-4e9a-a66c-fcf52f4921c4"

print("Fetching release information to MusicBrainz...")
release_data = mb.get_release(music_id)
if not release_data:
    print("Failed to fetch release data. Exiting.")
    exit(1)
album_title = release_data["album_title"]
tracks = release_data["tracks"]
print(f"Album: {album_title}")
print(f"Found {len(tracks)} tracks")

print("Connecting to the database...")
conn = db.create_connection()
if not conn:
    print("Failed to connect to the database. Exiting.")
    exit(1)

slug = ''.join(c if c.isalnum() else '-' for c in album_title.lower())

game_exists = db.game_exists(conn, slug)
if game_exists:
    print("Game already exists in the database. Exiting.")
    exit(0)


print("Downloading cover image...")
cover_path = mb.download_cover(music_id)
print(f"Cover downloaded to: {cover_path}")

print("Downloading audio from YouTube...")
downloaded_files = []
for track in tqdm(tracks):
    track_id = yt.download_audio(track)
    if track_id:
        file_path = f"dl/{track_id}.mp3"
        if os.path.exists(file_path):
            downloaded_files.append(file_path)
        tqdm.write(f"Downloaded track ID: {track_id}")

if conn:
    print("Inserting game data into the database...")
    game_data = {
        'igdbId': random.randint(-2147483648, 2147483647),
        'name': album_title,
        'slug': slug,
        'url': f'https://musicbrainz.org/release/{music_id}',
        'firstReleaseDate': '2024-01-01',
        'nsfw': False,
        'enabled': True
    }
    game_id = db.insert_game(conn, game_data)
    if game_id:
        print(f"Game inserted with ID: {game_id}")
    else:
        print("Failed to insert game.")
        exit(1)
