"""Additional public guide pages for Stemline101.

Each entry feeds the guides index, the "More guides" footer, the routes, and
the sitemap (see guides.py and main.py).
"""

MORE_GUIDES = [
    {
        "slug": "how-to-remove-vocals-from-a-song",
        "short": "Remove vocals",
        "title": "How to Remove Vocals from a Song (Instrumental and Acapella)",
        "desc": "How to remove vocals from a song or isolate them, why AI separation beats the old phase trick, and what results to expect.",
        "summary": "Make an instrumental or an acapella from any song, and why AI separation works far better than the old phase-cancellation trick.",
        "body": """
<h1>How to Remove Vocals from a Song (Instrumental and Acapella)</h1>
<p class="lede">Removing the vocal gives you an instrumental. Keeping only the vocal gives you an acapella. Both come from the same step: separating the song into stems.</p>

<h2>The old trick: phase cancellation</h2>
<p>Before AI tools, the common method was phase cancellation. A stereo song is two channels, left and right. If you flip the polarity of one channel and add the two together, anything that sits exactly in the center of the mix cancels out. Lead vocals are usually panned to the center, so they get quieter or disappear.</p>
<p>The trouble is that plenty of other things sit in the center too. The kick drum, the snare, and the bass guitar often go there as well, so they fade along with the voice. Reverb on the vocal is spread across both channels, so a ghostly echo of the voice stays behind. Mono recordings cannot be processed this way at all, because the two channels are identical and everything cancels. The result is usually thin, hollow, and full of artifacts.</p>

<h2>The modern way: AI stem separation</h2>
<p>AI separation models do not rely on panning. They learn what a voice looks and sounds like and estimate the vocal as its own track, while the drums, bass, and instruments stay intact. Because the vocal comes out as a separate stem, you can do either job: mute it for an instrumental, or solo it for an acapella. If you want the background on how this works, read <a href="/guides/how-ai-stem-separation-works">how AI stem separation works</a>.</p>

<h2>Making an instrumental</h2>
<ol>
  <li>Upload an MP3 or WAV and let it split into stems.</li>
  <li>The four stems load onto a deck by themselves when the split is done.</li>
  <li>Press MUTE under VOCALS.</li>
  <li>Play the song through and listen for leftovers. If you hear a faint echo of the voice, lowering the instruments fader a little can hide it.</li>
</ol>
<p>This is the usual approach for karaoke, for practicing a vocal part, and for putting new vocals over an existing backing track.</p>

<h2>Making an acapella</h2>
<p>Press SOLO under VOCALS, or mute everything else. The isolated voice is handy for mashups, for studying phrasing, and for remixes. An acapella pulled from a finished song will usually carry a trace of reverb tails and a little bleed from loud drums. Those are normal, and they are less noticeable once the acapella sits inside a new mix.</p>

<h2>What about backing vocals?</h2>
<p>Models tend to group lead and backing vocals together in the vocal stem, so muting that stem removes both. Some harmonies and ad-libs that are heavily processed can end up in the instruments stem instead. If a few background voices remain after you mute the vocals, check the instruments stem.</p>

<h2>Tips for better results</h2>
<ul>
  <li><strong>Start with the best file you have.</strong> A WAV or high-bitrate MP3 gives the model more detail to work with. See our guide to <a href="/guides/getting-cleaner-stems">getting cleaner stems</a>.</li>
  <li><strong>Pick songs with a clear vocal.</strong> Dry, upfront vocals separate more cleanly than ones buried in heavy reverb or layered with guitars.</li>
  <li><strong>Judge the instrumental in context.</strong> A faint vocal ghost is easy to hear when you listen alone with headphones, and much harder to notice at a party or under new vocals.</li>
</ul>

<h2>A note on rights</h2>
<p>Removing vocals does not change who owns the song. Use instrumentals and acapellas from music you own or have permission to use, and check the licensing before you perform or release anything built from someone else's recording.</p>

<p>Want to try it? <a href="/">Split a song in Stemline101</a>.</p>
""",
    },
    {
        "slug": "how-to-make-a-mashup",
        "short": "Make a mashup",
        "title": "How to Make a Mashup Using Stems",
        "desc": "A step-by-step guide to making a mashup: choosing songs, matching tempo and key, layering vocals over instrumentals, and mixing the result.",
        "summary": "A step-by-step project for blending the vocal from one song with the instrumental of another.",
        "body": """
<h1>How to Make a Mashup Using Stems</h1>
<p class="lede">A mashup puts parts of two or more songs together so they sound like one new track. Stems make that possible, because you can take the vocal from one song and the drums and bass from another.</p>

<h2>Step 1: Pick songs that can work together</h2>
<p>The best mashups start with a good pairing. Look for songs that share at least one of these:</p>
<ul>
  <li><strong>Similar tempo.</strong> Two songs within a few BPM of each other need very little stretching. Songs at half or double each other's speed also work well.</li>
  <li><strong>The same or a neighboring key.</strong> This keeps the vocal melody from clashing with the chords underneath.</li>
  <li><strong>Contrasting roles.</strong> A song with a strong vocal pairs nicely with a song that has a groove and a sparse top end. Two busy, vocal-heavy songs usually fight each other.</li>
</ul>
<p>Our guide to <a href="/guides/mixing-stems-bpm-and-key">BPM and key basics</a> covers how to check and match both.</p>

<h2>Step 2: Split both songs</h2>
<p>Upload each song and let it separate into stems. Splitting takes time, so do it ahead and press SAVE under each stem you want to keep in your Library. Then you can load them quickly when you start mixing.</p>

<h2>Step 3: Choose a foundation and a topline</h2>
<p>Most mashups use one song as the foundation and another as the topline.</p>
<ul>
  <li><strong>Foundation:</strong> the drums and bass (and often the instruments stem) from one song.</li>
  <li><strong>Topline:</strong> the vocal from the second song.</li>
</ul>
<p>Load the foundation stems onto Deck A with LOAD A, then put the vocal on Deck B with LOAD B. Resist the urge to use everything. Two basslines or two lead vocals at the same time make the mix muddy and confusing.</p>

<h2>Step 4: Match tempo and key</h2>
<p>Songs are matched to 120 BPM when they load, so the vocal and the foundation start at the same speed. If you move one deck's TEMPO slider, press SYNC on the other deck to match it. Turn on KEY LOCK if you do not want the pitch to move with the speed. Then listen for key clashes. The decks do not have a key control, so if the vocal sounds off against the chords, try a different song in a closer key.</p>

<h2>Step 5: Line up the downbeats</h2>
<p>Even at the same tempo, the two parts need to start on the same beat. Songs are built in phrases of 4, 8, or 16 bars. Start the vocal where one of its phrases begins, and line that up with the start of a phrase in the foundation. If it feels slightly early or late, drag that deck's waves on the screen until the downbeats hit together.</p>

<h2>Step 6: Balance the levels</h2>
<ul>
  <li>Move each stem's fader so nothing jumps out. Stems from different songs arrive at different loudness.</li>
  <li>Bring the vocal up until every word is clear, then stop.</li>
  <li>If the instruments crowd the vocal, lower the instruments fader a little.</li>
</ul>

<h2>Step 7: Add shape</h2>
<p>A mashup that stays the same the whole way through gets boring. Try bringing stems in and out: start with only drums, add the bass, then bring the vocal in on a chorus. Drop the drums for a breakdown, then bring them back for the final section. Even simple changes in which stems are playing give the track a sense of movement.</p>

<h2>Common problems</h2>
<ul>
  <li><strong>It sounds crowded.</strong> Remove a stem. Fewer parts almost always sound better.</li>
  <li><strong>The vocal sounds robotic.</strong> You stretched or shifted it too far. Pick a different song, or move the other stems toward the vocal instead.</li>
  <li><strong>It feels off the beat.</strong> The downbeats are misaligned by a fraction. Drag the waves on the screen rather than changing the tempo.</li>
  <li><strong>The vocal has a watery quality.</strong> That is a separation artifact. It is usually masked once the vocal plays with the rest of the mix.</li>
</ul>

<h2>A note on rights</h2>
<p>A mashup is built from other people's recordings. Using it privately or for practice is one thing, but releasing or performing it publicly may require permission from the rights holders. Check the licensing before you share anything widely.</p>

<p>Ready to build one? <a href="/">Open the Stemline101 decks</a>.</p>
""",
    },
    {
        "slug": "how-to-make-a-ringtone-from-a-song",
        "short": "Make a ringtone",
        "title": "How to Make a Ringtone from a Song",
        "desc": "How to turn a favorite song into a custom ringtone, choose the best section, use stems for a cleaner loop, and set it on iPhone or Android.",
        "summary": "Pick the best 20 to 30 seconds of a song, clean it up with stems, and set it as your ringtone.",
        "body": """
<h1>How to Make a Ringtone from a Song</h1>
<p class="lede">A good ringtone is a short, recognizable slice of a song that you can hear over background noise. Here is how to pick one and, if you want, use stems to make it stronger.</p>

<h2>Step 1: Choose the right section</h2>
<p>You only need 20 to 30 seconds. A few things make a section work as a ringtone:</p>
<ul>
  <li><strong>A strong hook.</strong> The chorus or a memorable riff is easier to recognize than a verse.</li>
  <li><strong>A clear start.</strong> Pick a point where the sound begins on a beat, so the ringtone starts right away instead of fading in slowly.</li>
  <li><strong>Not too quiet.</strong> A soft intro will get lost in a pocket or a busy room.</li>
</ul>

<h2>Step 2: Decide what should play</h2>
<p>This is where stems help. Instead of using the whole song as-is, you can shape what you hear.</p>
<ul>
  <li><strong>Instrumental only.</strong> Mute the vocals if you want something less intrusive, especially for a work phone.</li>
  <li><strong>Drums and bass.</strong> A rhythmic ringtone that is punchy and easy to notice without any melody.</li>
  <li><strong>Vocal hook on its own.</strong> Solo the vocals to pull out one memorable line for a ringtone that is instantly recognizable.</li>
  <li><strong>Drop what is distracting.</strong> If the guitars or keys in a section are too busy, mute the instruments stem and keep the rest.</li>
</ul>
<p>To get these stems, upload the song and let it separate. Our guide to <a href="/guides/how-to-remove-vocals-from-a-song">removing vocals from a song</a> walks through the basics.</p>

<h2>Step 3: Trim it to length</h2>
<p>There are two ways to get the sound out of Stemline 101:</p>
<ul>
  <li><strong>One stem:</strong> press SAVE under it, click its name in the Library, and press DOWNLOAD. This works on a free account, and the stem comes out at the song's own speed.</li>
  <li><strong>The whole mix:</strong> press DOWNLOAD MIX AS ONE MP3 (Premium). It keeps your mutes, faders, and tempo. Songs are matched to 120 BPM when they load, so turn on KEY LOCK and move the TEMPO slider first if you want the original speed.</li>
</ul>
<p>Then trim the file in any audio editor. Some points to keep in mind:</p>
<ul>
  <li>iPhone ringtones are limited to 40 seconds. Android phones are more flexible, but 20 to 30 seconds is plenty for any phone.</li>
  <li>Cut at a natural boundary, such as the end of a phrase, so the loop does not sound chopped.</li>
  <li>Add a very short fade at the start and a longer one at the end to avoid clicks and an abrupt cutoff.</li>
</ul>

<h2>Step 4: Set it on your phone</h2>
<p>The exact steps depend on your phone and software version, so check your phone's own help pages if the menus look different.</p>
<ul>
  <li><strong>iPhone:</strong> ringtones use the .m4r format. You can convert and add the file with the Music app or Finder, or create one in GarageBand, then choose it under Settings, Sounds &amp; Haptics, Ringtone.</li>
  <li><strong>Android:</strong> most phones accept MP3 files. Copy the file into your phone's Ringtones folder, then choose it under Settings, Sound, Phone ringtone.</li>
</ul>

<h2>Make a text or alarm sound</h2>
<p>A text alert only needs a second or two, and you can cut one right on the decks. Pause the deck, drag across a wave to highlight a drum hit or a single word, then right-click it, name it, and save it. It goes in the SAMPLES folder, and with Premium you can download it from there. The steps are on the <a href="/how-to-sample">How to sample</a> page.</p>

<h2>Tips for a ringtone you will not get sick of</h2>
<ul>
  <li>Test it in a noisy place. Something that sounds great with headphones can disappear in a car or a crowded room.</li>
  <li>Avoid very bass-heavy mixes, since small phone speakers cannot reproduce low frequencies.</li>
  <li>Keep the volume consistent. If you boost a quiet section, listen for distortion.</li>
</ul>

<h2>A note on rights</h2>
<p>Making a ringtone for your own phone from music you own is a very common personal use. Selling or distributing ringtones made from other people's recordings is a different matter and may require permission.</p>

<p>Want to try it? <a href="/">Split a song in Stemline101</a>.</p>
""",
    },
    {
        "slug": "dj-techniques-with-stems",
        "short": "DJ techniques",
        "title": "DJ Techniques with Stems: Transitions, Layering, and Bass Swaps",
        "desc": "Practical DJ techniques using stems: acapella over instrumental, bass swaps, drum layering, and building energy by adding and removing parts.",
        "summary": "Practical ways to use stems in a live set: bass swaps, acapella layering, drum loops, and building energy.",
        "body": """
<h1>DJ Techniques with Stems: Transitions, Layering, and Bass Swaps</h1>
<p class="lede">Stems turn a song from one block into separate parts you can bring in and out. That opens up transitions and layers that are hard to do with two finished tracks.</p>

<h2>Prepare before you play</h2>
<p>Splitting a song takes time, so do it ahead of your set. Build your library with the songs you plan to play, then load stems as you need them. It is also worth checking the tempo and key of the songs you want to blend. Our guide to <a href="/guides/mixing-stems-bpm-and-key">BPM and key basics</a> explains how to match them.</p>

<h2>Technique 1: Acapella over an instrumental</h2>
<p>This is the classic stem move. Keep the drums, bass, and other parts of the first song running, and bring in the vocal from a second song. It works best when both songs are close in tempo and in compatible keys. Start with the vocals fader down, then bring it up on the first beat of a phrase.</p>

<h2>Technique 2: The bass swap</h2>
<p>When you blend two songs, both basslines playing at once sounds muddy. A bass swap solves that.</p>
<ol>
  <li>Bring in the new song with its BASS muted, so you hear the drums and melody but not its bassline.</li>
  <li>Let both songs run together for a phrase or two.</li>
  <li>At a phrase change, mute the old song's BASS and unmute the new song's BASS at the same time.</li>
</ol>
<p>DJs without stems do this with the low EQ knob. Muting the bass stem is cleaner, because it takes out the bassline and leaves the kick drum alone.</p>

<h2>Technique 3: Drum layering</h2>
<p>Laying the drums from one song under the music of another adds energy or changes the groove. A steady drum stem is also a useful bridge between two songs with different feels: bring in drums from the next song first, so the beat carries you over before the melody changes.</p>

<h2>Technique 4: Dropping parts for a breakdown</h2>
<p>Mute the drums for a few bars and let the vocal and the melody hang by themselves, then bring the drums back in on a downbeat. The contrast makes the return of the beat feel bigger. You can also do the opposite and drop the vocal to let the instrumental breathe.</p>

<h2>Technique 5: Building energy by adding parts</h2>
<p>A simple way to make a set feel like it is going somewhere is to add stems one at a time. Start with drums and bass, add the instruments stem, and save the vocal for last. Each new element lifts the energy without raising the overall volume.</p>

<h2>Technique 6: Hot cues and loops</h2>
<p>Save the start of a chorus or a drum break as a HOT CUE, then press the same button to jump straight back to it. Press a LOOP button to repeat 1, 2, 4 or 8 beats, which gives you more time to bring in the next song. Press it again and the song carries on.</p>

<h2>Keep the mix clean</h2>
<ul>
  <li><strong>One bass at a time.</strong> Always.</li>
  <li><strong>One lead vocal at a time.</strong> Two vocals compete unless one is clearly in the background.</li>
  <li><strong>Watch your levels.</strong> Stems from different songs arrive at different loudness. Check each stem's fader before you rely on it.</li>
  <li><strong>Leave some space.</strong> Lower or mute the instruments stem when the vocal needs room.</li>
</ul>

<h2>Phrasing matters</h2>
<p>Bring new parts in on the first beat of a phrase, usually every 8 or 16 bars. Transitions that land on a phrase boundary sound intentional, and transitions that land mid-phrase sound sloppy even when the tempo is perfectly matched.</p>

<h2>Practice and monitoring</h2>
<p>A separate headphone output lets you listen to a stem privately before it goes out to the room. On the Stemline 101 decks, press the headphones button to hear a deck in your headphones while the crossfader keeps it away from the room. You need headphones and speakers connected as two separate outputs, and Chrome or Edge on a computer. Practice your moves at home with a few favorite songs until bringing parts in and out feels automatic.</p>

<h2>A note on rights</h2>
<p>Performing mixes built from other people's recordings can require licenses, depending on where and how you play. Venues often hold the licenses for live performances, but check the rules for anything you record, stream, or release.</p>

<p>Ready to practice? <a href="/">Open the Stemline101 decks</a>.</p>
""",
    },
    {
        "slug": "how-to-sample-drum-breaks-and-vocal-phrases",
        "short": "Sampling",
        "title": "How to Sample Drum Breaks and Vocal Phrases from Stems",
        "desc": "How to sample from a song: finding a drum break or vocal phrase, isolating it with stems, trimming it cleanly, and using it in your own music.",
        "summary": "Find a drum break or vocal phrase, isolate it, trim it cleanly, and put it to work in your own music.",
        "body": """
<h1>How to Sample Drum Breaks and Vocal Phrases from Stems</h1>
<p class="lede">Sampling means taking a short piece of a recording and reusing it. The hard part has always been getting the piece without the rest of the song on top of it. Stems make that much easier.</p>

<h2>What makes a good sample</h2>
<ul>
  <li><strong>A drum break:</strong> a section where the drums play alone or nearly alone, usually just a bar or two.</li>
  <li><strong>A vocal phrase:</strong> a short line, a shout, or an ad-lib that has a clear start and end.</li>
  <li><strong>A bass note or riff:</strong> a short pattern that loops cleanly.</li>
  <li><strong>A texture:</strong> a sustained chord, a sweep, or an ambient sound from the instruments stem.</li>
</ul>

<h2>Step 1: Find the part you want</h2>
<p>Listen to the song for sections where one instrument stands out. Intros, breakdowns, and the spaces between verses and choruses are good places to look. Make a note of where the sound starts and ends.</p>

<h2>Step 2: Isolate it with stems</h2>
<p>Upload the song and let it split. Then solo the stem that holds your sound: drums for a break, vocals for a phrase, bass for a riff. Because the other instruments are out of the way, you can hear the sample cleanly and pick the exact start and end points. Expect a little bleed from the other parts. A hint of vocal in a drum stem is normal, and it is less obvious once the sample sits in a new track.</p>

<h2>Step 3: Mark and trim the region</h2>
<p>Select the part of the waveform you want. A few tips:</p>
<ul>
  <li><strong>Start just before the first hit.</strong> Cutting right on the attack keeps the sample punchy. Starting a little early adds silence you can trim later.</li>
  <li><strong>End on a natural point.</strong> For a loop, end where the pattern would repeat. For a one-shot, let the sound ring out a bit before the cut.</li>
  <li><strong>Avoid clicks.</strong> If you cut in the middle of a loud waveform, you will hear a click. A very short fade in and out on the edges prevents it.</li>
</ul>
<p>In Stemline101, you can do this right on the <a href="/">decks</a>. Pause the deck, drag across a stem's wave to highlight a piece, then right-click it, name it and save it. It goes in your Library under SAMPLES, ready to play or load onto a deck.</p>

<h2>Step 4: Make it fit your track</h2>
<ul>
  <li><strong>Tempo:</strong> if a drum break plays at a different speed than your project, stretch it to match. Small changes sound natural, and big ones can smear the hits.</li>
  <li><strong>Pitch:</strong> a vocal phrase or bass note may need shifting by a semitone or two so it matches your key. See our guide to <a href="/guides/mixing-stems-bpm-and-key">BPM and key basics</a>.</li>
  <li><strong>Layering:</strong> put a sampled snare on top of your own drum pattern to add character, or lay a vocal phrase over a new beat.</li>
</ul>

<h2>Creative ideas</h2>
<ul>
  <li>Chop a drum break into single hits and re-arrange them into a new pattern.</li>
  <li>Repeat a single vocal syllable as a rhythmic hook.</li>
  <li>Reverse a sample for a swell that leads into a drop.</li>
  <li>Lower the pitch of a sample to make it heavier, or raise it for a brighter, thinner sound.</li>
</ul>

<h2>A note on rights</h2>
<p>A sample is a piece of someone's recording and, usually, someone's composition too. Using samples privately while you practice or experiment is common. If you plan to release or sell something that contains a sample, you generally need clearance from the rights holders. Check the rules that apply to you before you publish.</p>

<p>Want to try it? <a href="/">Open Stemline101</a>.</p>
""",
    },
    {
        "slug": "practice-along-with-stems",
        "short": "Practice along",
        "title": "How to Practice Your Instrument Along with Stems",
        "desc": "How musicians use stems to practice: mute your part, play along with the rest of the band, slow things down, and learn parts by ear.",
        "summary": "Mute your own instrument and play along with the original band, slow tricky parts down, and learn by ear.",
        "body": """
<h1>How to Practice Your Instrument Along with Stems</h1>
<p class="lede">One of the best uses of stems has nothing to do with remixing. If you play bass, guitar, drums, or sing, you can take your own part out of a song and play it yourself with the rest of the band behind you.</p>

<h2>The basic idea</h2>
<p>Upload a song you want to learn, let it split into stems, and mute the stem with your instrument in it. Everything else keeps playing, so you get a backing track made from the real recording, not a generic one.</p>

<h2>By instrument</h2>
<ul>
  <li><strong>Bass players:</strong> mute the bass stem and lock in with the drums. This is a good way to work on feel and timing, since the kick and bass are meant to move together.</li>
  <li><strong>Guitarists and keyboard players:</strong> mute the instruments stem and play the parts yourself. Guitars, keys, and synths share that stem, so they all drop out together.</li>
  <li><strong>Drummers:</strong> mute the drums and play along to the bass, instruments, and vocals. It is a great way to practice keeping steady time when you have no click track.</li>
  <li><strong>Singers:</strong> mute the vocals for a karaoke-style backing track, or keep them quiet in the background as a guide while you learn the melody. Our guide to <a href="/guides/how-to-remove-vocals-from-a-song">removing vocals</a> has more.</li>
</ul>

<h2>Learn parts by ear</h2>
<p>Soloing a stem is also a way to hear what a player is doing. Solo the bass to catch the exact notes, or solo the drums to work out a fill. Hearing the part alone is much easier than trying to pick it out of a full mix. Then alternate: listen to the isolated part, play it yourself, and then play along with the full band.</p>

<h2>Slow it down</h2>
<p>A hard passage is easier to learn at a slower speed. Lower the TEMPO slider until you can play it cleanly, then gradually speed it back up. Turn on KEY LOCK first and the song stays in the same key at any speed, so you can play along in tune.</p>

<h2>Change the key to suit you</h2>
<p>If a song sits too high for your voice or in an awkward key for your instrument, download the stems and shift the pitch by a few semitones in a music program until it feels comfortable. The Stemline 101 decks do not have a key control. Moving a song down a step or two is a common way for singers to find the right range.</p>

<h2>A simple practice routine</h2>
<ol>
  <li>Listen to the full song once, paying attention to your part.</li>
  <li>Solo your instrument's stem and learn the tricky sections slowly.</li>
  <li>Mute your stem and play along at a slower tempo.</li>
  <li>Bring the tempo up in small steps until you reach the original speed.</li>
  <li>Finish by playing the whole song through with your stem muted.</li>
</ol>

<h2>Tips for better practice tracks</h2>
<ul>
  <li><strong>Expect a little bleed.</strong> You may hear a faint trace of your instrument in the other stems. That is normal and comes from the separation process, as described in <a href="/guides/how-ai-stem-separation-works">how AI stem separation works</a>.</li>
  <li><strong>Use a clean source file.</strong> A WAV or high-quality MP3 gives better results. See <a href="/guides/getting-cleaner-stems">getting cleaner stems</a>.</li>
  <li><strong>Take notes.</strong> Write down the sections that gave you trouble so you can come back to them.</li>
</ul>

<h2>Sheet music and tab</h2>
<p>If you want to see the notes as well as hear them, Stemline101 offers sheet music and tablature as a Premium feature, built from the separated stems.</p>

<p>Ready to practice? <a href="/">Split a song in Stemline101</a>.</p>
""",
    },
    {
        "slug": "how-to-make-a-karaoke-track",
        "short": "Make a karaoke track",
        "title": "How to Make a Karaoke Track from Any Song",
        "desc": "Make your own karaoke track: remove the lead vocal, keep it at the right speed, leave a quiet guide vocal, and set up for singing at home.",
        "summary": "Take the singer out, set the speed, keep a quiet guide vocal if you want one, and get ready to sing.",
        "body": """
<h1>How to Make a Karaoke Track from Any Song</h1>
<p class="lede">Karaoke catalogs never have every song. If yours is missing, you can make the backing track yourself from the real recording, with the original band still playing behind you.</p>

<h2>What you need</h2>
<ul>
  <li>An MP3 or WAV of the song. A full-length, good-quality file works best.</li>
  <li>A free Stemline 101 account to split it. Saving the finished track as one MP3 needs Premium, but you can sing along right from the page without it.</li>
  <li>Speakers, and a microphone if you want your voice louder than the room.</li>
</ul>

<h2>Step 1: Split the song</h2>
<p>Drop the song onto the red box on the <a href="/">decks</a>. After a few minutes it comes back as four stems: vocals, drums, bass, and instruments. They load onto a deck by themselves. Do this before your guests arrive, because each song takes a little while.</p>

<h2>Step 2: Take the singer out</h2>
<p>Press MUTE under VOCALS and play the song. You should hear the whole band with a gap where the singer was. Listen to one verse and one chorus all the way through, since choruses usually have the most voices stacked up and are where leftovers show.</p>

<h2>Step 3: Decide whether you want a guide vocal</h2>
<p>Many people sing better with a little help. Instead of muting the vocal, pull its fader down until you can just make it out. You will catch your entrances and stay on the melody, and the room will mostly hear you. A good test is to sing over it at normal volume. If you can still hear the original singer, lower the fader a bit more.</p>
<p>For a song you know well, mute the vocal completely. For a duet, keep the guide vocal in, so one person can sing against the other part.</p>

<h2>Step 4: Set the speed</h2>
<p>This step is easy to miss. Songs are matched to 120 BPM when they load, which is great for mixing but may be faster or slower than the version you know. To put it back:</p>
<ol>
  <li>Turn on KEY LOCK, so the pitch stays put while you change the speed.</li>
  <li>Look up the song's BPM, or tap along to the original and count the beats in 15 seconds, then multiply by four.</li>
  <li>Move the TEMPO slider to that number. If the number is off the end of the slider, use double or half of it. A 70 BPM ballad, for example, goes at 140.</li>
</ol>
<p>Play it next to the original to check. If it feels right to sing, it is right.</p>

<h2>Step 5: Balance the band</h2>
<p>A karaoke mix is not the same as a finished record. The singer needs space and a beat to follow.</p>
<ul>
  <li><strong>Keep the drums clear.</strong> They hold everyone in time, especially after a long gap between verses.</li>
  <li><strong>Bring the instruments down slightly</strong> if guitars or keyboards cover the voice.</li>
  <li><strong>Leave the bass alone</strong> unless it booms in the room. Singers use it to find the note more than they realize.</li>
</ul>

<h2>Step 6: Save it or play it live</h2>
<p>With Premium, press DOWNLOAD MIX AS ONE MP3. It saves the song the way you have it set, including the muted vocal, the fader levels, the tempo, and KEY LOCK. Give the file a clear name, such as the song title followed by "karaoke".</p>
<p>On a free account, press SAVE under the drums, bass, and instruments to keep them in your Library. Next time, load those three onto a deck and skip the split completely.</p>

<h2>What if the song is too high or too low?</h2>
<p>This is the most common reason a song feels hard to sing. The decks do not have a separate key control. If you need a new key, download the three backing stems and shift them all by the same number of semitones in a music program. Two semitones down is a sensible first try for most voices. Do not shift the drums if you can avoid it, because they have no melody to match and sound best untouched.</p>

<h2>Fixing common problems</h2>
<ul>
  <li><strong>You can still hear a ghost of the singer.</strong> That is echo and reverb left behind in the other stems. It nearly disappears once someone sings over it. Lowering the instruments a touch helps too.</li>
  <li><strong>Background singers are gone as well.</strong> Lead and backing voices usually come out together in the vocals stem. Bring the vocals fader up a little to get some of them back.</li>
  <li><strong>Backing voices are still there.</strong> Heavily processed harmonies can land in the instruments stem. Think of them as free backup singers.</li>
  <li><strong>The track sounds thin.</strong> Try a better source file. A low-quality rip loses detail that no tool can put back. See <a href="/guides/getting-cleaner-stems">getting cleaner stems</a>.</li>
</ul>

<h2>Planning a karaoke night</h2>
<p>Split six to ten songs ahead of time and save the stems. Pick a mix: a couple everyone can shout along to, some slower ones, and one or two duets. Open with something easy, because nobody wants to go first on a hard song. Keep the words handy on a phone or tablet from a licensed lyrics service, since the track itself has no lyrics on screen.</p>
<p>For sound, put the speakers in front of the microphone, not behind it. A microphone pointed at a speaker is what causes that loud squeal.</p>

<h2>A note on rights</h2>
<p>Singing at home with friends is very different from selling karaoke tracks or posting them online. Taking out the vocal does not change who owns the song. Use music you own or have permission to use, and check the rules before you share a track or charge people to hear it.</p>

<p>Got a song in mind? <a href="/">Split it in Stemline 101</a>, or read more about <a href="/guides/how-to-remove-vocals-from-a-song">removing vocals</a>.</p>
""",
    },
    {
        "slug": "how-to-make-a-remix-with-stems",
        "short": "Make a remix",
        "title": "How to Make a Remix with Stems: A Beginner's Guide",
        "desc": "How to make your first remix: choose what to keep, build a new groove around the vocal, plan the arrangement, and finish it in a music program.",
        "summary": "Pick what to keep from the original, build something new around it, and shape it into a full track.",
        "body": """
<h1>How to Make a Remix with Stems: A Beginner's Guide</h1>
<p class="lede">A remix keeps the part of a song people love and changes the world around it. Stems make that possible without the original studio files, because you can pull the vocal, drums, bass, and instruments apart and choose what stays.</p>

<h2>Remix or mashup?</h2>
<p>They get mixed up a lot. A <a href="/guides/how-to-make-a-mashup">mashup</a> combines two or more existing songs. A remix starts with one song and adds new parts of your own, such as a different beat, a new bassline, or new chords. You can sketch either one on the decks. A full remix usually gets finished in a music program such as FL Studio, Ableton Live, GarageBand, or Audacity.</p>

<h2>Step 1: Find the one thing worth keeping</h2>
<p>Split the song, then press SOLO on each stem in turn and listen the whole way through. You are looking for the part that would still be recognizable on its own. It is often the vocal, but it might be a guitar line, a bass riff, or a single phrase before the chorus.</p>
<p>Write down the time of each part you like. Beginners tend to keep too much. If the original drums, bass, and chords all stay, you have an edit, not a remix.</p>

<h2>Step 2: Choose a direction</h2>
<p>Decide what will be different before you start building. One clear idea is enough:</p>
<ul>
  <li><strong>Change the energy.</strong> Turn a slow ballad into something for a dance floor, or strip a loud song down to voice and piano.</li>
  <li><strong>Change the rhythm.</strong> Put a straight song over a swung beat, or swap a busy drum part for a simple kick.</li>
  <li><strong>Change the focus.</strong> Build the whole track around one line that only appeared once in the original.</li>
</ul>

<h2>Step 3: Test it quickly on the decks</h2>
<p>Before you open a music program, find out whether the idea works. Load the vocal onto Deck A and try drums or a bassline from a different song on Deck B. Both are matched to 120 BPM when they load, so you can hear them together straight away. Press SYNC to line up the beats.</p>
<p>Then try your vocal at different speeds. Turn on KEY LOCK and move the TEMPO slider. Some vocals come alive when they are faster, and others fall apart. A few minutes here can save hours later. Highlight any short phrase you want to repeat and <a href="/how-to-sample">save it as a sample</a>.</p>

<h2>Step 4: Move the stems into your music program</h2>
<p>Press SAVE under each stem you want, then open its folder in the Library, click its name, and press DOWNLOAD. Downloaded stems are at the song's original speed, not the 120 BPM you heard on the decks. That matters for the next part:</p>
<ol>
  <li>Set your project to the tempo you chose while testing.</li>
  <li>Tell the program the original BPM of the stem, so it can stretch the audio to fit.</li>
  <li>Slide the stem until its first strong beat lands exactly on a bar line.</li>
  <li>Play it against a metronome for a full minute. If it drifts, the BPM you entered is slightly off.</li>
</ol>

<h2>Step 5: Build the new parts</h2>
<p>Work in this order and stop when it feels full:</p>
<ol>
  <li><strong>Drums.</strong> Start with a kick and one other sound. Get a loop you could listen to for two minutes.</li>
  <li><strong>Bass.</strong> Follow the root notes of the vocal melody and keep the rhythm simple. Leave room for the kick.</li>
  <li><strong>Chords or a hook.</strong> Changing the chords under a familiar vocal is the fastest way to make it feel new. Try a minor chord where the original had a major one, and trust your ears.</li>
  <li><strong>Small details.</strong> A reversed cymbal, a chopped vocal, or one echo at the end of a line. Add these last.</li>
</ol>
<p>If something clashes, check the key. Our guide to <a href="/guides/mixing-stems-bpm-and-key">BPM and key basics</a> explains which keys sit well together.</p>

<h2>Step 6: Arrange it</h2>
<p>A loop is not a song yet. Here is a simple plan you can copy for a first remix. Each block is counted in bars, with four beats to a bar.</p>
<ul>
  <li><strong>Intro, 16 bars:</strong> drums and one small sound. No vocal, or only a hint of it.</li>
  <li><strong>Verse, 16 bars:</strong> bring in the vocal and a light bassline.</li>
  <li><strong>Build, 8 bars:</strong> take the kick out and repeat a short vocal phrase.</li>
  <li><strong>Main section, 16 bars:</strong> everything plays, including your new hook.</li>
  <li><strong>Breakdown, 8 bars:</strong> just the vocal and chords, so people can breathe.</li>
  <li><strong>Main section again, 16 bars:</strong> the same as before with one new thing added.</li>
  <li><strong>Outro, 16 bars:</strong> remove parts one at a time until only drums are left.</li>
</ul>
<p>At 120 BPM that is a little over three minutes. Change something small every eight bars, and something big every sixteen.</p>

<h2>Step 7: Make it sit together</h2>
<ul>
  <li><strong>Hide the bleed.</strong> A separated vocal can carry faint traces of the old drums. New drums playing at the same moments usually cover them.</li>
  <li><strong>Cut the low end from the vocal.</strong> Roll it off below about 100 Hz with an EQ. There is little voice down there, only rumble.</li>
  <li><strong>Trim the gaps.</strong> Silence the vocal stem between lines so leftover noise does not build up.</li>
  <li><strong>Compare.</strong> Play a finished song you admire at the same volume. It will show you quickly whether your bass is too loud.</li>
</ul>

<h2>Mistakes almost everyone makes</h2>
<ul>
  <li>Using two basslines at once. Mute the old one.</li>
  <li>Stretching a vocal too far. Past roughly 10 percent it can start to sound watery.</li>
  <li>Adding more parts when the real problem is a weak drum loop.</li>
  <li>Never finishing. A rough three-minute remix teaches you more than ten perfect eight-bar loops.</li>
</ul>

<h2>A note on rights</h2>
<p>Practicing on a favorite song is a good way to learn. Releasing the result is another matter. An unofficial remix uses someone else's recording and songwriting, so you normally need permission from the rights holders before you publish or sell it. Remix contests and artists who share official stems are a great place to start, because the rules are written down for you.</p>

<p>Ready to pull a song apart? <a href="/">Open Stemline 101</a>.</p>
""",
    },
]

SLUGS = [g["slug"] for g in MORE_GUIDES]
