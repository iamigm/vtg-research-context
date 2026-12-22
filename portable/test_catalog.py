"""Run with python3 -B -m unittest discover -s portable"""
import json
import unittest

from catalog import build, companion_links, TABLE


class Catalog(unittest.TestCase):
    def test_links_and_removal(self):
        stem = "x/artifacts/runs/test/pilot/20/"
        key = stem+"data/cases/report.html"
        case = stem+"data/cases/item"
        sample = stem+"sample_metrics"
        route = {key:None,case+".json":None,sample+".json":None}
        src = "const routes="+json.dumps(route)+";if(route===null){}"
        csv = "evidence/experiments/"+sample+".csv"
        doc = dict(md="x/results/test/pilot/20/REPORT.md",assets=[case+".jpg"],
                   viewer="x/viewer.html",pdf="pdf/test.pdf",title="Results",id="demo")
        views, paths, script, routes = build(src,[doc],{csv},lambda p: True)
        self.assertIn(csv,paths)
        self.assertEqual(views[key]["csv"],[csv])
        links, related = companion_links(script,routes,{csv},{case+".jpg"})
        self.assertEqual(len(related),2)
        self.assertIn("link.after(a)",links)
        self.assertIsNone(routes[case+".json"])
        empty, paths, script, routes = build(src,[],{},lambda p: False)
        self.assertFalse(empty or paths or companion_links(script,routes,{},set())[1])

    def test_does_not_cross_run(self):
        src = 'const routes={"x/results/pilot/300/detail.html":null};'
        docs = [dict(md="x/results/pilot/600/REPORT.md")]
        self.assertFalse(build(src,docs,{},lambda p: True)[0])
        self.assertTrue(TABLE.search("|A|B|\n|---|---|\n|1|2|"))
        self.assertFalse(TABLE.search("No data"))


if __name__ == "__main__":
    unittest.main()
