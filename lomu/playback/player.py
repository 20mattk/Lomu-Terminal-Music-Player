import vlc
from ..library import Track


class Player():
    """
    The class for controlling the playback of an individual Track object.
    Built on top of Python's VLC library.
    """
    def __init__(self) -> None:
        instance = vlc.Instance("--no-video")
        if instance is None:
            raise RuntimeError("Could not initialize VLC.")

        self._vlc_instance: vlc.Instance = instance
        self._player: vlc.MediaPlayer = self._vlc_instance.media_player_new()

        self._open: bool = True
        self._current_track: Track | None = None
        # self._events: EventBus  # to be implemented later

    # === properties === #
    @property
    def state(self):
        return self._player.get_state()

    @property
    def position(self):
        return self._player.get_time()

    # === public methods === #
    def load(self, track: Track) -> None:
        self._ensure_player_open()
        self._ensure_track_type(track)
        self._ensure_track_exists(track)

        media: vlc.Media = self._vlc_instance.media_new(str(track.file_path))

        if not media:
            raise ValueError(f"Media not found at {str(track.file_path)}.")
            return

        self._player.set_media(media)

        media.release()

        self._current_track = track

    def play(self) -> None:
        # needs a callback: audio_set_callbacks(play)
        self._ensure_player_open()
        self._ensure_track_loaded()
        if self._player.get_state() == vlc.State.Ended:
            self._player.stop()
        self._player.play()

    def pause(self) -> None:
        # needs a callback: audio_set_callbacks()
        self._ensure_player_open()
        self._ensure_track_loaded()
        self._player.set_pause(1)

    def resume(self) -> None:
        # needs a callback: audio_set_callbacks()
        self._ensure_player_open()
        self._ensure_track_loaded()
        self._player.set_pause(0)

    def stop(self) -> None:
        # needs a callback: audio_set_callbacks()
        self._ensure_player_open()
        self._ensure_track_loaded()
        self._player.stop()

    def close(self) -> None:
        if not self._open:
            return

        self._player.stop()
        self._player.release()
        self._vlc_instance.release()

        self._current_track = None
        self._open = False

    def set_volume(self, volume: int) -> None:
        self._ensure_player_open()

        if not isinstance(volume, int):
            raise TypeError("Volume level must be of integer type (0-100).")

        volume = max(0, min(volume, 100))

        self._player.audio_set_volume(volume)

    # === private methods === #
    def _ensure_player_open(self) -> None:
        if not self._open:
            raise RuntimeError("The VLC player is closed.")

    def _ensure_track_loaded(self) -> None:
        if self._current_track is None:
            raise RuntimeError("No Track object is currently loaded into VLC.")

    def _ensure_track_exists(self, track: Track) -> None:
        if not track.file_path.exists():
            raise RuntimeError(f"The file for {track} does not exist.")

    def _ensure_track_type(self, track: Track) -> None:
        if not isinstance(track, Track):
            raise TypeError(f"{track} is not an instance of Track.")

    # _validate_position(): validate seek position
    # _publish_event(): publish through ?EventBus?
    # _attach_events(): register vlc event listeners?
    # _handle_vlc_events(): hanlde events from vlc
