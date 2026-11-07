# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox, font
import re


class FindDialog:
    """Metin arama penceresi."""
    
    def __init__(self, editor):
        self.editor = editor
             
        self.window = tk.Toplevel(editor.window)
        self.window.title("Bul")
        self.window.geometry("600x400")
        self.window.transient(editor.window)
        self.window.grab_set()
        
        self._setup_ui()
        
        # ESC ile kapat
        self.window.bind('<Escape>', lambda e: self.window.destroy())
        self.window.bind('<Return>', lambda e: self._find_next())

        # Pencere kapatma olayını yakala
        self.window.protocol("WM_DELETE_WINDOW", self._on_close)

    def _on_close(self):
        """Pencere kapatıldığında renklendirmeyi kaldır."""
        for line in self.editor.found_lines:
            self.editor.text_area.tag_remove("find_highlight_line", f"{line}.0", f"{line}.end")
        self.editor.text_area.tag_remove("find_highlight_line", "1.0", tk.END)        
        self.window.destroy()        
    
    def _setup_ui(self):
        """Arayüzü oluştur."""
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Arama metni
        ttk.Label(main_frame, text="Aranacak Kelime:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(main_frame, textvariable=self.search_var, width=30)
        self.search_entry.grid(row=0, column=1, columnspan=2, padx=5, pady=5, sticky=tk.EW)
        self.search_entry.focus()
        
        # Seçenekler
        self.case_var = tk.BooleanVar()
        ttk.Checkbutton(main_frame, text="Büyük/küçük harf duyarlı", 
                       variable=self.case_var).grid(row=1, column=0, columnspan=3, sticky=tk.W, pady=2)
        
        self.find_all_var = tk.BooleanVar()
        ttk.Checkbutton(main_frame, text="Hepsini Bul",
                        variable=self.find_all_var, command=self._find_all_highlight).grid(row=1, column=2, sticky=tk.W, pady=2)

        # Butonlar
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=3, pady=10, sticky=tk.EW)
        
        ttk.Button(button_frame, text="Sonrakini Bul", command=self._find_next).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Kapat", command=self.window.destroy).pack(side=tk.RIGHT, padx=5)
        
        main_frame.columnconfigure(1, weight=1)

        # Bulunan satırları listelemek için Listbox
        self.result_listbox = tk.Listbox(self.window)
        self.result_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Çift tıklama olayını bağla
        self.result_listbox.bind("<Double-1>", self._on_result_double_click)

    def _find_next(self):
        """Sonraki eşleşmeyi bul."""
        search_term = self.search_var.get()
        if search_term:
            # Hepsini Bul işaretli ise, tüm satırları renklendir
            if self.find_all_var.get():
                self._find_all_highlight()
                return
            found_start = self.editor.find_text(search_term, self.case_var.get())
            if found_start:
                line_num = int(found_start.split('.')[0])
                if line_num not in self.editor.found_lines:
                    line_content = self.editor.text_area.get(f"{line_num}.0", f"{line_num}.end")

                    # Listeye ekle
                    self.result_listbox.insert(tk.END, f"Satır {line_num}: {line_content}")
                    self.editor.found_lines.append(line_num)
                    print(f"   FIND_NEXT Append: {line_num} - {line_content.strip()}")
            else:
                messagebox.showinfo("Sonuç", "Aranan metin bulunamadı.", parent=self.window)

    def _find_all_highlight(self):
        """Tüm eşleşen satırları renklendir."""
        # Önce eski renklendirmeleri kaldır
        self.editor.text_area.tag_remove("find_highlight_line", "1.0", tk.END)
        self.result_listbox.delete(0, tk.END)
        self.editor.found_lines.clear()

        search_term = self.search_var.get()
        if not search_term:
            return

        content = self.editor.text_area.get('1.0', tk.END)
        lines = content.split('\n')
        case_sensitive = self.case_var.get()

        for i, line in enumerate(lines, 1):
            haystack = line if case_sensitive else line.lower()
            needle = search_term if case_sensitive else search_term.lower()
            if needle in haystack:
                self.editor.text_area.tag_add("find_highlight_line", f"{i}.0", f"{i}.end")
                self.result_listbox.insert(tk.END, f"Satır {i}: {line}")
                self.editor.found_lines.append(i)

        if not self.editor.found_lines:
            messagebox.showinfo("Sonuç", "Aranan metin bulunamadı.", parent=self.window)

    def _on_result_double_click(self, event):
        """Liste öğesine çift tıklanınca ilgili satıra git."""
        selection = self.result_listbox.curselection()
        if selection:
            index = selection[0]
            line_num = self.editor.found_lines[index]
            self.editor.text_area.mark_set(tk.INSERT, f"{line_num}.0")
            self.editor.text_area.see(f"{line_num}.0")


class FindReplaceDialog:
    """Bul ve değiştir penceresi."""
    
    def __init__(self, editor):
        self.editor = editor
        
        self.window = tk.Toplevel(editor.window)
        self.window.title("Bul ve Değiştir")
        self.window.geometry("450x200")
        self.window.transient(editor.window)
        self.window.grab_set()
        
        self._setup_ui()
        
        # ESC ile kapat
        self.window.bind('<Escape>', lambda e: self.window.destroy())
    
    def _setup_ui(self):
        """Arayüzü oluştur."""
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Arama metni
        ttk.Label(main_frame, text="Aranan:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(main_frame, textvariable=self.search_var, width=30)
        self.search_entry.grid(row=0, column=1, padx=5, pady=5, sticky=tk.EW)
        self.search_entry.focus()
        
        # Değiştirme metni
        ttk.Label(main_frame, text="Değiştirilecek:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.replace_var = tk.StringVar()
        self.replace_entry = ttk.Entry(main_frame, textvariable=self.replace_var, width=30)
        self.replace_entry.grid(row=1, column=1, padx=5, pady=5, sticky=tk.EW)
        
        # Seçenekler
        self.case_var = tk.BooleanVar()
        ttk.Checkbutton(main_frame, text="Büyük/küçük harf duyarlı", 
                       variable=self.case_var).grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=2)
        
        # Butonlar
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10, sticky=tk.EW)
        
        ttk.Button(button_frame, text="Bul", command=self._find_next).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Değiştir", command=self._replace).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Tümünü Değiştir", command=self._replace_all).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Kapat", command=self.window.destroy).pack(side=tk.RIGHT, padx=2)
        
        main_frame.columnconfigure(1, weight=1)
    
    def _find_next(self):
        """Sonraki eşleşmeyi bul."""
        search_term = self.search_var.get()
        if search_term:
            result = self.editor.find_text(search_term, self.case_var.get())
            if result is None:
                messagebox.showinfo("Sonuç", "Aranan metin bulunamadı.", parent=self.window)
    
    def _replace(self):
        """Seçili metni değiştir."""
        if self.editor.text_area.tag_ranges(tk.SEL):
            replace_text = self.replace_var.get()
            self.editor.text_area.delete(tk.SEL_FIRST, tk.SEL_LAST)
            self.editor.text_area.insert(tk.INSERT, replace_text)
            self.editor.is_modified = True
            self.editor._update_title()
            self.editor._syntax_highlight()
    
    def _replace_all(self):
        """Tüm eşleşmeleri değiştir."""
        search_term = self.search_var.get()
        replace_text = self.replace_var.get()
        
        if not search_term:
            return
        
        content = self.editor.text_area.get('1.0', tk.END)
        if not self.case_var.get():
            new_content = re.sub(re.escape(search_term), replace_text, content, flags=re.IGNORECASE)
        else:
            new_content = content.replace(search_term, replace_text)
        
        if new_content != content:
            self.editor.text_area.delete('1.0', tk.END)
            self.editor.text_area.insert('1.0', new_content)
            self.editor.is_modified = True
            self.editor._update_title()
            self.editor._update_line_numbers()
            self.editor._syntax_highlight()
            
            count = content.count(search_term) if self.case_var.get() else len(re.findall(re.escape(search_term), content, re.IGNORECASE))
            messagebox.showinfo("Sonuç", f"{count} eşleşme değiştirildi.", parent=self.window)
        else:
            messagebox.showinfo("Sonuç", "Değiştirilecek metin bulunamadı.", parent=self.window)


class FontDialog:
    """Yazı tipi seçim penceresi."""
    
    def __init__(self, editor):
        self.editor = editor
        
        self.window = tk.Toplevel(editor.window)
        self.window.title("Yazı Tipi")
        self.window.geometry("400x300")
        self.window.transient(editor.window)
        self.window.grab_set()
        
        self._setup_ui()
        
        # ESC ile kapat
        self.window.bind('<Escape>', lambda e: self.window.destroy())
    
    def _setup_ui(self):
        """Arayüzü oluştur."""
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Font ailesi
        ttk.Label(main_frame, text="Font:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.font_var = tk.StringVar()
        font_combo = ttk.Combobox(main_frame, textvariable=self.font_var, width=25)
        font_combo.grid(row=0, column=1, padx=5, pady=5, sticky=tk.EW)
        
        # Sistem fontlarını al
        font_families = list(font.families())
        font_families.sort()
        font_combo['values'] = font_families
        
        # Mevcut fontu seç
        current_font = self.editor.text_area.cget('font')
        if isinstance(current_font, tuple):
            self.font_var.set(current_font[0])
        else:
            self.font_var.set('Consolas')
        
        # Font boyutu
        ttk.Label(main_frame, text="Boyut:").grid(row=1, column=0, sticky=tk.W, pady=5)
        
        self.size_var = tk.StringVar()
        size_combo = ttk.Combobox(main_frame, textvariable=self.size_var, width=10)
        size_combo.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        
        sizes = [8, 9, 10, 11, 12, 14, 16, 18, 20, 22, 24, 26, 28, 36, 48, 72]
        size_combo['values'] = sizes
        
        # Mevcut boyutu seç
        if isinstance(current_font, tuple) and len(current_font) > 1:
            self.size_var.set(str(current_font[1]))
        else:
            self.size_var.set('10')
        
        # Önizleme
        preview_frame = ttk.LabelFrame(main_frame, text="Önizleme", padding=10)
        preview_frame.grid(row=2, column=0, columnspan=2, pady=10, sticky=tk.EW+tk.N)
        
        self.preview_label = ttk.Label(preview_frame, text="Python kod editörü örnek metin 123")
        self.preview_label.pack()
        
        # Butonlar
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10, sticky=tk.EW)
        
        ttk.Button(button_frame, text="Önizleme", command=self._preview_font).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Tamam", command=self._apply_font).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="İptal", command=self.window.destroy).pack(side=tk.RIGHT, padx=5)
        
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # İlk önizleme
        self._preview_font()
    
    def _preview_font(self):
        """Font önizlemesi göster."""
        try:
            font_name = self.font_var.get()
            font_size = int(self.size_var.get())
            
            preview_font = (font_name, font_size)
            self.preview_label.config(font=preview_font)
        except:
            pass
    
    def _apply_font(self):
        """Seçilen fontu uygula."""
        try:
            font_name = self.font_var.get()
            font_size = int(self.size_var.get())
            
            new_font = (font_name, font_size)
            self.editor.text_area.config(font=new_font)
            self.editor.line_numbers.config(font=new_font)
            
            self.window.destroy()
        except Exception as e:
            messagebox.showerror("Hata", f"Font ayarlanırken hata oluştu:\n{e}", parent=self.window)

