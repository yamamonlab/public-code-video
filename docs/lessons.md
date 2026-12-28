# 工程の自動演出と試読

印刷室では、先に届いた青い原稿が用紙の確認で止まる。別の列にいる赤い原稿は先に印刷できる。一列にまとめたら、どうなるだろう。この問いまでを試読ページで見せ、理由を聞いてから動画の答え合わせに進める。

## 見本から始める

次の二つの見本は、写真や録音を用意せずに試せる。書き出しの前に [環境と書体を準備する](../README.md#準備)。

```bash
python3 -m code_as_video new videos/printer --style studyline
python3 -m code_as_video new videos/ticket --style studyart
python3 -m code_as_video check videos/printer --strict
python3 -m code_as_video trial videos/printer --intro "先に出るのはどちら？" --intro "列を一つにすると何が変わる？"
```

- [印刷室の台本](../extensions/studyline/examples/print-queue/video.json) では `actors` に部品を定義する。`layers` の `[0, 0.2, "press", "fade", 0.4]` は、最初の句を2割読んだ時に印刷機を0.4秒かけて出す指定。カット開始時の句番号は `shots[].at` に書く。番号は0から始まる。
- [引換券の台本](../extensions/studyart/examples/ticket/video.json) では `[0, 0, "ticket", 580, 516, 1.12, "7", "stamp", -7]` の順に、句番号、句内の割合、絵、中心の横と縦、倍率、表示する字、動き、回転角を指定する。絵の種類は [OBJECTS](../extensions/studyart/objects.py) にある。`notes` は句番号、下に出す一文、その中で強調する語の組。
- 教材用のスタイルは `extensions/` にある。同名のものは `styles/`、環境変数 `CODE_AS_VIDEO_STYLES` の指定先、`extensions/` の順で探す。

## 初見の人に一案ずつ渡す

`build/reading-a.html` と `build/reading-b.html` を別々の人に渡す。`--intro` は冒頭の問いだけを変える。省略時は既定の問いでAだけを作る。台本と録音は変わらない。

`id` が `quiz` の場面までを収録し、`answer` 以降はHTMLに書き込まない。どちらもない台本は最後まで収録する。教材用スタイルは各カットの最後の図と文、ほかのスタイルや自由な場面は文だけを載せる。写真、音声、アニメーションは含まない。

試読者には、予想、その理由、途中で迷った箇所を聞く。同じ答えでも理由が違ったら、列や矢印のどこを見たかを確かめる。教材の `check --strict` と `trial` は、問題と解答があるとき、解答の最初の句が先に出ていないかを表示文・読み上げ用の文・図中の文字で調べる。試読時は冒頭の問いも調べる。句読点や空白を除いた文字の一致を使う。言い換え、絵だけで伝わる答え、説明の正しさは人が確認する。

## 同じ工程を二通りで描く

```bash
python3 -m code_as_video new videos/steps --like process
python3 -m code_as_video check videos/steps --style studyline --style studyart --strict
python3 -m code_as_video all videos/steps --style studyline --style studyart --tts silent
python3 -m code_as_video verify videos/steps --style studyline --style studyart
```

[共通台本](video-json.md#共通台本) の `process` で、操作と結果を2〜4組書く。声と句の時刻を共有し、`build/studyline/` と `build/studyart/` にそれぞれMP4と字幕を出す。引用、関係図、表の自動配置には既存の `rakugaki` や `fuda` を使う。

カラー版は操作と結果を一組ずつ見せる。手描き版は通常、操作と結果を行ごとに並べる。次の条件に合えば絵が変わる。

| 見せ方 | 台本の条件 |
|---|---|
| 往復 | 2組の `label` が「店→客」「客→店」のように反転する |
| 追い越し | 2組の結果が順に「遅延」「先着」。遅延は「通信待ち」「一時停止」でもよい |
| 一列と複数列 | 3組のうち、1組目の操作と結果の `detail` が「先に受付」「次に受付」。続く操作の `label` は「同じ列」「別の列」など |
| 問い合わせ | 3組の中央が「照会→応答」。最初と最後で両端の名前が同じで、送り元の値だけが変わる |

## 写真を加える

使用できる写真を動画フォルダの `assets/` に置き、[素材の一覧](assets.md) にファイル名、出所、使用条件を書く。カットに `"photo": {"asset": "cup"}` のように一覧の名前を付ける。手描き版は `"box": [60, 150, 320, 240]` のように、左上の横と縦、幅、高さも指定する。手描き版の座標は幅1205、カラー版は幅1920が基準。

一覧の項目に `sha256` を小文字の16進数64桁で書くとファイルを照合する。`check --strict --decode-images` は台本から参照するPNG、JPEG、WebPの静止画をPillowで読み込む。上限は16 MiB、縦横各16,384ピクセル、合計3,200万画素。SVGは通常の寸法確認のみ。写真を変更したら、出所と内容を見直してから照合値を更新する。

## 字幕と完成動画を確認する

```bash
python3 -m code_as_video all videos/ticket --tts silent
python3 -m code_as_video verify videos/ticket
```

`build/subtitles.srt` は、各場面の開始時刻に句の開始位置と長さを合わせた外付け字幕。表示には `text` を使う。`--tts silent` では字数による仮の時刻になる。声を録り直したら `build` と `render` もやり直す。

`verify` は書き出し後に個別に実行する。FFprobeとFFmpegで映像の尺、フレーム数、フレームレート、音声との開始・終了時刻のずれ（許容0.1秒）、全体の音量（−18〜−14 LUFS）を確認する。無音指定で別音源がないときは音声トラックと音量を必須にしない。

画面全体の平均の明るさが短時間で大きく往復した場合は、目で確認する時刻を表示する。局所的な点滅や色の変化は見落としうる。警告がなくても、安全性を保証する検査ではない。
