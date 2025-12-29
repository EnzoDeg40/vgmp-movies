import mb
import rich
import yt

print("Fetching release information to MusicBrainz...")
track_list = mb.get_release("42cb9592-ef2b-4e9a-a66c-fcf52f4921c4")
# rich.print(track_list)
print(f"Found {len(track_list)} tracks")

print("Downloading audio from YouTube...")
for track in track_list:
    track_id = yt.download_audio(track)
    print(f"Downloaded track ID: {track_id}")
