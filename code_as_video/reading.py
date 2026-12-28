"""初見の人が答えを見る前に試せる、単体の HTML を作る。"""
from html import escape
from unicodedata import category, normalize

from . import free, styles


def normalized(text):
    return ''.join(c for c in normalize('NFKC', text).casefold()
                   if not c.isspace() and not category(c).startswith('P'))


def visible(q):
    for sc in q['scenes']:
        if sc['id'] == 'answer':
            break
        yield sc
        if sc['id'] == 'quiz':
            break


def cuts(q, sc):
    """教材のカットは最終姿勢を使う。素材や外部の HTML は持ち込まない。"""
    proofs = getattr(styles.of(q).scenes, 'proofs', None)
    if not proofs or free.is_free(sc):
        yield '', sc['phrases']
        return
    frames = proofs(q, sc)
    ends = [shot['at'] for shot in sc['shots'][1:]] + [len(sc['phrases'])]
    for shot, svg, end in zip(sc['shots'], frames, ends, strict=True):
        yield svg, sc['phrases'][shot['at']:end]


def problems(q, intros=()):
    scenes = {sc['id']: sc for sc in q['scenes']}
    if not {'quiz', 'answer'} <= scenes.keys():
        return []
    if list(scenes).index('answer') < list(scenes).index('quiz'):
        return ['答えの場面は問題の後に置いてください']
    if not scenes['answer']['phrases']:
        return ['答えの場面には読み上げる文が必要です']
    first = scenes['answer']['phrases'][0]
    answers = {normalized(first[k]) for k in ('text', 'tts') if k in first}
    prompts = list(intros)
    for sc in visible(q):
        for svg, phrases in cuts(q, sc):
            if svg:
                from xml.etree import ElementTree
                root = ElementTree.fromstring(svg)
                prompts.extend(''.join(el.itertext()) for el in root.iter() if el.tag.endswith('}text'))
            for key in ('text', 'tts'):
                prompts.append(''.join(p.get(key, p['text']) for p in phrases))
        if q.get('style') == 'studyart' and not free.is_free(sc):
            for shot in sc['shots']:
                prompts.extend(layer[6] for layer in shot['layers'])
                prompts.extend(note[1] for note in shot.get('notes', []))
                if 'chapter' in shot:
                    prompts.append(shot['chapter'][1])
    for text in prompts:
        value = normalized(text)
        if any(a and (a == value or (len(a) >= 4 and a in value)) for a in answers):
            return ['答えの最初の句が問題か導入に含まれています']
    return []


def write(q, build, intros):
    pages = []
    for key, intro in zip('ab', intros or ['読んで、次に起こることを予想してください。']):
        body = ['<!doctype html><html lang="ja"><meta charset="utf-8">',
                '<meta name="viewport" content="width=device-width,initial-scale=1">',
                '<title>試読</title><style>body{max-width:48rem;margin:auto;padding:1rem;'
                'font:1.15rem/1.75 sans-serif;color:#202123}summary{cursor:pointer}details{'
                'border-top:1px solid #ccc;padding:1rem 0}svg{width:100%;height:auto}</style>',
                f'<h1>{escape(intro)}</h1><p>一つずつ開いて読んでください。</p>']
        for sc in visible(q):
            for svg, phrases in cuts(q, sc):
                label = '問題' if sc['id'] == 'quiz' else '次の場面'
                body.append(f'<details><summary>{label}</summary>{svg}')
                body.extend(f'<p>{escape(p["text"])}</p>' for p in phrases)
                body.append('</details>')
        body.append('<h2>読んだあとで</h2><p>どうなると思いますか。そう考えた理由と、迷ったところを教えてください。</p></html>')
        pages.append((build / f'reading-{key}.html', '\n'.join(body)))
    second = build / 'reading-b.html'
    if build.is_symlink() or second.is_symlink() or (build / 'reading-a.html').is_symlink():
        raise ValueError('試読ページの出力先にシンボリックリンクは使えません')
    build.mkdir(parents=True, exist_ok=True)
    for path, html in pages:
        path.write_text(html, encoding='utf-8')
    if len(pages) == 1 and second.is_file():
        second.unlink()
    return [path for path, _ in pages]
