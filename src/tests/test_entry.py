import pytest
from entry import read_multiline_input


class FakeInput:
    """Simulates input() with a list of lines."""
    def __init__(self, lines):
        self.lines = lines
        self.index = 0

    def __call__(self):
        if self.index >= len(self.lines):
            raise EOFError("No more input")
        line = self.lines[self.index]
        self.index += 1
        return line


class TestReadMultilineInput:
    def test_single_line_then_blank(self):
        """Single line followed by blank Enter."""
        fake = FakeInput(["hello", ""])
        result = read_multiline_input(input_func=fake)
        assert result == "hello"

    def test_multiple_lines_then_blank(self):
        """Multiple lines followed by blank Enter."""
        fake = FakeInput(["line1", "line2", "line3", ""])
        result = read_multiline_input(input_func=fake)
        assert result == "line1\nline2\nline3"

    def test_immediate_blank_returns_empty_string(self):
        """Immediate blank Enter returns empty string."""
        fake = FakeInput([""])
        result = read_multiline_input(input_func=fake)
        assert result == ""

    def test_two_lines_then_blank(self):
        """Two lines then blank."""
        fake = FakeInput(["first", "second", ""])
        result = read_multiline_input(input_func=fake)
        assert result == "first\nsecond"

    def test_blank_in_middle_stops_early(self):
        """A blank line in the middle stops collection early."""
        fake = FakeInput(["line1", "", "line3"])
        result = read_multiline_input(input_func=fake)
        assert result == "line1"
        # "line3" is never read

    def test_all_empty_lines(self):
        """Multiple blank lines — first blank stops immediately."""
        fake = FakeInput(["", "", ""])
        result = read_multiline_input(input_func=fake)
        assert result == ""

    def test_line_with_spaces_only_is_not_blank(self):
        """A line with only spaces is NOT blank input, it's kept."""
        fake = FakeInput(["   ", ""])
        result = read_multiline_input(input_func=fake)
        assert result == "   "

    def test_unicode_multiline(self):
        """Unicode characters across multiple lines."""
        fake = FakeInput(["你好", "世界", "🌍", ""])
        result = read_multiline_input(input_func=fake)
        assert result == "你好\n世界\n🌍"
