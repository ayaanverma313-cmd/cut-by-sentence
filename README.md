# Cut by Sentence

Pick lines from three takes, preview the assembled edit and download an MP4. The example mixes English and Romanized Hindi. The synthetic demo footage has visible captions and distinct tones to make each cut easy to identify.

## Run locally

Use Python 3.11 or newer. In a virtual environment in this repository, run:

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

Claude features are optional. Set `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` to an API key and a vision-capable Messages API model ID available to your account. Restart the app after setting them. Clicking a Claude control sends the selected material to Anthropic and may incur API charges. The local demo uses no key.

Use the illustrated demo or upload three clips with matching SRT transcripts. A cue represents one editable sentence. The first transcript sets the order. Choose a source take and sentence for each row. You can skip lines. Local alignment uses token similarity. The optional Claude alignment handles paraphrases. FFmpeg normalizes size, frame rate, and audio before concatenation. Output is a square 720p video with preserved source aspect ratios. Inputs with no audio get silence.

