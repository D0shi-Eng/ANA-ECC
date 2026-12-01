"""عميل Ollama محلي + قياس طاقة GPU عبر nvidia-smi (تكامل القدرة على الزمن)."""
import json
import subprocess
import threading
import time
import urllib.request

URL = "http://127.0.0.1:11434/api/generate"
TEMP_LIMIT_C = 80.0


def generate(model: str, prompt: str, num_predict=24) -> dict:
    body = json.dumps({"model": model, "prompt": prompt, "stream": False, "keep_alive": "10m",
                       "options": {"temperature": 0, "seed": 0, "num_predict": num_predict,
                                   "num_ctx": 4096}}).encode()
    req = urllib.request.Request(URL, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.loads(r.read())
    return {"text": d.get("response", ""), "prompt_tokens": d.get("prompt_eval_count", 0),
            "gen_tokens": d.get("eval_count", 0), "seconds": d.get("total_duration", 0) / 1e9}


class PowerMeter:
    """يأخذ عينات القدرة كل 100ms؛ يتوقف عن التجربة إن تجاوزت الحرارة 80°م."""

    def __init__(self):
        self.samples, self._stop = [], threading.Event()
        self.max_temp = 0.0

    def _run(self):
        p = subprocess.Popen(["nvidia-smi", "--query-gpu=power.draw,temperature.gpu",
                              "--format=csv,noheader,nounits", "-lms", "100"],
                             stdout=subprocess.PIPE, text=True)
        for line in p.stdout:
            if self._stop.is_set():
                break
            try:
                w, t = (float(x) for x in line.split(","))
            except ValueError:
                continue
            self.samples.append((time.perf_counter(), w))
            self.max_temp = max(self.max_temp, t)
        p.kill()

    def __enter__(self):
        self.t0 = time.perf_counter()
        self.th = threading.Thread(target=self._run, daemon=True)
        self.th.start()
        return self

    def __exit__(self, *a):
        self._stop.set()
        self.t1 = time.perf_counter()

    def joules(self) -> float:
        s = self.samples
        return sum((s[i + 1][0] - s[i][0]) * (s[i][1] + s[i + 1][1]) / 2 for i in range(len(s) - 1))

    def too_hot(self) -> bool:
        return self.max_temp >= TEMP_LIMIT_C
