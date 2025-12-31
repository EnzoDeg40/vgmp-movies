import mb
import rich
import yt
import db
import api
from time import sleep
from tqdm import tqdm
import random
import os
import dotenv


music_id = "42cb9592-ef2b-4e9a-a66c-fcf52f4921c4"
dotenv.load_dotenv()

# db
conn = db.create_connection()
if not conn:
    print("Failed to connect to the database")
    exit(1)

# api
vgmq_api = api.VGMQApi()
email = os.getenv("VGMQ_EMAIL")
password = os.getenv("VGMQ_PASSWORD")
if not email or not password:
    print("VGMQ credentials not found in environment variables")
    exit(1)
if not vgmq_api.login(email, password):
    print("Failed to login to VGMQ API. Check your credentials and if captcha is disabled.")
    exit(1)


print("Fetching release information to MusicBrainz...")
release_data = mb.get_release(music_id)
if not release_data:
    print("Failed to fetch release data. Exiting.")
    exit(1)
album_title = release_data["album_title"]
tracks = release_data["tracks"]
print(f"Album: {album_title}")
print(f"Found {len(tracks)} tracks")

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

# Upload des fichiers audio via l'API
print("\nUploading audio files to the API...")
if downloaded_files:
    print(f"Uploading {len(downloaded_files)} file(s)...")
    if vgmq_api.upload_musics(slug, downloaded_files):
        print("All files uploaded successfully!")
        
        # Générer les albums automatiquement
        print("\nGenerating albums...")
        vgmq_api.generate_albums(slug)
    else:
        print("Failed to upload files.")
else:
    print("No files to upload.")

    