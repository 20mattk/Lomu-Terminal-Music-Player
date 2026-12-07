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

        self._open: bool = False
        self._current_track: Track | None = None
        # self._events: EventBus  # to be implemented later

    # === properties === #
    @property
    def state(self) -> vlc.State:
        return self._player.get_state()

    @property
    def current_track(self) -> Track | None:
        return self._current_track

    @property
    def volume(self) -> int:
        return self._player.audio_get_volume()

    @property
    def position(self) -> int:
        return self._player.get_time()

    @property
    def duration(self) -> int:
        return self._player.get_length()

    # === public methods === #
    def load(self, track: Track) -> None:
        self._is_player_open()

        if not self._is_track_type(track):
            raise TypeError(f"{track} object is not an instance of Track.")
            return

        if not track.file_path.exists():
            raise RuntimeError(f"The file for {track} does not exist.")

        media: vlc.Media = self._vlc_instance.media_new(track.file_path)

        if not media:
            raise ValueError(f"Media not found at {track.file_path}.")
            return

        self._player.set_media(media)

        self._current_track = track
        

    def play(self) -> None:
        # needs a callback: audio_set_callbacks(play)
        if not self._is_track_loaded():
            raise ValueError("No track is currently loaded.")

        if self._player.get_state() == vlc.State.Ended:
            self._player.stop()

        self._player.play()

    def pause(self) -> None:
        # needs a callback: audio_set_callbacks()
        if not self._is_track_loaded():
            raise ValueError("No track is currently loaded.")
        self._player.set_pause(1)

    def resume(self) -> None:
        # needs a callback: audio_set_callbacks()
        if not self._is_track_loaded():
            raise ValueError("No track is currently loaded.")
        self._player.set_pause(0)

    def stop(self) -> None:
        # needs a callback: audio_set_callbacks()
        self._player.stop()

    def close(self) -> None:
        self._is_player_open()

        if self._player.get_state() == vlc.State.Ended:
            return

        self._player.stop()
        self._player.release()

        self._current_track = None
        self._open = True

    def seek(self, position: float) -> None:
        self._is_player_open()

        if not self._is_track_loaded():
            raise ValueError("No track is currently loaded.")

        if (
            not self._player.get_state() is vlc.State.Playing
            or not self._player.get_state() is vlc.State.Paused
        ):
            return

        if not self._player.is_seekable():
            return

        position = max(0, min(position, self._player.get_length()))

        self._player.set_time(position)

    def set_volume(self, volume: int) -> None:
        self._is_player_open()

        if not isinstance(volume, int):
            raise TypeError("Volume level must be of integer type (0-100).")

        volume = max(0, min(volume, 100))

        self._player.audio_set_volume(volume)

    # === private methods === #
    def _is_player_open(self) -> bool:
        if self._open is not True:
            raise RuntimeError("The VLC player is not open and available.")

    def _is_track_loaded(self) -> bool:
        if self._current_track is None:
            raise RuntimeError("No Track object is currently loaded into VLC.")
        return True

    def _is_track_valid_type(self, track: Track) -> bool:
        return isinstance(track, Track)

    def _validate_volume(self, volume: int) -> bool:
        # validate between 0 - 100
        raise NotImplementedError

    # _validate_position(): validate seek position
    # _publish_event(): publish through ?EventBus?
    # _attach_events(): register vlc event listeners?
    # _handle_vlc_events(): hanlde events from vlc
