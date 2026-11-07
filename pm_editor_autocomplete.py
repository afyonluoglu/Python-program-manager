# -*- coding: utf-8 -*-

import tkinter as tk
import keyword
import builtins
import re
try:
    import jedi
except ImportError:
    jedi = None


class EditorAutocomplete:
    """Python kod editörü için otomatik tamamlama (Autocomplete) yöneticisi."""

    def __init__(self, editor):
        self.editor = editor
        self.text_area = editor.text_area
        self.window = editor.window
        self.app = editor.app

        # Autocomplete pencere ve veri alanları
        self.autocomplete_window = None
        self.suggestions = []
        self.current_word = ""

        # Listbox ve handler referansları
        self._autocomplete_listbox = None
        self._autocomplete_selecting = False
        self._ac_up_id = None
        self._ac_down_id = None
        self._ac_return_id = None
        self._ac_tab_id = None
        self._ac_escape_id = None
        self._autocomplete_click_handler_id = None

    def setup(self):
        """Otomatik tamamlama olaylarını ayarlar."""
        self.text_area.bind('<KeyRelease>', self.on_key_release)
        self.text_area.bind('<Control-space>', self._trigger_autocomplete)
        self.text_area.bind('<FocusOut>', self._on_focus_out)

    def _on_focus_out(self, event=None):
        """Focus kaybedildiğinde autocomplete'i akıllıca yönetir."""
        if self._autocomplete_selecting:
            return
            
        if not self.autocomplete_window:
            return
            
        try:
            focused_widget = self.window.focus_get()
            
            # Autocomplete penceresine veya listbox'a geçtiyse kapatma
            if focused_widget and self._autocomplete_listbox:
                if focused_widget == self._autocomplete_listbox:
                    return
                if self.autocomplete_window and focused_widget == self.autocomplete_window:
                    return
            
            # Autocomplete widget'larından birine geçtiyse görmezden gel
            if focused_widget:
                widget_str = str(focused_widget)
                if 'autocomplete' in widget_str.lower() or (self.autocomplete_window and widget_str.startswith(str(self.autocomplete_window))):
                    return
                    
            # 100ms gecikme ile kapat
            self.window.after(100, self._delayed_hide_check)
        except Exception as e:
            print(f"[DEBUG] _on_focus_out: Hata - {e}")

    def _delayed_hide_check(self):
        """Gecikmiş kontrol - focus hala dışarıdaysa kapat."""
        if not self.autocomplete_window:
            return
        if self._autocomplete_selecting:
            return
        try:
            focused_widget = self.window.focus_get()
            if focused_widget != self.text_area and focused_widget != self._autocomplete_listbox:
                self.hide_autocomplete()
        except:
            pass

    def _trigger_autocomplete(self, event=None):
        """Ctrl+Space ile autocomplete'i manuel tetikler."""
        current_pos = self.text_area.index(tk.INSERT)
        line_start = current_pos.split('.')[0] + '.0'
        current_line = self.text_area.get(line_start, current_pos)
        
        words = re.findall(r'\b\w+$', current_line)
        self.current_word = words[0] if words else ""
        
        self.show_autocomplete()
        return "break"

    def on_key_release(self, event):
        """Tuş bırakıldığında otomatik tamamlama kontrol et ve satır numaralarını güncelle."""
        self.editor._update_line_numbers()
        
        if event.keysym in ['Control_L', 'Control_R', 'Shift_L', 'Shift_R', 'Alt_L', 'Alt_R', 'space']:
            return
        
        if self.autocomplete_window:
            if event.keysym in ['Up', 'Down', 'Return', 'Tab', 'Escape']:
                return
        
        if event.keysym == 'Return':
            return
        
        if event.keysym in ['Left', 'Right']:
            self.hide_autocomplete()
            return
        
        # Otomatik tetikleme (en az 2 karakter yazıldığında)
        current_pos = self.text_area.index(tk.INSERT)
        line_start = current_pos.split('.')[0] + '.0'
        current_line = self.text_area.get(line_start, current_pos)

        words = re.findall(r'\b\w+$', current_line)
        if words and len(words[0]) >= 2:
            self.current_word = words[0]
            self.show_autocomplete()
        else:
            if self.autocomplete_window:
                self.hide_autocomplete()

    def show_autocomplete(self):
        """Otomatik tamamlama penceresini gösterir."""
        try:
            content = self.text_area.get('1.0', tk.END)
            cursor_pos = self.text_area.index(tk.INSERT)
            line_col = cursor_pos.split('.')
            line = int(line_col[0])
            col = int(line_col[1])
            
            completions = []
            if jedi is not None:
                try:
                    script = jedi.Script(code=content, path="temp.py")
                    completions = script.complete(line=line, column=col)
                except TypeError:
                    try:
                        script = jedi.Script(source=content, line=line, column=col, path="temp.py")
                        completions = script.completions()
                    except:
                        completions = []
                except:
                    completions = []
            
            keywords = [kw for kw in keyword.kwlist if kw.startswith(self.current_word)]
            builtins_list = [name for name in dir(builtins) 
                             if not name.startswith('_') and name.startswith(self.current_word)]
            
            self.suggestions = []
            
            for completion in completions[:8]:
                try:
                    self.suggestions.append({
                        'name': completion.name,
                        'type': getattr(completion, 'type', 'unknown'),
                        'description': getattr(completion, 'description', '')
                    })
                except:
                    self.suggestions.append({
                        'name': str(completion),
                        'type': 'completion',
                        'description': ''
                    })
            
            for kw in keywords[:4]:
                self.suggestions.append({
                    'name': kw,
                    'type': 'keyword',
                    'description': 'Python keyword'
                })
            
            for builtin_name in builtins_list[:4]:
                self.suggestions.append({
                    'name': builtin_name,
                    'type': 'builtin',
                    'description': 'Built-in function'
                })
            
            if self.suggestions:
                self.create_autocomplete_window()
            else:
                self.hide_autocomplete()
                
        except Exception as e:
            print(f"Otomatik tamamlama hatası: {e}")
            self.fallback_suggestions()

    def fallback_suggestions(self):
        """Jedi hata verirse basit öneriler sunar."""
        try:
            current_pos = self.text_area.index(tk.INSERT)
            line_start = current_pos.split('.')[0] + '.0'
            current_line = self.text_area.get(line_start, current_pos)
            
            words = re.findall(r'\b\w+$', current_line)
            if words:
                self.current_word = words[0]
                keywords = [kw for kw in keyword.kwlist if kw.startswith(self.current_word)]
                builtins_list = [name for name in dir(builtins) 
                                 if not name.startswith('_') and name.startswith(self.current_word)]
                
                self.suggestions = []
                
                for kw in keywords[:6]:
                    self.suggestions.append({
                        'name': kw,
                        'type': 'keyword',
                        'description': 'Python keyword'
                    })
                
                for builtin_name in builtins_list[:6]:
                    self.suggestions.append({
                        'name': builtin_name,
                        'type': 'builtin',
                        'description': 'Built-in function'
                    })
                
                if self.suggestions:
                    self.create_autocomplete_window()
        except:
            pass

    def create_autocomplete_window(self):
        """Otomatik tamamlama penceresini oluşturur ve olayları yönetir."""
        self.hide_autocomplete()
        
        try:
            cursor_pos = self.text_area.index(tk.INSERT)
            bbox = self.text_area.bbox(cursor_pos)
            if not bbox: 
                return

            x, y, _, _ = bbox
            x += self.text_area.winfo_rootx()
            y += self.text_area.winfo_rooty() + 25

            self.autocomplete_window = tk.Toplevel(self.window)
            self.autocomplete_window.wm_overrideredirect(True)
            self.autocomplete_window.geometry(f"+{x}+{y}")
            self.autocomplete_window.wm_attributes("-topmost", True)
        
            listbox = tk.Listbox(
                self.autocomplete_window,
                height=min(8, len(self.suggestions)),
                width=40,
                font=('Consolas', 10),
                bg='#F0F0F0',
                fg='black',
                selectbackground='#0078D7',
                selectforeground='white',
                exportselection=False,
                activestyle='none'
            )
            listbox.pack()
            self._autocomplete_listbox = listbox

            for suggestion in self.suggestions:
                display_text = f"{suggestion['name']} ({suggestion['type']})"
                listbox.insert(tk.END, display_text)
            
            if self.suggestions:
                listbox.selection_set(0)
                listbox.activate(0)

            def on_selection(event=None):
                self.insert_completion(listbox)
                return "break"

            def on_escape(event=None):
                self.hide_autocomplete()
                return "break"
            
            def on_listbox_click(event):
                self._autocomplete_selecting = True
                index = listbox.nearest(event.y)
                if index >= 0:
                    listbox.selection_clear(0, tk.END)
                    listbox.selection_set(index)
                    listbox.activate(index)
                    self.window.after(50, lambda: self._apply_listbox_selection(listbox))
                return "break"
            
            def on_listbox_release(event):
                self.window.after(200, self._clear_selecting_flag)
                return "break"

            listbox.bind('<Button-1>', on_listbox_click)
            listbox.bind('<ButtonRelease-1>', on_listbox_release)
            listbox.bind('<Double-Button-1>', lambda e: on_selection())
            listbox.bind('<Return>', lambda e: on_selection())
            listbox.bind('<Escape>', on_escape)

            def handle_up_key(event):
                if not self.autocomplete_window or not self._autocomplete_listbox:
                    return None
                current = listbox.curselection()
                if current and current[0] > 0:
                    listbox.selection_clear(0, tk.END)
                    listbox.selection_set(current[0] - 1)
                    listbox.activate(current[0] - 1)
                    listbox.see(current[0] - 1)
                return "break"
            
            def handle_down_key(event):
                if not self.autocomplete_window or not self._autocomplete_listbox:
                    return None
                current = listbox.curselection()
                if current and current[0] < listbox.size() - 1:
                    listbox.selection_clear(0, tk.END)
                    listbox.selection_set(current[0] + 1)
                    listbox.activate(current[0] + 1)
                    listbox.see(current[0] + 1)
                return "break"
            
            def handle_return_key(event):
                if not self.autocomplete_window or not self._autocomplete_listbox:
                    return None
                on_selection()
                return "break"
            
            def handle_tab_key(event):
                if not self.autocomplete_window or not self._autocomplete_listbox:
                    return None
                on_selection()
                return "break"
            
            def handle_escape_key(event):
                if not self.autocomplete_window:
                    return None
                on_escape()
                return "break"
            
            def handle_click_outside(event):
                if self.autocomplete_window:
                    self.hide_autocomplete()
                return None
            
            self._ac_up_id = self.text_area.bind('<Up>', handle_up_key)
            self._ac_down_id = self.text_area.bind('<Down>', handle_down_key)
            self._ac_return_id = self.text_area.bind('<Return>', handle_return_key)
            self._ac_tab_id = self.text_area.bind('<Tab>', handle_tab_key)
            self._ac_escape_id = self.text_area.bind('<Escape>', handle_escape_key)
            self._autocomplete_click_handler_id = self.text_area.bind('<Button-1>', handle_click_outside, add='+')
            
        except Exception as e:
            self.hide_autocomplete()

    def _clear_selecting_flag(self):
        """Seçim flag'ini temizler."""
        self._autocomplete_selecting = False

    def _apply_listbox_selection(self, listbox):
        """Listbox'ta seçili öğeyi uygular."""
        if self.autocomplete_window and listbox.curselection():
            self.insert_completion(listbox)

    def insert_completion(self, listbox):
        """Seçilen tamamlamayı editöre ekler."""
        try:
            selection = listbox.curselection()
            if selection:
                selected = self.suggestions[selection[0]]
                
                current_pos = self.text_area.index(tk.INSERT)
                line_start = current_pos.split('.')[0] + '.0'
                current_line = self.text_area.get(line_start, current_pos)

                match = re.search(r'\b\w+$', current_line)
                if match:
                    start_pos = f"{current_pos.split('.')[0]}.{match.start()}"
                    self.text_area.delete(start_pos, current_pos)
                
                self.text_area.insert(tk.INSERT, selected['name'])

        except Exception as e:
            print(f"[DEBUG] insert_completion: HATA - {e}")
        finally:
            self.hide_autocomplete()

    def hide_autocomplete(self, event=None):
        """Otomatik tamamlama penceresini gizle ve geçici binding'leri temizle."""
        for attr in ['_ac_up_id', '_ac_down_id', '_ac_return_id', '_ac_tab_id', '_ac_escape_id']:
            binding_id = getattr(self, attr, None)
            if binding_id:
                try:
                    event_name = {
                        '_ac_up_id': '<Up>',
                        '_ac_down_id': '<Down>',
                        '_ac_return_id': '<Return>',
                        '_ac_tab_id': '<Tab>',
                        '_ac_escape_id': '<Escape>'
                    }.get(attr)
                    if event_name:
                        self.text_area.unbind(event_name, binding_id)
                except tk.TclError as e:
                    print(f"[DEBUG] hide_autocomplete: {attr} unbind hatası - {e}")
                setattr(self, attr, None)
            
        if self._autocomplete_click_handler_id:
            try:
                self.text_area.unbind('<Button-1>', self._autocomplete_click_handler_id)
            except tk.TclError:
                pass
            self._autocomplete_click_handler_id = None
        
        self._autocomplete_listbox = None
        self._autocomplete_selecting = False

        if self.autocomplete_window:
            try:
                self.autocomplete_window.destroy()
            except tk.TclError:
                pass
            finally:
                self.autocomplete_window = None

