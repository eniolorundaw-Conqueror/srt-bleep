# srt-bleep

Censor swear words in `.srt` caption files and get a list of timestamps to drop bleeps on.

Short-form clips with uncensored profanity in the captions can get demonetized, age-restricted or rejected from paid clipping campaigns. Fixing captions by hand is slow. `srt-bleep` does it in one command.

## What it does

- Reads any `.srt` file (from CapCut, Premiere, Whisper, YouTube, etc.)
- Masks swear words: `fuck` → `f***` (or `****`, or `[bleep]`)
- Matches whole words only, so "class" and "assessment" stay untouched
- Prints an estimated timestamp for every hit, so you know where to put the bleep sound
- Optional CSV report of every bleep
- No installs, Python standard library only

## Usage

```bash
python3 srt_bleep.py captions.srt
python3 srt_bleep.py captions.srt -o clean.srt --style bleep
python3 srt_bleep.py captions.srt --words my_words.txt --report bleeps.csv
```

Example output:

```
3 cues, 2 words censored -> captions.clean.srt
  cue 1: 'fuck' at 00:00:01,782
  cue 2: 'Bullshit' at 00:00:04,038
```

`--words` takes a text file with one extra word per line (lines starting with `#` are ignored).

## Who it's for

Stream clippers, short-form editors and small creators posting to YouTube Shorts, TikTok and Reels who need ad-friendly captions fast.

## Note on timing

SRT files only have timing per caption line, not per word, so bleep times are estimated from where the word sits in the line. They're usually within a few hundred milliseconds. For exact times, use word-level captions (e.g. Whisper with word timestamps).

## Tests

```bash
python3 -m unittest discover tests
```

## License

MIT
