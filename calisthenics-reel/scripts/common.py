"""Shared helpers: probing clips and streaming decoded frames through ffmpeg."""
import json
import subprocess

import numpy as np

VIDEO_EXT = (".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi")


def even(x):
    return max(2, int(round(x / 2.0)) * 2)


def probe(path):
    """Display size (rotation applied), fps, duration and audio presence of a clip."""
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)],
        capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    has_audio = any(s["codec_type"] == "audio" for s in d["streams"])
    w, h = int(v["width"]), int(v["height"])
    rot = 0
    for sd in v.get("side_data_list") or []:
        if "rotation" in sd:
            rot = int(round(float(sd["rotation"])))
    if "rotate" in (v.get("tags") or {}):
        rot = int(v["tags"]["rotate"])
    if abs(rot) % 180 == 90:  # ffmpeg auto-rotates on decode, so report display size
        w, h = h, w

    def rate(s):
        n, dd = s.split("/")
        return float(n) / float(dd) if float(dd) else 0.0

    fps = rate(v.get("avg_frame_rate", "0/1"))
    if not fps or fps > 240:
        fps = rate(v.get("r_frame_rate", "30/1"))
    dur = float(d["format"].get("duration") or v.get("duration") or 0)
    return dict(path=str(path), width=w, height=h, fps=round(fps, 3), duration=dur,
                rotation=rot, has_audio=has_audio, codec=v.get("codec_name"))


class FrameReader:
    """Streams RGB24 frames of a clip (auto-rotated, optional resample/scale) from ffmpeg."""

    def __init__(self, path, width, height, start=0.0, duration=None, fps=None):
        vf = []
        if fps:
            vf.append(f"fps={fps}")
        vf.append(f"scale={width}:{height}:flags=bicubic")
        cmd = ["ffmpeg", "-v", "error", "-nostdin"]
        if start > 0:
            cmd += ["-ss", f"{start:.3f}"]
        cmd += ["-i", str(path)]
        if duration:
            cmd += ["-t", f"{duration:.3f}"]
        cmd += ["-vf", ",".join(vf), "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        self.w, self.h = width, height
        self.size = width * height * 3
        # stderr is dropped: ffmpeg complains about the closed pipe when we stop reading early
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                     bufsize=self.size * 2)

    def read(self):
        buf = self.proc.stdout.read(self.size)
        if len(buf) < self.size:
            return None
        return np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)

    def close(self):
        try:
            self.proc.stdout.close()
        finally:
            self.proc.kill()
            self.proc.wait()

    def __iter__(self):
        while True:
            f = self.read()
            if f is None:
                self.close()
                return
            yield f
