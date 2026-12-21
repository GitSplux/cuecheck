# CueCheck

Catch caption timing mistakes before exporting a short video. CueCheck reads a UTF-8 SubRip (.srt) file locally. It needs Python 3.9+ and no third-party packages.

## Try it

Download or clone this repository, open the folder in a terminal, and run

```sh
python3 cuecheck.py example.srt --duration-ms 3000
```

The sample deliberately has two problems.

```text
Block 2 [overlap] Still on screen at 1900 ms: block 1
Block 2 [overrun] Ends 250 ms past video
2 issue(s)
```

Change the second interval to `00:00:02,000 --> 00:00:03,000` and shorten the line to “Watch the tip.” Run the command again to get zero issues.

## Check your own export

```sh
python3 cuecheck.py captions.srt --duration-ms 30500 --max-cps 18 --json
```

- Omit `--duration-ms` to skip the video boundary check. 30500 means 30.5 seconds.
- The default reading speed limit is 20 characters per second. Adjust it for your audience. Spaces and markup count, and lines are joined with one space.
- JSON output is an array of findings with block, code and message fields. Blocks count from 1 in file order. Block 0 means the file was empty.
- Exit codes are 0 for clean, 1 for findings and 2 for input or argument errors.

CueCheck expects blank lines between captions and comma-separated milliseconds. It flags malformed timestamps, reversed or zero-length intervals, missing text and out-of-order starts. Adjacent cues are fine. Check ordering first and rerun after fixing it, since overlap detection assumes chronological order. Intentional simultaneous dialogue can trigger warnings. The tool does not inspect audio, video or caption placement.

## Contributing

Run `python3 -m unittest -v`. For a parsing bug, include a minimal SRT example with invented dialogue and the expected result. Please keep private footage and transcripts out of issues.

Released under the MIT License.
