"""完成した MP4 の映像と音声を実測する。点滅の候補は目視用。"""
import json
import re
import subprocess
from fractions import Fraction
from math import isfinite

from . import assets, styles


def problems(video, audio, duration, fps, silent):
    errors = []
    if type(duration) not in (int, float) or not isfinite(duration) or duration <= 0 or fps <= 0:
        raise ValueError('予定の尺とフレームレートを確認してください')
    if not all(isfinite(track[key]) for track in (video, audio) if track for key in ('start', 'duration')):
        raise ValueError('映像か音声の時刻を読み取れません')
    if abs(video['fps'] - fps) > .001:
        errors.append(f'フレームレートが {fps} fps と違います')
    if abs(video['frames'] - round(duration * fps)) > 1:
        errors.append('フレーム数が予定と違います')
    if abs(video['duration'] - duration) > 1 / fps + .001 or abs(video['start']) > 1 / fps:
        errors.append('映像の開始時刻か尺が予定と違います')
    if audio is None:
        if not silent:
            errors.append('音声トラックがありません')
        return errors
    drift = audio['start'] - video['start']
    if max(abs(drift), abs(drift + audio['duration'] - video['duration'])) > .100001:
        errors.append('音声と映像の先頭か末尾が 0.1 秒を超えてずれています')
    if not silent and (audio['lufs'] is None or not -18 <= audio['lufs'] <= -14):
        errors.append(f'音量が -18〜-14 LUFS の範囲外です（実測 {audio["lufs"]}）')
    return errors


def swings(levels, fps):
    """全画面平均の明るさが 1/4 秒以内に大きく変わり、すぐ逆転する位置。"""
    window = max(1, round(fps / 4))
    anchor = 0
    previous = None
    for i, level in enumerate(levels):
        anchor = max(anchor, i - window)
        delta = level - levels[anchor]
        if abs(delta) >= 40:
            if previous and i - previous[0] <= window and previous[1] * delta < 0:
                yield round(i / fps, 3)
            previous = i, delta
            anchor = i


def verify(q, build, shared):
    path = (build / (q['slug'] + '.mp4')).resolve()
    if not path.is_file():
        raise ValueError('先に build と render で MP4 を作ってください')
    duration = assets.read_json(build / 'timing.json')['total']
    fps = q.get('canvas', {}).get('fps', styles.of(q).tokens['canvas']['fps'])
    provider = assets.read_json(shared / 'segments.json')['provider']
    if not isinstance(provider, str) or not provider.strip():
        raise ValueError('録音方法を確認してください')
    silent = provider.split()[0] == 'silent' and not (build / 'video/audio/bed.wav').exists()
    media = ['-protocol_whitelist', 'file', '-f', 'mov', '-i', str(path)]
    probe = subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-show_entries',
                                     'stream=codec_type,start_time,duration,nb_read_frames,r_frame_rate',
                                     '-of', 'json', *media])
    streams = json.loads(probe)['streams']
    videos = [s for s in streams if s['codec_type'] == 'video']
    sounds = [s for s in streams if s['codec_type'] == 'audio']
    if len(videos) != 1 or len(sounds) > 1:
        raise ValueError('映像は1本、音声は最大1本にしてください')
    v = videos[0]
    video = dict(start=float(v['start_time']), duration=float(v['duration']),
                 frames=int(v['nb_read_frames']), fps=float(Fraction(v['r_frame_rate'])))
    ffmpeg = ['ffmpeg', '-nostdin', '-hide_banner', '-nostats', '-xerror', *media]
    audio = None
    if sounds:
        a = sounds[0]
        audio = dict(start=float(a['start_time']), duration=float(a['duration']), lufs=None)
        if not silent:
            log = subprocess.check_output(ffmpeg + ['-vn', '-af', 'ebur128=framelog=verbose',
                                         '-f', 'null', '-'], stderr=subprocess.STDOUT)
            values = re.findall(rb'I:\s*(-?\d+(?:\.\d+)?)\s*LUFS', log)
            audio['lufs'] = float(values[-1]) if values else None
    levels = subprocess.check_output(ffmpeg + ['-v', 'error', '-an', '-vf', 'scale=1:1:flags=area,format=gray',
                                               '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'])
    warnings = [f'{s:.3f} 秒付近の明暗の変化を目視してください' for s in swings(levels, fps)]
    return problems(video, audio, duration, fps, silent), warnings
