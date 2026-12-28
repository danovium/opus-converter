import base64
import subprocess
import tempfile
from pathlib import Path

from mutagen.flac import Picture
from mutagen.oggopus import OggOpus

# Configuration
SOURCE_DIR = "."  # the directory you're cd'ed into, including subfolders
TARGET_EXTENSIONS = {".mp3", ".flac", ".m4a", ".alac"}
BITRATE = "192k"
DELETE_ORIGINALS = True  # set to False for a test run


def embed_cover_art(source_file: Path, opus_file: Path):
    with tempfile.TemporaryDirectory() as tmp_dir:
        cover = Path(tmp_dir) / "cover.jpg"
        res = subprocess.run(
            ["ffmpeg", "-i", str(source_file), "-an", "-c:v", "mjpeg",
             "-frames:v", "1", "-y", str(cover)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        if res.returncode != 0 or not cover.exists() or cover.stat().st_size == 0:
            return  # no cover art in this file

        pic = Picture()
        pic.data = cover.read_bytes()
        pic.type = 3  # front cover
        pic.mime = "image/jpeg"
        pic.desc = "Cover"

        audio = OggOpus(opus_file)
        audio["metadata_block_picture"] = [base64.b64encode(pic.write()).decode("ascii")]
        audio.save()


def safe_name(name: str) -> str:
    # no slashes (AC/DC) and no leading dots
    return name.replace("/", "-").replace("\0", "").strip().lstrip(".")


def target_path(root: Path, opus_file: Path, filename: str) -> Path:
    tags = OggOpus(opus_file)
    artist = (tags.get("albumartist") or tags.get("album_artist")
              or tags.get("artist") or [""])[0]
    album = (tags.get("album") or [""])[0]
    return (root
            / (safe_name(artist) or "Unknown Artist")
            / (safe_name(album) or "Unknown Album")
            / filename)


def convert_audio_files(root: Path):
    for source in list(root.rglob("*")):
        if not source.is_file() or source.suffix.lower() not in TARGET_EXTENSIONS:
            continue

        print(f"[CONVERTING] {source}")
        part = source.with_name(f".{source.stem}.part.opus")

        try:
            subprocess.run(
                ["ffmpeg", "-i", str(source), "-vn", "-c:a", "libopus",
                 "-b:a", BITRATE, "-map_metadata", "0", "-y", str(part)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            )
            embed_cover_art(source, part)

            target = target_path(root, part, f"{source.stem}.opus")
            if target.exists():
                print(f"[SKIP] Already exists, original kept: {target}")
                continue

            target.parent.mkdir(parents=True, exist_ok=True)
            part.rename(target)
            print(f"[DONE] {target}")

            if DELETE_ORIGINALS:
                source.unlink()
        except subprocess.CalledProcessError as e:
            print(f"[ERROR] {source.name}: {e.stderr.decode(errors='replace')}")
        except Exception as e:
            print(f"[ERROR] {source.name}: {e}")
        finally:
            part.unlink(missing_ok=True)


def organize_opus_files(root: Path):
    # sorts .opus files that were already there
    for file in list(root.rglob("*.opus")):
        if file.name.startswith("."):
            continue
        try:
            target = target_path(root, file, file.name)
            if target == file:
                continue  # already sorted
            if target.exists():
                print(f"[SKIP] Already exists: {target}")
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            file.rename(target)
            print(f"[MOVED] {target}")
        except Exception as e:
            print(f"[ERROR] {file}: {e}")


if __name__ == "__main__":
    root = Path(SOURCE_DIR)
    convert_audio_files(root)
    organize_opus_files(root)
    print("\nDone!")
