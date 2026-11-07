# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os

# Alt modüllerden importlar
from pm_editor_dialogs import FindDialog, FindReplaceDialog, FontDialog
from pm_editor_highlighter import EditorSyntaxHighlighter
from pm_editor_autocomplete import EditorAutocomplete


class PythonEditor:
    """Python kod editörü penceresi."""
    
    def __init__(self, app_instance, file_path=None, read_only=False):
        self.app = app_instance
        self.file_path = file_path
        self.current_file_path = file_path
        self.is_modified = False
        self._original_content = ""  # Orijinal içerik (undo karşılaştırması için)
        self.read_only = read_only
        self.found_lines = []  # Bulunan satırların konumlarını takip etmek için liste        

        # Editör penceresi oluştur
        self.window = tk.Toplevel(self.app)
        self.window.title("Python Editörü")
        
        # Pencere geometrisi
        self.app.load_or_center_window("python_editor", self.window, 1000, 700)
        
        self.window.transient(self.app)
        self.window.focus_set()
        
        # Kapatma işleyicisi
        def on_closing():
            if self._check_unsaved_changes():
                geom = self.window.winfo_geometry()
                self.app.db.save_window_geometry("python_editor", geom)
                self.window.destroy()
        
        self.window.protocol("WM_DELETE_WINDOW", on_closing)
        self.window.bind("<Escape>", lambda e: on_closing())
        
        # Temel UI kurulumu
        self._setup_ui()
        
        # Syntax highlighter ve autocomplete yöneticileri
        self.highlighter = EditorSyntaxHighlighter(self.text_area)
        self.autocomplete = EditorAutocomplete(self)
        self.autocomplete.setup()
        
        # Dosya varsa yükle
        if file_path and os.path.exists(file_path):
            self._load_file(file_path)
        
        # Klavye kısayolları
        self._bind_shortcuts()

    # --- Autocomplete Uyumluluk Delegasyonları ---
    @property
    def autocomplete_window(self):
        return self.autocomplete.autocomplete_window

    @property
    def suggestions(self):
        return self.autocomplete.suggestions

    def setup_autocomplete(self):
        self.autocomplete.setup()

    def show_autocomplete(self):
        self.autocomplete.show_autocomplete()

    def hide_autocomplete(self, event=None):
        self.autocomplete.hide_autocomplete(event)

    def on_key_release(self, event):
        self.autocomplete.on_key_release(event)

    # --- Syntax Highlighting Delegasyonu ---
    def _setup_syntax_highlighting(self):
        pass

    def _syntax_highlight(self):
        self.highlighter.highlight()
    
    def _setup_ui(self):
        """Kullanıcı arayüzünü oluşturur."""
        main_frame = ttk.Frame(self.window)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        self._create_menu()
        self._create_toolbar(main_frame)
        self._create_editor_area(main_frame)
        self._create_status_bar(main_frame)
    
    def _create_menu(self):
        """Menü çubuğunu oluşturur."""
        menubar = tk.Menu(self.window)
        self.window.config(menu=menubar)
        
        # Dosya menüsü
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Dosya", menu=file_menu)
        file_menu.add_command(label="Yeni", command=self._new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Aç...", command=self._open_file, accelerator="Ctrl+O")
        if not self.read_only:
            file_menu.add_command(label="Kaydet", command=self._save_file, accelerator="Ctrl+S")
            file_menu.add_command(label="Farklı Kaydet...", command=self._save_as_file, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="Çık", command=self.window.destroy)
        
        # Düzen menüsü
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Düzen", menu=edit_menu)
        edit_menu.add_command(label="Geri Al", command=self._undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Yinele", command=self._redo, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Kes", command=self._cut, accelerator="Ctrl+X")
        edit_menu.add_command(label="Kopyala", command=self._copy, accelerator="Ctrl+C")
        edit_menu.add_command(label="Yapıştır", command=self._paste, accelerator="Ctrl+V")
        edit_menu.add_command(label="Tümünü Seç", command=self._select_all, accelerator="Ctrl+A")
        edit_menu.add_separator()
        edit_menu.add_command(label="Bul...", command=self._find, accelerator="Ctrl+F")
        edit_menu.add_command(label="Bul ve Değiştir...", command=self._find_replace, accelerator="Ctrl+H")
        edit_menu.add_separator()
        edit_menu.add_command(label="Bulunan satıra konumlan", command=self._goto_next_highlighted_line, accelerator="F3")
        edit_menu.add_command(label="Bulunan satır renklerini kaldır", command=self._clear_all_highlighted_lines, accelerator="F4")

        # Çalıştır menüsü
        run_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Çalıştır", menu=run_menu)
        run_menu.add_command(label="Çalıştır", command=self._run_python, accelerator="F5")
        
        # Görünüm menüsü
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Görünüm", menu=view_menu)
        view_menu.add_command(label="Satır Numaralarını Göster/Gizle", command=self._toggle_line_numbers)
        view_menu.add_command(label="Yazı Tipi...", command=self._change_font)
    
    def _create_toolbar(self, parent):
        """Araç çubuğunu oluşturur."""
        toolbar = ttk.Frame(parent)
        toolbar.pack(fill=tk.X, padx=5, pady=2)
        
        ttk.Button(toolbar, text="📄 Yeni", command=self._new_file).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="📂 Aç", command=self._open_file).pack(side=tk.LEFT, padx=2)
        if not self.read_only:
            ttk.Button(toolbar, text="💾 Kaydet", command=self._save_file).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=5, fill=tk.Y)
        ttk.Button(toolbar, text="⏪ Geri", command=self._undo).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="⏩ İleri", command=self._redo).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=5, fill=tk.Y)
        ttk.Button(toolbar, text="🔍 Bul", command=self._find).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=5, fill=tk.Y)
        ttk.Button(toolbar, text="▶️ Çalıştır", command=self._run_python).pack(side=tk.LEFT, padx=2)
    
    def _create_editor_area(self, parent):
        """Editör alanını oluşturur."""
        editor_frame = ttk.Frame(parent)
        editor_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=2)
        
        text_frame = tk.Frame(editor_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        self.line_numbers = tk.Text(text_frame, width=4, padx=3, takefocus=0,
                                   border=0, state='disabled', wrap='none',
                                   font=('Consolas', 10))
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)
        
        self.text_area = tk.Text(text_frame, wrap=tk.NONE, undo=True, maxundo=50,
                                autoseparators=True,
                                font=('Consolas', 10), insertbackground='black',
                                selectbackground='lightblue')

        v_scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self._sync_scroll)
        self.text_area.configure(yscrollcommand=v_scrollbar.set)
        
        h_scrollbar = ttk.Scrollbar(editor_frame, orient=tk.HORIZONTAL, command=self.text_area.xview)
        self.text_area.configure(xscrollcommand=h_scrollbar.set)

        if self.read_only:
            self.text_area.config(state='disabled')

        self.text_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.text_area.bind('<Key>', self._on_key_press)
        self.text_area.bind('<Button-1>', self._on_click)
        self.text_area.bind('<KeyRelease>', self._on_key_release)
        self.text_area.bind('<MouseWheel>', self._on_mousewheel)
        
        self.text_area.bind('<Up>', self._on_navigate)
        self.text_area.bind('<Down>', self._on_navigate)
        self.text_area.bind('<Left>', self._on_navigate)
        self.text_area.bind('<Right>', self._on_navigate)
        self.text_area.bind('<Prior>', self._on_navigate)
        self.text_area.bind('<Next>', self._on_navigate)
        self.text_area.bind('<Home>', self._on_navigate)
        self.text_area.bind('<End>', self._on_navigate)
        self.text_area.bind('<Control-Home>', self._on_navigate)
        self.text_area.bind('<Control-End>', self._on_navigate)
                
        self._update_line_numbers()

    def _on_navigate(self, event):
        """Klavye navigasyon tuşlarıyla hareket edildiğinde görünümü günceller."""
        self.window.after(10, self._sync_line_numbers)
        return None
        
    def _sync_line_numbers(self):
        """Satır numaraları görünümünü metin alanıyla senkronize eder."""
        first_visible = self.text_area.yview()[0]
        self.line_numbers.config(state='normal')
        self.line_numbers.yview_moveto(first_visible)        
        self.line_numbers.config(state='disabled')

    def _create_status_bar(self, parent):
        """Durum çubuğunu oluşturur."""
        status_frame = ttk.Frame(parent)
        status_frame.pack(fill=tk.X, padx=5, pady=2)
        
        self.status_label = ttk.Label(status_frame, text="Hazır")
        self.status_label.pack(side=tk.LEFT)
        
        self.position_label = ttk.Label(status_frame, text="Satır: 1, Sütun: 1")
        self.position_label.pack(side=tk.RIGHT)
    
    def _sync_scroll(self, *args):
        """Satır numaraları ve ana metin alanının scrolling'ini senkronize eder."""
        self.text_area.yview(*args)
        self.line_numbers.yview(*args)
    
    def _on_mousewheel(self, event):
        """Mouse wheel ile scrolling."""
        self.line_numbers.yview_scroll(int(-1*(event.delta/120)), "units")
        self.text_area.yview_scroll(int(-1*(event.delta/120)), "units")
        return "break"
    
    def _on_key_press(self, event):
        """Tuş basma olayını işler."""
        non_modifying_keys = {
            'F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7', 'F8', 'F9', 'F10', 'F11', 'F12',
            'Control_L', 'Control_R', 'Shift_L', 'Shift_R', 'Alt_L', 'Alt_R',
            'Caps_Lock', 'Escape', 'Up', 'Down', 'Left', 'Right', 'Home', 'End',
            'Prior', 'Next', 'Insert', 'Pause', 'Scroll_Lock', 'Num_Lock',
            'Print', 'Win_L', 'Win_R', 'Menu'
        }
        
        if event.state & 0x4 or event.state & 0x20000:
            return None
        
        if event.keysym in non_modifying_keys:
            return None
        
        try:
            self.text_area.edit_separator()
        except tk.TclError as e:
            print(f"[DEBUG] _on_key_press: edit_separator hatası - {e}")
        
        self.is_modified = True
        self._update_title()
        
        if event.keysym == 'Return':
            self._auto_indent()
        elif event.keysym == 'Tab':
            self.text_area.insert(tk.INSERT, "    ")
            return "break"
    
    def _on_key_release(self, event):
        """Tuş bırakma olayını işler."""
        self._update_cursor_position()
        self._syntax_highlight()
    
    def _on_click(self, event):
        """Mouse tıklama olayını işler."""
        self._update_cursor_position()
    
    def _auto_indent(self):
        """Otomatik girinti yapar."""
        current_line = self.text_area.get("insert linestart", "insert lineend")
        indent = ""
        for char in current_line:
            if char in " \t":
                indent += char
            else:
                break
        
        if current_line.strip().endswith(":"):
            indent += "    "
        
        self.text_area.insert(tk.INSERT, "\n" + indent)
        return "break"
    
    def _update_line_numbers(self):
        """Satır numaralarını günceller."""
        self.line_numbers.config(state='normal')
        self.line_numbers.delete('1.0', tk.END)
        
        line_count = int(self.text_area.index('end-1c').split('.')[0])
        line_numbers_text = "\n".join(str(i) for i in range(1, line_count + 1))
        self.line_numbers.insert('1.0', line_numbers_text)
        
        self.line_numbers.config(state='disabled')
    
    def _update_cursor_position(self):
        """İmleç konumunu günceller."""
        try:
            line, col = self.text_area.index(tk.INSERT).split('.')
            self.position_label.config(text=f"Satır: {line}, Sütun: {int(col) + 1}")
        except:
            pass

    def _bind_shortcuts(self):
        """Klavye kısayollarını bağlar."""
        self.window.bind('<Control-n>', lambda e: self._new_file())
        self.window.bind('<Control-o>', lambda e: self._open_file())
        self.window.bind('<Control-s>', lambda e: self._save_file())
        self.window.bind('<Control-S>', lambda e: self._save_as_file())
        self.window.bind('<Control-z>', lambda e: self._undo())
        self.window.bind('<Control-y>', lambda e: self._redo())
        self.window.bind('<Control-x>', lambda e: self._cut())
        self.window.bind('<Control-c>', lambda e: self._copy())
        self.window.bind('<Control-v>', lambda e: self._paste())
        self.window.bind('<Control-a>', lambda e: self._select_all())
        self.window.bind('<Control-f>', lambda e: self._find())
        self.window.bind('<Control-h>', lambda e: self._find_replace())
        self.window.bind('<F5>', lambda e: self._run_python())
        self.window.bind('<F3>', lambda e: self._goto_next_highlighted_line())
        self.window.bind('<F4>', lambda e: self._clear_all_highlighted_lines())
        
    def _clear_all_highlighted_lines(self):
        """F4 ile tüm 'hepsini bul' renklendirmelerini kaldır."""
        self.text_area.tag_remove("find_highlight_line", "1.0", tk.END)
        self.found_lines.clear()
        self.highlighted_line_index = -1
        
    def _goto_next_highlighted_line(self):
        """F3 ile renklendirilmiş satırlar arasında gez."""
        if not hasattr(self, 'highlighted_line_index'):
            self.highlighted_line_index = -1

        if hasattr(self, 'found_lines') and self.found_lines:
            self.highlighted_line_index = (self.highlighted_line_index + 1) % len(self.found_lines)
            line_num = self.found_lines[self.highlighted_line_index]
            self.text_area.mark_set(tk.INSERT, f"{line_num}.0")
            self.text_area.see(f"{line_num}.0")
            self.text_area.tag_remove("highlight_line", "1.0", tk.END)
            self.text_area.tag_add("highlight_line", f"{line_num}.0", f"{line_num}.end")
            self.text_area.tag_configure("highlight_line", background="darkblue", foreground="white")
            self.window.after(1000, lambda: self.text_area.tag_remove("highlight_line", "1.0", tk.END))
        else:
            self.highlighted_line_index = -1

    def _new_file(self):
        """Yeni dosya oluşturur."""
        if self._check_unsaved_changes():
            self.text_area.delete('1.0', tk.END)
            self.current_file_path = None
            self.is_modified = False
            self._update_title()
            self._update_line_numbers()
    
    def _open_file(self):
        """Dosya açar."""
        if self._check_unsaved_changes():
            file_path = filedialog.askopenfilename(
                title="Python Dosyası Aç",
                filetypes=[("Python Dosyaları", "*.py"), ("Tüm Dosyalar", "*.*")],
                parent=self.window
            )
            if file_path:
                self._load_file(file_path)
    
    def _load_file(self, file_path):
        """Belirtilen dosyayı yükler."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            if self.read_only:
                self.text_area.config(state='normal')

            self.text_area.delete('1.0', tk.END)
            self.text_area.insert('1.0', content)
            self.text_area.edit_reset()
            self._original_content = content
            
            if self.read_only:
                self.text_area.config(state='disabled')
                            
            self.current_file_path = file_path
            self.is_modified = False
            self._update_title()
            self._update_line_numbers()
            self._syntax_highlight()
            
            self.status_label.config(text=f"Dosya yüklendi: {os.path.basename(file_path)}")
            
        except Exception as e:
            messagebox.showerror("Hata", f"Dosya açılırken hata oluştu:\n{e}", parent=self.window)
    
    def _save_file(self):
        """Dosyayı kaydeder."""
        if self.current_file_path:
            self._save_to_file(self.current_file_path)
        else:
            self._save_as_file()
    
    def _save_as_file(self):
        """Dosyayı farklı kaydet."""
        file_path = filedialog.asksaveasfilename(
            title="Dosyayı Kaydet",
            defaultextension=".py",
            filetypes=[("Python Dosyaları", "*.py"), ("Tüm Dosyalar", "*.*")],
            parent=self.window
        )
        if file_path:
            self._save_to_file(file_path)
    
    def _save_to_file(self, file_path):
        """Belirtilen yola dosyayı kaydeder."""
        try:
            content = self.text_area.get('1.0', 'end-1c')
            with open(file_path, 'w', encoding='utf-8') as file:
                file.write(content)
            
            self.current_file_path = file_path
            self.is_modified = False
            self._update_title()
            self.status_label.config(text=f"Kaydedildi: {os.path.basename(file_path)}")
                
        except Exception as e:
            messagebox.showerror("Hata", f"Dosya kaydedilirken hata oluştu:\n{e}", parent=self.window)
    
    def _undo(self):
        """Geri al."""
        try:
            self.text_area.edit_undo()
            self._update_line_numbers()
            self._syntax_highlight()
            self._check_modified_state()
        except tk.TclError as e:
            print(f"[DEBUG] _undo: TclError - {e}")
    
    def _redo(self):
        """Yinele."""
        try:
            self.text_area.edit_redo()
            self._update_line_numbers()
            self._syntax_highlight()
            self._check_modified_state()
        except tk.TclError:
            pass
    
    def _check_modified_state(self):
        """Mevcut içeriğin orijinal içerikle aynı olup olmadığını kontrol eder."""
        if hasattr(self, '_original_content'):
            current_content = self.text_area.get('1.0', 'end-1c')
            contents_match = current_content == self._original_content
            self.is_modified = not contents_match
            self._update_title()
        else:
            print(f"[DEBUG] _check_modified_state: _original_content yok!")
    
    def _cut(self):
        """Kes."""
        try:
            self.text_area.event_generate("<<Cut>>")
            self._update_line_numbers()
            self._syntax_highlight()
        except tk.TclError:
            pass
    
    def _copy(self):
        """Kopyala."""
        try:
            self.text_area.event_generate("<<Copy>>")
        except tk.TclError:
            pass
    
    def _paste(self):
        """Yapıştır."""
        try:
            self.text_area.event_generate("<<Paste>>")
            self._update_line_numbers()
            self._syntax_highlight()
        except tk.TclError:
            pass
    
    def _select_all(self):
        """Tümünü seç."""
        self.text_area.tag_add(tk.SEL, "1.0", tk.END)
        self.text_area.mark_set(tk.INSERT, "1.0")
        self.text_area.see(tk.INSERT)
    
    def _find(self):
        """Metin arama penceresi açar."""
        FindDialog(self)
    
    def _find_replace(self):
        """Bul ve değiştir penceresi açar."""
        FindReplaceDialog(self)
    
    def open_file_at_line(self, file_path, line_number):
        """Dosyayı belirtilen satırda açar."""
        self._load_file(file_path)
        
        self.text_area.mark_set(tk.INSERT, f"{line_number}.0")
        self.text_area.see(f"{line_number}.0")
        
        first_visible = self.text_area.yview()[0]
        self.line_numbers.config(state='normal')
        self.line_numbers.yview_moveto(first_visible)        
        self.line_numbers.config(state='disabled')

        self.text_area.tag_remove("highlight_line", "1.0", tk.END)
        self.text_area.tag_add("highlight_line", f"{line_number}.0", f"{line_number}.end")
        self.text_area.tag_configure("highlight_line", background="yellow", foreground="black")
        print(f"   🚩 Line Number {line_number} highlighted in {file_path}")
           
        self.text_area.mark_set(tk.INSERT, f"{line_number}.0")
        self.text_area.see(f"{line_number}.0")        
               
        self.window.after(60000, lambda: self.text_area.tag_remove("highlight_line", "1.0", tk.END))
        self.window.lift()
        self.window.focus_force()

    def _run_python(self):
        """Python kodunu çalıştırır."""
        if self.is_modified and self.current_file_path and not self.read_only:
            result = messagebox.askyesnocancel(
                "Kaydedilmemiş Değişiklikler",
                "Dosyada kaydedilmemiş değişiklikler var. Çalıştırmadan önce kaydetmek ister misiniz?",
                parent=self.window
            )
            if result is None:
                return
            elif result:
                self._save_file()
        
        if self.current_file_path:
            self.app.execution_manager.run_python_file(self.current_file_path, source="editor")
        else:
            messagebox.showwarning("Uyarı", "Dosyayı çalıştırmak için önce kaydetmeniz gerekir.", parent=self.window)
    
    def _toggle_line_numbers(self):
        """Satır numaralarını göster/gizle."""
        if self.line_numbers.winfo_viewable():
            self.line_numbers.pack_forget()
        else:
            self.line_numbers.pack(side=tk.LEFT, fill=tk.Y, before=self.text_area)
    
    def _change_font(self):
        """Yazı tipi değiştirme penceresi açar."""
        FontDialog(self)
    
    def _check_unsaved_changes(self):
        """Kaydedilmemiş değişiklikleri kontrol eder."""
        if self.is_modified and not self.read_only:
            result = messagebox.askyesnocancel(
                "Kaydedilmemiş Değişiklikler",
                "Dosyada kaydedilmemiş değişiklikler var. Kaydetmek ister misiniz?",
                parent=self.window
            )
            if result is None:
                return False
            elif result:
                self._save_file()
                return not self.is_modified
        return True
    
    def _update_title(self):
        """Pencere başlığını günceller."""
        if self.current_file_path:
            filename = os.path.basename(self.current_file_path)
            title = f"Python Editörü - {filename}"
        else:
            title = "Python Editörü - Yeni Dosya"
        
        if self.is_modified:
            title += " *"
        
        self.window.title(title)
    
    def find_text(self, search_term, case_sensitive=False, whole_word=False):
        """Metin arama fonksiyonu."""
        if not search_term:
            return None
        
        if not case_sensitive:
            search_term = search_term.lower()
        
        content = self.text_area.get('1.0', tk.END)
        if not case_sensitive:
            content = content.lower()
        
        start_pos = self.text_area.index(tk.INSERT)
        search_content = content[self.text_area.count('1.0', start_pos, 'chars')[0]:]
        
        pos = search_content.find(search_term)
        if pos != -1:
            char_pos = self.text_area.count('1.0', start_pos, 'chars')[0] + pos
            line_pos = content[:char_pos].count('\n') + 1
            col_pos = char_pos - content[:char_pos].rfind('\n') - 1 if '\n' in content[:char_pos] else char_pos
            
            found_start = f"{line_pos}.{col_pos}"
            found_end = f"{line_pos}.{col_pos + len(search_term)}"
            
            self.text_area.tag_remove(tk.SEL, '1.0', tk.END)
            self.text_area.tag_add(tk.SEL, found_start, found_end)
            self.text_area.mark_set(tk.INSERT, found_end)
            self.text_area.see(found_start)
            self.text_area.tag_add("find_highlight_line", f"{line_pos}.0", f"{line_pos}.end")
            self._sync_line_numbers()

            return found_start
        else:
            pos = content.find(search_term)
            if pos != -1:
                line_pos = content[:pos].count('\n') + 1
                col_pos = pos - content[:pos].rfind('\n') - 1 if '\n' in content[:pos] else pos
                
                found_start = f"{line_pos}.{col_pos}"
                found_end = f"{line_pos}.{col_pos + len(search_term)}"
                
                self.text_area.tag_remove(tk.SEL, '1.0', tk.END)
                self.text_area.tag_add(tk.SEL, found_start, found_end)
                self.text_area.mark_set(tk.INSERT, found_end)
                self.text_area.see(found_start)
                self.text_area.tag_add("find_highlight_line", f"{line_pos}.0", f"{line_pos}.end")
                self._sync_line_numbers()

                return found_start
        
        return None
