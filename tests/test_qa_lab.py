import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import qa_lab

class LabTests(unittest.TestCase):
    def test_demo_counts(self):
        result = qa_lab.analyze((qa_lab.ROOT/'samples/synthetic_logcat.txt').read_text())
        self.assertEqual(result['parsed_lines'], 7)
        self.assertEqual(result['levels']['E'], 2)
        self.assertEqual(len(result['diagnostic_candidates']), 3)
    def test_empty_and_unrecognized_lines(self):
        self.assertEqual(qa_lab.analyze('')['parsed_lines'], 0)
        self.assertEqual(qa_lab.analyze('not a log')['unparsed_lines'], 1)
    def test_html_escapes_untrusted_log_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            qa_lab.write_report('12-25 10:00:00.001 1 1 E App: <script>alert(1)</script>', Path(tmp), '<unsafe>')
            result = (Path(tmp)/'report.html').read_text()
            self.assertNotIn('<script>',result)
            self.assertIn('&lt;script&gt;',result)
            self.assertIn('&lt;unsafe&gt;',result)
    def test_missing_adb_gives_actionable_error(self):
        with patch('qa_lab.shutil.which', return_value=None):
            with self.assertRaisesRegex(ValueError,'ADB is missing'):
                qa_lab.collect('example',Path('unused'))
    def test_capture_uses_selected_device_and_propagates_metadata(self):
        import subprocess
        answers = [subprocess.CompletedProcess([],0,stdout=t,stderr='') for t in ['device\n','DemoPhone\n','15\n','12-25 10:00:00.001 1 1 I App: hello\n']]
        with tempfile.TemporaryDirectory() as tmp, patch('qa_lab.shutil.which', return_value='/fake/adb'), patch('qa_lab.subprocess.run', side_effect=answers) as run:
            result = qa_lab.collect('test-serial',Path(tmp))
            self.assertEqual(result['metadata']['model'],'DemoPhone')
            self.assertEqual(result['parsed_lines'],1)
            self.assertTrue((Path(tmp)/'logcat.txt').exists())
            for call in run.call_args_list:
                self.assertEqual(call.args[0][:3],['adb','-s','test-serial'])
    def test_adb_failure_is_not_reported_as_success(self):
        import subprocess
        with patch('qa_lab.shutil.which', return_value='/fake/adb'), patch('qa_lab.subprocess.run', return_value=subprocess.CompletedProcess([],1,stdout='',stderr='device unauthorized')):
            with self.assertRaisesRegex(ValueError,'unauthorized'):
                qa_lab.collect('test',Path('unused'))

if __name__ == '__main__':
    unittest.main()
