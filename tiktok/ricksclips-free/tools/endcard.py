"""Loop end card: the cover builds itself over the last seconds of a Short while
the narrator asks a question that the first line of the video answers.
The last frames are the finished cover - pick them as the thumbnail frame.

usage: python3 endcard.py <project_dir> <config.json>
config: {"text": "WHO CURES A|PLAGUE WITH|A *BAND*?", "tag": "TRUE STORY",
         "card_at": 40.55, "question": "audio/question.wav", "question_at": 40.85,
         "question_words": [0.0, 0.12, 0.4, 0.52, 0.8, 1.08, 1.18], "hold": 0.7,
         "splice_at": 40.0, "source": "out.mp4", "out": "final.mp4"}
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cover import Card, W, H

HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30


def run(*a): subprocess.run(a, check=True)


def main(proj, cfg_path):
    c = json.load(open(cfg_path)); P = lambda p: os.path.join(proj, p)
    qlen = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", P(c["question"])], capture_output=True, text=True).stdout)
    end = round((c["question_at"] + qlen + c.get("hold", 0.7)) * FPS) / FPS
    # 1. render the tail of the scene a little longer, no audio
    spec = json.load(open(P("short.json"))); spec["end"] = end; spec["captions"] = False
    json.dump(spec, open(P("short_tail.json"), "w"))
    run("node", os.path.join(HERE, "..", "stage", "render.mjs"), P("short_tail.json"), P("tail.mp4"), "--from", str(c["splice_at"]), "--to", str(end), "--no-audio")
    # 2. composite the card over the tail frames
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", P("tail.mp4"), "-f", "rawvideo", "-pix_fmt", "rgba", "-"], capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 4)
    card = Card(c["text"], c.get("tag", "TRUE STORY")); n = len(card.words)
    qw = c["question_words"] + [None] * n
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", P("tail_card.mp4")], stdin=subprocess.PIPE)
    last = None
    for i, fr in enumerate(frames):
        t = c["splice_at"] + i / FPS; k = t - c["card_at"]
        bg = Image.fromarray(fr, "RGBA")
        if k > 0:
            words = []
            for j in range(n):
                tw = c["question_at"] + (qw[j] if qw[j] is not None else qw[len(c["question_words"]) - 1] + 0.1 * (j - len(c["question_words"]) + 1))
                words.append((t - tw + 0.06) / 0.22)
            qend = c["question_at"] + qlen
            bg = card.draw(bg, grad=k / 0.45, pill=(k - 0.12) / 0.3, words=words, rule=(t - qend + 0.15) / 0.3, badge=(t - qend + 0.05) / 0.35)
        last = bg; enc.stdin.write(bg.tobytes())
    enc.stdin.close(); enc.wait()
    last.convert("RGB").save(P("cover.jpg"), quality=90)
    # 3. splice: original up to splice_at + carded tail, then the audio with the question laid in
    run("ffmpeg", "-v", "error", "-y", "-i", P(c["source"]), "-t", str(c["splice_at"]), "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", P("head.mp4"))
    open(P("concat.txt"), "w").write("file 'head.mp4'\nfile 'tail_card.mp4'\n")
    run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", P("concat.txt"), "-c", "copy", P("video_only.mp4"))
    d = int(c["question_at"] * 1000)
    run("ffmpeg", "-v", "error", "-y", "-i", P("video_only.mp4"), "-i", P(c["source"]), "-i", P(c["question"]),
        "-filter_complex", "[1:a]apad[a0];[2:a]adelay=%d|%d,apad[a1];[a0][a1]amix=inputs=2:duration=first:normalize=0,atrim=0:%.3f[a]" % (d, d, end),
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", "%.3f" % end, P(c["out"]))
    for f in ("head.mp4", "tail.mp4", "tail_card.mp4", "video_only.mp4", "concat.txt", "short_tail.json"): os.remove(P(f))
    print("wrote %s (%.2f s) and cover.jpg" % (P(c["out"]), end))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
