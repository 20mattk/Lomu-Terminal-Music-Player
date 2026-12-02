from pathlib import Path
import struct
import wave
from mutagen.id3 import APIC, ID3, TIT2, TPE1, TALB, TRCK, TDRC, TDOR
from mutagen.flac import FLAC, Picture
from mutagen.wave import WAVE


ID3_FRAMES = {
    "TIT2": TIT2,
    "TPE1": TPE1,
    "TALB": TALB,
    "TRCK": TRCK,
    "TRDC": TDRC,
    "TDOR": TDOR
}

TINY_PNG: bytes = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000"
    "d49444154789c6360000002000001e221bc330000000049454e44ae426082"
)


def _add_id3_frames(
    id3,
    tags: dict[str, str] | None,
    cover: bytes | None
) -> None:
    for frame_id, text in (tags or {}).items():
        id3.add(ID3_FRAMES[frame_id](encoding=3, text=[text]))
    if cover is not None:
        id3.add(APIC(
            encoding=3, mime="image/png", type=3, desc="cover", data=cover
        ))


def build_mp3(
    path: Path,
    *,
    frames: int = 40,
    tags: dict[str, str] | None = None,
    cover: bytes | None = None
) -> Path:
    """
    Write a silent MP3 made of `frames` MPEG-1 Layer III frames (128 kbps,
    44.1 kHz). Each frame is 1152 samples, so duration ~ frames * 1152 / 44100.
    `tags` uses ID3 frame IDs. Pass tags=None and no cover for an untagged MP3.
    """
    frame = bytes([0xFF, 0xFB, 0x90, 0x00]) + b"\x00" * (417 - 4)
    path.write_bytes(frame * frames)
    if tags is not None or cover is not None:
        id3 = ID3()
        _add_id3_frames(id3, tags, cover)
        id3.save(str(path))
    return path


def build_flac(
    path: Path,
    *,
    seconds: int = 2,
    tags: dict[str, str] | None = None,
    covers: list[bytes] | None = None,
) -> Path:
    """
    Write a FLAC file containing only a STREAMINFO block (no audio frames).
    mutagen reads the duration from STREAMINFO, which is all these tests need.
    The file is NOT playable. Duration is exactly `seconds`. `tags` uses Vorbis
    field names.
    """
    rate = 44100
    streaminfo = struct.pack(">HH", 4096, 4096) + b"\x00" * 6
    packed = (rate << 44) | (1 << 41) | (15 << 36) | (rate * seconds)
    streaminfo += packed.to_bytes(8, "big") + b"\x00" * 16
    path.write_bytes(b"fLaC" + bytes([0x80]) + len(streaminfo).to_bytes(3, "big") + streaminfo)
    if tags is not None or covers:
        flac = FLAC(str(path))
        flac.add_tags()
        for key, value in (tags or {}).items():
            flac[key] = value
        for data in covers or []:
            picture = Picture()
            picture.type, picture.mime, picture.data = 3, "image/png", data
            flac.add_picture(picture)
        flac.save()
    return path


def build_wav(
    path: Path,
    *,
    seconds: float = 1.0,
    tags: dict[str, str] | None = None,
    cover: bytes | None = None,
) -> Path:
    """
    Write a silent mono 8 kHz WAV. Duration is exactly `seconds`.
    `tags` uses ID3 frame IDs, e.g. {"TIT2": "Song", "TRCK": "3/10"}.
    Pass tags=None and no cover for a WAV with no ID3 chunk at all.
    """
    rate = 8000
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"\x00\x00" * int(rate * seconds))
    if tags is not None or cover is not None:
        audio = WAVE(str(path))
        audio.add_tags()
        _add_id3_frames(audio.tags, tags, cover)
        audio.save()
    return path
