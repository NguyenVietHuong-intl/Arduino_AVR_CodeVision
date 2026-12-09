"""C syntax highlighter for the generated AVR code."""

from __future__ import annotations

import re

from PySide6.QtGui import QColor, QFont, QSyntaxHighlighter, QTextCharFormat


class CSyntaxHighlighter(QSyntaxHighlighter):
    def __init__(self, document, dark: bool = True) -> None:
        super().__init__(document)
        self.dark = dark
        self._rules: list[tuple[re.Pattern[str], QTextCharFormat]] = []
        self._build_rules()

    def _fmt(self, color: str, bold: bool = False, italic: bool = False) -> QTextCharFormat:
        f = QTextCharFormat()
        f.setForeground(QColor(color))
        if bold:
            f.setFontWeight(QFont.Weight.Bold)
        if italic:
            f.setFontItalic(True)
        return f

    def _build_rules(self) -> None:
        self._rules.clear()
        if self.dark:
            c_kw, c_type, c_pre, c_str = "#c084fc", "#38bdf8", "#fb7185", "#4ade80"
            c_num, c_fn, c_macro, c_cmt = "#fbbf24", "#60a5fa", "#2dd4bf", "#64748b"
        else:
            c_kw, c_type, c_pre, c_str = "#7c3aed", "#0284c7", "#e11d48", "#15803d"
            c_num, c_fn, c_macro, c_cmt = "#b45309", "#2563eb", "#0f766e", "#64748b"

        keywords = (
            r"\b(?:void|int|char|short|long|float|double|unsigned|signed|const|static|"
            r"volatile|struct|typedef|enum|union|if|else|for|while|do|switch|case|"
            r"default|break|continue|return|sizeof|extern|inline|ISR|interrupt)\b"
        )
        self._rules.append((re.compile(keywords), self._fmt(c_kw, bold=True)))
        types = r"\b(?:uint8_t|uint16_t|uint32_t|int8_t|int16_t|int32_t|FILE|bool)\b"
        self._rules.append((re.compile(types), self._fmt(c_type, bold=True)))
        self._rules.append((re.compile(r"\b[A-Z][A-Z0-9_]+\b"), self._fmt(c_macro)))
        self._rules.append((re.compile(r"\b[A-Za-z_]\w*(?=\s*\()"), self._fmt(c_fn)))
        self._rules.append((re.compile(r"\b(?:0x[0-9A-Fa-f]+U?L?|\d+U?L?)\b"), self._fmt(c_num)))
        self._rules.append((re.compile(r"^\s*#\s*\w+.*$"), self._fmt(c_pre)))
        self._rules.append((re.compile(r'"[^"\n]*"'), self._fmt(c_str)))
        self._cmt_fmt = self._fmt(c_cmt, italic=True)
        self._rules.append((re.compile(r"//[^\n]*"), self._cmt_fmt))
        self._mc_start = re.compile(r"/\*")
        self._mc_end = re.compile(r"\*/")

    def highlightBlock(self, text: str) -> None:
        for pat, fmt in self._rules:
            for m in pat.finditer(text):
                self.setFormat(m.start(), m.end() - m.start(), fmt)
        self.setCurrentBlockState(0)
        start = 0
        if self.previousBlockState() != 1:
            m = self._mc_start.search(text)
            start = m.start() if m else -1
        while start >= 0:
            end_m = self._mc_end.search(text, start + 2)
            if end_m:
                self.setFormat(start, end_m.end() - start, self._cmt_fmt)
                nxt = self._mc_start.search(text, end_m.end())
                start = nxt.start() if nxt else -1
            else:
                self.setCurrentBlockState(1)
                self.setFormat(start, len(text) - start, self._cmt_fmt)
                break
