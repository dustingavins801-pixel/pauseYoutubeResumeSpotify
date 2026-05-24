"""
YouTube Pause → Spotify Auto-Play (Keyboard Detection)
-------------------------------------------------------
Detects when you press Space or K to pause/play YouTube,
then mirrors that state to Spotify silently in the background.

Requirements:
    pip install spotipy pygetwindow keyboard

Setup:
    1. Go to https://developer.spotify.com/dashboard
    2. Create an app → get Client ID and Client Secret
    3. Set Redirect URI to: http://127.0.0.1:8080/callback
    4. Fill in your credentials below in the CONFIG section
"""

import keyboard
import spotipy
from spotipy.oauth2 import SpotifyOAuth

try:
    import pygetwindow as gw
except ImportError:
    raise SystemExit("Missing dependency: run  pip install pygetwindow")

# ─────────────────────────────────────────────
# CONFIG — fill these in
# ─────────────────────────────────────────────
SPOTIFY_CLIENT_ID     = "incert"
SPOTIFY_CLIENT_SECRET = "incert"
SPOTIFY_REDIRECT_URI  = "incert"
# ─────────────────────────────────────────────

# Tracks whether YouTube is currently paused
yt_paused = False
sp = None


def get_spotify_client():
    """Authenticate and return a Spotify client."""
    scope = "user-modify-playback-state user-read-playback-state"
    auth = SpotifyOAuth(
        client_id=SPOTIFY_CLIENT_ID,
        client_secret=SPOTIFY_CLIENT_SECRET,
        redirect_uri=SPOTIFY_REDIRECT_URI,
        scope=scope,
        open_browser=True,
    )
    return spotipy.Spotify(auth_manager=auth)


def is_youtube_focused() -> bool:
    """Return True if the active window is a YouTube tab."""
    try:
        active = gw.getActiveWindow()
        return active is not None and "YouTube" in active.title
    except Exception:
        return False


def is_spotify_playing() -> bool:
    """Return True if Spotify has an active, playing track."""
    try:
        playback = sp.current_playback()
        return playback is not None and playback.get("is_playing", False)
    except Exception:
        return False


def resume_spotify():
    """Resume Spotify playback silently."""
    try:
        sp.start_playback()
        print("[Spotify] ▶ Resumed playback")
    except spotipy.exceptions.SpotifyException as e:
        if "NO_ACTIVE_DEVICE" in str(e):
            print("[Spotify] No active device — open Spotify and play something first.")
        else:
            print(f"[Spotify] Error resuming: {e}")


def pause_spotify():
    """Pause Spotify playback silently."""
    try:
        sp.pause_playback()
        print("[Spotify] ⏸ Paused playback")
    except spotipy.exceptions.SpotifyException as e:
        print(f"[Spotify] Error pausing: {e}")


def on_toggle(e):
    """Called when Space or K is pressed — toggle Spotify if YouTube is focused."""
    global yt_paused

    if not is_youtube_focused():
        return

    # Flip the paused state
    yt_paused = not yt_paused

    if yt_paused:
        print("[YouTube] ⏸ Paused — resuming Spotify")
        resume_spotify()
    else:
        print("[YouTube] ▶ Playing — pausing Spotify")
        pause_spotify()


def main():
    global sp

    print("Connecting to Spotify...")
    sp = get_spotify_client()
    print("Connected.\n")
    print("Watching for Space / K keypresses on YouTube...")
    print("Press Ctrl+C to stop.\n")

    keyboard.on_press_key("space", on_toggle)
    keyboard.on_press_key("k", on_toggle)

    keyboard.wait()  # Blocks here until Ctrl+C


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")