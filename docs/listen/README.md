# Listen to Stage 05F

[Download the narrated MP3](05f-tour.mp3?raw=true) · [Offline player](radio.html) · [Receiver results](../../README.md#receiver-results)

Start at low volume. On GitHub, open `radio.html`, choose **Download raw file** and open the saved file in a browser. From a checkout, double-click `docs/listen/radio.html`. It includes the audio, plots and transcript. No server, installation or network access is needed for playback.

Choose **Narrated tour** to hear the entire sequence. To skip the narration, select an experiment and click a listening point. **Loop** repeats that clip. The graph shows the chosen clip's average spectrum before MP3 encoding, relative to its strongest line. The orange marker tracks the interference. The graph stays on that clip during its introduction.

## What to listen for

| Time | Experiment | What changes |
|---|---|---|
| 0:00 | One station | Compare a pure 1 kHz reference with the filtered receiver at 1 MHz. |
| 0:13 | +10 kHz | A second station at 1,010 kHz carries a 3.5 kHz tone. The two carriers produce a 10 kHz whistle at A2. Hear the filtered output at 0:21. |
| 0:26 | +9 kHz | Listen for 5.5 kHz, the difference between 9 and 3.5 kHz. This is easier to hear on many speakers. The filtered clip starts after the introduction at 0:34. |
| 0:38 | Strong neighbor | The 1,009 kHz station is now 20 dB stronger. Even after filtering, its 3.5 kHz tone exceeds the wanted tone by 7.09 dB. Both are in the audio passband. |
| 0:45 | Speech | “This is Modern Software Radio. One megahertz, on the AM dial.” Compare the voice alone with A2 at 0:55, the first filter at 1:04 and the final output at 1:12. |

Times mark the spoken introductions. The voice and tone groups each use a common playback gain so that switching between stages preserves level differences within that group.

## What the numbers mean

Each tone scene below uses a 1,000 kHz station with a 1 kHz test tone. The neighboring station has equal induced voltage in both rows. The margin compares the wanted tone with the largest other line among the 40 saved frequencies. The identity of that line can change.

| Simulation | Margin at A2 | Margin after the board | Strongest other line before → after |
|---|---:|---:|---|
| [1,010 kHz neighbor](../stage05f/measurements/plus10.json) | 19.19 dB | 42.45 dB | 10 kHz → 3.5 kHz |
| [1,009 kHz neighbor](../stage05e/receiver/trial/plus9.json) | 15.72 dB | 32.48 dB | 5.5 kHz → 5.5 kHz |

In the +10 kHz case, the beat itself drops from 416.3 µV to 4.21 µV peak, about 40 dB. The wanted tone changes from 3.790 to 3.906 mV peak. The smaller improvement in overall margin reflects the remaining 3.5 kHz tone.

**Tone reconstruction.** The [generator](../../scripts/listen_stage05f.py) checks the [frozen circuit](../../config/stage05f.json) and reads the saved full-receiver runs. Each simulated clip repeats a 2 ms waveform 1,000 times, preserving the amplitudes and phases at 500 Hz intervals through 20 kHz. The original reference is a generated sine matched to the nominal output. The clips omit DC and have short fades. They illustrate steady tones and interference. They cannot reproduce startup, gradual fading or a continuous noise floor.

**Speech model.** The source voice is band-limited for AM, with a taper from 4 to 4.5 kHz. It modulates the 1 MHz station at 50% peak depth. The 1,010 kHz station carries 3.5 kHz at 50% depth. The generator uses the +10 kHz case at TT, 1.8 V, 27 °C and DX gain.

1. Measure three small-signal frequency responses in ngspice using a copy of the receiver deck. Hold the LO low for antenna loading, drive the IF through the mixer load resistance, and inject current at the detector output to measure the audio response.
2. Apply the complex RF and IF responses to both stations. Ideal high-side mixing reverses the frequency offsets. Ideal envelope detection recovers the audio, including the beat. Apply the audio response and scale the result using the saved 1 kHz pad level.
3. Drive the [board replay circuit](../../xschem/simulation/receiver_stage05b_replay_tb.spice) with this waveform and the simulated DC bias in a fresh ngspice transient. Read the first section at `xlp.mid` and the second at `filtered`. Check both against predictions from the loaded AC sweeps. Generation fails above 2% relative RMS disagreement.

The speech model holds the gain operating point fixed. It omits switching transients, AGC dynamics and nonlinear overload. Use the [full-receiver cases](../stage05f/README.md) for those measurements. The filter replay checks the board response only. All displayed voltages and margins come from simulation data before lossy compression.

## Run your own audio

From the repository root, use the [Python environment](../../README.md#run-the-radio). To generate the seven individual tone WAVs, only the Python dependencies are needed.

```bash
python scripts/listen_stage05f.py --tones-only
```

Speech and narration also require ngspice with the XSPICE `filesource` model, SKY130 models and FFmpeg with the Flite `slt` and `rms` voices and `libmp3lame`. The default station ID and narration use synthetic voices. With an installed sky130A PDK, run either command below.

```bash
pdk="$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"
python scripts/listen_stage05f.py --pdk-library "$pdk"
python scripts/listen_stage05f.py --pdk-library "$pdk" --input my-voice.wav
```

Alternatively, use the pinned upstream models used to generate the included examples.

```bash
python scripts/fetch_models.py
python scripts/listen_stage05f.py --raw-models _deps/sky130_fd_pr
```

Open `build/stage05f/listen/radio.html` and select **Speech**. A custom file replaces the station ID with up to the first 12 seconds of local audio. Each run reuses the same build directory. The four 48 kHz mono WAVs are `voice-source.wav`, `voice-pad.wav`, `voice-a.wav` and `voice-out.wav`. The directory also contains `tour.wav`, `05f-tour.mp3`, `cues.json` and the generated ngspice decks and logs in `ac/` and `voice/`.

To refresh the two files in this folder, maintainers can add `--publish` to a default full generation. The script rejects that flag with custom input. Edit the [player template](../../scripts/listen_stage05f.html) before regenerating the HTML.
