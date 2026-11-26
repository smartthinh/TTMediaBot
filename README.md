# TTMediaBot (Windows Edition)

Hello! I am Smart Thinh. Welcome to the TTMediaBot edition optimized specifically for Microsoft Windows (based on João Almeida's fork and the original TTMediaBot by Amir Gumerov).

This repository is dedicated to rock-solid stability, studio-grade audio quality, seamless Windows compatibility (Windows 10, 11, and Windows Server), and ultra-fast response times.

> 🔗 Official Repository: https://github.com/smartthinh/TTMediaBot  
> 🐧 Looking for Linux/Docker? This repository is specifically dedicated to the Native Windows Edition. If you need the Linux/Docker version, please visit [João Almeida's upstream repository](https://github.com/JoaoDEVWHADS/TTMediaBot) or the [original TTMediaBot](https://github.com/gumerov-amir/TTMediaBot).

---

## ✨ Highlights of the Windows Edition

Compared to the original Linux/Docker implementation, this edition has been completely re-architected for Windows:

1. Pure Native Windows Architecture (Zero Docker / Zero Node.js):
   - Completely removes Docker containers, Linux shell scripts (*.sh), systemd services, and the external Node.js youtube_bridge daemon.
   - Runs directly on Windows with Python 3.10+, utilizing pre-bundled TeamTalk5.dll and mpv.dll dynamic libraries.
   - Powered by the Windows WASAPI audio backend (ao="wasapi"), delivering bit-perfect, jitter-free playback with ultra-low latency.
   - Features automatic in-memory patching (_disable_trial_dialog) in TeamTalkPy/TeamTalk5.py to eliminate blocking trial dialog popups during bot startup on Windows.
   - Built-in UTF-8 console output for international/Unicode titles and prioritized IPv4 DNS lookups to eliminate network resolution bottlenecks.

2. Live Synchronized Subtitles and Lyrics (sub, ly):
   - Streams live, synchronized subtitles and captions of YouTube videos directly onto the bot's status message in TeamTalk in real-time, just like YouTube closed captions.
   - Automatically supports official creator captions, YouTube automatic speech recognition (ASR) in multiple languages, and synced lyric fallbacks via syncedlyrics.
   - Fetches full synced lyrics on demand using the ly command across major providers (LRCLIB, Musixmatch, NetEase, Genius).

3. Intelligent Hybrid Song Recognition (ws):
   - Integrates a 3-tier hybrid recognition engine: YouTube Chapters -> Shazam -> Google Voice AI.
   - Accurately identifies both instrumentals without words (piano, guitar, lofi) and vocal songs (Bolero, pop, covers, live performances).
   - High-speed parallel concurrency architecture: extracts a single 10-second 16kHz mono WAV slice, queries Shazam and Google Speech simultaneously, and returns results in 3 to 5 seconds.

4. Studio-Grade Audio DSP Suite:
   - Musical Pitch Shift (pt): Shift playback pitch in real-time between -12 and +12 semitones using mpv's tuned Rubber Band v3 engine, preserving punchy drum transients and crystal-clear vocals.
   - Automated Silence Trimming (ts): Strips leading and trailing dead silence from streams to ensure seamless track transitions.

5. Seamless Audio Seeking and High-Performance Caching:
   - Built-in 256MB RAM demuxer cache with up to 3600 seconds of lookahead buffer, multi-tier audio buffering, and Windows HIGH_PRIORITY_CLASS scheduling prevents audio dropouts and stuttering even under heavy multitasking or opening dozens of browser tabs.
   - Safe boundary seeking clamped within valid track duration, preventing track skipping or player stalls.

6. Self-Contained Direct yt-dlp Media Engine:
   - Resolves YouTube and YouTube Music streams directly via native Python yt-dlp without external background daemons.
   - Multi-track prefetching pipeline resolves both the upcoming track and the track after next for instant, buffer-free track skipping.
   - Retrieve permanent canonical YouTube URLs with the yl command (with optional TinyURL shortening).
   - Download complete playlists and albums as compressed ZIP archives to the channel via the dlp command.

---

## 🚀 Windows Installation Guide

### 1. Prerequisites
- Operating System: Windows 10, Windows 11, or Windows Server (64-bit).
- Python 3.10 or newer (Python 3.11, 3.12, or 3.13 64-bit recommended). Make sure to check "Add python.exe to PATH" during installation.
- TeamTalk 5 client installed on Windows (the bot automatically detects TeamTalk5.dll from C:\Program Files\TeamTalk5\ or the bot root folder).
- mpv.dll (shared C library for the MPV audio engine, setup in Step 2 below).

### 2. Setup Steps

#### Step 1: Clone or Download the Repository
Clone the repository with Git or download and extract the ZIP file:
```cmd
git clone https://github.com/smartthinh/TTMediaBot.git
cd TTMediaBot
```

#### Step 2: Download and Setup the MPV Library (mpv.dll)
Because the high-performance mpv.dll dynamic library exceeds 100MB, obtain the official Windows release directly:
1. Visit the official Windows releases page: https://github.com/shinchiro/mpv-winbuild-cmake/releases
2. In the Assets section of the latest release, search for and download the archive starting with:
   ```
   mpv-dev-x86_64-*.7z
   ```
   > Important note:
   > - Make sure the archive contains dev (mpv-dev-x86_64-...). Do not download standard player builds as they lack the C developer DLL.
   > - Avoid builds containing v3 (such as mpv-dev-x86_64-v3-...) if deploying to a VPS or older PC, as they require AVX2 instructions and will crash on virtual machine CPUs.
3. Extract the downloaded .7z archive using 7-Zip or WinRAR.
4. Inside the extracted folder, find libmpv-2.dll (or mpv-2.dll) and rename it to:
   ```
   mpv.dll
   ```
5. Copy mpv.dll and paste it into the root directory of the bot (TTMediaBot).

#### Step 3: Install Dependencies
Open Command Prompt (cmd) or PowerShell inside the bot directory and run:
```cmd
pip install -r requirements.txt
```
(The static-ffmpeg package automatically manages FFmpeg binaries for Windows, so no manual system PATH configuration is required).

#### Step 4: Inspect Audio Devices
Run the following command in your terminal:
```cmd
python TTMediaBot.py --devices
```
This will print a numbered list of available Windows audio Input and Output devices along with their device IDs.

#### Step 5: Configure the Bot (config.json)
Open config.json with Notepad or your favorite editor and configure your server settings:
- teamtalk.hostname: TeamTalk 5 server address (e.g., tt5.example.com).
- teamtalk.tcp_port and udp_port: Connection ports (default: 10333).
- teamtalk.username and password: Bot account login credentials.
- teamtalk.nickname: Nickname displayed by the bot in channels.
- teamtalk.channel: Channel the bot joins on connect (e.g., / or /Music).
- teamtalk.users.admins: Array of TeamTalk usernames with administrator privileges (e.g., ["admin"]).
- sound_devices.output_device: Output device ID obtained from Step 4.
- sound_devices.input_device: Input device ID obtained from Step 4.

#### Step 6: Start the Bot
Run the following command:
```cmd
python TTMediaBot.py
```

---

## 🎮 Command Reference

Send commands via private message (PM) to the bot or directly in the channel (if channel messages are enabled).

> [!TIP]
> - **All commands start with `/`**: Every command must begin with a forward slash (for example: `/p`, `/s`, `/v 50`, `/h`).
> - **Chatting with the bot operator**: To send a message to the bot owner/operator, simply press **Enter** directly on the bot in TeamTalk, type your message normally (without `/`), and press Enter to send.

### User Commands

| Command | Arguments | Description |
| :--- | :--- | :--- |
| /h | [command] | Shows the general help menu or detailed instructions for a specific command. |
| /p | [query/url/path] | Plays tracks from a search query, web URL (YouTube, streams, etc.), or local file/folder path. Without arguments, toggles Pause / Resume. |
| /s | | Stops playback. |
| /n | [number/?] | Plays the next track, jumps to a track index, or reports current position with ?. |
| /b | | Plays the previous track. |
| /v | [0-100] | Adjusts playback volume (0 to 100%). Calling without an argument displays current volume. |
| /sb | [seconds] | Seeks backward by the specified duration (default: 5 seconds). |
| /sf | [seconds] | Seeks forward by the specified duration (default: 5 seconds). |
| /c | [number/?] | Jumps to a track number or reports the current playlist position with ?. |
| /m | [mode] | Sets playback mode: SingleTrack, RepeatTrack, TrackList, RepeatTrackList, Random. |
| /pt | [-12 to 12] | Shifts playback pitch in semitones (e.g., /pt 2, /pt -2, /pt 0 to reset). Calling without arguments displays the current pitch. |
| /ts | | Toggles silence trimming: Automatically removes leading and trailing dead silence from audio streams. |
| /ws | [-s] | Identifies the song playing in a mix or compilation using Chapters, Shazam, or Google Voice AI. Use /ws -s to bypass chapters and force acoustic recognition. |
| /ly | [name] | Retrieves lyrics for the currently playing song (or specified song name) using multi-source providers (LRCLIB, Musixmatch, NetEase, Genius via syncedlyrics). |
| /sub | | Toggles live video subtitles: Streams real-time synchronized subtitles/captions of the video or song directly onto the bot status message (like YouTube CC). Calling again turns it off. |
| /yl | | Returns the permanent canonical YouTube watch URL of the current playing track. |
| /gl | | Returns the direct CDN stream link of the current track. |
| /sv | [yt/ytm] | Switches playback service: /sv yt (YouTube) or /sv ytm (YouTube Music). |
| /sp | [0.25-4] | Adjusts playback speed. |
| /f | [+/-][num] | Manages Favorites: /f lists, /f + adds current track, /f - removes, /f [num] plays. |
| /r | [num] | Manages playback history (Recents): /r lists recent tracks, /r [num] plays. |
| /qa | [query/url/path] | Adds a track to the playback queue from a search query, web URL, or local file/folder path. |
| /ql | | Lists all tracks currently waiting in the queue. |
| /qr | [num] | Removes a specific track from the queue by index. |
| /qc | | Clears the entire playback queue. |
| /qs | | Skips the current track and immediately plays the next track from the queue. |
| /dl | | Downloads the current track (converted to your selected audio format if configured) and uploads it to the TeamTalk channel. |
| /dlv | | Downloads the current track as a video file and uploads it to the channel. |
| /dlp | [url] | Downloads an entire playlist/album (converted to your selected audio format), zips it, and uploads the archive to the channel. |
| /aad | [link] | Adds a single URL to your custom download queue. |
| /ad | [link1 link2] | Adds multiple space-separated links to your custom download queue. |
| /ld | | Lists all links currently in your custom download queue. |
| /rd | [num/link] | Removes a link from the download list by its index or URL. |
| /ldd | [link] | Directly downloads a link and uploads the audio to the channel. |
| /ads | [1/2] | Downloads custom list: Option 1 (sequential files) or Option 2 (compressed ZIP). |
| /adsc | | Toggles local download mode: saves files locally on the computer instead of uploading to TeamTalk. |
| /jc | | Directs the bot to join the requester's current channel. |
| /sr | [on/off] | Toggles Search Results mode: /p QUERY presents a numbered list instead of playing immediately. |
| /sl | [num] | Selects and plays a numbered track from the last /sr search list. |
| /slc | [num] | Configures the number of search results shown in /sr mode. |
| /ra | [query] | Searches and plays an internet radio station globally. |
| /raf | | Adds the currently playing radio to your radio favorites list. |
| /rmr | [num] | Removes a radio from your radio favorites by its index. |
| /rpf | [num] | Plays a radio from your radio favorites by its index. |
| /tr | [on/off/from to] | Checks status, enables/disables public channel translation, or sets language pair (e.g., /tr on, /tr off, /tr auto en, /tr vi en). |
| /tm | [on/off/end/minutes] | Sets a sleep timer to automatically stop playback (e.g., /tm end, /tm on, /tm off, /tm 30, /tm 45). Use /tm end to stop after the current video/track ends. Check remaining time with /tm. |
| /a | | Displays bot version, author details, and about information. |

---

### Admin Commands
Restricted to accounts listed in the teamtalk.users.admins array in config.json.

| Command | Arguments | Description |
| :--- | :--- | :--- |
| /adh | [command] | Shows the administrator commands list or help for a specific admin command. |
| /cg | [n/m/f] | Changes the bot's account gender (n: None, m: Male, f: Female). |
| /cl | [code] | Changes bot language (e.g., /cl vi, /cl en, /cl pt_BR). |
| /cn | [name] | Updates the bot's nickname on the server. |
| /cs | [status] | Updates the bot's status text message. |
| /cc | [r/f] | Clears cache data (/cc r: clears recents history, /cc f: clears favorites). |
| /cm | | Toggles channel messaging mode between public channel broadcasts and private messages (PM). |
| /ajc | [id] [pass] | Force-joins a channel using channel ID and optional password. |
| /bc | [+/-cmd] | Blocks or unblocks a specific command for non-admin users. |
| /l | | Locks or unlocks the bot (when locked, only admins can issue commands). |
| /ua | [+/-user] | Grants or revokes administrator privileges for a TeamTalk user. |
| /ub | [+/-user] | Bans or unbans a user from interacting with the bot. |
| /eh | | Toggles custom event handling routines. |
| /sc | | Saves current runtime settings to config.json. |
| /va | | Toggles voice transmission on/off. |
| /rs | | Restarts the bot process. |
| /q | | Shuts down the bot. |
| /gcid | | Outputs the current channel ID. |
| /da | [query/link] | Downloads the current track (or specified query/link) as audio and saves it locally to the host machine's downloads folder without uploading to TeamTalk. |
| /dv | [query/link] | Downloads the current track (or specified query/link) as video (.mp4) and saves it locally to the host machine's downloads folder without uploading to TeamTalk. |
| /uf | <file_path> | Uploads a specified local file to the current TeamTalk channel (strict validation: rejects folders and missing paths). |
| /df | [file_name] | Deletes a specific file by name/ID, or deletes all uploaded files currently present in the TeamTalk channel if no argument is given. |

---

## ⌨️ GUI Keyboard Shortcuts and Access Keys

The Server Manager interface (`TTMediaBot-GUI`) is fully accessible for keyboard power users and screen readers (NVDA, JAWS, Narrator):

### Server List Navigation
| Key | Action |
| :--- | :--- |
| `Enter` / `Numpad Enter` | Connect to or disconnect from the selected server. |
| `Applications` / `Shift + F10` | Opens the context menu for the selected server (Connect/Disconnect, Edit Server, Delete Server). |
| `Delete` | Deletes the selected server profile (with confirmation). |
| `Up` / `Down` arrows | Navigates through the server list. |

### Access Keys (Alt Mnemonics)
| Shortcut | Control / Action | Description |
| :--- | :--- | :--- |
| `Alt + S` | **Servers List** | Jumps focus directly to the server list. |
| `Alt + E` | **Search** | Focuses the search box to filter servers in real-time. |
| `Alt + L` | **Language** | Selects the active interface and bot language (`vi`, `en`, `pt_BR`). |
| `Alt + A` | **Audio Format** | Selects the downloaded audio format (`mp3`, `ogg`, `wav`, `flac`, `m4a`, `opus`, `aac`, `wma`). |
| `Alt + M` | **MP3 Bitrate** | Selects MP3 bitrate (e.g., 320 kbps, 256 kbps). Automatically visible when MP3 format is active. |
| `Alt + P` | **Sampling Rate** | Selects playback and download audio sampling rate (e.g., `48000 Hz`, `44100 Hz`, `96000 Hz`). |
| `Alt + C` | **Connect All / Disconnect All** | Connects or disconnects all configured servers at once. |
| `Alt + D` | **Delete All Servers** | Deletes all saved server profiles after confirmation. |
| `Alt + A` / Add Server | **Add Server...** | Opens the dialog to add a new TeamTalk server. |
| `Alt + H` | **Hide Window** | Minimizes the application window to the Windows System Tray. |
| `Alt + V` | **View Logs...** | Opens the live diagnostic log viewer window. |
| `Alt + K` | **Check for Updates** | Checks for new software releases with visible installation progress. |
| `Alt + O` | **Downloads Folder** | Opens the local downloads folder (`downloads/music` and `downloads/videos`) in File Explorer. |
| `Alt + W` | **Visit Website** | Opens the official GitHub repository in your default web browser. |
| `Alt + J` | **Join Telegram Channel** | Opens the official Telegram support channel. |
| `Alt + X` | **Exit** | Fully shuts down all active bot instances and closes TTMediaBot. |

## 🍪 YouTube and YouTube Music Cookies Configuration (Recommended)

Due to YouTube rate-limiting and bot checks, configuring authentication cookies is recommended for reliable, uninterrupted playback.

### How to Export Cookies:
1. Log into your Google / YouTube account in your web browser (Chrome, Edge, or Firefox).
2. Install a Netscape-compatible cookie exporter extension:
   - Chrome / Edge: [Get cookies.txt LOCALLY](https://chrome.google.com/webstore/detail/get-cookiestxt/bgaddhkoddajcdgocldbbfleckgcbcid)
   - Firefox: [cookies.txt](https://addons.mozilla.org/en-US/firefox/addon/cookies-txt/)
3. Visit youtube.com.
4. Click the extension icon, select "Export All Cookies", and save the file as cookies.txt.
5. Create a data folder inside your bot root directory and place the file at data/cookies.txt.
6. Ensure services.yt.cookiefile_path in config.json points to "data/cookies.txt".

---

## 🔧 Windows Troubleshooting and FAQ

### 1. Bot connects but there is no sound
- Verify your audio device settings: Run python TTMediaBot.py --devices to ensure the device IDs specified in config.json under sound_devices match your active Windows playback hardware.
- Test volume levels by sending v 80 to the bot.

### 2. Missing DLL or Module Error on Startup
- Re-run pip install -r requirements.txt in your command prompt.
- Confirm that TeamTalk5.dll and mpv.dll are located directly in the root directory alongside TTMediaBot.py. Refer to Step 2 above if you need to download and set up mpv.dll.

### 3. Running Multiple Bots Simultaneously on Windows
You can run multiple bot instances concurrently on a single Windows machine:
1. Make a copy of config.json (e.g., config_bot2.json).
2. Modify nickname (and username if separate accounts are needed on the TeamTalk server).
3. Open a second command prompt window and start the secondary bot:
   ```cmd
   python TTMediaBot.py -c config_bot2.json
   ```

### 4. Viewing Diagnostics and Logs
All execution logs, track resolution diagnostics, and song identification logs are recorded in:
```
TTMediaBot.log
```
located directly in the bot root directory.

---

## ⚖️ License and Disclaimer

This software is free software distributed under the terms of the [GNU General Public License v3.0 (GPLv3)](LICENSE).

```
TTMediaBot - TeamTalk 5 Media Bot
Copyright (C) 2021 Gumerov Amir Eduardovich
Copyright (C) 2024 João Almeida
Copyright (C) 2026 Smart Thinh
```

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the [GNU General Public License](LICENSE) for more details.
