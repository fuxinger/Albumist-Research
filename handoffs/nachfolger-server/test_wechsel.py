"""Fiktive OCI-Antworten. Weder Konto noch CLI noch VM nötig."""
import contextlib
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import wechsel as w


class Cloud:
    def __init__(self):
        self.calls = []
        self.timeout = False
        self.room = True

    def __call__(self, cmd, *args):
        self.calls.append((cmd, args))
        def get(key):
            return args[args.index(key)+1]
        if cmd == w.REPORT:
            assert json.loads(get("--shape-availabilities")) == [
                {"instanceShape": w.A1, "instanceShapeConfig": {"ocpus": 2, "memoryInGBs": 12}}]
            return {"availability-domain": get("--availability-domain"), "shape-availabilities": [{
                "instance-shape": w.A1, "instance-shape-config": {"ocpus": 2, "memory-in-gbs": 12},
                "available-count": int(self.room),
                "availability-status": "AVAILABLE" if self.room else "OUT_OF_HOST_CAPACITY"}]}
        if cmd == w.LAUNCH:
            if self.timeout:
                raise TimeoutError()
            return {"shape": w.A1, "shape-config":{"ocpus":2,"memory-in-gbs":12}, "lifecycle-state": "PROVISIONING"}
        if cmd == "iam region-subscription list":
            return [{"region-name":"home","is-home-region":True,"status":"READY"}]
        if cmd == "iam availability-domain list":
            return [{"name":"west"}, {"name":"east"}]
        if cmd == "iam compartment list":
            return [{"lifecycle-state":"ACTIVE","id":"child"}]
        if cmd == "limits resource-availability get":
            return {"used":0, "available":2 if "core" in get("--limit-name") else 12}
        if cmd == "compute instance list" and get("--compartment-id") == "child":
            return [{"id":"old","availability-domain":"east","shape":w.A2,"compartment-id":"child",
                     "shape-config":{"ocpus":8,"memory-in-gbs":96},"display-name":"test",
                     "lifecycle-state":"RUNNING"}]
        if cmd == "bv boot-volume list" and get("--compartment-id") == "child" and get("--availability-domain") == "east":
            return [{"id":"boot","lifecycle-state":"AVAILABLE","size-in-gbs":100,"availability-domain":"east",
                     "vpus-per-gb":10, "auto-tuned-vpus-per-gb":None, "is-auto-tune-enabled":False, "autotune-policies":[]}]
        if cmd == "bv backup list" and get("--compartment-id") == "root":
            return [{"id":"backup","size-in-gbs":70,"unique-size-in-gbs":4,"lifecycle-state":"AVAILABLE"}]
        if cmd in ("bv backup list","bv boot-volume-backup list","bv boot-volume list",
                   "bv volume list","compute instance list"):
            return []
        if cmd == "compute boot-volume-attachment list":
            return [{"lifecycle-state":"ATTACHED","boot-volume-id":"boot"}]
        if cmd == "compute instance list-vnics":
            return [{"is-primary":True,"public-ip":True,"subnet-id":"net","nsg-ids":["group"],"lifecycle-state":"AVAILABLE"}]
        if cmd == "network subnet get":
            return {"id":"net","lifecycle-state":"AVAILABLE","availability-domain":None,"prohibit-public-ip-on-vnic":False}
        if cmd == "compute image list":
            return [{"id":"image","compartment-id":None,"display-name":"Canonical-Ubuntu-24.04-aarch64-2026.09.18-0",
                     "lifecycle-state":"AVAILABLE","time-created":"2026"}]
        if cmd == "compute shape list":
            return [{"shape":w.A1}]
        raise AssertionError(cmd)


class Guard(unittest.TestCase):
    def setUp(self):
        self.api = Cloud()
        self.snap = w.inventory(self.api, "root", "home")
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.marker = Path(t.name) / w.MARK

    def launch(self, answer="EINMAL", latest=None):
        with patch.object(w,"checked_files",return_value=["script","public"]), patch.object(w,"window"):
            with contextlib.redirect_stdout(io.StringIO()):
                w.attempt(self.api, lambda: latest or self.snap, self.snap, 1, self.marker, lambda _:answer)

    def test_numeric_get_only(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            w.display(self.snap)
        self.assertRegex(buf.getvalue(), r"^[\d \n]+$")
        self.assertIn("14 70 4 1\n",buf.getvalue())
        self.assertIn("5 1 1 0 0 2 12 1\n", buf.getvalue())
        for cmd,args in self.api.calls:
            self.assertIn(cmd.split()[-1],("get","list"))
            if cmd.endswith("list"):
                self.assertIn("--all",args)
        self.assertEqual(len([1 for c,a in self.api.calls if c=="bv boot-volume list"]),4)
        with self.assertRaises(ValueError):
            w.inventory(self.api,"root","away")

    def test_strict_gates(self):
        for name,value in (("block",[{}]),("a1",[{}]),("copies",self.snap["copies"]*6),
                           ("old",[]),("quota",[[0,2,0,12],[0,2,1,11]])):
            with self.subTest(name=name), self.assertRaises(ValueError):
                w.eligible(dict(self.snap, **{name:value}),1)
        for key,value in (("size-in-gbs",101),("vpus-per-gb",20),("autotune-policies",[{}])):
            changed = copy.deepcopy(self.snap)
            changed["boot"][0][key] = value
            with self.assertRaises(ValueError):
                w.eligible(changed,1)

    def test_no_capacity_refusal_drift(self):
        self.api.room = False
        with self.assertRaises(ValueError):
            self.launch()
        self.api.room = True
        with self.assertRaises(ValueError):
            self.launch("nein")
        with self.assertRaises(ValueError):
            self.launch(latest=dict(self.snap, copies=[]))
        self.assertFalse(self.marker.exists())
        self.assertNotIn(w.LAUNCH, [x[0] for x in self.api.calls])

    def test_success_and_repeat(self):
        self.launch()
        with self.assertRaises(ValueError):
            self.launch()
        args = w.one(a for c,a in self.api.calls if c == w.LAUNCH)
        self.assertEqual(json.loads(args[args.index("--shape-config")+1]),w.SIZE)
        self.assertEqual(json.loads(args[args.index("--source-details")+1])["bootVolumeVpusPerGB"],10)
        self.assertIn("start.sh",args)
        self.assertIn("zugang.pub",args)
        self.assertIn('["group"]',args)

    def test_timeout_keeps_lock(self):
        self.api.timeout = True
        with self.assertRaises(TimeoutError):
            self.launch()
        with self.assertRaises(ValueError):
            self.launch()
        self.assertEqual(sum(cmd == w.LAUNCH for cmd,_ in self.api.calls),1)
        self.assertEqual(self.marker.read_text(), "1\n")

    def test_start_digest(self):
        self.assertEqual(w.hashlib.sha256(Path(__file__).with_name("start.sh").read_bytes()).hexdigest(),w.START)
