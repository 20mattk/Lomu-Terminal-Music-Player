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
        self._current_media: vlc.Media | None = None

        self._closed: bool = False
        self._current_track: Track | None = None
        # self._events: EventBus  # to be implemented later

    # === properties === #
    @property
    def state(self) -> PlayerState:
        return self._player.get_state()

    @property
    def is_playing(self) -> bool:
        return self._player.get_state() == vlc.State.Playing

    @property
    def is_paused(self) -> bool:
        return self._player.get_state() == vlc.State.Paused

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
        media: vlc.Media = self._vlc_instance.media_new(track.file_path)

        if not media:
            raise ValueError(f"Media not found at {track.file_path}.")
            return

        self._player.set_media(media)

        self._current_media = media
        self._current_track = track
        

    def play(self) -> None:
        # needs a callback: audio_set_callbacks(play)
        if self._current_track is None or self._current_media is None:
            raise ValueError("No track is currently loaded.")
        self._player.play()

    def pause(self) -> None:
        # needs a callback: audio_set_callbacks()
        if self._current_track is None or self._currentmedia is None:
            raise ValueError("No track is currently loaded.")
        self._player.set_pause(1)

    def resume(self) -> None:
        # vlc: set_pause(0)
        pass

    def stop(self) -> None:
        # vlc: stop()
        pass

    def seek(self, position: float) -> None:
        # vlc: set_time()
        pass

    def set_volume(self, volume: int) -> None:
        # vlc: audio_set_volume()
        pass

    def close(self) -> None:
        # vlc: release()
        pass

    # === private methods === #
    def _validate_track(self, track: Track) -> bool:
        # validate track instance
        raise NotImplementedError

    def _validate_volume(self, volume: int) -> bool:
        # validate between 0 - 100
        raise NotImplementedError

    # _validate_position(): validate seek position
    # _publish_event(): publish through ?EventBus?
    # _attach_events(): register vlc event listeners?
    # _handle_vlc_events(): hanlde events from vlc
