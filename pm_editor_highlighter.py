# -*- coding: utf-8 -*-

import re
import keyword
import builtins
import tkinter as tk


class EditorSyntaxHighlighter:
    """Python sözdizimi vurgulayıcısı (Syntax Highlighter)."""

    def __init__(self, text_area):
        self.text_area = text_area
        
        # Arama için renklendirme tag'leri
        self.text_area.tag_configure('find_highlight_line', background="#BAFFBB", foreground="#57d039")

        # Renk tanımlamaları
        self.syntax_colors = {
            'keyword': '#0000FF',      # Mavi
            'builtin': '#800080',      # Mor
            'string': '#008000',       # Yeşil
            'comment': '#808080',      # Gri
            'number': '#FF8000',       # Turuncu
            'operator': '#000000',     # Siyah
            'function': '#0080FF',     # Açık mavi
            'class': '#8000FF'         # Açık mor
        }
        
        # Tag'leri yapılandır
        for tag, color in self.syntax_colors.items():
            self.text_area.tag_configure(tag, foreground=color)
        
        # Keyword listeleri
        self.keywords = set(keyword.kwlist)
        self.builtins = set(dir(builtins))

    def highlight(self):
        """Syntax highlighting uygular."""
        # Mevcut tag'leri temizle
        for tag in self.syntax_colors.keys():
            self.text_area.tag_remove(tag, '1.0', tk.END)
        self.text_area.tag_remove('comment_bg', '1.0', tk.END)  

        content = self.text_area.get('1.0', tk.END)
        lines = content.split('\n')

        for line_num, line in enumerate(lines, 1):
            # Satır başı comment ise arkaplanı boya
            if line.lstrip().startswith('#'):
                self.text_area.tag_add('comment_bg', f"{line_num}.0", f"{line_num}.end")

            # String highlighting
            self._highlight_strings(line, line_num)
            
            # Comment highlighting
            comment_pos = line.find('#')
            if comment_pos != -1:
                start = f"{line_num}.{comment_pos}"
                end = f"{line_num}.{len(line)}"
                self.text_area.tag_add('comment', start, end)
            
            # Keyword ve builtin highlighting
            words = re.findall(r'\b\w+\b', line)
            for word in words:
                if word in self.keywords:
                    self._highlight_word(word, line, line_num, 'keyword')
                elif word in self.builtins:
                    self._highlight_word(word, line, line_num, 'builtin')
            
            # Number highlighting
            numbers = re.finditer(r'\b\d+\.?\d*\b', line)
            for match in numbers:
                start = f"{line_num}.{match.start()}"
                end = f"{line_num}.{match.end()}"
                self.text_area.tag_add('number', start, end)
        
        # Tag'ın arkaplan rengini ayarla - Yorum satırı arkaplan rengi 
        self.text_area.tag_configure('comment_bg', background="#DDDDDD")  # Açık gri

    def _highlight_strings(self, line, line_num):
        """String'leri vurgular."""
        # Triple quotes
        triple_single = re.finditer(r"'''.*?'''", line, re.DOTALL)
        triple_double = re.finditer(r'""".*?"""', line, re.DOTALL)
        
        for match in triple_single:
            start = f"{line_num}.{match.start()}"
            end = f"{line_num}.{match.end()}"
            self.text_area.tag_add('string', start, end)
        
        for match in triple_double:
            start = f"{line_num}.{match.start()}"
            end = f"{line_num}.{match.end()}"
            self.text_area.tag_add('string', start, end)
        
        # Single quotes
        single_quotes = re.finditer(r"'([^'\\]|\\.)*'", line)
        double_quotes = re.finditer(r'"([^"\\]|\\.)*"', line)
        
        for match in single_quotes:
            start = f"{line_num}.{match.start()}"
            end = f"{line_num}.{match.end()}"
            self.text_area.tag_add('string', start, end)
        
        for match in double_quotes:
            start = f"{line_num}.{match.start()}"
            end = f"{line_num}.{match.end()}"
            self.text_area.tag_add('string', start, end)

    def _highlight_word(self, word, line, line_num, tag):
        """Belirli bir kelimeyi vurgular."""
        start = 0
        while True:
            pos = line.find(word, start)
            if pos == -1:
                break
            
            # Kelime sınırlarını kontrol et
            if (pos == 0 or not line[pos-1].isalnum()) and \
               (pos + len(word) == len(line) or not line[pos + len(word)].isalnum()):
                start_pos = f"{line_num}.{pos}"
                end_pos = f"{line_num}.{pos + len(word)}"
                self.text_area.tag_add(tag, start_pos, end_pos)
            
            start = pos + 1

