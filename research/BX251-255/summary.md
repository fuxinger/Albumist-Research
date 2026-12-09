# Derived compact results
Timestamp test, 24 clips, 144 targets. Exact active-frame agreement: index 54, nearest 138, display 144, FFmpeg fps=1:start_time=0:round=up 144. Mean distance to active source time: .8367/.0267/0/0 sec. Event in any sample: 12/18/24/24 clips; event at 2s: 6/18/18/18. Display is reference definition, FFmpeg confirms. Not independent natural data.
Motion test, 24 clips, 1272 frame pairs, 2 artificial textures. Clip-macro MAE in px/s:
| Estimator | Nominal | Average | PTS |
|---|---:|---:|---:|
| Farneback all |44.3662|33.3909|20.3028|
| Phase random |94.8982|26.7576|2.3672|
| Phase periodic |903.3592|288.5221|505.1264|
Gate phase response >=.3 and dt<=.2: random 570/636 accepted, pair-weighted MAE 2.7452 vs ungated 2.6994, within5 .7789 vs .8003. Periodic 0/636 accepted. Periodic roll witness exact pixel equality. No robust universal speed estimator; not semantic importance.
Verification PASS: 2592 main decoded frames (plus 144 FPS samples), 576+7632 stored method decisions, 48 clips. Raw SHA256 results.json bd1eb42746b7ad0a3e621c19c63a3e242b9ccef8259858c8f8031d4027642cab; motion.json 70efaa71c1148e205b886dffd612059ad43055161aa1844db9aa96d6a65bff4b. Full data in delta. No native or human acceptance.
