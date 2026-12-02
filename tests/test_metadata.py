import pytest
from pathlib import Path
from lomu.library import Library, Track
from tests.build_audio import build_mp3, build_flac, build_wav, TINY_PNG


# === FIXTURES ============================================================== #

@pytest.fixture
def audio_dir(tmp_path: Path) -> Path:
    """
    A directory holding 4 audio files and 1 non-audio file.
    a.mp3, b.flac, c.wav, sub/d.mp3, notes.txt (which is ignored).
    """
    build_mp3(tmp_path / "a.mp3", tags={"TIT2": "A"})
    build_flac(tmp_path / "b.flac", tags={"title": "B"})
    build_wav(tmp_path / "c.wav", tags={"TIT2": "C"})
    (tmp_path / "notes.txt").write_text("not audio")

    subfolder: Path = tmp_path / "sub"
    subfolder.mkdir()
    build_mp3(subfolder / "d.mp3", tags={"TIT2": "D"})

    return tmp_path


@pytest.fixture
def populated_library(audio_dir: Path) -> Library:
    """A Library that has already scanned audio_dir."""
    library: Library = Library(audio_dir)
    library.populate_library()

    assert len(library) == 4

    return library

# =========================================================================== #


# === TEST CASES ============================================================ #

class TestLibraryInitialization:
    def test_library_initialization_instance(self):
        """Test: Initialized library is of Library type."""
        assert isinstance(Library(Path("/")), Library)

    def test_initialized_track_count(self):
        """Test: Affirm newly-initialized library has 0 tracks."""
        assert len(Library(Path("/"))) == 0

    def test_initialized_duration(self):
        """Test: Affirm newly-initialized library has 0.0 duration."""
        assert Library(Path("/")).total_duration == 0.0

    def test_initialized_track_list(self):
        """Test: Affirm newly-initialized library has empty track list."""
        assert Library(Path("/")).tracks == tuple()

    def test_initialized_home_dir(self):
        """Test: Affirm newly-initialized library has Path type home_dir."""
        assert isinstance(Library(Path("/")).home_dir, Path)

    def test_home_dir_accepts_a_str(self, tmp_path):
        """Test: A str home_dir is converted to a Path"""
        assert Library(str(tmp_path)).home_dir == tmp_path


class TestFileScanning:
    def test_scanning_finds_only_audio_files_recursively(self, audio_dir):
        """Test: scan_home_dir() finds audio in subfolders and skips others."""
        file_paths: list[Path] = Library(audio_dir).scan_home_dir()
        assert all(isinstance(file, Path) for file in file_paths)
        assert sorted(file.name for file in file_paths) == [
            "a.mp3", "b.flac", "c.wav", "d.mp3"
        ]

    def test_scanning_ignores_extension_case(self, tmp_path):
        """Test: scan_home_dir() matches audio ext case-insensitively."""
        build_mp3(tmp_path / "LOUD.MP3", tags={"TIT2": "Loud"})
        file_paths: list[Path] = Library(tmp_path).scan_home_dir()
        assert [file.name for file in file_paths] == ["LOUD.MP3"]

    def test_scanning_empty_path(self, tmp_path):
        """Test: scan_home_dir() returns nothing when no audio found."""
        file_paths: list[Path] = Library(tmp_path).scan_home_dir()
        assert file_paths == []

    def test_scanning_missing_directory_raises(self, tmp_path):
        """Test: scan_home_dir() FileNotFoundError when the dir not exist."""
        with pytest.raises(FileNotFoundError):
            Library(tmp_path / "does_not_exist").scan_home_dir()

    def test_scanning_a_file_raises(self, tmp_path):
        """Test: scan_home_dir() NotADirectoryError when path file, not dir."""
        not_a_directory: Path = tmp_path / "file.txt"
        not_a_directory.write_text("hello")
        with pytest.raises(NotADirectoryError):
            Library(not_a_directory).scan_home_dir()


class TestLibraryPopulation:
    def test_library_population(self, audio_dir):
        """Test: Adding tracks successfully populates the library."""
        library: Library = Library(audio_dir)
        library.populate_library()
        assert len(library) == 4
        assert all(isinstance(track, Track) for track in library)

    def test_population_of_empty_directory(self, tmp_path):
        """Test: Populating from a folder with no audio loads nothing."""
        library: Library = Library(tmp_path)
        library.populate_library()
        assert len(library) == 0

    def test_population_skips_unreadable_files(self, audio_dir):
        """Test: A corrupt audio file is skipped, not fatal."""
        (audio_dir / "corrupt.mp3").write_bytes(b"this is not audio " * 50)
        library: Library = Library(audio_dir)
        library.populate_library()
        assert len(library) == 4

    def test_repopulating_replaces_instead_of_duplicating(self, audio_dir):
        """Test: A rescan fully replaces the existing library."""
        library: Library = Library(audio_dir)
        library.populate_library()
        library.populate_library()
        assert len(library) == 4

    def test_total_duration_sums_all_tracks(self, populated_library):
        """Test: total_duration is the sum of every track's duration."""
        expected: float = sum(track.duration for track in populated_library)
        assert populated_library.total_duration > 0.0
        assert populated_library.total_duration == pytest.approx(expected)


class TestLibraryCleaning:
    def test_library_cleans_tracks(self, populated_library):
        """Test: Clearing a populated library clears track list."""
        populated_library.clear_library()
        assert populated_library.tracks == tuple()

    def test_library_cleans_track_count(self, populated_library):
        """Test: Clearing a populated library resets track count."""
        populated_library.clear_library()
        assert len(populated_library) == 0

    def test_library_cleans_duration(self, populated_library):
        """Test: Clearing a populated library resets total duration."""
        assert populated_library.total_duration > 0.0
        populated_library.clear_library()
        assert populated_library.total_duration == 0.0

    def test_library_clean_leaves_home_dir(self, populated_library, audio_dir):
        """Test: Clearing a populated library doesn't alter home_dir."""
        populated_library.clear_library()
        assert populated_library.home_dir == audio_dir

# =========================================================================== #
