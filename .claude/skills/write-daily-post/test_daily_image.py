"""The daily post image script: what it asks Gemini for. Gemini is never called; everything here is invented text."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('generate_daily_image', HERE / 'generate_daily_image.py')
image = importlib.util.module_from_spec(spec)
spec.loader.exec_module(image)


def test_the_prompt_asks_for_correct_spelling_and_little_text():
    assert 'check spelling errors' in image.PROMPT_PREFIX
    assert 'Minimal text' in image.PROMPT_PREFIX
    assert 'Do not write function names or code' in image.PROMPT_PREFIX


def test_the_env_file_is_read_without_comments_or_blank_lines(tmp_path):
    env = tmp_path / '.env'
    env.write_text('# a comment\n\nGEMINI_API_KEY=test-key\nOTHER=1\n')
    assert image.load_env(str(env)) == {'GEMINI_API_KEY': 'test-key', 'OTHER': '1'}
    assert image.load_env(str(tmp_path / 'missing')) == {}


def test_the_image_is_asked_for_square_and_saved_at_512():
    assert image.SIZE == 512
    payload = image.build_payload('An invented post.')
    assert payload['generationConfig']['imageConfig']['aspectRatio'] == '1:1'
    assert payload['contents'][0]['parts'][0]['text'] == 'An invented post.'


def test_svg_only_renders_the_drawing_and_calls_no_api(monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(image, 'render_svg', lambda *a: calls.append(a))
    monkeypatch.setattr(image.subprocess, 'run', lambda *a, **k: 1 / 0)
    monkeypatch.setattr(image.sys, 'argv', ['x', '--svg', 'a.svg', 'a.png'])
    image.main()
    assert calls == [('a.svg', 'a.png')]
    assert capsys.readouterr().out.strip() == 'a.png'

