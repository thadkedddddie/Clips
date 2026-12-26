# Rook Retells, 24-hour run (3D party style)

Thad asked on Dec 23, 2026: "over the next 24 hours every two hours research a vid to make in that style and post it on the acc".
Account = Rook Retells (YouTube UCxur9RqiIYIwp8-NgN1JUbg, TikTok @rook.retells). NOT Instagram. NOT Your Stories. Free only: no vidIQ credits.
Stop: last run is Dec 24, 8 PM ET. Nothing new after 10 PM ET Dec 24.

## VOICE AND LENGTH (Thad, Dec 24, applies to every video from now on)
- Narrator = Kokoro Adam (am_adam) for every Rook video. NEVER use Michael (am_michael) again, for any part.
- George (bm_george) is only for party videos, never Rook.
- Every video is at least 61 seconds. Adam may read at a different speed than Michael, so check the printed length after recording.
- The voice files now stop with an error if a line uses Michael or the audio is under 61 seconds. Fix the cause, don't remove the check.
- Adam speed about 1.06.
- The five older videos waiting for YouTube (Petrov, Nome, Okene, Tilly, Poon Lim) still have Michael baked in: do NOT upload those files. Re-voice first: python3 voiceN.py, python3 mix.py eN, then the run chain (about 11 min each).
- Until then the YouTube try each run uses the newest Adam-voiced video (first: moon_yt.mp4, title "On Christmas Eve they went behind the Moon with one engine. #shorts"; then candy_yt.mp4, title "He dropped candy to hungry kids from his plane. #shorts").

## Each run
1. SERIOUS TONE (Thad, Dec 24): real events told straight and dramatic, not funny. No gag bubbles, dancing or party music. Pick one gripping true story from history (2-4 searches; at least two good sources per claim; drop myths or say "the story goes").
   Clear stakes and a real turn. Say it when historians disagree. No gore, no hard drugs, no real modern person made to look bad, no invented quotes for real people.
   Mix eras and places. Skip anything in DONE below or already on either channel.
2. Script about 165-185 spoken words, 66-75 seconds (never under 61). Hook in the first 3 seconds, "you" as the character,
   a % meter, twist, then vote1 / voteA / voteB, then "Follow for daily history stories."
3. New files: add the lines to EP in voice.py (run only that episode), write eN.js (cast, sets, shots, METER, BUB, VOTE, WHO) using e1/e2/e3.js as the pattern,
   add an `if e=='eN'` sound block to mix.py (public-domain tunes or synth only).
4. `bash sheet.sh eN` and LOOK at sheet.jpg. Fix covered faces, cropped people, empty frames. Bubbles go above heads.
5. `nohup setsid bash go.sh eN &` (12-15 min), `python3 mix.py eN`, `bash fin.sh eN "Name.mp4"`, look at check.jpg.
6. `bash enc.sh "Name.mp4" name_yt.mp4 eNx` = 1080p copy under 3.7 MB for Chrome's upload limit.
7. Post once each, public, about 2 hours after the last one:
   - YouTube: after 3 AM ET use Composio (workbench, YOUTUBE_MULTIPART_UPLOAD_VIDEO, account youtube_affray-parado, category 27) with the full-size file staged through vidiq_video_upload.
     If the daily limit is hit, use YouTube Studio in Chrome: not made for kids, public.
   - TikTok: TikTok Studio in Chrome, everyone, comments on, AI-generated label ON, content check ON, wait for "No issues found".
   - Title ends in "(True Story) #shorts". Caption has the A/B question and "Follow for daily history stories!"
   Check the channel first so nothing is ever posted twice. If a check finds a problem, fix it or skip the post and say so.
8. Add it to The Machine (artifact e885c92b-0ab9-4034-927f-9194c3a66280): LATEST[1], VIDS yt1/tt1 + STATS, a VNAME line.
9. Add the topic to DONE, push source + video to clips repo branch rook-retells.
10. If the Chromebook is unreachable: retry for ~6 min, still do YouTube, keep the TikTok copy, and post it later (spaced out) when Chrome is back.
Close the Chrome tab when done. Finish with a 2-line message: story, links, anything Thad has to fix.

## DONE (never repeat)
Titanic, Pompeii, Apollo 13, Hannibal, Chilean miners, Shackleton, Emu War, Chernobyl, Hindenburg, Johnstown Flood, Thai cave, Hudson landing,
Mutiny on the Bounty, Kentucky Meat Shower, Dog Saint (Guinefort), 1904 Marathon, Juliane Koepcke, Eggnog Riot, Santa wrong number (NORAD), Christmas Truce, Donner Party, Pig War (1859), Caesar and the pirates, Wojtek the soldier bear, 6 days alone on Everest (Dawa Sherpa, 2026), Louvre heist (2025), Artemis 2 (2026), Halifax explosion / Vince Coleman (1917), Stanislav Petrov / 1983 nuclear false alarm, 1925 serum run to Nome (Balto + Togo), Harrison Okene / 60 hours in a sunken tugboat (2013), Tilly Smith / 2004 tsunami beach warning, Poon Lim / 133 days on a raft (1942), Gail Halvorsen the Candy Bomber / Berlin airlift (1948), Apollo 8 / Christmas Eve at the Moon (1968), Washington crossing the Delaware / Trenton (1776)

## Extra set, Dec 24 (separate chat)
- Modern sets + cast (party house, front door, street, kitchen, cops, DJ) are in lib2.js. Use build2.sh (as build.sh), voice6.py + eps.py, mix2.py (edm() party beat, doc() serious score), overlay2.js (METER.txt = text labels instead of %).
- Rook extras are e101-e103 (serious, real recent events). p1-p3 are Your Stories party comedy.
- Thad, Dec 24: Rook Retells should be serious, real events, not funny. Your Stories should be funny and party oriented.

## Tips (a run takes about 30 min)
- voice4.py = voice.py with only one episode in EP. Copy it to voiceN.py and swap the lines. Narrator stays am_adam.
- e4.js has reusable hats (nap/kepi/shako/bic/pickel/straw), belts, pig, rifle, flash, smoke, ships, flags, cannons, sacks, farm/beach/deck/palace sets. Copy what you need: each eN.js stands alone.
- Use `nap` hair under tall hats (swoop pokes through). Camera z about 5 fits 2 people, 6+ for a group.
- `grep -c` nothing: after sheet.sh pass times, e.g. `bash sheet.sh e4 3.0 16.9`, to see the exact moments.
- YouTube dialog: Next is at the bottom right (its height changes with the window), so take a screenshot first.
- e5.js has: pirates, Romans (toga, helmets, laurel), island day/night, ship deck, galleys, campfire, chest, cage, throne. eng.js at() now resets tilt, so set g.rotation.x AFTER at().
- e6.js has: bear (a Guy with fur, works with every pose), Polish/British soldiers, truck, ammo crates, desert camp day/night, showers, dock + ship, hill, zoo, badge.

## Another chat also posts here (seen Dec 24, 2:30 AM)
Thad's other chat makes recent-event Rook videos with this same engine: Everest 6 days alone (TikTok 3:35 AM), Louvre heist (5:35 AM), Artemis II / farthest humans (likely ~7:35 AM). Never repeat those topics, never touch those posts,
check both content lists for new scheduled posts each run, and keep at least 45 min between posts.

## Serious episodes, the quick way (e7 = Halifax is the pattern)
- voice7.py via ep7.py; build7.sh / sheet7.sh / go7.sh use overlay2.js (METER.txt labels, BUB=[]). doc() from mix2.py is now inside mix.py.
- Render is about 8 min, enc.sh about 4 min. `.visible` must be true/false, never 0/1 (three.js ignores 0).
- e7.js has: harbor + steamers, fire, smoke, steam, explosion cloud, white flash, station office, telegraph desk, clock, wires, steam train + cars, ruins, city Christmas tree, 1910s hats and coats.
- shrink.sh leaves *.log and *.mbtree files: delete them before committing.
- YouTube views on the back-to-back posts have been near 0. Check this at the 10:10 AM halfway run.

## YouTube upload limit (hit Dec 24, 6:33 AM on the Rook channel)
- Studio said "Daily upload limit reached. Verify, or wait 24 hours." Only Thad can verify. Do NOT try to get around it (no API, no other account).
- OWED TO YOUTUBE, oldest first: petrov_yt.mp4 (title "The computer said 5 nuclear missiles were coming. He said no. #shorts"; already on TikTok 7722832671914691871);
  nome_yt.mp4 (title "The only way to save this town was dogs. #shorts"; already on TikTok 7722862576085781791). Tried 8:29 AM: still capped;
  okene_yt.mp4 (title "Trapped at the bottom of the ocean for 60 hours. #shorts"; already on TikTok 7722893345571261727). Tried 10:12 AM: still capped;
  tilly_yt.mp4 (title "A 10 year old saved 100 people because she paid attention in class. #shorts"; already on TikTok 7722919973223501087). Tried 12:10 PM: still capped;
  raft_yt.mp4 (title "He was alone on a raft in the ocean for 133 days. #shorts"; already on TikTok 7722955640187964703). Tried 2:26 PM: still capped.
- Each run: try YouTube ONCE with the oldest owed video. If it goes through, post only that one and add the new video to this list. If it says limit, close the window, post the new one to TikTok only, add it here.
- The tail of the list goes out on later days, spaced apart; say so in the 8:10 PM wrap-up.

## e8 = Petrov (fastest run so far, posted 25 min after the start)
- After ANY edit to eN.js run build7.sh (or sheet7.sh) before go7.sh: go does not rebuild. METER labels: 20 characters max or they run off the screen.
- Fix a few seconds: `node r.mjs eN vid START END out.mp4` (frames), then trim + concat in ffmpeg.
- e8.js has: bunker with alarm screens and sirens, control desk, phone, logbook, big clock, satellite + Earth, missiles, night city, sunrise path, officers.

## e9 = Balto and Togo (posted 21 min after the start)
- e9.js has: sled dogs (mkdog/dpose/team: run cycle, lead dog + 6, sled, driver), parkas with fur hoods and mittens, fog (fog()), wind-blown snow (wnd), snowfield + sea ice that scroll, cracked ice, snow town, sick room, Alaska map with moving route, bronze statue, park.
- Name clash: eng.js already owns W, H, V, C, D, S. Do not reuse them.
- Views, 8:32 AM: every TikTok since 3:35 AM has 0-3 views (Wojtek at 2:32 AM got 151); every YouTube Short since Caesar has 0. Told Thad; the 10:10 AM run must follow up on this first.

## Halfway check, Dec 24 10:12 AM
- TikTok: the 8 posts before 3 AM got 74-151 views each. The 7 posts from 3:35 AM to 9:40 AM got 0-3 each, including the old flat-style plane-fall one, so it is not the 3D style. No warning or removal showed on any post.
- YouTube: last good one is Christmas Truce (178). Shorts since Caesar have 0-1. Channel upload cap still on.
- Asked Thad twice (8:32 and 10:35 AM) to slow to 2-3 a day. If he has replied, do what he said first.

## e10 = Okene
- e10.js has: sea with animated waves, breaking wave, rain, tugboat (upright and upside down), sea floor, bubbles, flooded cabin with see-through water, flooded hallway, divers with helmets and lamps, close-up hands, pressure chamber, deck, reef with fish, scuba suit + mask.
- eng/common also own `buzz` and `swoop` hair. Underwater shots need key light about 2.3 or faces go too dark.

## VIDEO 8 = Tilly Smith, POSTED to TikTok Dec 24 12:14 PM (7722919973223501087). YouTube owed.
- Files: "Rook Retells - The Girl Who Saved the Beach.mp4" (send to Thad), tilly_yt.mp4 (upload copy). 1:16, checked frame by frame.
- TikTok caption: A 10 year old saved a whole beach because she paid attention in class. Thailand, 2004, true story. Stay with family or warn everyone, A or B? #truestory #history #tsunami #geography #storytime
- YouTube title: A 10 year old saved 100 people because she paid attention in class. #shorts (add to OWED list if still capped)
- 12:15 PM views: TikToks since 3:35 AM still 0-3. YouTube: Truce 221, Santa 1,073, Pig War 31, others 0-2.
- Thad, 10:56 AM: "Keep every 2 hours" (asked about pace, he chose this). Do not ask him again about pace today; just report views.
- e11.js has: beach with foam shoreline, palms, umbrellas, hotel with balcony, classroom + chalkboard, big incoming wave, candles, family, guard, tourists.
- The shirt YouTube channel (@membersofnothing) was terminated by YouTube on Dec 24. If Rook's Studio ever shows a warning, stop YouTube uploads and tell Thad right away.

## e12 = Poon Lim (posted 2:32 PM, 22 min after the start)
- run12.sh chains build, render, final cut and upload copy (about 14 min total). A tool call caps at 10 min: start it in the background, then wait.
- e12.js has: raft (bobs with the sea: onR/sitR/stR, optional canvas roof), cargo ship + far ship, torpedo with foam trail, sinking ship, steward deck + tray, supplies, flashlight/spring/hook close-up, fishing line + fish, shark + fin, Navy plane, gulls, storm, fishing boat + 3 fishermen, map with a moving route, medal + hall, flare.
- Seated heads get cut off by the top label: aim the camera at about y 1.7 and stay 4+ away.
- 2:30 PM views: TikTok Truce 133, Santa 119, Hudson 120, Wojtek 152, Caesar 94, Pig War 78, Eggnog 94; every TikTok since 3:35 AM 0-4. YouTube: Truce 253, Santa 1,078, Pig War 32, rest 0-2.

## e13 = Candy Bomber (posted 4:29 PM, 19 min after the start)
- e13.js has: bombed-out city street, roadblock + soldiers, 4-engine cargo planes (mkpl/fly, nose is +x), parachutes with candy (falls), 6 kids with cheer/kd poses, barbed fence, airfield, barracks, office, colonel + general, newspaper, truck, crate, sacks.
- 4:27 PM: YouTube still capped (tried candy_yt). Views: TikTok Truce 170 (13 likes), Wojtek 155, Santa 138, Hudson 127, Eggnog 107, Caesar 103, Pig War 80; posts since 3:35 AM 0-7, but likes + comments are starting. YouTube: Truce 302, Santa 1,078, Pig War 35, rest 0-2.

## e14 = Apollo 8 (posted 6:30 PM, 20 min after the start)
- e14.js has: Moon with craters (moonMk), Earth (earthMk), Apollo ship with engine flame (ship), Saturn V + tower + launch smoke, capsule cabin with a window that can show Moon or Earth, astronauts in caps or bareheaded, Mission Control + desk, 1968 living room with TV, tree, garland.
- `flat` hair is the good short 60s haircut (no bald spot).
- The 1904 Marathon TikTok went out by itself at 5:35 PM. YouTube still capped at 6:28 PM (tried moon_yt).
- 6:29 PM views: TikTok Truce 227 (21 likes), Santa 158, Wojtek 156, Hudson 129, Eggnog 110, Caesar 104, Pig War 82; posts since 3:35 AM 0-7. YouTube: Truce 344, Santa 1,078, Ferrari 532, Pig War 36, rest about the same.

## VIDEO 12 of 12 = Christmas Night Gamble (Washington, 1776). THE 24-HOUR RUN IS FINISHED. Do not start more runs from it.
- Posted Dec 24 8:30 PM: TikTok 7723047822743883039, YouTube 0a83enCW8Lo.
- The YouTube limit had lifted by 8:33 PM, so Christmas Eve at the Moon went up too: H0B26MAscV0.
- STILL OWED TO YOUTUBE: candy_yt.mp4 (Adam voice, ready). petrov, nome, okene, tilly, raft: Michael voice baked in, re-voice with Adam before uploading. Space them out, one or two a day.
- Final views 8:16 PM: TikTok Truce 246, Santa 165, Wojtek 156, Hudson 129, Eggnog 110, Caesar 104, Pig War 82, everything after 3:35 AM 0-7. YouTube Santa 1,078, Truce 372, Pig War 45, rest 0-3.
- e15.js has: tricorn hats, wigs, Continental and Hessian uniforms, muskets, Durham boats + oars, river with ice floes, tent camp, campfire, snowy road, colonial town, card table room, cannons with smoke.

## p5 = My Grandma STOLE A Cop Car (Your Stories, Dec 25)
- George voice (bm_george 1.2), 1:16. Run: python3 voice6.py p5, bash build2.sh p5, python3 mix2.py p5, bash sheet2.sh p5, bash go.sh p5 (8 min), bash fin.sh p5 "Name.mp4".
- p5.js has: grandma with party hat, ride() = someone sticking out of the cop car roof, donuts with smoke + tire marks, pajama neighbors, conga line, walkie-talkie, police mic, fireworks (fire()), crate of rockets, bingo card, cop tears. mix2.py p5 has siren, engine, skid, rocket sounds.
- 9:16 is narrow: at camera distance 6 only x -1.6 to 1.6 shows. Angle cars about 55 degrees (ry -.95) instead of side-on.
