"""SRT uses the same scene starts and spoken intervals as the video."""
from html import escape


def stamp(ms):
    minutes, ms = divmod(ms, 60_000)
    hours, minutes = divmod(minutes, 60)
    seconds, ms = divmod(ms, 1000)
    return f'{hours:02}:{minutes:02}:{seconds:02},{ms:03}'


def srt(slides, timing):
    cues = []
    for slide, clock in zip(slides, timing, strict=True):
        if slide['id'] != clock['id']:
            raise ValueError('字幕と映像の場面順が違います')
        for phrase in slide['phrases']:
            start = clock['start'] + phrase['offset']
            first = round(start * 1000)
            last = round((start + phrase['duration']) * 1000)
            if first < 0 or last <= first:
                raise ValueError('字幕の開始時刻と長さを確認してください')
            # Keep a single cue even when a display string contains blank lines.
            text = escape(' '.join(phrase['text'].splitlines()), quote=False)
            cues.append(f'{len(cues)+1}\n{stamp(first)} --> {stamp(last)}\n{text}\n')
    return '\n'.join(cues)
