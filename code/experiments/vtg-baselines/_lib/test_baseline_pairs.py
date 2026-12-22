"""CPU integration tests. All candidate files and mutations stay in a temporary project."""
import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import baseline_pairs as pairs


def dump(path, obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False))


def jsonl(path,rows):
    path.write_text("".join(json.dumps(r,ensure_ascii=False,allow_nan=False)+"\n" for r in rows))


class PilotPairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.project = Path(tmp.name).resolve()
        cls.runs = cls.project/pairs.RUNS
        cls.gt = cls.runs/"gt_sft"/pairs.SCOPE
        shutil.copytree(pairs.PROJECT/pairs.COMMON,cls.project/pairs.COMMON)
        original = pairs.PROJECT/pairs.RUNS/"gt_sft"/pairs.SCOPE
        for rel in ("metadata/config.json","metadata/order.json","metadata/split_manifest.json",
                    "metadata/evaluation_plan.json","validation/comparison.json",
                    "adapters/GT-SFT/adapter_config.json","evaluation/Base.jsonl","evaluation/GT-SFT.jsonl"):
            (cls.gt/rel).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(original/rel,cls.gt/rel)
        cls.protocol = pairs.load_protocol(cls.project)
        cls.base,cls.tuned = pairs.validated_methods(cls.project)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=self.runs)
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/pairs.SCOPE
        self.meta = self.path/"metadata"
        self.meta.mkdir(parents=True)
        (self.path/"evaluation").mkdir()
        self.entry = dict(id="fixture",label="Temporary fixture",predictions="evaluation/output.jsonl",
                          greedy=True,**self.protocol["identity"])
        self.rows = copy.deepcopy(self.tuned["rows"])[::-1]
        for row in self.rows:
            row["condition"] = self.entry["id"]
        self.config = copy.deepcopy(self.protocol["shared"])
        self.register()

    def register(self):
        dump(self.meta/"comparison.json",self.entry)
        dump(self.meta/"config.json",self.config)
        jsonl(self.path/"evaluation/output.jsonl",self.rows)

    def test_unregistered_ignored_and_reordered_registration_aligned(self):
        (self.meta/"comparison.json").unlink()
        baseline = pairs.validated_methods(self.project)
        self.assertEqual([(m["id"],m["label"]) for m in baseline],[("Base","Zero-shot"),("GT-SFT","GT-SFT")])
        self.register()
        *_,registered = pairs.validated_methods(self.project)
        self.assertEqual(registered["id"],"fixture")
        self.assertEqual(registered["rows"],self.rows[::-1])
        self.assertEqual(registered["path"],self.path/self.entry["predictions"])
        self.assertTrue(registered["path"].is_absolute())

    def test_wrong_declarations_and_path_escape(self):
        for field,value in (("epoch",4),("steps",319),("protocol_sha256","x"),("init_sha256","x"),
                            ("greedy",False),("greedy",1),("predictions","../output.jsonl"),
                            ("predictions",str(self.path/"evaluation/output.jsonl")),("id","../bad")):
            with self.subTest(field=field,value=value), self.assertRaises(ValueError):
                dump(self.meta/"comparison.json",dict(self.entry,**{field:value}))
                pairs.validate_registration(self.path,self.protocol)
        self.register()
        prediction = self.path/self.entry["predictions"]
        prediction.unlink()
        prediction.symlink_to(self.gt/"evaluation/Base.jsonl")
        with self.assertRaises(ValueError):
            pairs.validate_registration(self.path,self.protocol)

    def test_duplicate_method_names(self):
        for field,value in (("id","Base"),("label","GT-SFT"),("label","zero-shot")):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,"duplicate id or label"):
                dump(self.meta/"comparison.json",dict(self.entry,**{field:value}))
                pairs.validated_methods(self.project)

    def test_changed_training_conditions(self):
        for field,value in (("split_sha256","x"),("order_sha256","x"),("model","x"),("revision","x"),
                            ("train_filter","threshold"),("prompt","x"),("train",128),("max_tokens",32),
                            ("optimizer",dict(self.config["optimizer"],lr=1e-4)),
                            ("lora",dict(self.config["lora"],rank=16))):
            with self.subTest(field=field), self.assertRaises(ValueError):
                dump(self.meta/"config.json",dict(self.config,**{field:value}))
                pairs.validate_registration(self.path,self.protocol)
        self.register()
        dump(self.meta/"order.json",{"epochs":[]})
        with self.assertRaises(ValueError):
            pairs.validate_registration(self.path,self.protocol)

    def test_duplicate_missing_foreign_or_wrong_scope(self):
        first = self.rows[0]
        malformed = [self.rows[:-1],self.rows+[first],self.rows[:-1]+[first]]
        for key,value in (("sample_key","unknown"),("video_id","x"),("query","x"),("duration",1),
                          ("gt",[0,1]),("scope","Dev"),("condition","Base"),("input_tokens",4),
                          ("visual_tokens",8),("input_hashes",dict(first["input_hashes"],input_ids="x"))):
            malformed.append([dict(first,**{key:value})]+self.rows[1:])
        for i,rows in enumerate(malformed):
            with self.subTest(case=i), self.assertRaises(ValueError):
                pairs.validate_rows(rows,"fixture",self.protocol)

    def test_prediction_and_score_consistency(self):
        first = self.rows[0]
        free = first["free"]
        for key,value in (("answer","wrong"),("eos",False),("interval",[100,101]),("over",not free["over"]),
                          ("ids",free["ids"][:-1]),("ids",[151645]+free["ids"]),("ids",[0]*65),
                          ("ids",[-1,151645]),("failure","parse"),("iou",float("nan")),
                          ("iou",1 if free["iou"]==0 else 0),("iou",False)):
            with self.subTest(field=key,value=value), self.assertRaises(ValueError):
                pairs.validate_free(dict(free,**{key:value}),first,self.config)

    def test_valid_parse_failure_and_truncation_are_kept(self):
        first = self.rows[0]
        for ids,text,reason in (([151645],"","parse"),([220]*64," "*64,"truncated")):
            free = dict(ids=ids,answer=text,eos=reason=="parse",failure=reason,interval=None,
                        iou=0.0,over=False,clock=False)
            pairs.validate_free(free,first,self.config)

    def test_tampered_immutable_inputs(self):
        key = self.rows[0]["sample_key"]
        for file in (self.project/pairs.COMMON/"inputs"/(key+".json"),self.gt/"metadata/order.json",
                     self.project/pairs.COMMON/"protocol.json",self.project/pairs.COMMON/"initial_lora.safetensors"):
            before = file.read_bytes()
            try:
                file.write_bytes(before+b" ")
                with self.subTest(file=file.name), self.assertRaises(ValueError):
                    pairs.load_protocol(self.project)
            finally:
                file.write_bytes(before)


if __name__ == "__main__":
    unittest.main()
