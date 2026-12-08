"""Demostración reproducible con pequeñas muestras de los datos del profesor."""
import json
from pathlib import Path
import unittest
from src.json_parser import parser

EXAMPLES = Path(__file__).resolve().parent / 'examples/json'


class TestJSONExamples(unittest.TestCase):
    def test_real_samples(self):
        for name in ['movies.json', 'properties.json', 'stays.json']:
            with self.subTest(file=name):
                text = (EXAMPLES / name).read_text(encoding='utf-8')
                self.assertEqual(parser.parse(text), json.loads(text))

    def test_invalid_samples(self):
        for name, error in [('invalid_duplicate.json', ValueError),
                            ('invalid_syntax.json', SyntaxError),
                            ('outside_subset.json', SyntaxError)]:
            with self.subTest(file=name), self.assertRaises(error):
                parser.parse((EXAMPLES / name).read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
