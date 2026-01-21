import os
from traceback import print_exc
import logging
import threading

import pylast
from concurrent.futures import ThreadPoolExecutor, as_completed
from qobuz_dl.core import QobuzDL

from log_snooper import ThreadErrorCatcher

MAX_ATTEMPTS = 5
DOWNLOAD_TOP_LIMIT = int(os.environ.get("DOWNLOAD_TOP_LIMIT", "100"))

# LastFM setup
API_KEY = os.environ.get("LAST_FM_API_KEY")
API_SECRET = os.environ.get("LAST_FM_API_SECRET")
username = os.environ.get("LAST_FM_USERNAME")
password_hash = pylast.md5(os.environ.get("LAST_FM_PASSWORD"))
network = pylast.LastFMNetwork(
    api_key=API_KEY,
    api_secret=API_SECRET,
    username=username,
    password_hash=password_hash,
)
user = network.get_user(username)

# Qobuz Setup
dl_folder = "qobuz_dl"
email = os.environ.get("QOBUZ_EMAIL")
password = os.environ.get("QOBUZ_PASSWORD")

qobuz = QobuzDL(directory=dl_folder)
qobuz.get_tokens() # get 'app_id' and 'secrets' attrs
qobuz.initialize_client(email, password, qobuz.app_id, qobuz.secrets)


def chunks(iterable, chunk_size):
    """Yield successive n-sized chunks from lst."""
    for i in range(0, len(iterable), chunk_size):
        yield iterable[i:i + chunk_size]


def _download_album(album):
    query = f"{album['artist']} - {album['album_title']}"
    dl = qobuz.lucky_mode(query)
    return dl


def download_album(album):
    # Use the specific logger name used by the lib, if you know it.
    # Otherwise root logger works but is noisier.
    lib_logger = logging.getLogger("qobuz_dl")

    catcher = ThreadErrorCatcher(threading.get_ident())
    lib_logger.addHandler(catcher)
    try:
        result = _download_album(album)
    finally:
        lib_logger.removeHandler(catcher)

    if catcher.had_error:
        # include last message for debugging
        msg = catcher.records[-1].getMessage() if catcher.records else "download failed"
        raise RuntimeError(msg)

    return result


if __name__ == "__main__":

    _top_albums = user.get_top_albums(limit=DOWNLOAD_TOP_LIMIT)

    top_albums = [
        {
            "artist": album.item.artist.name,
            "album_title": album.item.title
        }
        for album in _top_albums
    ]

    to_reprocess = []
    total_reprocess_count = {}

    # Initial Processing
    with ThreadPoolExecutor(max_workers=5) as executor:
    
        futures = {
            executor.submit(download_album, album): album
            for album in top_albums
        }

        for future in as_completed(futures):
            album = futures[future]
            try:
                result = future.result()
                print(f"Completed: {album['artist']} - {album['album_title']}")
                print(result)
            except Exception as exc:
                _key = f"{album['artist']} - {album['album_title']}"
                total_reprocess_count[_key] = total_reprocess_count.get(_key, 0) + 1
                if total_reprocess_count[_key] >= MAX_ATTEMPTS:
                    print(f"Failed downloading {_key} after {MAX_ATTEMPTS} attempts, giving up.")
                    continue
                print(f"Error downloading {_key}, will try again.")
                print_exc()
                to_reprocess.append(album)

    # Reprocess failures
    while len(to_reprocess) > 0:

        if len(to_reprocess) > 100:
            # Something is very wrong if we have this many failures
            print("Too many failures, aborting.")
            import sys
            sys.exit(1)

        with ThreadPoolExecutor(max_workers=5) as executor:
        
            futures = {
                executor.submit(download_album, album): album
                for album in to_reprocess
            }

            # Reset for next iteration
            to_reprocess = []

            for future in as_completed(futures):
                album = futures[future]
                try:
                    result = future.result()
                    print(f"Completed: {album['artist']} - {album['album_title']}")
                    print(result)
                except Exception as exc:
                    _key = f"{album['artist']} - {album['album_title']}"
                    total_reprocess_count[_key] = total_reprocess_count.get(_key, 0) + 1
                    if total_reprocess_count[_key] >= MAX_ATTEMPTS:
                        print(f"Failed downloading {_key} after {MAX_ATTEMPTS} attempts, giving up.")
                        continue
                    print(f"Error downloading {_key}, will try again.")
                    print_exc()
                    to_reprocess.append(album)
