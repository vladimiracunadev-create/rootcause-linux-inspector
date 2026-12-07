import os,unittest,tempfile,json,platform
POSIX=unittest.skipUnless(os.name=='posix','la persistencia usa primitivas POSIX (O_NOFOLLOW, getuid)')
from pathlib import Path
from rootcause.core import cpu_times,cpu_percent,memory,evaluate,validate_thresholds,capture
from rootcause.store import Store,export
class Core(unittest.TestCase):
    def test_cpu(self):self.assertEqual(cpu_percent(cpu_times('cpu 10 0 10 80 0 0 0 0 5 0'),cpu_times('cpu 30 0 20 150 0 0 0 0 8 0')),30)
    def test_invalid_cpu(self):
        with self.assertRaises(ValueError):cpu_percent((2,1),(2,1))
    def test_memory(self):self.assertEqual(memory('MemTotal: 1000 kB\nMemAvailable: 200 kB')['used_percent'],80)
    def test_missing_memory(self):
        with self.assertRaises(KeyError):memory('MemTotal: 1000 kB')
    def test_thresholds(self):
        with self.assertRaises(ValueError):validate_thresholds(90,80)
    def test_rules(self):
        f,v=evaluate({'cpu_percent':95,'disk_used_percent':80},{'warning':80,'critical':95});self.assertEqual(v,'critical');self.assertEqual(len(f),2)
    def test_unknown(self):self.assertEqual(evaluate({}, {'warning':80,'critical':95})[1],'unknown')
    @unittest.skipUnless(platform.system()=='Linux','Linux only')
    def test_live(self):
        s=capture();self.assertEqual(s['assessment'],'partial');self.assertIn('memory',s['coverage']);self.assertEqual(s['product'],'rootcause-linux-inspector')
    @POSIX
    def test_store(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d)
            for i in range(105):s.add({'i':i})
            self.assertEqual(len(s.history()),100);self.assertEqual(s.history()[0]['i'],104);s.save(70,90);self.assertEqual(s.settings()['warning'],70);s.clear();self.assertEqual(s.history(),[]);s.close()
    @POSIX
    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.json';export(p,{'x':1});self.assertEqual(json.loads(p.read_text()),{'x':1})
            with self.assertRaises(FileExistsError):export(p,{})
