from pathlib import Path
import re
import threading

import cv2
import mss
import numpy as np


class ScreenRecorder:
    def __init__(self, output_path, fps=5):
        if fps <= 0:
            raise ValueError("Recording frame rate must be greater than zero")

        self.output_path = Path(output_path)
        self.fps = fps
        self._stop_event = threading.Event()
        self._ready_event = threading.Event()
        self._thread = None
        self._writer = None
        self._error = None

    def start(self):
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self._thread = threading.Thread(target=self._record, daemon=True)
        self._thread.start()
        self._ready_event.wait()
        self._raise_if_failed()

    def stop(self):
        if self._thread is None:
            return

        self._stop_event.set()
        self._thread.join()
        self._raise_if_failed()

    def _record(self):
        try:
            with mss.mss() as screen:
                monitor = screen.monitors[1]
                width = monitor["width"] - monitor["width"] % 2
                height = monitor["height"] - monitor["height"] % 2
                if width <= 0 or height <= 0:
                    raise ValueError("The primary display has an invalid resolution")

                codec = cv2.VideoWriter_fourcc(*"mp4v")
                self._writer = cv2.VideoWriter(
                    str(self.output_path), codec, self.fps, (width, height)
                )
                if not self._writer.isOpened():
                    raise RuntimeError(f"Could not open video file: {self.output_path}")

                self._ready_event.set()
                while not self._stop_event.is_set():
                    frame = np.asarray(screen.grab(monitor))[:height, :width, :3]
                    self._writer.write(frame)
                    self._stop_event.wait(1 / self.fps)
        except Exception as error:
            self._error = error
        finally:
            if self._writer is not None:
                self._writer.release()
            self._ready_event.set()

    def _raise_if_failed(self):
        if self._error is not None:
            raise RuntimeError(
                f"Screen recording failed for {self.output_path}"
            ) from self._error


def recording_path(output_dir, test_name):
    safe_name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", test_name).strip(" .")
    return Path(output_dir) / f"{safe_name or 'test'}.mp4"
