import unittest
from pymax.types.domain.attachments.video import VideoRequest
from pymax.dispatch.mapping import EventResolver
from pymax.protocol import Command, Opcode
from pymax.formatting.markdown import Formatter
from types import SimpleNamespace
from unittest.mock import patch

class CompatibilityTests(unittest.TestCase):
    def test_bold_markers_become_native_max_formatting(self):
        text, entities = Formatter.format_markdown('**Заголовок**\nТекст')
        self.assertEqual(text, 'Заголовок\nТекст')
        self.assertEqual([entity.type for entity in entities], ['STRONG'])

    def test_code_fence_preserves_stars_as_literal_text(self):
        text, entities = Formatter.format_markdown('```\n**Заголовок**```')
        self.assertEqual(text, '**Заголовок**')
        self.assertEqual([entity.type for entity in entities], ['CODE'])

    def test_personal_client_underline_syntax_differs_from_bot_api(self):
        text, entities = Formatter.format_markdown('__текст__')
        self.assertEqual(text, 'текст')
        self.assertEqual([entity.type for entity in entities], ['UNDERLINE'])
        text, entities = Formatter.format_markdown('++текст++')
        self.assertEqual(text, '++текст++')
        self.assertEqual(entities, [])

    def test_dynamic_video_cdn_path(self):
        result=VideoRequest.model_validate({'CACHE': True,'/video/a.mpd':['cdn.example.org']})
        self.assertEqual(result.url,'https://cdn.example.org/video/a.mpd')
    def test_standard_video_selects_best_mp4(self):
        result=VideoRequest.model_validate({'CACHE':True,'MP4_360':'https://cdn.example.org/360.mp4','MP4_720':'https://cdn.example.org/720.mp4'})
        self.assertEqual(result.url,'https://cdn.example.org/720.mp4')
    def test_event_command_maps_messages(self):
        frame=SimpleNamespace(cmd=Command.EVENT,opcode=Opcode.NOTIF_MESSAGE,payload={})
        with patch.dict('pymax.dispatch.mapping.EVENT_MAP',{Opcode.NOTIF_MESSAGE:lambda _: 'handled'}):
            self.assertEqual(EventResolver().resolve(frame),'handled')
if __name__=='__main__':unittest.main()
