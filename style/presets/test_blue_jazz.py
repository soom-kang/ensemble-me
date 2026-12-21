import unittest

from blue_jazz import BlueJazz, validate


class BlueJazzTests(unittest.TestCase):
    def test_identity(self):
        source = bytes([0, 16, 235, 255, 1, 248])
        self.assertEqual(BlueJazz(0).apply(source, 2, 2), source)

    def test_emulsion(self):
        # Golden values from the C++ Emulsion lum and uv tables.
        source = bytes([16, 16, 128, 128, 235, 235] * 2 + [128, 100, 128, 128, 160, 128])
        expected = bytes([25, 25, 111, 111, 225, 225] * 2 + [144, 95, 121, 115, 166, 133])
        self.assertEqual(BlueJazz(1).apply(source, 6, 2), expected)

    def test_blend(self):
        source = bytes([64] * 4 + [100, 160])
        self.assertEqual(BlueJazz(.5).apply(source, 2, 2), bytes([57] * 4 + [103, 159]))

    def test_invalid_strength(self):
        for strength in (-.01, 1.01, float("nan")):
            with self.assertRaises(ValueError):
                BlueJazz(strength)

    def test_stream(self):
        stream = dict(width=6, height=2, pix_fmt="yuv420p", color_range="tv",
                      color_space="bt709", color_transfer="bt709", color_primaries="bt709")
        validate(stream)
        for key, value in (("color_range", "unknown"), ("color_range", "pc"),
                           ("color_space", "bt2020nc"), ("color_transfer", "smpte2084"),
                           ("color_primaries", None), ("pix_fmt", "yuv422p"), ("width", 3)):
            with self.assertRaisesRegex(ValueError, key):
                validate({**stream, key: value})

    def test_preview_preserves_samples(self):
        import subprocess
        import sys
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp4"
            output = Path(folder) / "output.mp4"
            ffmpeg = ["ffmpeg", "-v", "error"]
            subprocess.run(ffmpeg + ["-f", "lavfi", "-i", "testsrc2=size=64x32:rate=24,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709",
                                     "-frames:v", "2", "-c:v", "libx264", "-color_range", "tv",
                                     "-colorspace", "bt709", "-color_trc", "bt709",
                                     "-color_primaries", "bt709", source], check=True)
            script = Path(__file__).with_name("blue_jazz.py")
            subprocess.run([sys.executable, script, source, output, "--strength", "0"],
                           check=True, stdout=subprocess.PIPE)

            def decode(path):
                return subprocess.check_output(ffmpeg + ["-i", path, "-f", "rawvideo", "-"])

            self.assertEqual(decode(source), decode(output))
