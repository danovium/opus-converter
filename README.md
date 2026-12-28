# Opus converter script

yeah this is a personal script that I use to convert files to opus (192kbps) as it takes up less space.
Most of it was slopped, you may ignore if this is an issue for you. I have checked all the code myself and fixed things I didn't like
BY DEFAULT, the script DELETES your original files, if you do not want this, please set 'DELETE_ORIGINALS' to False. 

### Instructions
- make python venv
- install ffmpeg and mutagen
- cd to your music folder
- run

only really tested on linux, I don't know how well it will work on other OSes

also the script automatically sorts all songs into Artist/Album/song.opus, for convenience
it also scans subfolders too
