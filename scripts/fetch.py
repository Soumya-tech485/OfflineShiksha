import sys, os, time, urllib.request, urllib.error, zipfile
url, dest = sys.argv[1], sys.argv[2]
z = dest + ".zip"; marker = os.path.join(dest, ".extracted")

def download_once(url, path):
    size = os.path.getsize(path) if os.path.isfile(path) else 0
    req = urllib.request.Request(url, headers={"Range": "bytes=%d-" % size} if size else {})
    r = urllib.request.urlopen(req, timeout=60)
    total = int(r.headers.get("Content-Length", 0)) + size
    mode = "ab" if (size and r.status == 206) else "wb"
    if mode == "wb": size = 0
    got = size
    with open(path, mode) as f:
        while True:
            chunk = r.read(1 << 16)
            if not chunk: break
            f.write(chunk); got += len(chunk)
            if total: sys.stdout.write("\r  %d%% (%d MB)" % (got*100//total, got//(1<<20))); sys.stdout.flush()
    print()
    return got, total

def download(url, path):
    for attempt in range(1, 61):
        try:
            got, total = download_once(url, path)
            if total and got >= total: return
            if not total and got > 0:
                # no length header: verify by trying to open as zip
                try:
                    with zipfile.ZipFile(path): return
                except zipfile.BadZipFile:
                    os.remove(path); continue
        except (urllib.error.URLError, ConnectionResetError, TimeoutError, OSError) as e:
            print("  reset (%s) — resuming from %d MB, try %d/60" % (type(e).__name__, (os.path.getsize(path) if os.path.isfile(path) else 0)//(1<<20), attempt))
            time.sleep(2)
    raise SystemExit("download failed after 60 resumes")

if not os.path.isfile(marker):
    os.makedirs(dest, exist_ok=True)
    print("downloading...")
    download(url, z)
    print("extracting...")
    with zipfile.ZipFile(z) as f: f.extractall(dest)
    os.remove(z)
    open(marker, "w").write("ok")
print("ready:", dest)
