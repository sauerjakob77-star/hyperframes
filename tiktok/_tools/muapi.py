"""Tiny muapi.ai client: upload a file, run a model, wait, download the outputs.

Auth is injected by the session proxy; a dummy key is sent so the header exists.
Usage (module): run(endpoint, payload, out_paths) -> list of saved paths
"""
import json, time, sys, os, urllib.request

BASE = "https://api.muapi.ai/api/v1"
HDR = {"x-api-key": "proxy-injected", "Content-Type": "application/json"}


def _req(method, url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, method=method, headers=headers or HDR)
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())


def upload(path):
    import uuid
    boundary = uuid.uuid4().hex
    name = os.path.basename(path)
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{name}\"\r\n"
            f"Content-Type: application/octet-stream\r\n\r\n").encode() + open(path, "rb").read() + f"\r\n--{boundary}--\r\n".encode()
    h = {"x-api-key": "proxy-injected", "Content-Type": f"multipart/form-data; boundary={boundary}"}
    r = _req("POST", f"{BASE}/upload_file", body, h)
    return r.get("url") or r.get("file_url") or r


def run(endpoint, payload, outs, poll=4, timeout=900):
    r = _req("POST", f"{BASE}/{endpoint}", json.dumps(payload).encode())
    rid = r.get("request_id") or r.get("id")
    if not rid:
        raise RuntimeError(f"no request id: {r}")
    t0 = time.time()
    while True:
        time.sleep(poll)
        s = _req("GET", f"{BASE}/predictions/{rid}/result", headers={"x-api-key": "proxy-injected"})
        st = s.get("status")
        if st == "completed":
            urls = s.get("outputs") or []
            saved = []
            for u, o in zip(urls, outs):
                urllib.request.urlretrieve(u, o)
                saved.append(o)
            return saved
        if st in ("failed", "error"):
            raise RuntimeError(f"failed: {s}")
        if time.time() - t0 > timeout:
            raise TimeoutError(rid)


if __name__ == "__main__":
    print(upload(sys.argv[1]))
