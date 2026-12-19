#!/usr/bin/env python3
"""Kegeyli storage agent: sends this server's disk, memory, CPU and services to the portal (storage.html, sql/145).

Runs every 5 minutes from the systemd timer kq-agent.timer (installed by install.sh). Python standard library only.
Config /etc/kq-agent.json (root only, mode 600): {"key": "kqo_…", "services": ["jurnal-api", "caddy", …]}
The key is made on the portal page (Storage → Oracle → Make a key); only its sha256 is in the database.
Test without sending: python3 kq_agent.py --dry
"""
import json, os, socket, subprocess, sys, time, urllib.request

VERSION = "1.0"
URL = "https://giktgjvhfsijthmogjna.supabase.co/rest/v1/rpc/sd_oracle_push"
ANON = "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp"   # the portal's public key (same as portal/config.js)
CONFIG = os.environ.get("KQ_AGENT_CONFIG", "/etc/kq-agent.json")
REAL_FS = {"ext4", "ext3", "xfs", "btrfs", "zfs", "vfat"}


def read(path, default=""):
    try:
        with open(path) as f:
            return f.read()
    except OSError:
        return default


def cpu_times():
    v = [int(x) for x in read("/proc/stat").splitlines()[0].split()[1:]]
    idle = v[3] + (v[4] if len(v) > 4 else 0)
    return sum(v), idle


def cpu_pct():
    t1, i1 = cpu_times()
    time.sleep(1)
    t2, i2 = cpu_times()
    return round(100 * (1 - (i2 - i1) / max(t2 - t1, 1)), 1)


def meminfo():
    m = {}
    for line in read("/proc/meminfo").splitlines():
        k, _, rest = line.partition(":")
        m[k] = int(rest.split()[0]) * 1024 if rest.split() else 0
    return m


def disks():
    out, seen = [], set()
    for line in read("/proc/mounts").splitlines():
        dev, mnt, fs = line.split()[:3]
        if fs not in REAL_FS or dev in seen or mnt.startswith(("/snap", "/boot/efi")):
            continue
        seen.add(dev)
        try:
            s = os.statvfs(mnt)
        except OSError:
            continue
        total = s.f_blocks * s.f_frsize
        used = total - s.f_bfree * s.f_frsize
        out.append({"mount": mnt, "total": total, "used": used})
    out.sort(key=lambda d: (d["mount"] != "/", d["mount"]))   # the root disk first: the page charts disks[0]
    return out[:8]


def net():
    rx = tx = 0
    for line in read("/proc/net/dev").splitlines()[2:]:
        name, _, rest = line.partition(":")
        if name.strip() == "lo":
            continue
        f = rest.split()
        rx += int(f[0]); tx += int(f[8])
    return rx, tx


def services(names):
    out = []
    for n in names[:20]:
        try:
            st = subprocess.run(["systemctl", "is-active", n], capture_output=True, text=True, timeout=5).stdout.strip()
        except Exception:
            st = "unknown"
        out.append({"name": n, "active": st == "active", "state": st[:20]})
    return out


def top():
    try:
        ps = subprocess.run(["ps", "-eo", "comm,%cpu,%mem", "--sort=-%cpu", "--no-headers"],
                            capture_output=True, text=True, timeout=5).stdout.splitlines()[:6]
    except Exception:
        return []
    rows = []
    for line in ps:
        p = line.split()
        if len(p) >= 3:
            rows.append({"name": " ".join(p[:-2])[:40], "cpu": float(p[-2]), "mem": float(p[-1])})
    return rows


def os_name():
    for line in read("/etc/os-release").splitlines():
        if line.startswith("PRETTY_NAME="):
            return line.split("=", 1)[1].strip('"')
    return sys.platform


def collect(cfg):
    m = meminfo()
    rx, tx = net()
    return {
        "host": socket.gethostname()[:60], "os": os_name()[:60], "agent": VERSION,
        "uptime_s": int(float(read("/proc/uptime", "0").split()[0])),
        "load": [float(x) for x in read("/proc/loadavg", "0 0 0").split()[:3]],
        "cpus": os.cpu_count() or 1, "cpu_pct": cpu_pct(),
        "mem_total": m.get("MemTotal", 0), "mem_used": m.get("MemTotal", 0) - m.get("MemAvailable", 0),
        "swap_total": m.get("SwapTotal", 0), "swap_used": m.get("SwapTotal", 0) - m.get("SwapFree", 0),
        "disks": disks(), "net_rx": rx, "net_tx": tx,
        "services": services(cfg.get("services", [])), "top": top(),
    }


def send(key, data):
    body = json.dumps({"p_key": key, "p_data": data}).encode()
    req = urllib.request.Request(URL, data=body, method="POST", headers={
        "apikey": ANON, "Authorization": "Bearer " + ANON, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode()


def main():
    try:
        with open(CONFIG) as f:
            cfg = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit(f"kq-agent: cannot read {CONFIG}: {e}")
    data = collect(cfg)
    if "--dry" in sys.argv:
        print(json.dumps(data, indent=2))
        return
    try:
        print("kq-agent:", send(cfg["key"], data))
    except Exception as e:   # never print the key
        sys.exit(f"kq-agent: send failed: {e}")


if __name__ == "__main__":
    main()
