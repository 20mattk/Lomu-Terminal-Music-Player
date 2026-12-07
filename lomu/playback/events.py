# === TODO ================================================================== #

# lomu/
# └── playback/
#     ├── __init__.py
#     ├── context.py     # Track scope/eligibility for current playback session
#     ├── queue.py       # Ordering and shuffling of Tracks in the Queue
#     ├── controller.py  # Track playback state (play/next, etc, send to Player)
#     ├── player.py      # Audio playback with VLC and event reporting
#     └── events.py      # Defines events to be reported by the Player

# Structure
# 1. EventType (the VLC event kinds)
# 2. PlaybackEvent (the event record with a payload contract written in the
#    module docstring)
# 3. EventBus (an inbox, subscriber list, `publish`, and `drain`

# =========================================================================== #


from enum import Enum, auto


class EventType(enum):
    MediaMetaChanged = auto()
    MediaSubItemAdded = auto()
    MediaDurationChanged = auto()
    MediaParsedChanged = auto()
    MediaFreed = auto()
    MediaStateChanged = auto()
    MediaSubItemTreeAdded = auto()
    MediaPlayerMediaChanged = auto()
    MediaPlayerNothingSpecial = auto()
    MediaPlayerOpening = auto()
    MediaPlayerBuffering = auto()
    MediaPlayerPlaying = auto()
    MediaPlayerPaused = auto()
    MediaPlayerStopped = auto()
    MediaPlayerForward = auto()
    MediaPlayerBackward = auto()
    MediaPlayerEndReached = auto()
    MediaPlayerEncounteredError = auto()
    MediaPlayerTimeChanged = auto()
    MediaPlayerPositionChanged = auto()
    MediaPlayerSeekableChanged = auto()
    MediaPlayerPausableChanged = auto()
    MediaPlayerTitleChanged = auto()
    MediaPlayerSnapshotTaken = auto()
    MediaPlayerLengthChanged = auto()
    MediaPlayerVout = auto()
    MediaPlayerScrambledChanged = auto()
    MediaPlayerESAdded = auto()
    MediaPlayerESDeleted = auto()
    MediaPlayerESSelected = auto()
    MediaPlayerCorked = auto()
    MediaPlayerUncorked = auto()
    MediaPlayerMuted = auto()
    MediaPlayerUnmuted = auto()
    MediaPlayerAudioVolume = auto()
    MediaPlayerAudioDevice = auto()
    MediaPlayerChapterChanged = auto()
    MediaListItemAdded = auto()
    MediaListWillAddItem = auto()
    MediaListItemDeleted = auto()
    MediaListWillDeleteItem = auto()
    MediaListEndReached = auto()
    MediaListViewItemAdded = auto()
    MediaListViewWillAddItem = auto()
    MediaListViewItemDeleted = auto()
    MediaListViewWillDeleteItem = auto()
    MediaListPlayerPlayed = auto()
    MediaListPlayerNextItemSet = auto()
    MediaListPlayerStopped = auto()
    MediaDiscovererStarted = auto()
    

@dataclass(frozen=True)
class PlaybackEvent:
    event_type: EventType
    track: Track | None
    # value: object | None
    # message: str | None


class EventBus:
    # keeps track of the current queue
    # emits (puts) events

    def __init__(self) -> None:
        self.event_bus: list[PlaybackEvent] = []
        self.subscribers = []

    def subscribe():
        raise NotImplementedError

    def unsubscribe():
        raise NotImplementedError

    def publish():
        raise NotImplementedError

    def drain():
        raise NotImplementedError

