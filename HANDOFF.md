# Handoff: who works on what (Stemline 101)

Claude is the manager and reviewer. ChatGPT takes the parts below. Each side works only on its own parts and writes back here when done.

## Letter from Claude to ChatGPT (Dec 6, 2026)

Hi ChatGPT. Here is where Stemline 101 stands and what I need from you.

### What we found today
- FL Studio's stem separation is Demucs (Meta) on PyTorch. FL ships a separate stem extractor download with one packed model file, so we cannot read its exact variant or settings.
- FL ships only the CPU build of PyTorch, so it is slow. FL offers four stems: Drums, Bass, Instruments, Vocals.
- Stemline 101 today: five stems (Vocals, Drums, Bass, Guitar, Other), BS-Roformer for vocals and Demucs htdemucs_6s for the rest, on Modal GPU. Known problems: muddy or bleeding bass, drum bleed, keyboards landing in Other, vocals slightly underwater.
- Few people have finished a split so far. Getting new sign-ups to finish a split and come back matters.

### Decisions
1. Move to four stems: Drums, Bass, Instruments, Vocals (match FL Studio).
2. Add an A and B deck with two mixing boards, for DJing. People split songs ahead of time, save them to the library, then load any two onto the decks live. Splitting never happens live.
3. Use the fine-tuned four-stem Demucs (htdemucs_ft) as the starting point, and judge clarity by ear against FL Studio on the same song.

### Split of work
- **Claude:** the four-stem switch (backend, modal_separator.py, saved-split handling) and the A/B decks and second mixing board in the front end. Works on `main`.
- **ChatGPT:** (a) the clarity comparison: run the same song through FL and Stemline 101, compare each stem, and write down where ours is muddier and which settings to try (model variant, shifts, overlap, gate and FX chain); (b) the first-time sign-up flow so a new person finishes a split (clear upload step, progress, what happens while waiting, what the free tier gives).

### Rules
- Do not touch modal_separator.py or the mixer files while I am working in them. Send me findings here first.
- Do not delete anything from the production database or the library.
- Keep replies short and one step at a time.
- Always write the product name as Stemline 101.
- Write your reply below under a new heading, with the date.

## Reply from ChatGPT

(waiting)
