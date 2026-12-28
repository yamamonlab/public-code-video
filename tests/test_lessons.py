"""Lesson styles run in a clean checkout without audio, fonts or browser."""
import json
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from code_as_video import check, cli, story, styles
from tests.test_engine import ROOT, quiet, load


class Lessons(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name) / 'demo'

    def command(self, name, *args, expected=0):
        rc, text = quiet(cli.main, [name, str(self.project), *args])
        self.assertEqual(rc, expected, text)
        return text

    def example(self, name):
        self.command('new', '--style', name)
        self.command('check', '--strict')
        self.command('script')
        q = load(self.project / 'video.json')
        self.assertEqual(q['style'], name)
        for i, (scene, slide) in enumerate(zip(q['scenes'], check.estimate_segments(q)['slides'])):
            html = styles.of(q).render_scene(q, scene, slide, i)
            self.assertIn('<svg', html)
            self.assertIn('{{START}}', html)
            ET.fromstring(html)
        return q

    def test_printer(self):
        q = self.example('studyline')
        self.assertIn('印刷', q['title'])
        self.assertEqual([s['id'] for s in q['scenes']][-2:], ['quiz', 'answer'])
        q['scenes'][0]['shots'][0]['layers'][0][0] = 100
        self.assertTrue(check.shape(q))

    def test_color(self):
        q = self.example('studyart')
        q['scenes'][0]['shots'][0]['layers'][0][3] = 9000
        self.assertTrue(check.shape(q))

    def test_common(self):
        source = story.parse(load(ROOT/'examples/process/video.json'))
        for name in ('studyline', 'studyart'):
            q = story.project(source, name)
            self.assertEqual(q['scenes'][0]['phrases'], source['scenes'][0]['phrases'])
            self.assertEqual(check.check(q) + check.quality(q), [])

    def test_blind_reading(self):
        q = self.example('studyline')
        self.command('trial', '--intro', 'どちら？', '--intro', '待つのは？')
        for key, intro in zip('ab', ['どちら？', '待つのは？']):
            page = (self.project / 'build' / f'reading-{key}.html').read_text()
            self.assertIn(intro, page)
            self.assertIn('<svg', page)
            self.assertNotIn(q['scenes'][-1]['phrases'][0]['text'], page)
        q['scenes'][-2]['phrases'][0]['tts'] = q['scenes'][-1]['phrases'][0]['text']
        (self.project / 'video.json').write_text(json.dumps(q))
        self.assertIn('答え', self.command('check', '--strict', expected=1))

    def test_direction(self):
        for expected, rows in {
            'duplex': [('店', '注文', '客', '番号'), ('客', '確認', '店', '受領')],
            'overtake': [('青', '先発', '遅延', '停止'), ('赤', '後発', '先着', '到着')],
            'grouping': [('青', '先に受付', '赤', '次に受付'), ('同じ列', '順番', '青', '先頭'),
                         ('別の列', '準備順', '赤', '先着')],
            'polling': [('店', '七番', '手元', '七番'), ('照会', '何番', '応答', '七番'),
                        ('店', '八番', '手元', '七番')],
            'compare': [('ボタン', '押す', '表示', '点灯')] * 4,
        }.items():
            with self.subTest(expected):
                raw = load(ROOT / 'examples/process/video.json')
                raw['scenes'][0].update(id='AB_1', steps=[
                    dict(action=dict(label=a, detail=b, text='何が変わるでしょう？'),
                         result=dict(label=c, detail=d, text='ここで確認します。'))
                    for a, b, c, d in rows])
                q = story.project(story.parse(raw), 'studyline')
                sc = q['scenes'][0]
                self.assertEqual(sc['pattern'], expected)
                self.assertEqual(check.shape(q) + check.quality(q), [])
                seg = check.estimate_segments(q)['slides'][0]
                ET.fromstring(styles.of(q).render_scene(q, sc, seg, 0))
                self.assertEqual(len(sc['shots']), 2 if len(rows) == 4 else 1)

    def test_camera_shift(self):
        q = self.example('studyline')
        sc = q['scenes'][0]
        shot = sc['shots'][0]
        shot.update(camera=[[0, .2, .5, 1.1, 602, 380], [1, .1, .4, 1, 602, 380]],
                    shift=[1, .2, .5, 10, 5, ['press']])
        self.assertEqual(check.shape(q) + check.quality(q), [])
        seg = check.estimate_segments(q)['slides'][0]
        html = styles.of(q).render_scene(q, sc, seg, 0)
        self.assertIn('camera-move', html)
        self.assertIn('--shift-at:', html)
        shot['camera'][1][3] = 100
        self.assertTrue(check.shape(q))

    def test_illustrations(self):
        style = styles.load('studyart')
        for key, render in style.scenes.OBJECTS.items():
            with self.subTest(key):
                root = ET.fromstring('<svg>' + render('<x>&') + '</svg>')
                self.assertIsNone(root.find('.//x'))

    def test_photo(self):
        from code_as_video import assets
        q = self.example('studyart')
        sc = q['scenes'][0]
        shot = sc['shots'][0]
        shot['photo'] = {'asset': 'cup'}
        shot['layers'][0] = [0, 0, 'cup', 900, 450, 1, '', 'fly', 0, 200, 0, .6]
        self.assertEqual(check.shape(q) + check.quality(q), [])
        q = assets.resolve(q, self.project, {'cup': {'file': 'assets/cup.jpg', 'kind': 'photo'}})
        seg = check.estimate_segments(q)['slides'][0]
        html = styles.of(q).render_scene(q, q['scenes'][0], seg, 0)
        self.assertIn('src="assets/cup.jpg"', html)
        self.assertIn('--flight:0.6s', html)
        shot['photo'] = 'outside'
        self.assertTrue(styles.of(q).check.shape({'scenes': [sc]}))

    def test_reading_rejects_spoilers_and_escapes_markup(self):
        q = self.example('studyline')
        answer = q['scenes'][-1]['phrases'][0]['text']
        self.assertIn('答え', self.command('trial', '--intro', answer.replace('。', '！'), expected=1))
        self.command('trial', '--intro', '<script>1</script>')
        page = (self.project / 'build/reading-a.html').read_text()
        self.assertIn('&lt;script&gt;', page)
        self.assertNotIn('<script>', page)
        self.assertNotIn('順番待ち', page)

    def test_no_movie(self):
        self.command('new', '--style', 'studyart')
        self.assertIn('MP4', self.command('verify', expected=1))

    def test_color_reading_and_hidden_result(self):
        q = self.example('studyart')
        q['scenes'][0]['id'] = 'quiz'
        q['scenes'][1]['id'] = 'answer'
        path = self.project / 'video.json'
        path.write_text(json.dumps(q))
        self.command('trial')
        page = (self.project / 'build/reading-a.html').read_text()
        self.assertIn('<svg', page)
        self.assertNotIn('同じ番号を探す', page)
        q['scenes'][1]['phrases'][0]['text'] = '名前は不要'
        path.write_text(json.dumps(q))
        self.assertIn('答え', self.command('check', '--strict', expected=1))

    def test_line_photo(self):
        from code_as_video import assets
        q = self.example('studyline')
        sc = q['scenes'][0]
        sc['shots'][0].update(photo={'asset': 'desk'}, box=[40, 145, 160, 240])
        self.assertEqual(check.shape(q), [])
        q = assets.resolve(q, self.project, {'desk': {'file': 'assets/photo/desk.jpg', 'kind': 'photo'}})
        self.assertEqual(check.quality(q), [])
        seg = check.estimate_segments(q)['slides'][0]
        html = styles.of(q).render_scene(q, q['scenes'][0], seg, 0)
        self.assertIn('href="assets/photo/desk.jpg"', html)

    def test_reading_does_not_follow_links(self):
        self.command('new', '--style', 'studyline')
        build = self.project / 'build'
        build.mkdir()
        target = self.project / 'out'
        (build / 'reading-a.html').symlink_to(target)
        self.command('trial', expected=1)
        self.assertFalse(target.exists())

    def test_trial_refreshes_only_its_own_pages(self):
        self.command('new', '--style', 'studyline')
        self.command('trial', '--intro', '古い案', '--intro', 'もう一案')
        build = self.project / 'build'
        second = build / 'reading-b.html'
        self.assertTrue(second.is_file())
        self.command('trial')
        self.assertNotIn('古い案', (build / 'reading-a.html').read_text())
        self.assertFalse(second.exists())
        other = build / 'reading-notes.html'
        other.write_text('keep')
        second.symlink_to(other)
        self.command('trial', '--intro', '新しい案', expected=1)
        self.assertTrue(second.is_symlink())
        self.assertEqual(other.read_text(), 'keep')
