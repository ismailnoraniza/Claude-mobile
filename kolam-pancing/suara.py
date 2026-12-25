# Masukkan suara/*.mp3 ke dalam index.html supaya game kekal satu fail.
import base64, pathlib, re
here = pathlib.Path(__file__).parent
body = ','.join(f"{f.stem}:'data:audio/mpeg;base64,{base64.b64encode(f.read_bytes()).decode()}'"
                for f in sorted((here / 'suara').glob('*.mp3')))
for name in ('index.html', 'menegak.html'):
    page = here / name
    page.write_text(re.sub(r'const VOICE = \{.*?\};', lambda _: f'const VOICE = {{{body}}};', page.read_text(), count=1))
