import html
import unittest
from orca_wave_studio.language_packs import load_language_packs
from orca_wave_studio.studio_ui import get_studio_html
from orca_wave_studio.send_dialog import dialog_html,review,PrinterConnection


class LayerCountWarningTests(unittest.TestCase):
    def test_layer_count_warning_is_explicit_in_every_existing_language(self):
        packs,_=load_language_packs(strict=True)
        for code,pack in packs.items():
            with self.subTest(code=code):
                self.assertTrue(pack['translations'].get('warning_layers'))
        self.assertIn('podem ficar incorretas',packs['pt']['translations']['warning_layers'])
        self.assertIn('may be inaccurate',packs['en']['translations']['warning_layers'])

    def test_banner_and_send_review_display_the_warning_without_changing_send_eligibility(self):
        packs,_=load_language_packs(strict=True)
        c=PrinterConnection('Fixture','Selected profile',{'host_type':'octoprint','print_host':'http://127.0.0.1:1','printhost_apikey':'fixture','printer_agent':''})
        identity={'file':'fixture.gcode.3mf','sha256':'a'*64,'plate_index':0}
        for dock in (False,True):
            self.assertTrue('id="warning-layers"' in get_studio_html({},dock=dock),'missing layer warning element')
        for code,pack in packs.items():
            with self.subTest(code=code):
                state=review(identity,c,{},verified=True);state['language']=code
                self.assertTrue(state['send_allowed'])
                document=html.unescape(dialog_html(state))
                self.assertIn(pack['translations']['warning_layers'],document)
                self.assertIn('id="send-warning-layers"',document)
