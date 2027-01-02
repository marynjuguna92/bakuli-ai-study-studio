import json
import unittest
from unittest.mock import patch

import httpx

from bakuli.agent import explain, model_explain
from bakuli.tools import retrieve_passages


class ExplanationTests(unittest.IsolatedAsyncioTestCase):
    source = {"id": "S1", "text": (
        "Insulation is a layer of material. Insulation works by trapping air. "
        "This slows heat transfer. Insulation helps because it reduces energy loss."
    )}

    def state(self, question):
        return dict(question=question, sources=retrieve_passages(question, [self.source]), trace=[])

    def test_question_focus(self):
        for intent, start in [('What is', 'Insulation is'), ('How does', 'Insulation works'),
                              ('Why use', 'Insulation helps')]:
            section = explain(self.state(intent + ' insulation?'))['sections'][0]
            self.assertTrue(section['quote'].startswith(start))
            self.assertIn(section['quote'], self.source['text'])
            if intent == 'How does':
                self.assertIn('This slows heat transfer.', section['quote'])

    @patch.dict('os.environ', OPENAI_API_KEY='mock')
    async def test_quote_validation(self):
        state = self.state('How does insulation work?')
        section = dict(title='Trapped air', text='Insulation works by trapping the air.',
                       source_id='S1', quote='Insulation works by trapping air.')
        with patch('httpx.AsyncClient.post') as post:
            for quote in ['Insulation works by trapping air.', 'Insulation works by capturing air.']:
                section['quote'] = quote
                content = json.dumps({'sections': [section]})
                post.return_value = httpx.Response(200, request=httpx.Request('POST', 'https://example.org'),
                    json={'choices': [{'message': {'content': content}}]})
                answer = await model_explain(state)
                self.assertIn(answer['sections'][0]['quote'], self.source['text'])
                if 'capturing' in quote:
                    self.assertEqual(answer, explain(state))
                else:
                    self.assertEqual(answer['sections'], [section])

            # A genuine first sentence cannot support an uncited second claim.
            section.update(text='Air gets trapped in the layer. Heat moves more slowly.',
                           quote='Insulation works by trapping air.')
            content = json.dumps({'sections': [section]})
            post.return_value = httpx.Response(200, request=httpx.Request('POST', 'https://example.org'),
                json={'choices': [{'message': {'content': content}}]})
            self.assertEqual(await model_explain(state), explain(state))
