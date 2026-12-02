# অজানা রহস্য documentary pipeline
- render_doc.py: builds timeline from 3 voice parts (audio/v1-3.mp3) + Scribe transcripts.json, Ken Burns scene clips (img/NN.png, anchors in SC), xfade join, Bengali subtitles + chapter cards -> base.mp4
- finalize_doc.py: voice+music mix (music looped x3 with acrossfade, aligned so the track's own ending lands at the video end), platform watermark + end card, fade out -> final_yt.mp4 / final_fb.mp4
- Font: NotoSansBengali bengali-700 + latin-700 merged (fontTools). Voice: Firose z0Zv03cQPQE5lnzMLXVz.
