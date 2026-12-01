import json
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import Mock,patch
from orca_wave_studio.calculation_progress import CalculationProgress,ProgressMessage,stage_progress
from orca_wave_studio.controller import StudioController
from orca_wave_studio.fixtures import cylinder_snapshot
from orca_wave_studio.geometry import analyze_snapshot


class CalculationProgressTests(unittest.TestCase):
    def test_progress_uses_work_stages_not_the_clock_and_never_finishes_early(self):
        now=[100.]
        with tempfile.TemporaryDirectory() as folder:
            p=CalculationProgress(folder,'continuous_layers',225154,clock=lambda:now[0])
            self.assertEqual(p.state()['percent'],0)
            self.assertEqual(p.state()['estimated_total_seconds'],720)
            p.update(ProgressMessage('Restaurando','paths_geometry',.5))
            self.assertEqual(p.state()['percent'],81)
            now[0]+=900
            self.assertEqual(p.state()['percent'],81)
            self.assertIsNone(p.state()['estimated_remaining_seconds'])
            self.assertTrue(p.state()['estimate_exceeded'])
            p.update(ProgressMessage('Outra distribuição','planning'))
            self.assertEqual(p.state()['percent'],81)
            p.update(ProgressMessage('Pacote','package',1.))
            self.assertEqual(p.state()['percent'],99)
            p.finish();done=p.state();now[0]+=60
            self.assertEqual(p.state()['elapsed_seconds'],done['elapsed_seconds'])
            self.assertEqual(done['percent'],100);self.assertFalse(done['active'])
            history=json.loads((Path(folder)/'calculation_times.json').read_bytes())
            self.assertEqual(set(history[0]),{'backend','triangles','seconds'})
            learned=CalculationProgress(folder,'continuous_layers',225154,clock=lambda:now[0])
            self.assertEqual(learned.state()['estimate_source'],'local_history')
            self.assertEqual(learned.state()['estimated_total_seconds'],900)

    def test_bad_history_and_unrelated_models_do_not_produce_invalid_estimates(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'calculation_times.json'
            for raw in ('{broken','{}','[null,{"backend":"continuous_layers","triangles":true,"seconds":2}]'):
                path.write_text(raw)
                self.assertEqual(CalculationProgress(folder,'continuous_layers',50).estimate_source,'initial_approximation')
            path.write_text(json.dumps([{'backend':'continuous_layers','triangles':100000,'seconds':10}]))
            self.assertEqual(CalculationProgress(folder,'native_local',100000).estimate_source,'initial_approximation')
            self.assertEqual(CalculationProgress(folder,'continuous_layers',10).estimate_source,'initial_approximation')

    def test_callback_remains_string_compatible_and_checks_fractions(self):
        messages=[];stage_progress(messages.append,'slice','Fatiando…',.5)
        self.assertEqual(messages,['Fatiando…']);self.assertIsInstance(messages[0],str)
        for fraction in (float('nan'),-1,1.1,True):
            with self.assertRaises(ValueError):ProgressMessage('invalid','slice',fraction)


class CalculationCancellationTests(unittest.TestCase):
    def host(self,storage):
        snapshot=cylinder_snapshot();host=Mock()
        host.snapshot.return_value=snapshot;host.allowed_source_roots.return_value=(storage,)
        host.capture_ready.return_value=True
        host.export_project.side_effect=lambda path:(path.parent.mkdir(parents=True,exist_ok=True),path.write_bytes(b'original'))
        c=StudioController(storage,host);c.snapshot=snapshot;c._objects=analyze_snapshot(snapshot)
        return c,host

    def wait(self,c):
        deadline=time.monotonic()+2
        while c._job and time.monotonic()<deadline:time.sleep(.005)
        self.assertIsNone(c._job)

    def test_cancel_waits_for_worker_ack_and_ignores_an_old_job_token(self):
        started=threading.Event();release=threading.Event()
        with tempfile.TemporaryDirectory() as folder:
            c,host=self.host(Path(folder))
            def build(*args,**kwargs):
                kwargs['progress'](ProgressMessage('Distribuindo','planning'));started.set();release.wait(2)
                self.assertTrue(kwargs['cancelled']());raise RuntimeError('cancelled worker')
            with patch('orca_wave_studio.surface_workflow.build_surface',side_effect=build):
                c.build_surface(['100'],{'backend':'continuous_layers'},open_after_study=True)
                self.assertTrue(started.wait(2));job=c.state()['calculation']['job_id']
                c.handle({'action':'cancel_build','job_id':'old-job'})
                self.assertFalse(c.state()['calculation']['cancel_requested'])
                c.handle({'action':'cancel_build','job_id':job})
                cancelling=c.state()['calculation'];self.assertTrue(cancelling['active']);self.assertTrue(cancelling['cancel_requested'])
                self.assertIsNone(c.state()['result']);release.set();self.wait(c)
            self.assertIsNone(c.state()['calculation']);self.assertIsNone(c.state()['result'])
            self.assertFalse((Path(folder)/'calculation_times.json').exists())
            self.assertFalse(c._pending_open);host.open_preview.assert_not_called()

    def test_only_success_can_publish_100_percent_and_learn_a_duration(self):
        with tempfile.TemporaryDirectory() as folder:
            c,host=self.host(Path(folder))
            with patch('orca_wave_studio.surface_workflow.build_surface',return_value={'sha256':'fixture'}):
                c.build_surface(['100'],{'backend':'native_local'},open_after_study=False);self.wait(c)
            self.assertEqual(c.state()['calculation']['percent'],100)
            self.assertEqual(c.state()['status'],'ready')
            self.assertTrue((Path(folder)/'calculation_times.json').exists())
            c.invalidate('new request')
            with patch('orca_wave_studio.surface_workflow.build_surface',side_effect=RuntimeError('fixture error')):
                c.build_surface(['100'],{'backend':'native_local'},open_after_study=False);self.wait(c)
            self.assertEqual(c.state()['status'],'error');self.assertIsNone(c.state()['calculation'])
            self.assertIsNone(c.state()['result']);host.open_preview.assert_not_called()
