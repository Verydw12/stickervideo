# stickervideo-editor

Plugin Claude untuk editing video vertikal.

| Skill | Fungsi |
|---|---|
| `edit-reel-kolase` | Reel kolase dengan teks kinetik dan stiker dari repo ini |
| `video-orbit-ootd` | Video affiliate/OOTD bergaya orbit |

## Memasang (Claude Code)

```
/plugin marketplace add Verydw12/stickervideo
/plugin install stickervideo-editor@stickervideo
```

## Menjalankan script orbit sendiri

```
pip install numpy pillow opencv-python-headless
python3 skills/video-orbit-ootd/scripts/orbit.py config.json hasil.mp4
```
ffmpeg harus terpasang. Font diunduh otomatis saat pertama dipakai.
