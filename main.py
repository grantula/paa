import os

import pylast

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
print(f"Logged in as: {user.get_name()}")
print(f"Playcount: {user.get_playcount()}")
top_artists = user.get_top_artists(limit=5)

