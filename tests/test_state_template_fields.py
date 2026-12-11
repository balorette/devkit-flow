"""Every field line in pack/state.md.template has a doc in its comment block."""
import re
import unittest
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "pack" / "state.md.template"


class StateTemplateFields(unittest.TestCase):
    def test_every_field_line_has_a_doc(self):
        text = TEMPLATE.read_text(encoding="utf-8")
        start, end = text.index("<!--"), text.index("-->")
        outside = text[:start] + text[end + 3:]
        comment = text[start:end]
        fields = set(re.findall(r"^\*\*(.+?):\*\*", outside, re.M))
        documented = set()
        for m in re.finditer(r"^  (\S.*?)\s{2,}", comment, re.M):
            documented.update(n.strip() for n in m.group(1).split(" / "))
        missing = sorted(fields - documented)
        self.assertFalse(missing, f"field lines with no doc in the comment block: {missing}")


if __name__ == "__main__":
    unittest.main()
