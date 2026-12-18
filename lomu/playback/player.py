import vlc
from ..library import Track
from .events import PlaybackEvent, EventBus


class Player:
    """
    The class for controlling the playback of an individual Track object.
    Built on top of Python's VLC library.
    """

    _HANDLED_EVENTS = (
        vlc.EventType.MediaPlayerPlaying,
        vlc.EventType.MediaPlayerPaused,
        vlc.EventType.MediaPlayerStopped,
        vlc.EventType.MediaPlayerEndReached,
        vlc.EventType.MediaPlayerEncounteredError
    )

    def __init__(self, event_bus: EventBus) -> None:
        instance = vlc.Instance("--no-video")
        if instance is None:
            raise RuntimeError("Could not initialize VLC.")

        self._vlc_instance: vlc.Instance = instance
        self._player: vlc.MediaPlayer = self._vlc_instance.media_player_new()

        self._event_bus: EventBus = event_bus
        self._event_manager: vlc.EventManager = self._player.event_manager()

        self._open: bool = True
        self._current_track: Track | None = None

        self._attach_events()

    # === properties === #
    @property
    def current_track(self) -> Track | None:
        """Return the current track."""
        self._ensure_player_open()
        return self._current_track

    @property
    def state(self) -> vlc.State:
        """Return the VLC state of the internal MediaPlayer."""
        self._ensure_player_open()
        return self._player.get_state()

    @property
    def position(self) -> float:
        """Return the position in milliseconds of the current track."""
        self._ensure_player_open()
        return self._player.get_time()

    # === public methods === #
    def load(self, track: Track) -> None:
        """
        Load a given track into a new VLC media instance and set current track.

        Arguments:
            track (Track): The Track object to load into VLC.
        """
        self._ensure_player_open()
        self._ensure_track_type(track)
        self._ensure_track_exists(track)

        media: vlc.Media = self._vlc_instance.media_new(str(track.file_path))

        if not media:
            raise ValueError(f"Media not found at {str(track.file_path)}.")

        self._player.set_media(media)

        media.release()

        self._current_track = track

    def play(self) -> None:
        """Play the currently loaded Track in VLC."""
        self._ensure_player_open()
        self._ensure_track_loaded()
        if self._player.get_state() == vlc.State.Ended:
            self._player.stop()
        self._player.play()

    def pause(self) -> None:
        """Pause the currently playing Track in VLC."""
        self._ensure_player_open()
        self._ensure_track_loaded()
        self._player.set_pause(1)

    def resume(self) -> None:
        """Resume the currently playing Track in VLC."""
        self._ensure_player_open()
        self._ensure_track_loaded()
        self._player.set_pause(0)

    def stop(self) -> None:
        """Stop the VLC media player instance."""
        self._ensure_player_open()
        self._ensure_track_loaded()
        self._player.stop()

    def close(self) -> None:
        """Close the entire VLC media player instance and release the track."""
        if not self._open:
            return

        self._detach_events()
        self._player.stop()
        self._player.release()
        self._vlc_instance.release()

        self._current_track = None
        self._open = False

    def set_volume(self, volume: int) -> None:
        """
        Adjust the volume of the VLC player, within the range of 0 to 100.

        Arguments:
            volume (int): The integer [0-100] to adjust the volume level to.
        """
        self._ensure_player_open()

        if not isinstance(volume, int):
            raise TypeError("Volume level must be of integer type (0-100).")

        volume = max(0, min(volume, 100))

        self._player.audio_set_volume(volume)

    # === private methods === #
    def _ensure_player_open(self) -> None:
        """Ensure the VLC player protection flag is open to be used."""
        if not self._open:
            raise RuntimeError("The VLC player is closed.")

    def _ensure_track_loaded(self) -> None:
        """Ensure there is a currently-loaded Track object for VLC."""
        if self._current_track is None:
            raise RuntimeError("No Track object is currently loaded into VLC.")

    def _ensure_track_exists(self, track: Track) -> None:
        """Ensure that the Track object exists in storage."""
        if not track.file_path.exists():
            raise RuntimeError(f"The file for {track} does not exist.")

    def _ensure_track_type(self, track: Track) -> None:
        """Ensure that the Track object is of Track type."""
        if not isinstance(track, Track):
            raise FileNotFoundError(f"{track} is not an instance of Track.")

    def _attach_events(self) -> None:
        """Attach chosen handled events to the VLC event manager."""
        for event_type in self._HANDLED_EVENTS:
            self._event_manager.event_attach(
                event_type,
                self._handle_vlc_event
            )

    def _detach_events(self) -> None:
        """Detach chosen handled events from the VLC event manager."""
        for event_type in self._HANDLED_EVENTS:
            self._event_manager.event_detach(event_type)

    def _handle_vlc_event(self, event: vlc.Event) -> None:
        """Create PlaybackEvent and publish it to the bus."""
        track = self._current_track
        event_type = vlc.EventType(event.type.value)
        self._event_bus.publish(PlaybackEvent(event_type, track))
