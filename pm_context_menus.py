# -*- coding: utf-8 -*-

import os
import tkinter as tk
from tkinter import simpledialog, messagebox
from pm_custom_widgets import ColoredContextMenu


def show_file_context_menu(app, event):
    """Dosya listesinde sağ tıklandığında içerik menüsünü gösterir."""
    # Tıklanan satırı belirle
    selected_item = app.file_list.identify_row(event.y)
    if not selected_item:
        return # Boş alana tıklandıysa çık

    # Menüyü göstermeden önce tıklanan öğeyi seçili hale getir
    app.file_list.selection_set(selected_item)
    app.file_list.focus(selected_item)

    try:              
        # Seçili öğenin tam yolunu al (values'daki ikinci öğe)
        item_tags = app.file_list.item(selected_item, "tags")
        file_path = app.file_list.item(selected_item, "values")[2] # İndeks 2'ye güncellendi

        # Renkli context menu oluştur
        context_menu = ColoredContextMenu(app)

        # --- Dosya Adı Değiştir seçeneği ---
        def rename_file_dialog(p=file_path, item=selected_item):
            current_name = os.path.basename(p)
            new_name = simpledialog.askstring("Dosya Adı Değiştir", f"Yeni dosya adını girin:", initialvalue=current_name, parent=app)
            if new_name and new_name != current_name:
                new_path = os.path.join(os.path.dirname(p), new_name)
                try:
                    os.rename(p, new_path)
                    # Dosya listesinde güncelle
                    app.file_list.item(item, text=new_name)
                    values = list(app.file_list.item(item, "values"))
                    values[2] = new_path
                    app.file_list.item(item, values=values)
                    app.status_label.config(text=f"Dosya adı değiştirildi: {new_name}")
                    app.db.add_history(f"Yeniden adlandırıldı: '{current_name}' -> '{new_name}' ({os.path.dirname(p)})", event_type="rename")
                except Exception as e:
                    messagebox.showerror("Hata", f"Dosya adı değiştirilemedi:\n{e}", parent=app)

        context_menu.add_command(
            "✏️ Dosya Adı Değiştir...",
            rename_file_dialog,
            color="#00796B",
            bg_color="#E0F2F1",
            hover_color="#B2DFDB"
        )

        # Eğer seçilen dosya bir klasörse, "Klasör" seçeneğini ekle
        if os.path.isdir(file_path):
            context_menu.add_command(
                "📂 Klasör Özellikleri",
                lambda p=file_path: app.show_folder_properties(p),
                color="#92540A",
                bg_color="#FFEBD0",
                hover_color="#FCB44F"
            )            
        
        context_menu.add_command("📂 Dosyaya Git", 
                           lambda p=file_path: app.file_browser.go_to_file(p),
                           color="#1976D2", 
                           bg_color="#E3F2FD",
                           hover_color="#BBDEFB")

        if "python_file" in item_tags:
            context_menu.add_command("🚀 Çalıştır", 
                               lambda p=file_path: app.execution_manager.run_python_file(p),
                               color="#2E7D32", 
                               bg_color="#E8F5E8",
                               hover_color="#C8E6C9")
            
            context_menu.add_separator()
                            
            context_menu.add_command("📝 Python Dosyasını Görüntüle", 
                               lambda p=file_path: app._open_python_editor(p),
                               color="#F57C00", 
                               bg_color="#FFF3E0",
                               hover_color="#FFE0B2")
            
            context_menu.add_command("💫 Python Proje Analizi", 
                               lambda p=file_path: app.python_analyzer.analyze_python_file(p),
                               color="#7B1FA2", 
                               bg_color="#F3E5F5",
                               hover_color="#E1BEE7")
            
            context_menu.add_command("📦 Dependency Analizi", 
                               lambda p=file_path: app.show_dependency_analysis(p),
                               color="#455A64", 
                               bg_color="#ECEFF1",
                               hover_color="#CFD8DC")
            
            context_menu.add_command("🔍 Python Metod Kontrolü", 
                               lambda p=file_path: app.analyze_python_methods_for_path(p),
                               color="#5D4037", 
                               bg_color="#EFEBE9",
                               hover_color="#D7CCC8")
            
            context_menu.add_separator()
            
            # Favoriler için renkli seçenekler
            if app.db.is_favorite(file_path):
                context_menu.add_command("💔 Favorilerden Kaldır", 
                                   lambda p=file_path: app.favorites_manager._remove_from_favorites(p),
                                   color="#D32F2F", 
                                   bg_color="#FFEBEE",
                                   hover_color="#FFCDD2")
            else:
                context_menu.add_command("❤️ Favorilere Ekle", 
                                   lambda p=file_path: app.favorites_manager._add_to_favorites(p),
                                   color="#C2185B", 
                                   bg_color="#FCE4EC",
                                   hover_color="#F8BBD9")
            
            context_menu.add_command("⚙️ EXE'ye Çevir", 
                               lambda p=file_path: app.action_manager.convert_py_to_exe(p),
                               color="#D84315", 
                               bg_color="#FBE9E7",
                               hover_color="#FFCCBC")
            context_menu.add_command("✏️ Açıklama Düzenle...", 
                               lambda p=file_path, item=selected_item: app.file_browser.edit_description(p, item),
                               color="#303F9F", 
                               bg_color="#E8EAF6",
                               hover_color="#C5CAE9")
    
        elif "exe_file" in item_tags:
            context_menu.add_command("🚀 Çalıştır", 
                            lambda p=file_path: app.execution_manager.run_executable_file(p),
                            color="#2E7D32", 
                            bg_color="#E8F5E8",
                            hover_color="#C8E6C9")
        
        elif "zip_file" in item_tags:
            context_menu.add_command("✏️ ZIP Adını Değiştir...", 
                            lambda p=file_path, item=selected_item: app.file_browser.rename_selected_file(p, item, "zip"),
                            color="#F57C00", 
                            bg_color="#FFF3E0",
                            hover_color="#FFE0B2")
        
        elif "other_file" in item_tags:
            context_menu.add_command("🔗 Aç (Varsayılan)", 
                            lambda p=file_path: app.execution_manager.open_file_with_default_app(p),
                            color="#1976D2", 
                            bg_color="#E3F2FD",
                            hover_color="#BBDEFB")
        
        elif "mp3_file" in item_tags:
            context_menu.add_command("🎵 MP3 Çal", 
                            lambda p=file_path: app.execution_manager.play_mp3_file(p),
                            color="#C2185B", 
                            bg_color="#FCE4EC",
                            hover_color="#F8BBD9")
        
        elif "db_file" in item_tags:
            context_menu.add_command("🔗 Aç (Varsayılan)", 
                            lambda p=file_path: app.execution_manager.open_file_with_default_app(p),
                            color="#1976D2", 
                            bg_color="#E3F2FD",
                            hover_color="#BBDEFB")
        elif "json_file" in item_tags:
            context_menu.add_command("📄 JSON Dosyasını Görüntüle", 
                            lambda p=file_path: app._show_json_viewer(p),
                            color="#FF6600", 
                            bg_color="#FFF8E6",
                            hover_color="#FFE0B2")
        elif "markdown_file" in item_tags:
            context_menu.add_command("📖 Markdown Dosyasını Görüntüle", 
                            lambda p=file_path: app._show_markdown_viewer(p),
                            color="#0366D6", 
                            bg_color="#F6F8FA",
                            hover_color="#E1E7ED")
            
            context_menu.add_command("🔗 Aç (Varsayılan)", 
                            lambda p=file_path: app.execution_manager.open_file_with_default_app(p),
                            color="#1976D2", 
                            bg_color="#E3F2FD",
                            hover_color="#BBDEFB")

        context_menu.add_separator()
        context_menu.add_command("🗑️ Sil...", 
                        lambda p=file_path, item=selected_item: app.file_browser.delete_file(p, item),
                        color="#D32F2F", 
                        bg_color="#FFEBEE",
                        hover_color="#FFCDD2")
        
        # Menüyü göster
        context_menu.popup(event.x_root, event.y_root)
        
    except Exception as e:
        print(f"❗ Context menü hatası: {e}")


def show_dir_context_menu(app, event):
    """Klasör ağacında sağ tıklandığında içerik menüsünü gösterir."""
    item_id = app.dir_tree.identify_row(event.y)
    if not item_id:
        return

    app.dir_tree.selection_set(item_id)
    app.dir_tree.focus(item_id)

    try:
        item_path = app.dir_tree.item(item_id, "values")[0]
        if os.path.isdir(item_path):
            context_menu = tk.Menu(app, tearoff=0)
            context_menu.add_command(label="🗜️ Sıkıştır (ZIP)...",
                                      command=lambda p=item_path: app.action_manager.prompt_compression_options(p))
            context_menu.add_command(label="🗂️ Özellikler...",
                                      command=lambda p=item_path: app.show_folder_properties(p))
            context_menu.tk_popup(event.x_root, event.y_root)
    except IndexError:
        print(f"❗ Hata: Klasör ağacı sağ tık menüsü için yol alınamadı: {item_id}")
    except Exception as e:
        print(f"❗ Klasör ağacı sağ tık menüsü oluşturulurken hata: {e}")


def create_right_click_menu_DEPRECATED(app, tree):
    """Dosya listesi için sağ tık menüsü oluşturur."""
    menu = tk.Menu(app, tearoff=0)
    menu.add_command(label="🚀 Çalıştır", command=lambda: app.run_selected_file())
    menu.add_command(label="📝 Düzenle", command=lambda: app.edit_selected_file())
    menu.add_separator()
    menu.add_command(label="🔗 Varsayılan Uygulama ile Aç", command=lambda: app.open_with_default())
    menu.add_command(label="📂 Dosya Konumunu Aç", command=lambda: app.open_file_location())
    menu.add_separator()
    menu.add_command(label="📄 Yeniden Adlandır", command=lambda: app.rename_selected_file())
    menu.add_command(label="🗑️ Sil", command=lambda: app.delete_selected_file())
    menu.add_separator()
    menu.add_command(label="🗜️ Sıkıştır (ZIP)", command=lambda: app.compress_selected_files())
    menu.add_command(label="🎵 MP3 Çal", command=lambda: app.play_mp3_file())
    menu.add_separator()
    menu.add_command(label="🔍 Python Metod Kontrolü", command=lambda: app.analyze_python_methods())
    
    return menu

