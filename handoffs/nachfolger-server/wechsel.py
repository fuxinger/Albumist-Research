"""Nur für Fuchs in OCI Cloud Shell. Standardmodus ausschließlich GET.
Kein automatischer Formwechsel. Ein einziger optionaler Launch-Versuch.
"""

import configparser
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

A1, A2 = "VM.Standard.A1.Flex", "VM.Standard.A2.Flex"
SIZE = {"ocpus": 2, "memoryInGBs": 12}
START = "a0f01e5f105563a6a1ccad3a8c7f8cea5e90dcef3601c8565b9f79040c4afb95"
END = datetime.datetime(2027, 1, 7, 6, tzinfo=datetime.timezone.utc)
MARK = ".albumist-55-einmal"
REPORT = "compute compute-capacity-report create"
LAUNCH = "compute instance launch"


def need(ok):
    if not ok:
        raise ValueError()


def one(items):
    result, = items
    return result


def number(n):
    need(type(n) in (float, int) and int(n) == n and n >= 0)
    return int(n)


def rows(*values):
    print(*(number(x) for x in values), flush=True)


def call(command, *args):
    # All identifiers and server responses stay inside the process tree.
    argv = ["oci", "--no-retry", "--cli-rc-file", "/dev/null", "--output", "json",
            "--region", os.environ["OCI_CLI_PROFILE"]] + command.split() + list(args)
    p = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, timeout=100, check=True)
    need(not p.stderr.strip())
    if not p.stdout.strip() and "--all" in args:
        return []
    return json.loads(p.stdout)["data"]


def profile():
    need(os.environ["OCI_CLI_AUTH"] == "instance_obo_user")
    need(not any(os.environ.get(k) for k in (
        "OCI_CLI_ENDPOINT", "OCI_CLI_DEBUG",
        "OCI_CLI_DEFAULTS_FILE", "OCI_CLI_CLI_RC_FILE")))
    region = os.environ["OCI_CLI_PROFILE"]
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read(os.environ["OCI_CLI_CONFIG_FILE"])
    root = cfg[region]["tenancy"]
    need(os.environ.get("OCI_CLI_TENANCY", root) == root and os.environ.get("OCI_CLI_REGION", region) == region)
    need(root.startswith("ocid1.tenancy.") and cfg[region]["region"] == region)
    return root, region


def inventory(api, root, region):
    def all_of(cmd, *args):
        need(cmd.endswith(" list"))
        data = api(cmd, *args, "--all")
        need(isinstance(data, list))
        return data

    subs = all_of("iam region-subscription list", "--tenancy-id", root)
    home = one(s for s in subs if s["is-home-region"] is True)
    need(home["region-name"] == region and home["status"] == "READY")
    ads = sorted(d["name"] for d in all_of("iam availability-domain list", "--compartment-id", root))
    need(ads and len(ads) == len(set(ads)))
    parts = [root]
    for part in all_of("iam compartment list", "--compartment-id", root, "--compartment-id-in-subtree",
                       "true", "--access-level", "ANY"):
        if part["lifecycle-state"] != "DELETED":
            need(part["lifecycle-state"] == "ACTIVE")
            parts.append(part["id"])
    need(len(parts) == len(set(parts)))
    machines, boot, block, copies = [], [], [], []
    for part in sorted(parts):
        machines.extend(all_of("compute instance list", "--compartment-id", part))
        for ad in ads:
            boot.extend(all_of("bv boot-volume list", "--compartment-id", part, "--availability-domain", ad))
        block.extend(all_of("bv volume list", "--compartment-id", part))
        for cmd in ("bv backup list", "bv boot-volume-backup list"):
            copies.extend(all_of(cmd, "--compartment-id", part))
    machines = [m for m in machines if m["lifecycle-state"] != "TERMINATED"]
    boot, block, copies = ([v for v in group if v["lifecycle-state"] != "TERMINATED"]
                           for group in (boot, block, copies))
    a1 = [m["shape-config"] for m in machines if m["shape"] == A1]
    old = [m for m in machines if m["shape"] == A2]
    quota = []
    for ad in ads:
        limits = []
        for key in ("standard-a1-core-count", "standard-a1-memory-count"):
            limit = api("limits resource-availability get", "--compartment-id", root,
                        "--service-name", "compute", "--limit-name", key, "--availability-domain", ad)
            for k, alt in (("used", "fractional-usage"), ("available", "fractional-availability")):
                n = number(limit[k])
                need(limit.get(alt) in (None, n))
                limits.append(n)
        quota.append(limits)
    for group in (old, boot, block, copies, machines):
        group.sort(key=lambda x: x["id"])
    return dict(ads=ads, quota=quota, old=old, a1=a1, boot=boot, block=block, copies=copies,
                machines=machines, parts=sorted(parts))


def display(s):
    def total(group, key):
        return sum(number(x[key]) for x in group)
    rows(1, len(s["a1"]), total(s["a1"], "ocpus"), total(s["a1"], "memory-in-gbs"),
         len(s["old"]), len(s["parts"]))
    for tag, group in enumerate(("boot", "block", "copies"), 2):
        rows(tag, len(s[group]), total(s[group], "size-in-gbs"))
        for v in sorted(s[group], key=lambda x: x["id"]):
            extra = v.get("vpus-per-gb") if tag < 4 else v.get("unique-size-in-gbs")
            rows(10 + tag, v["size-in-gbs"], extra if extra is not None else 0,
                 int(extra is not None))
    for i, (ad, values) in enumerate(zip(s["ads"], s["quota"]), 1):
        cpu, spare, ram, gb = values
        rows(5, i, int(any(m["availability-domain"] == ad for m in s["old"])),
             cpu, ram, spare, gb, int(spare >= 2 and gb >= 12))
    rows(9)


def capacity(api, compartment, ad):
    body = [{"instanceShape": A1, "instanceShapeConfig": SIZE}]
    result = api(REPORT, "--compartment-id", compartment, "--availability-domain", ad,
                 "--shape-availabilities", json.dumps(body))
    need(result["availability-domain"] == ad)
    slot = one(result["shape-availabilities"])
    need(slot["instance-shape"] == A1)
    cfg = slot["instance-shape-config"]
    need(cfg["ocpus"] == 2 and cfg["memory-in-gbs"] == 12)
    status = slot["availability-status"]
    if status in ("OUT_OF_HOST_CAPACITY", "HARDWARE_NOT_SUPPORTED"):
        return 0
    need(status == "AVAILABLE")
    return int(number(slot["available-count"]) > 0)


def eligible(s, index):
    m = one(s["old"])
    need(m["lifecycle-state"] in ("RUNNING", "STOPPED") and m["availability-domain"] in s["ads"])
    need(m["shape-config"]["ocpus"] == 8 and m["shape-config"]["memory-in-gbs"] == 96)
    need(not s["a1"] and not s["block"] and len(s["copies"]) <= 5)
    need(len(s["machines"]) == 1)
    need(all(x["lifecycle-state"] == "AVAILABLE" for x in s["copies"]))
    need(not any(x["display-name"] == "albumist-55" for x in s["machines"]))
    volume = one(s["boot"])
    need(volume["lifecycle-state"] == "AVAILABLE" and volume["size-in-gbs"] == 100)
    need(volume["availability-domain"] == m["availability-domain"])
    need(volume["vpus-per-gb"] == 10 and volume["auto-tuned-vpus-per-gb"] in (None, 10))
    need(volume["is-auto-tune-enabled"] in (False, None) and volume["autotune-policies"] in (None, []))
    need(1 <= index <= len(s["ads"]) and all(c == r == 0 for c, _, r, _ in s["quota"]))
    _, cpus, _, ram = s["quota"][index - 1]
    need(cpus >= 2 and ram >= 12)
    return m, s["ads"][index - 1]


def plan(api, s, index):
    m, ad = eligible(s, index)
    part = m["compartment-id"]
    attached = api("compute boot-volume-attachment list", "--compartment-id", part,
                   "--availability-domain", m["availability-domain"], "--instance-id", m["id"], "--all")
    a = one(v for v in attached if v["lifecycle-state"] == "ATTACHED")
    need(a["boot-volume-id"] == one(s["boot"])["id"])
    vnic = one(api("compute instance list-vnics", "--compartment-id", part, "--instance-id", m["id"], "--all"))
    need(vnic["is-primary"] is True and vnic["public-ip"] and vnic["lifecycle-state"] == "AVAILABLE")
    sub = api("network subnet get", "--subnet-id", vnic["subnet-id"])
    need(sub["lifecycle-state"] == "AVAILABLE" and sub["availability-domain"] in (None, ad))
    need(sub["prohibit-public-ip-on-vnic"] is False and sub["id"] == vnic["subnet-id"])
    images = api("compute image list", "--compartment-id", part, "--shape", A1, "--all")
    approved = [x for x in images if x["compartment-id"] is None and x["lifecycle-state"] == "AVAILABLE"
                and re.fullmatch(r"Canonical-Ubuntu-24\.04-aarch64-\d{4}\.\d{2}\.\d{2}-\d+", x["display-name"])]
    image = max(approved, key=lambda x: x["time-created"])
    shapes = api("compute shape list", "--compartment-id", part, "--availability-domain", ad,
                 "--image-id", image["id"], "--all")
    need(any(x["shape"] == A1 for x in shapes))
    need(capacity(api, part, ad) == 1)
    src = {"sourceType": "image", "imageId": image["id"], "bootVolumeSizeInGBs": 100,
           "bootVolumeVpusPerGB": 10}
    args = ["--compartment-id", part, "--availability-domain", ad, "--display-name", "albumist-55",
            "--shape", A1, "--shape-config", json.dumps(SIZE), "--source-details", json.dumps(src),
            "--instance-options", '{"areLegacyImdsEndpointsDisabled":true}',
            "--subnet-id", sub["id"], "--assign-public-ip", "true",
            "--ssh-authorized-keys-file", "zugang.pub", "--user-data-file", "start.sh"]
    if vnic["nsg-ids"]:
        args += ["--nsg-ids", json.dumps(sorted(vnic["nsg-ids"]))]
    return args


def checked_files():
    files = [Path(p) for p in ("start.sh", "zugang.pub")]
    need(all(f.is_file() and not f.is_symlink() and f.stat().st_size <= 32000 for f in files))
    hashes = [hashlib.sha256(f.read_bytes()).hexdigest() for f in files]
    need(hashes[0] == START)
    key, = files[1].read_text().splitlines()
    need(re.fullmatch(r"ssh-(rsa|ed25519) [A-Za-z0-9+/]+={0,2}( [^\r\n]*)?", key))
    subprocess.run(["ssh-keygen", "-l", "-f", "zugang.pub"], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    return hashes


def window():
    now = datetime.datetime.now(datetime.timezone.utc)
    need(END - datetime.timedelta(hours=22) <= now < END - datetime.timedelta(hours=7))


def attempt(api, read, initial, index, marker, prompt):
    window()
    need(not marker.exists())
    checked = checked_files()
    args = plan(api, initial, index)
    need(prompt("Nur Ersatz. Gratisumfang und Januar geprüft, Daten gesichert, A2-Wechsel gescheitert, "
                "SSH und Netz geprüft, keine parallele Änderung? EINMAL eingeben: ") == "EINMAL")
    current = read()
    need(initial == current and args == plan(api, current, index))
    need(checked == checked_files())
    window()
    # Durable before the only launch call. Also stays after timeouts or unknown outcome.
    fd = os.open(marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "wb") as file:
        file.write(b"1\n")
        file.flush()
        os.fsync(file.fileno())
    handle = os.open(marker.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(handle)
    finally:
        os.close(handle)
    response = api(LAUNCH, *args)
    need(response["shape-config"]["ocpus"] == 2 and response["shape-config"]["memory-in-gbs"] == 12)
    need(response["shape"] == A1 and response["lifecycle-state"] in ("PROVISIONING", "STARTING", "RUNNING"))
    rows(8)


def main(argv):
    need(argv in (["lesen"], ["platz"]))
    root, region = profile()
    def read():
        return inventory(call, root, region)
    initial = read()
    display(initial)
    if argv == ["lesen"]:
        return
    need(sys.stdin.isatty())
    old = one(initial["old"])
    choices = []
    for i, ad in enumerate(initial["ads"], 1):
        room = capacity(call, old["compartment-id"], ad)
        rows(6, i, room)
        if room and initial["quota"][i-1][1] >= 2 and initial["quota"][i-1][3] >= 12:
            choices.append(i)
    if not choices:
        rows(7, 0)
        return
    choice = int(input("Nur Bericht oder Umstellung: 0. Nur für Ersatz die Domänennummer: "))
    if choice == 0:
        return
    need(choice in choices)
    attempt(call, read, initial, choice, Path.home() / MARK, input)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (Exception, KeyboardInterrupt):
        rows(0)
        sys.exit(1)
