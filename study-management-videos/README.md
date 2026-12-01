# Strategic Management — GitHub render pack

Clean study material, checked against the 17 handwritten photos.
No invented content. Break-even Analysis is a heading only, as in the notes.
Units: 1, 3, 4, 5. There is no Unit 2 in the notes.

## What is in this pack

- study-management-videos/unit-01/ — slides S01-S14 (1920x1080 PNGs), concat.txt, audio.mp3 (12m33s), narration.txt
- study-management-videos/unit-03/ — slides S15-S18, concat.txt, audio.mp3 (3m58s), narration.txt
- study-management-videos/unit-04/ — slides S19-S22, concat.txt, audio.mp3 (3m44s), narration.txt
- study-management-videos/unit-05/ — render_slides.py, durations.json, slides slide1-7.png, concat.txt, audio.mp3 (2m28s), narration.txt
- study-management-videos/study_video.py + durations.txt — Manim source for the stills, if you want to re-render a slide
- strategic-management-CLEAN.md — full clean study material, with the audit of mistakes fixed
- .github/workflows/study-unit-01.yml, study-unit-03.yml, study-unit-04.yml, study-unit-05.yml — one workflow per unit

## How to use on GitHub

1. Copy the whole pack into the repo, keeping the folder names exactly as they are.
   Keep it separate from the pipeline folders.
2. Commit and push.
3. In GitHub, go to Actions, pick e.g. "Study Management Unit 01 render", Run workflow.
4. When it finishes, download the artifact (unit01-video, etc.). That is the finished video with sound.
5. Unit 5: the workflow re-renders its 7 slides from render_slides.py first, then assembles the video. Units 1, 3, 4 use the PNG slides already in the pack, so no Manim install is needed on the runner.

## Video lengths

- Unit 1: 12m33s, 14 slides
- Unit 3: 3m58s, 4 slides
- Unit 4: 3m44s, 4 slides
- Unit 5: 2m28s, 7 slides
