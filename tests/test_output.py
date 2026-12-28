import tempfile
import unittest
from pathlib import Path
from code_as_video import assets


class Output(unittest.TestCase):
    def test_captions(self):
        from code_as_video.captions import srt
        slides = [{'id':'a', 'phrases':[]},
                  {'id':'b', 'phrases':[dict(text='三つ', tts='みっつ', offset=.25, duration=1.5)]}]
        timing = [dict(id='a', start=0), dict(id='b', start=59.75)]
        self.assertEqual(srt(slides, timing), '1\n00:01:00,000 --> 00:01:01,500\n三つ\n')
        with self.assertRaises(ValueError):
            srt(slides, timing[::-1])

    def test_image_checksum(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'assets'
            p.mkdir()
            (p/'a.svg').write_text('<svg width="12" height="20"/>')
            manifest = {'a': dict(kind='icon', file='assets/a.svg', sha256='0'*64)}
            errors, _ = assets.problems({'scenes':[{'asset':'a'}]}, d, manifest)
            self.assertIn('sha256', str(errors))

    def test_movie(self):
        from code_as_video.delivery import problems
        video = dict(duration=1, frames=30, start=0, fps=30)
        silent = dict(duration=1, start=0, lufs=None)
        self.assertEqual(problems(video, silent, 1, 30, True), [])
        self.assertEqual(problems(video, None, 1, 30, True), [])
        self.assertTrue(problems(video, silent, 1, 30, False))
        self.assertTrue(problems(video, None, 1, 30, False))
        self.assertTrue(problems(video, dict(silent, start=.3, lufs=-16), 1, 30, False))
        self.assertTrue(problems(dict(video, frames=15), silent, 1, 30, True))

    def test_broken_image(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'assets'
            p.mkdir()
            image = p / 'a.png'
            q = {'scenes': [{'asset': 'assets/a.png'}]}
            image.write_bytes(b'\x89PNG\r\n\x1a\n')
            self.assertTrue(assets.problems(q, d)[0])
            image.write_bytes(image.read_bytes() + b'\x00' * 20)
            self.assertTrue(assets.problems(q, d, decode=True)[0])
            image.unlink()
            image.symlink_to(Path(d) / 'file')
            self.assertTrue(assets.problems(q, d)[0])

    def test_decode_and_sha(self):
        from tests.test_assets import png
        import importlib.util
        if not importlib.util.find_spec('PIL'):
            self.skipTest('Pillow is optional')
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'assets'
            p.mkdir()
            image = p / 'a.png'
            png(image, 12, 10, True)
            m = {'a': dict(kind='icon', file='assets/a.png', sha256=assets.checksum(image))}
            q = {'scenes': [{'asset': 'a'}]}
            self.assertEqual(assets.problems(q, d, m, decode=True), ([], []))
            image.write_bytes(image.read_bytes()[:30])
            self.assertTrue(assets.problems(q, d, m, decode=True)[0])

    def test_levels(self):
        from code_as_video.delivery import swings
        self.assertEqual(list(swings([0, 0, 255, 0, 0], 30)), [.1])
        self.assertEqual(list(swings([10, 30, 50, 30, 10], 20)), [.2])
        self.assertEqual(list(swings([255] * 100, 30)), [])

    def test_probe(self):
        import json
        from unittest.mock import patch
        from code_as_video import delivery
        with tempfile.TemporaryDirectory() as d:
            build = Path(d)
            (build/'timing.json').write_text('{"total":1}')
            (build/'segments.json').write_text('{"provider":"command"}')
            (build/'demo.mp4').touch()
            probe = json.dumps(dict(streams=[
                dict(codec_type='video', nb_read_frames='30', start_time='0', duration='1', r_frame_rate='30/1'),
                dict(codec_type='audio', start_time='0', duration='1')]))
            for level, broken in [(-16, False), (-21, True), (-12, True)]:
                with patch.object(delivery.subprocess, 'check_output', side_effect=[
                        probe, f'I: {level} LUFS'.encode(), bytes([0, 220, 0])]):
                    errors, warnings = delivery.verify({'slug':'demo'}, build, build)
                    self.assertEqual(bool(errors), broken)
                    self.assertTrue(warnings)
