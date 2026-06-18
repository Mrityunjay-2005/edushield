from PyQt5.QtCore import Qt, QRegExp
from PyQt5.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor, QFont

class PythonHighlighter(QSyntaxHighlighter):
    def __init__(self, document):
        super().__init__(document)
        self.highlightingRules = []

        # Keyword Format
        keywordFormat = QTextCharFormat()
        keywordFormat.setForeground(QColor("#569cd6"))
        keywordFormat.setFontWeight(QFont.Bold)

        keywords = [
            "and", "as", "assert", "break", "class", "continue", "def",
            "del", "elif", "else", "except", "False", "finally", "for",
            "from", "global", "if", "import", "in", "is", "lambda", "None",
            "nonlocal", "not", "or", "pass", "raise", "return", "True",
            "try", "while", "with", "yield"
        ]

        for word in keywords:
            pattern = QRegExp("\\b" + word + "\\b")
            self.highlightingRules.append((pattern, keywordFormat))

        # Class/Function Definition highlight overrides
        functionFormat = QTextCharFormat()
        functionFormat.setForeground(QColor("#dcdcaa"))
        self.highlightingRules.append((QRegExp("\\bdef\\b\\s+([A-Za-z0-9_]+)"), functionFormat))
        
        classFormat = QTextCharFormat()
        classFormat.setForeground(QColor("#4ec9b0"))
        classFormat.setFontWeight(QFont.Bold)
        self.highlightingRules.append((QRegExp("\\bclass\\b\\s+([A-Za-z0-9_]+)"), classFormat))

        # String Format
        stringFormat = QTextCharFormat()
        stringFormat.setForeground(QColor("#ce9178"))
        self.highlightingRules.append((QRegExp("\".*\""), stringFormat))
        self.highlightingRules.append((QRegExp("'.*'"), stringFormat))

        # Comment Format
        commentFormat = QTextCharFormat()
        commentFormat.setForeground(QColor("#6a9955"))
        self.highlightingRules.append((QRegExp("#[^\n]*"), commentFormat))

    def highlightBlock(self, text):
        for pattern, format in self.highlightingRules:
            expression = QRegExp(pattern)
            index = expression.indexIn(text)
            while index >= 0:
                length = expression.matchedLength()
                self.setFormat(index, length, format)
                index = expression.indexIn(text, index + length)
