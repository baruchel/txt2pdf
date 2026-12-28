import unittest
from io import BytesIO, StringIO

from txt2pdf import Margins, PDFCreator, parser


class StreamTests(unittest.TestCase):
    def creator(self, source):
        args = parser.parse_args(['-q', '-b', 'unused.txt'])
        args.filename = source
        args.output = BytesIO()
        return PDFCreator(args, Margins(2, 2, 2, 2)), args.output

    def test_binary_input_and_output_stay_open(self):
        source = BytesIO(b'first\nlast')
        creator, output = self.creator(source)
        creator.generate()
        self.assertFalse(source.closed)
        self.assertTrue(output.getvalue().startswith(b'%PDF-'))

    def test_text_input_marks_last_line_without_seeking(self):
        source = StringIO(u'skip\nfirst\nlast\n')
        source.readline()
        creator, _ = self.creator(source)
        self.assertEqual(list(creator._readDocument()),
                         [(False, u'first'), (True, u'last')])
        self.assertFalse(source.closed)

    def test_empty_input(self):
        creator, _ = self.creator(BytesIO())
        self.assertEqual(list(creator._readDocument()), [])
