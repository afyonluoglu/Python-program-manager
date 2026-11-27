# Python_program_manager — Metod ve Mimari Dokümantasyonu

Bu doküman, Python_program_manager projesindeki tüm Python modüllerinin mimarisini, veri modellerini, sınıflarını ve fonksiyonlarını detaylandırmaktadır.

## 1. Mimari Genel Bakış
Python Program Manager; Python geliştiricilerinin betiklerini, projelerini ve modüllerini organize etmelerini, çalıştırmalarını, kod yapılarını analiz etmelerini (AST ile metot ve bağımlılık analizi), dahili editörle düzenlemelerini ve arşivlemelerini sağlayan masaüstü yönetim aracıdır.

Mimari Yapı ve Tasarım Desenleri:
- **Yönetici Deseni (Manager Pattern):** Uygulama mantığı merkezi bir `App` sınıfı etrafında modüler yöneticilere (`FileBrowser`, `DatabaseManager`, `ExecutionManager`, `FavoritesManager`, `HistoryManager`, `ThemeManager`, `ActionManager`, `SearchManager`, `PythonEditor`, `PythonAnalyzer`) delege edilmiştir.
- **Merkezi Koordinatör (`pm_app_gui.py`):** `App` sınıfı grafik arayüz bileşenlerini, menü çubuklarını ve alt panelleri oluşturup yönetici sınıflar arasındaki iletişimi koordine eder.
- **Dahili Düzenleme ve Analiz:** Bağımsız pencereler olarak çalışan sözdizimi vurgulamalı `PythonEditor`, AST tabanlı `pm_metod_analiz` / `PythonAnalyzer` araçları ve yerleşik `pm_markdown_viewer` içerir.
- **Kullanılan Kütüphaneler:** Grafik arayüz için `tkinter` ve `ttk`, yerel veri yönetimi için `sqlite3` ve `json`, kod analizi için `ast`, süreç yönetimi için `subprocess` ve `threading`, High-DPI desteği için `ctypes` kullanılır.

## 2. Klavye Kısayolları ve Etkileşimler
| Kısayol / Etkileşim | Kapsam / Bileşen | İşlev |
| :--- | :--- | :--- |
| `Ctrl + N` | Python Kod Editörü | Yeni dosya oluşturur |
| `Ctrl + O` | Python Kod Editörü | Dosya açma iletişim kutusunu görüntüler |
| `Ctrl + S` | Python Kod Editörü | Aktif dosyayı kaydeder |
| `Ctrl + Shift + S` | Python Kod Editörü | Aktif dosyayı farklı kaydeder |
| `Ctrl + Z` | Python Kod Editörü | Yapılan son işlemi geri alır (Undo) |
| `Ctrl + Y` | Python Kod Editörü | Geri alınan işlemi tekrarlar (Redo) |
| `Ctrl + X` | Python Kod Editörü | Seçili metni keser |
| `Ctrl + C` | Python Kod Editörü | Seçili metni panoya kopyalar |
| `Ctrl + V` | Python Kod Editörü | Panodaki metni yapıştırır |
| `Ctrl + A` | Python Kod Editörü | Editördeki tüm metni seçer |
| `Ctrl + F` | Python Kod Editörü | Metin arama panelini açar |
| `Ctrl + H` | Python Kod Editörü | Bul ve değiştir panelini açar |
| `F5` | Python Kod Editörü | Düzenlenen Python dosyasını çalıştırır |
| `F3` | Python Kod Editörü | Sonraki vurgulanan arama sonucuna gider |
| `F4` | Python Kod Editörü | Arama vurgularını temizler |
| `Escape` | Editör / Markdown Penceresi | İletişim kutusunu veya aktif pencereyi kapatır |
| `Çift Tıklama (Double-1)` | Dosya / Favoriler Listesi | Dosyayı çalıştırır veya varsayılan işlemle açar |
| `Sağ Tıklama (Button-3)` | Dosya Listesi | Dosya bağlam menüsünü gösterir |
| `Sağ Tıklama (Button-3)` | Dizin Ağacı | Klasör bağlam menüsünü gösterir |
| `Delete` | Dosya Listesi | Seçilen dosyayı silme onay penceresi açar |
| `<<TreeviewOpen>>` | Dizin Ağacı | Klasör düğmünü genişletip alt dizinleri yükler |

## 3. Veritabanı ve Şema Yapısı
Uygulama durumunu, kullanıcı tercihlerini ve geçmişi saklamak için yerel SQLite veritabanı (`program_manager_data.db`) kullanılır.
- `settings`: Uygulama genel ayarları (`key` TEXT PRIMARY KEY, `value` TEXT).
- `file_descriptions`: Dosyalara eklenen özel açıklamalar (`path` TEXT PRIMARY KEY, `description` TEXT).
- `execution_history`: Betiklerin çalıştırılma geçmişi (`id` INTEGER PRIMARY KEY AUTOINCREMENT, `path` TEXT, `timestamp` TEXT, `event_type` TEXT).
- `themes`: Kullanıcı tanımlı ve hazır renk temaları (`name` TEXT PRIMARY KEY, `config` TEXT).
- `window_geometry`: Pencerelerin son konum ve boyutları (`window_name` TEXT PRIMARY KEY, `geometry` TEXT).
- `favorites`: Favorilere eklenen dosya ve klasörler (`path` TEXT PRIMARY KEY, `timestamp` TEXT, `alias` TEXT, `order_index` INTEGER).
- `compression_exclusions`: Klasör bazlı ZIP sıkıştırma hariç tutma desenleri (`folder_path` TEXT PRIMARY KEY, `exclusion_pattern` TEXT).

## MODÜL VE YÖNTEM DETAYLARI

### [pm_action_manager.py](pm_action_manager.py)

**Modül Tanımı:** pm_action_manager.py modülü işlevsel görevleri yerine getirir.

#### `ActionManager` (Sınıf)

ActionManager sınıfı, ilgili işlevleri ve süreçleri yönetir.

  * **`__init__(self, app_instance)`**
    * **İşlevi:** ActionManager sınıfını ve gerekli bileşenlerini ilklendirir.

  * **`prompt_compression_options(self, folder_path)`**
    * **İşlevi:** Kullanıcıya sıkıştırma seçeneklerini soran bir dialog açar.
    * **Parametreler:**
      * `folder_path`: Hedef klasörün dosya sistemindeki tam yolu.

  * **`_combine_exclusion_patterns(self, user_pattern, global_pattern)`**
    * **İşlevi:** Kullanıcı ve global exclusion pattern'lerini birleştirir.
    * **Parametreler:**
      * `user_pattern`: Kullanıcının belirlediği dosya/klasör filtreleme deseni.
      * `global_pattern`: Uygulama genelinde geçerli olan hariç tutma filtre deseni.

  * **`_execute_compression(self, source_folder_path, include_subfolders, file_pattern, user_zip_filename, exclusion_pattern)`**
    * **İşlevi:** Belirtilen filtre desenleri ve hariç tutma kuralları doğrultusunda hedef klasörü arka planda ZIP arşivi olarak sıkıştırır.
    * **Parametreler:**
      * `source_folder_path`: Sıkıştırılacak veya işlenecek kaynak klasör yolu.
      * `include_subfolders`: İşlemin alt klasörleri kapsayıp kapsamayacağını belirten bayrak (bool).
      * `file_pattern`: Dahil edilecek dosya uzantı veya arama deseni (örn. "*.py").
      * `user_zip_filename`: Kullanıcının oluşturulacak ZIP dosyası için girdiği özel dosya adı.
      * `exclusion_pattern`: Dışlama işlemlerinde kullanılan glob veya regex filtre deseni.

  * **`_handle_compression_cancelled(self, folder_name)`**
    * **İşlevi:** Kullanıcı tarafından sıkıştırma işlemi iptal edildiğinde durum çubuğu mesajını ve arayüz kontrollerini günceller.
    * **Parametreler:**
      * `folder_name`: İşlem yapılacak veya arşivlenecek klasörün adı.

  * **`_handle_compression_success(self, folder_name, abs_zip_file_path, abs_backup_dir_path)`**
    * **İşlevi:** Sıkıştırma işlemi başarıyla tamamlandığında başarı iletişim kutusunu görüntüler ve ilgili klasörün dosya listesini yeniler.
    * **Parametreler:**
      * `folder_name`: İşlem yapılacak veya arşivlenecek klasörün adı.
      * `abs_zip_file_path`: Oluşturulan veya açılan ZIP arşiv dosyasının tam dosya yolu.
      * `abs_backup_dir_path`: Yedekleme klasörünün tam (mutlak) dosya yolu.

  * **`_handle_compression_error(self, folder_name, e, abs_zip_file_path)`**
    * **İşlevi:** Sıkıştırma sürecinde hata oluştuğunda hata mesajını ekrana yansıtır ve durumu günlüğe kaydeder.
    * **Parametreler:**
      * `folder_name`: İşlem yapılacak veya arşivlenecek klasörün adı.
      * `e`: İşlem sırasında meydana gelen hata veya istisna (Exception) nesnesi.
      * `abs_zip_file_path`: Oluşturulan veya açılan ZIP arşiv dosyasının tam dosya yolu.

  * **`convert_py_to_exe(self, py_file_path)`**
    * **İşlevi:** PyInstaller aracını kullanarak seçilen Python dosyasını tekil çalıştırılabilir (.exe) ikili dosyaya dönüştürme sürecini başlatır.
    * **Parametreler:**
      * `py_file_path`: İşlem yapılacak Python kaynak dosyasının yolu.

  * **`_handle_exe_conversion_success(self, original_py_name, exe_path)`**
    * **İşlevi:** EXE dönüştürme işlemi tamamlandığında kullanıcıya başarı mesajı gösterir ve oluşan çıktı klasörünü açma seçeneği sunar.
    * **Parametreler:**
      * `original_py_name`: Dönüştürülecek veya işlenecek orijinal Python dosyasının adı.
      * `exe_path`: Çalıştırılacak veya denetlenecek çalıştırılabilir (.exe) dosya yolu.

  * **`_handle_exe_conversion_error(self, original_py_name, error_message)`**
    * **İşlevi:** EXE dönüştürme sırasında meydana gelen derleme hatalarını kullanıcıya hata penceresi ile bildirir.
    * **Parametreler:**
      * `original_py_name`: Dönüştürülecek veya işlenecek orijinal Python dosyasının adı.
      * `error_message`: Kullanıcıya gösterilecek veya günlüğe yazılacak açıklayıcı hata iletisi.

  * **`_finalize_exe_conversion_ui(self)`**
    * **İşlevi:** EXE dönüştürme işlemi sona erdiğinde fare imlecini ve pencere butonlarını tekrar etkinleştirerek arayüzü normale döndürür.

---

### [pm_app_gui.py](pm_app_gui.py)

**Modül Tanımı:** pm_app_gui.py modülü işlevsel görevleri yerine getirir.

#### `App` (Sınıf)

Python Program Yöneticisi ana uygulama sınıfı.

  * **`__init__(self)`**
    * **İşlevi:** App sınıfını başlatır ve tüm bileşenleri yükler.

  * **`_bind_global_shortcuts(self)`**
    * **İşlevi:** Uygulama geneli klavye kısayollarını bağlar.

  * **`_on_favorite_click(self, event)`**
    * **İşlevi:** Favoriler listesinden bir öğe seçildiğinde dosya gezgini ağacını ilgili konuma odaklar ve dosya listesini günceller.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`load_or_center_window(self, window_key, window_obj, default_width, default_height)`**
    * **İşlevi:** Loads saved geometry or centers the window.
    * **Parametreler:**
      * `window_key`: Veritabanında pencere geometrisini tanımlayan benzersiz anahtar.
      * `window_obj`: Tkinter Toplevel veya Tk pencere nesnesi referansı.
      * `default_width`: Pencere veya bileşenin varsayılan piksel genişliği (int).
      * `default_height`: Pencere veya bileşenin varsayılan piksel yüksekliği (int).

  * **`center_window(self, window, width, height)`**
    * **İşlevi:** Bir Toplevel penceresini ekranın ortasına yerleştirir.
    * **Parametreler:**
      * `window`: Açık olan pencere veya Toplevel diyalog nesnesi.
      * `width`: Bileşenin piksel cinsinden genişlik değeri.
      * `height`: Bileşenin piksel cinsinden yükseklik değeri.

  * **`on_closing(self)`**
    * **İşlevi:** Pencere kapatılırken yapılacaklar.

  * **`_apply_saved_sash_position(self, manage_visibility)`**
    * **İşlevi:** Kaydedilmiş PanedWindow splitter konumunu uygular.
    * **Parametreler:**
      * `manage_visibility`: Bileşen görünürlüğünün otomatik ayarlanıp ayarlanmayacağını belirten bayrak (bool).

  * **`_apply_sash_positions_after_delay(self, sash_info)`**
    * **İşlevi:** Kısa bir gecikmeden sonra sash pozisyonlarını uygular.
    * **Parametreler:**
      * `sash_info`: PanedWindow ayraç (sash) konumu ve boyut bilgilerini tutan demet/sözlük.

  * **`select_folder(self)`**
    * **İşlevi:** Kullanıcının yeni bir ana klasör seçmesini sağlar.

  * **`on_file_double_click(self, event)`**
    * **İşlevi:** Dosya listesindeki bir öğeye çift tıklandığında dosyayı çalıştırır.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`sort_file_list_by_column(self, column_id)`**
    * **İşlevi:** Dosya listesini belirtilen sütuna göre sıralar.
    * **Parametreler:**
      * `column_id`: Treeview veya tablodaki hedef sütunun tanımlayıcı kimliği.

  * **`_update_file_list_header_indicators(self)`**
    * **İşlevi:** Dosya listesi başlıklarındaki sıralama göstergelerini günceller.

  * **`run_python_file(self, file_path, source)`**
    * **İşlevi:** Seçilen Python dosyasını yapılandırılmış Python yorumlayıcısı ile ExecutionManager üzerinden çalıştırır.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.
      * `source`: İşlem kaynağı veya kaynak kod metni.

  * **`run_executable_file(self, file_path, source)`**
    * **İşlevi:** Seçilen çalıştırılabilir (.exe, .bat vb.) dosyayı sistem seviyesinde başlatır.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.
      * `source`: İşlem kaynağı veya kaynak kod metni.

  * **`show_file_context_menu(self, event)`**
    * **İşlevi:** Dosya listesinde sağ tıklandığında içerik menüsünü gösterir.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`show_dir_context_menu(self, event)`**
    * **İşlevi:** Klasör ağacında sağ tıklandığında içerik menüsünü gösterir.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`create_right_click_menu_DEPRECATED(self, tree)`**
    * **İşlevi:** Dosya listesi için sağ tık menüsü oluşturur.
    * **Parametreler:**
      * `tree`: Tkinter ttk.Treeview ağaç bileşeni referansı.

  * **`_show_markdown_viewer(self, file_path)`**
    * **İşlevi:** Markdown dosyasını formatlanmış olarak gösteren pencere açar.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_show_json_viewer(self, file_path)`**
    * **İşlevi:** JSON dosyasını formatlı olarak gösteren pencere açar.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_open_python_editor(self, file_path)`**
    * **İşlevi:** Python editörü penceresi açar.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`format_file_size(size_bytes)`**
    * **İşlevi:** Dosya boyutunu uygun birimle (KB, MB, GB) formatlı string olarak döndürür.
    * **Parametreler:**
      * `size_bytes`: Dosya veya bellek boyutu (bayt cinsinden int).

  * **`show_folder_properties(self, folder_path)`**
    * **İşlevi:** Klasör özelliklerini hesaplar ve bir bilgi penceresinde görüntüler.
    * **Parametreler:**
      * `folder_path`: Hedef klasörün dosya sistemindeki tam yolu.

  * **`_handle_compression_success(self, folder_name, abs_zip_file_path, abs_backup_dir_path)`**
    * **İşlevi:** Klasör sıkıştırma işlemi başarılı olduğunda ana pencere bildirimini ve durum metnini günceller.
    * **Parametreler:**
      * `folder_name`: İşlem yapılacak veya arşivlenecek klasörün adı.
      * `abs_zip_file_path`: Oluşturulan veya açılan ZIP arşiv dosyasının tam dosya yolu.
      * `abs_backup_dir_path`: Yedekleme klasörünün tam (mutlak) dosya yolu.

  * **`_handle_compression_cancelled(self, folder_name)`**
    * **İşlevi:** Sıkıştırma iptal edildiğinde ana pencere durum çubuğuna iptal bilgisini yazar.
    * **Parametreler:**
      * `folder_name`: İşlem yapılacak veya arşivlenecek klasörün adı.

  * **`_handle_compression_error(self, folder_name, e, abs_zip_file_path)`**
    * **İşlevi:** Sıkıştırma işlemi hata verdiğinde ana pencerede hata uyarısı görüntüler.
    * **Parametreler:**
      * `folder_name`: İşlem yapılacak veya arşivlenecek klasörün adı.
      * `e`: İşlem sırasında meydana gelen hata veya istisna (Exception) nesnesi.
      * `abs_zip_file_path`: Oluşturulan veya açılan ZIP arşiv dosyasının tam dosya yolu.

  * **`_handle_exe_conversion_success(self, original_py_name, exe_path)`**
    * **İşlevi:** EXE oluşturma tamamlandığında durum çubuğunda başarı durumunu gösterir.
    * **Parametreler:**
      * `original_py_name`: Dönüştürülecek veya işlenecek orijinal Python dosyasının adı.
      * `exe_path`: Çalıştırılacak veya denetlenecek çalıştırılabilir (.exe) dosya yolu.

  * **`_handle_exe_conversion_error(self, original_py_name, error_message)`**
    * **İşlevi:** EXE dönüştürme başarısız olduğunda kullanıcıya hata penceresi sunar.
    * **Parametreler:**
      * `original_py_name`: Dönüştürülecek veya işlenecek orijinal Python dosyasının adı.
      * `error_message`: Kullanıcıya gösterilecek veya günlüğe yazılacak açıklayıcı hata iletisi.

  * **`_finalize_exe_conversion_ui(self)`**
    * **İşlevi:** EXE derleme süreci bitiminde arayüz bileşenlerinin durumunu varsayılana çeker.

  * **`_finalize_search_ui(self)`**
    * **İşlevi:** Dosya arama işlemi tamamlandığında arayüzdeki yükleniyor göstergelerini kapatır ve butonları etkinleştirir.

  * **`_handle_search_error(self, error)`**
    * **İşlevi:** Dosya araması sırasında oluşan hataları kullanıcıya iletir.
    * **Parametreler:**
      * `error`: Oluşan hata detayını içeren istisna veya mesaj metni.

  * **`_show_search_results(self, found_files_details, pattern, root_folder_searched)`**
    * **İşlevi:** Dosya arama sonuçlarını SearchResultsWindow penceresi oluşturarak kullanıcıya listeler.
    * **Parametreler:**
      * `found_files_details`: Arama sonucunda bulunan dosyaların meta veri ayrıntılarını içeren liste.
      * `pattern`: Eşleştirme veya filtrelemede kullanılan desen (glob/regex).
      * `root_folder_searched`: Arama işleminin yürütüldüğü kök klasörün adı veya yolu.

  * **`_finalize_word_search_ui(self)`**
    * **İşlevi:** Kelime arama işlemi bittiğinde arama arayüzünün durumunu tamamlandı olarak günceller.

  * **`_handle_word_search_error(self, error)`**
    * **İşlevi:** Dosya içi kelime arama hatasını ekranda gösterir.
    * **Parametreler:**
      * `error`: Oluşan hata detayını içeren istisna veya mesaj metni.

  * **`_show_word_search_results(self, found_items, search_word, root_folder_searched)`**
    * **İşlevi:** Kelime arama sonuçlarını WordSearchResultsWindow penceresi aracılığıyla tablo halinde sunar.
    * **Parametreler:**
      * `found_items`: Arama kriteriyle eşleşen satır veya dosya öğelerinin listesi.
      * `search_word`: Dosyaların içinde taranan hedef kelime.
      * `root_folder_searched`: Arama işleminin yürütüldüğü kök klasörün adı veya yolu.

  * **`edit_description(self, file_path, item_id)`**
    * **İşlevi:** Seçili dosya için veritabanında saklanan açıklama metnini düzenlemek üzere açıklama giriş penceresini açar.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.
      * `item_id`: Treeview veya liste bileşenindeki hedef öğenin benzersiz kimlik belirteci.

  * **`open_general_settings_dialog(self)`**
    * **İşlevi:** Genel ayarlar penceresini açar (Exclusion List vb.).

  * **`open_window_settings_dialog(self)`**
    * **İşlevi:** Pencere geometrisi ayarlarını yönetmek için pencere açar.

  * **`show_help(self)`**
    * **İşlevi:** Yardım penceresini gösterir.

  * **`_format_time(self, seconds)`**
    * **İşlevi:** Saniye cinsinden verilen süreyi "DD:SS" (dakika:saniye) biçiminde biçimlendirip döndürür.
    * **Parametreler:**
      * `seconds`: Süre veya zaman farkı değeri (saniye cinsinden).

  * **`show_mp3_controls(self, duration_sec, filename)`**
    * **İşlevi:** Ana pencerenin alt kısmında yer alan MP3 oynatıcı kontrol panelini görünür hale getirir.
    * **Parametreler:**
      * `duration_sec`: Medya dosyasının saniye cinsinden toplam oynatma süresi.
      * `filename`: İşlenen dosyanın adı veya dosya yolu.

  * **`hide_mp3_controls(self)`**
    * **İşlevi:** MP3 oynatıcı kontrol panelini arayüzden gizler.

  * **`update_mp3_play_pause_button_state(self, paused)`**
    * **İşlevi:** MP3 oynatmanın aktif durumuna göre oynat/duraklat butonunun simgesini ve metnini günceller.
    * **Parametreler:**
      * `paused`: Medya oynatıcının duraklatılmış olup olmadığını belirten bayrak (bool).

  * **`on_mp3_play_pause(self)`**
    * **İşlevi:** MP3 kontrol panelindeki oynat/duraklat butonuna tıklandığında oynatma durumunu değiştirir.

  * **`on_mp3_stop(self)`**
    * **İşlevi:** Çalan MP3 dosyasını durdurur, başa sarar ve kontrolleri sıfırlar.

  * **`on_mp3_seek_start(self, event)`**
    * **İşlevi:** Kullanıcı MP3 ilerleme çubuğunu (slider) sürüklemeye başladığında periyodik durum güncellemelerini duraklatır.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`on_mp3_seek_end(self, event)`**
    * **İşlevi:** Kullanıcı ilerleme çubuğunu bıraktığında MP3 oynatmayı yeni konuma sarar ve periyodik güncellemeleri sürdürür.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`on_mp3_seek_user_initiated(self, value_str)`**
    * **İşlevi:** Kullanıcının ilerleme çubuğuyla belirlediği konuma doğrudan sarma işlemini uygular.
    * **Parametreler:**
      * `value_str`: Veritabanına veya ayara yazılacak dize (string) değer.

  * **`_start_mp3_polling(self)`**
    * **İşlevi:** MP3 oynatma pozisyonunu ve süresini arayüzde canlı güncellemek için periyodik zamanlayıcı döngüsünü başlatır.

  * **`_stop_mp3_polling(self)`**
    * **İşlevi:** MP3 canlı konum sorgulama döngüsünü sonlandırır.

  * **`_poll_mp3_status(self)`**
    * **İşlevi:** Oynatılan MP3'ün anlık saniyesini sorgular, ilerleme çubuğunu ve zaman etiketini günceller.

  * **`show_about(self)`**
    * **İşlevi:** Hakkında penceresini gösterir.

  * **`show_dependency_analysis(self, file_path)`**
    * **İşlevi:** Python dosyası için dependency analizi yapıp sonuçları gösterir.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`analyze_python_methods_for_path(self, file_path)`**
    * **İşlevi:** Belirtilen Python dosyası için metod analizi yapar.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

---

### [pm_constants.py](pm_constants.py)

**Modül Tanımı:** Python Program Yöneticisi - Sabitler ve Enum Tanımları.

#### `FileType` (Sınıf)

Desteklenen dosya türlerini tanımlar.

#### `EventType` (Sınıf)

Çalıştırma geçmişi olay türlerini tanımlar.

#### `ThemeColor` (Sınıf)

Tema renk anahtarlarını tanımlar.

#### `SearchMode` (Sınıf)

Arama modlarını tanımlar.

#### Bağımsız Fonksiyonlar

* **`get_file_type(file_path)`**
  * **İşlevi:** Dosya yolundan dosya türünü belirler.
  * **Parametreler:**
    * `file_path`: Dosya yolu veya dosya adı.

---

### [pm_custom_widgets.py](pm_custom_widgets.py)

**Modül Tanımı:** pm_custom_widgets.py modülü işlevsel görevleri yerine getirir.

#### `ColoredContextMenu` (Sınıf)

Renkli simgeler ve modern görünümlü context menu.

  * **`__init__(self, parent)`**
    * **İşlevi:** ColoredContextMenu sınıfını ve gerekli bileşenlerini ilklendirir.
    * **Parametreler:**
      * `parent`: Üst pencere veya taşıyıcı arayüz bileşeni referansı.

  * **`add_command(self, label, command, color, bg_color, hover_color)`**
    * **İşlevi:** Renkli komut ekler.
    * **Parametreler:**
      * `label`: Arayüz bileşeninde görüntülenecek başlık veya etiket metni.
      * `command`: Seçim veya tıklama anında tetiklenecek geri çağırım fonksiyonu.
      * `color`: Hex veya RGB formatında renk kodu (örn: "#FFCC00").
      * `bg_color`: Bileşenin veya metin alanının arka plan rengi (HEX veya renk adı).
      * `hover_color`: Fare imleci üzerine geldiğinde buton veya alana uygulanacak vurgu rengi.

  * **`add_separator(self)`**
    * **İşlevi:** Ayırıcı ekler.

  * **`popup(self, x, y)`**
    * **İşlevi:** Menüyü belirtilen koordinatlarda gösterir.
    * **Parametreler:**
      * `x`: Yatay eksendeki piksel veya nokta koordinatı.
      * `y`: Düşey eksendeki piksel veya nokta koordinatı.

  * **`clear(self)`**
    * **İşlevi:** Menü öğelerini temizler.

---

### [pm_db_manager.py](pm_db_manager.py)

**Modül Tanımı:** pm_db_manager.py modülü işlevsel görevleri yerine getirir.

#### `DatabaseManager` (Sınıf)

SQLite veritabanı işlemlerini yönetir.

  * **`__init__(self, db_path)`**
    * **İşlevi:** DatabaseManager'ı başlatır.
    * **Parametreler:**
      * `db_path`: Veritabanı dosyasının yolu.

  * **`_connect(self)`**
    * **İşlevi:** Veritabanına bağlanır.

  * **`_close(self)`**
    * **İşlevi:** Veritabanı bağlantısını kapatır.

  * **`_execute(self, query, params, fetchone, fetchall, commit)`**
    * **İşlevi:** SQL sorgularını güvenli bir şekilde çalıştırır.
    * **Parametreler:**
      * `query`: Çalıştırılacak SQL sorgu metni.
      * `params`: Fonksiyon veya SQL sorgusuna aktarılacak parametreler demeti/sözlüğü.
      * `fetchone`: Sorgudan sadece tek bir kaydın döndürülüp döndürülmeyeceğini belirten bayrak (bool).
      * `fetchall`: Sorgudan dönen tüm kayıtların alınıp alınmayacağını belirten bayrak (bool).
      * `commit`: Veritabanı sorgusu sonrasında değişikliklerin kaydedilip kaydedilmeyeceğini belirten bayrak (bool).

  * **`_create_tables(self)`**
    * **İşlevi:** Gerekli tabloları oluşturur (eğer yoksa).

  * **`get_setting(self, key, default)`**
    * **İşlevi:** Belirtilen ayar anahtarına karşılık gelen değeri "settings" tablosundan sorgular.
    * **Parametreler:**
      * `key`: Ayar, sözlük veya yapılandırma anahtarı adı.
      * `default`: Anahtar bulunamadığında döndürülecek varsayılan değer.

  * **`set_setting(self, key, value)`**
    * **İşlevi:** Belirtilen ayar anahtarını ve değerini "settings" tablosuna kaydeder veya günceller.
    * **Parametreler:**
      * `key`: Ayar, sözlük veya yapılandırma anahtarı adı.
      * `value`: Atanacak veya güncellenecek özellik değeri.

  * **`get_description(self, path)`**
    * **İşlevi:** Tek bir dosya için açıklamayı döndürür.
    * **Parametreler:**
      * `path`: Dosya yolu.

  * **`get_descriptions_batch(self, paths)`**
    * **İşlevi:** Birden fazla dosya için açıklamaları toplu olarak döndürür.
    * **Parametreler:**
      * `paths`: Dosya yollarının listesi.

  * **`set_description(self, path, description)`**
    * **İşlevi:** Dosya için açıklama kaydeder veya günceller.
    * **Parametreler:**
      * `path`: Dosya yolu.
      * `description`: Kaydedilecek açıklama. None veya boş ise açıklama silinir.

  * **`delete_description(self, path)`**
    * **İşlevi:** Dosya açıklamasını siler.
    * **Parametreler:**
      * `path`: Dosya yolu.

  * **`add_history(self, path, event_type)`**
    * **İşlevi:** Çalıştırma geçmişine yeni kayıt ekler.
    * **Parametreler:**
      * `path`: Çalıştırılan dosyanın yolu veya işlem açıklaması.
      * `event_type`: Olay türü (varsayılan: "run_normal").

  * **`get_history(self)`**
    * **İşlevi:** Tüm çalıştırma geçmişini döndürür.

  * **`get_history_batch(self, start_date, end_date, event_types, limit)`**
    * **İşlevi:** Filtrelenmiş çalıştırma geçmişini toplu olarak döndürür.
    * **Parametreler:**
      * `start_date`: Başlangıç tarihi (YYYY-MM-DD formatında).
      * `end_date`: Bitiş tarihi (YYYY-MM-DD formatında).
      * `event_types`: Filtrelenecek olay türlerinin listesi.
      * `limit`: Maksimum sonuç sayısı.

  * **`save_theme(self, name, config_dict)`**
    * **İşlevi:** Tema adını ve renk yapılandırma sözlüğünü "themes" tablosuna JSON formatında kaydeder.
    * **Parametreler:**
      * `name`: Kategori, etiket veya font gibi öğelere atanan tanımlayıcı ad.
      * `config_dict`: Yapılandırma ayarlarını barındıran veri sözlüğü.

  * **`get_theme(self, name)`**
    * **İşlevi:** Belirtilen ada sahip temanın yapılandırma sözlüğünü "themes" tablosundan okur ve ayrıştırır.
    * **Parametreler:**
      * `name`: Kategori, etiket veya font gibi öğelere atanan tanımlayıcı ad.

  * **`get_all_theme_names(self)`**
    * **İşlevi:** Veritabanında kayıtlı tüm kullanıcı temalarının isimlerini liste halinde döndürür.

  * **`delete_theme(self, name)`**
    * **İşlevi:** Belirtilen ada sahip temayı "themes" tablosundan siler.
    * **Parametreler:**
      * `name`: Kategori, etiket veya font gibi öğelere atanan tanımlayıcı ad.

  * **`get_active_theme_name(self)`**
    * **İşlevi:** Ayarlar tablosunda saklanan aktif temanın adını getirir.

  * **`set_active_theme_name(self, name)`**
    * **İşlevi:** Aktif olarak seçilen tema adını veritabanı ayarlarına kaydeder.
    * **Parametreler:**
      * `name`: Kategori, etiket veya font gibi öğelere atanan tanımlayıcı ad.

  * **`save_window_geometry(self, window_name, geometry_string)`**
    * **İşlevi:** Belirtilen pencerenin geometri (boyut ve konum) dizgisini "window_geometry" tablosuna kaydeder.
    * **Parametreler:**
      * `window_name`: Boyut ve konumu saklanacak veya okunacak pencerenin tanımlayıcı adı (örn: "main").
      * `geometry_string`: Pencere konumu ve boyutunu belirten geometri dizgesi (örn. "800x600+100+100").

  * **`get_window_geometry(self, window_name)`**
    * **İşlevi:** Pencere adına göre kaydedilmiş son geometri dizesini veritabanından sorgular.
    * **Parametreler:**
      * `window_name`: Boyut ve konumu saklanacak veya okunacak pencerenin tanımlayıcı adı (örn: "main").

  * **`delete_window_geometry(self, window_name)`**
    * **İşlevi:** Belirtilen pencereye ait kayıtlı geometri bilgisini veritabanından siler.
    * **Parametreler:**
      * `window_name`: Boyut ve konumu saklanacak veya okunacak pencerenin tanımlayıcı adı (örn: "main").

  * **`add_favorite(self, path, alias)`**
    * **İşlevi:** Verilen dosya veya klasör yolunu favoriler tablosuna zaman damgasıyla birlikte ekler.
    * **Parametreler:**
      * `path`: İşlem yapılan dosya veya dizin yolu.
      * `alias`: Favori kaydına veya kısayola atanan kullanıcı tanımlı özel takma ad.

  * **`remove_favorite(self, path)`**
    * **İşlevi:** Belirtilen yolu favoriler tablosundan siler.
    * **Parametreler:**
      * `path`: İşlem yapılan dosya veya dizin yolu.

  * **`get_favorites(self)`**
    * **İşlevi:** Favorilere eklenmiş tüm kayıtları sıralama indeksi ve eklenme tarihine göre döndürür.

  * **`is_favorite(self, path)`**
    * **İşlevi:** Verilen dosya yolunun favoriler tablosunda bulunup bulunmadığını kontrol eder (bool).
    * **Parametreler:**
      * `path`: İşlem yapılan dosya veya dizin yolu.

  * **`update_favorite_alias(self, path, alias)`**
    * **İşlevi:** Favori kaydına atanmış kullanıcı takma adını (alias) günceller.
    * **Parametreler:**
      * `path`: İşlem yapılan dosya veya dizin yolu.
      * `alias`: Favori kaydına veya kısayola atanan kullanıcı tanımlı özel takma ad.

  * **`update_favorites_order(self, ordered_paths)`**
    * **İşlevi:** Verilen yolların listesine göre favorilerin order_index'ini günceller.
    * **Parametreler:**
      * `ordered_paths`: Sıralanmış dosya yolları listesi.

  * **`_migrate_favorites_order_index(self)`**
    * **İşlevi:** Mevcut favorilere order_index atar (eğer NULL ise).

  * **`get_compression_exclusion(self, folder_path)`**
    * **İşlevi:** Belirli bir klasör için kaydedilmiş exclusion pattern'ini döndürür.
    * **Parametreler:**
      * `folder_path`: Hedef klasörün dosya sistemindeki tam yolu.

  * **`set_compression_exclusion(self, folder_path, exclusion_pattern)`**
    * **İşlevi:** Belirli bir klasör için exclusion pattern'ini kaydeder veya günceller.
    * **Parametreler:**
      * `folder_path`: Hedef klasörün dosya sistemindeki tam yolu.
      * `exclusion_pattern`: Dışlama işlemlerinde kullanılan glob veya regex filtre deseni.

  * **`get_global_exclusion_list(self)`**
    * **İşlevi:** Program genelinde uygulanacak hariç tutma listesini döndürür.

  * **`set_global_exclusion_list(self, exclusion_list)`**
    * **İşlevi:** Program genelinde uygulanacak hariç tutma listesini kaydeder.
    * **Parametreler:**
      * `exclusion_list`: İşleme dahil edilmeyecek dosya ve klasör isimlerinin listesi.

  * **`__del__(self)`**
    * **İşlevi:** DatabaseManager nesnesi bellekten silinirken açık olan SQLite bağlantısını güvenle kapatır.

---

### [pm_exclusion_utils.py](pm_exclusion_utils.py)

**Modül Tanımı:** Exclusion Utils - Merkezi Hariç Tutma Yardımcı Modülü.

#### `ExclusionManager` (Sınıf)

Hariç tutma pattern'lerini yöneten merkezi sınıf.

  * **`__init__(self, exclusion_string)`**
    * **İşlevi:** ExclusionManager başlatıcı.
    * **Parametreler:**
      * `exclusion_string`: Virgülle ayrılmış exclusion pattern'leri.

  * **`_parse_patterns(self)`**
    * **İşlevi:** Exclusion pattern'lerini klasör ve dosya pattern'lerine ayırır.

  * **`should_exclude_dir(self, dir_name)`**
    * **İşlevi:** Klasörün hariç tutulup tutulmayacağını kontrol eder.
    * **Parametreler:**
      * `dir_name`: Klasör adı (sadece isim, yol değil).

  * **`should_exclude_file(self, file_name)`**
    * **İşlevi:** Dosyanın sadece dosya adına göre hariç tutulup tutulmayacağını kontrol eder.
    * **Parametreler:**
      * `file_name`: Dosya adı (sadece isim, yol değil).

  * **`is_file_excluded(self, file_name, file_path, root_folder)`**
    * **İşlevi:** Dosyanın hariç tutulup tutulmayacağını tam olarak kontrol eder.
    * **Parametreler:**
      * `file_name`: Dosya adı.
      * `file_path`: Dosyanın tam yolu.
      * `root_folder`: Ana klasör yolu (göreceli yol hesabı için).

  * **`count_files_in_dir(self, dir_path)`**
    * **İşlevi:** Belirtilen klasördeki toplam dosya sayısını döndürür.
    * **Parametreler:**
      * `dir_path`: Klasör yolu.

  * **`get_debug_info(self)`**
    * **İşlevi:** Debug bilgilerini döndürür.

  * **`has_patterns(self)`**
    * **İşlevi:** Pattern tanımlanmış mı kontrol eder.

  * **`__repr__(self)`**
    * **İşlevi:** ExclusionManager örneğinin geçerli hariç tutma kurallarını özetleyen biçimli dize temsilini döndürür.

---

### [pm_execution_manager.py](pm_execution_manager.py)

**Modül Tanımı:** pm_execution_manager.py modülü işlevsel görevleri yerine getirir.

#### `ExecutionManager` (Sınıf)

ExecutionManager sınıfı, ilgili işlevleri ve süreçleri yönetir.

  * **`__init__(self, app_instance)`**
    * **İşlevi:** ExecutionManager sınıfını ve gerekli bileşenlerini ilklendirir.

  * **`_initialize_pygame_audio(self)`**
    * **İşlevi:** Initializes Pygame and its mixer if not already initialized.

  * **`run_python_file(self, file_path, source)`**
    * **İşlevi:** Belirtilen Python dosyasını çalıştırır ve hataları yakalar.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.
      * `source`: İşlem kaynağı veya kaynak kod metni.

  * **`run_executable_file(self, file_path, source)`**
    * **İşlevi:** Belirtilen çalıştırılabilir dosyayı (.exe) çalıştırır.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.
      * `source`: İşlem kaynağı veya kaynak kod metni.

  * **`open_file_with_default_app(self, file_path)`**
    * **İşlevi:** Belirtilen dosyayı işletim sisteminin varsayılan uygulamasıyla açar.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_get_mp3_duration(self, file_path)`**
    * **İşlevi:** MP3 dosyasının süresini saniye cinsinden döndürür.
    * **Parametreler:**
      * `file_path`: MP3 dosyasının yolu.

  * **`play_mp3_file(self, file_path)`**
    * **İşlevi:** Plays the specified MP3 file.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`toggle_mp3_play_pause(self)`**
    * **İşlevi:** Arka planda çalan ses dosyasını duraklatır veya duraklatılmışsa oynatmaya devam eder.

  * **`stop_mp3(self)`**
    * **İşlevi:** MP3 oynatıcı alt sürecini veya ses akışını tamamen durdurur.

  * **`seek_mp3(self, position_seconds)`**
    * **İşlevi:** Oynatılan ses dosyasını saniye cinsinden verilen konuma sarar.
    * **Parametreler:**
      * `position_seconds`: Medya dosyasında atlanacak hedef saniye konumu (float/int).

  * **`get_mp3_current_time_sec(self)`**
    * **İşlevi:** MP3 dosyasının o an çalınmakta olan saniye değerini döndürür.

  * **`is_mp3_still_busy(self)`**
    * **İşlevi:** MP3 çalıcının halen ses üretip üretmediğini (meşgul olup olmadığını) denetler.

---

### [pm_favorites_manager.py](pm_favorites_manager.py)

**Modül Tanımı:** pm_favorites_manager.py modülü işlevsel görevleri yerine getirir.

#### `FavoritesManager` (Sınıf)

Favori dosyaların yönetimini sağlar.

  * **`__init__(self, app_instance)`**
    * **İşlevi:** FavoritesManager'ı başlatır.

  * **`_populate_favorites_list(self)`**
    * **İşlevi:** Favoriler listesini (Treeview) doldurur.

  * **`_show_favorites_panel(self)`**
    * **İşlevi:** Favoriler panelini gösterir.

  * **`_hide_favorites_panel(self)`**
    * **İşlevi:** Favoriler panelini gizler.

  * **`_toggle_favorites_panel(self)`**
    * **İşlevi:** Favoriler panelinin görünürlüğünü değiştirir.

  * **`_add_to_favorites(self, file_path)`**
    * **İşlevi:** Bir dosyayı favorilere ekler.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_remove_from_favorites(self, file_path)`**
    * **İşlevi:** Bir dosyayı favorilerden kaldırır.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_edit_favorite_alias(self, file_path)`**
    * **İşlevi:** Favori bir dosyanın takma adını düzenler.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_show_favorites_context_menu(self, event)`**
    * **İşlevi:** Favoriler listesinde sağ tıklandığında içerik menüsünü gösterir.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`_on_favorite_double_click(self, event)`**
    * **İşlevi:** Favoriler listesindeki bir dosyaya çift tıklandığında çalıştırır.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`_move_favorite_up(self)`**
    * **İşlevi:** Seçili favoriyi listede bir yukarı taşır.

  * **`_move_favorite_down(self)`**
    * **İşlevi:** Seçili favoriyi listede bir aşağı taşır.

  * **`_move_favorite_selected_item(self, direction)`**
    * **İşlevi:** Seçili favoriyi belirtilen yönde taşır.
    * **Parametreler:**
      * `direction`: Arama veya gezinme yönü ("forward" / "backward").

---

### [pm_file_browser.py](pm_file_browser.py)

**Modül Tanımı:** pm_file_browser.py modülü işlevsel görevleri yerine getirir.

#### `FileBrowser` (Sınıf)

Dosya tarayıcı ve klasör gezinme yöneticisi.

  * **`__init__(self, app_instance)`**
    * **İşlevi:** FileBrowser'ı başlatır.

  * **`populate_tree(self, start_path)`**
    * **İşlevi:** Klasör ağacını belirtilen yoldan başlayarak doldurur.
    * **Parametreler:**
      * `start_path`: Gezginin veya taramanın başlayacağı başlangıç dizin yolu.

  * **`_populate_node_children(self, parent_node, parent_path)`**
    * **İşlevi:** Bir düğümün alt klasörlerini ağaca ekler (lazy loading için).
    * **Parametreler:**
      * `parent_node`: Hiyerarşik ağaçta üst (ebeveyn) düğümün kimliği.
      * `parent_path`: Hedef öğenin bulunduğu üst dizin yolu.

  * **`on_node_expand(self, event)`**
    * **İşlevi:** Bir klasör düğümü genişletildiğinde alt klasörleri yükler.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`on_tree_select(self, event)`**
    * **İşlevi:** Ağaçta bir klasör seçildiğinde dosya listesini günceller.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`setup_file_list_colors(self)`**
    * **İşlevi:** Dosya listesi için dosya türüne göre renk ayarlarını yapar.

  * **`format_file_size(size_bytes)`**
    * **İşlevi:** Dosya boyutunu uygun birimle (KB, MB, GB) formatlı string olarak döndürür.
    * **Parametreler:**
      * `size_bytes`: Dosya veya bellek boyutu (bayt cinsinden int).

  * **`populate_file_list(self, folder_path)`**
    * **İşlevi:** Belirtilen klasördeki Python dosyalarını sağ bölmede listeler.
    * **Parametreler:**
      * `folder_path`: Hedef klasörün dosya sistemindeki tam yolu.

  * **`select_folder(self)`**
    * **İşlevi:** Kullanıcının yeni bir ana klasör seçmesini sağlar.

  * **`show_zip_contents(self, zip_file_path)`**
    * **İşlevi:** Belirtilen ZIP dosyasının içeriğini yeni bir pencerede gösterir.
    * **Parametreler:**
      * `zip_file_path`: Açılacak veya incelenecek ZIP arşiv dosyasının tam yolu.

  * **`go_to_file(self, file_path)`**
    * **İşlevi:** Seçili dosyanın bulunduğu klasörü dosya gezgininde açar.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`edit_description(self, file_path, item_id)`**
    * **İşlevi:** Seçili dosyanın açıklamasını düzenlemek için dialog açar.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.
      * `item_id`: Treeview veya liste bileşenindeki hedef öğenin benzersiz kimlik belirteci.

  * **`rename_selected_file(self, old_file_path, item_id, file_type_hint)`**
    * **İşlevi:** Seçili dosyayı (ZIP) yeniden adlandırır.
    * **Parametreler:**
      * `old_file_path`: Yeniden adlandırılacak veya taşınacak eski dosya yolu.
      * `item_id`: Treeview veya liste bileşenindeki hedef öğenin benzersiz kimlik belirteci.
      * `file_type_hint`: Dosyanın tipini belirten ipucu dizgisi (örn. "python", "markdown").

  * **`delete_file(self, file_path, item_id)`**
    * **İşlevi:** Seçili dosyayı onay alarak siler.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.
      * `item_id`: Treeview veya liste bileşenindeki hedef öğenin benzersiz kimlik belirteci.

  * **`on_file_delete_key(self, event)`**
    * **İşlevi:** Dosya listesinde DELETE tuşuna basıldığında seçili dosyayı siler.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

---

### [pm_history_manager.py](pm_history_manager.py)

**Modül Tanımı:** pm_history_manager.py modülü işlevsel görevleri yerine getirir.

#### `HistoryManager` (Sınıf)

HistoryManager sınıfı, ilgili işlevleri ve süreçleri yönetir.

  * **`__init__(self, app_instance)`**
    * **İşlevi:** HistoryManager sınıfını ve gerekli bileşenlerini ilklendirir.

  * **`show_history(self)`**
    * **İşlevi:** Çalıştırma geçmişini yeni bir pencerede gösterir.

  * **`_on_stats_closing(self, window_obj, window_key, tree_widget, tree_col_setting_key)`**
    * **İşlevi:** İstatistik penceresi kapatılırken geometri ve sütun genişliklerini kaydeder.
    * **Parametreler:**
      * `window_obj`: Tkinter Toplevel veya Tk pencere nesnesi referansı.
      * `window_key`: Veritabanında pencere geometrisini tanımlayan benzersiz anahtar.
      * `tree_widget`: Treeview ağaç arayüz bileşeni referansı.
      * `tree_col_setting_key`: Sütun genişlik ayarlarının veritabanında saklandığı ayar anahtarı.

  * **`_show_history_statistics(self, history_data, show_run, show_compress, show_zip_extraction, show_search, show_rename, show_open_default, show_play_mp3, show_analysis, show_python_editor)`**
    * **İşlevi:** Geçmiş işlem istatistiklerini gösteren bir pencere açar.
    * **Parametreler:**
      * `history_data`: Çalıştırma geçmişi kayıtlarını içeren veri listesi veya sözlüğü.
      * `show_run`: Menüde dosyayı çalıştırma seçeneğinin gösterilme bayrağı (bool).
      * `show_compress`: Menüde ZIP sıkıştırma seçeneğinin gösterilme bayrağı (bool).
      * `show_zip_extraction`: Menüde ZIP çıkarma seçeneğinin gösterilme bayrağı (bool).
      * `show_search`: Menüde arama yapma seçeneğinin gösterilme bayrağı (bool).
      * `show_rename`: Menüde yeniden adlandırma seçeneğinin gösterilme bayrağı (bool).
      * `show_open_default`: Menüde varsayılan uygulama ile açma seçeneğinin gösterilme bayrağı (bool).
      * `show_play_mp3`: Menüde MP3 çalma seçeneğinin gösterilip gösterilmeyeceğini belirten bayrak (bool).
      * `show_analysis`: Menüde kod analizi seçeneğinin gösterilip gösterilmeyeceğini belirleyen bayrak (bool).
      * `show_python_editor`: Menüde Python editöründe açma seçeneğinin gösterilme bayrağı (bool).

---

### [pm_icon_loader.py](pm_icon_loader.py)

**Modül Tanımı:** pm_icon_loader.py modülü işlevsel görevleri yerine getirir.

#### Bağımsız Fonksiyonlar

* **`_load_icon(icon_path, icon_name_for_log)`**
  * **İşlevi:** Belirli bir ikonu yükler ve PhotoImage nesnesini döndürür.
  * **Parametreler:**
    * `icon_path`: Yüklenecek ikon dosyasının tam dosya yolu.
    * `icon_name_for_log`: Günlük kaydına yazılacak ikon tanıtıcı adı.

* **`load_all_icons(base_path)`**
  * **İşlevi:** Tüm uygulama ikonlarını yükler ve bir sözlük olarak döndürür.
  * **Parametreler:**
    * `base_path`: Temel referans dizin veya dosya yolu.

---

### [pm_metod_analiz.py](pm_metod_analiz.py)

**Modül Tanımı:** pm_metod_analiz.py modülü işlevsel görevleri yerine getirir.

#### `MethodAnalyzer` (Sınıf)

MethodAnalyzer sınıfı, ilgili işlevleri ve süreçleri yönetir.

  * **`__init__(self, app_instance)`**
    * **İşlevi:** MethodAnalyzer sınıfını ve gerekli bileşenlerini ilklendirir.

  * **`_is_excluded_method(self, method_name, method_info)`**
    * **İşlevi:** Metodun analiz dışında bırakılıp bırakılmayacağını kontrol eder.
    * **Parametreler:**
      * `method_name`: Analiz edilen, aranan veya çağrılan metodun adı.
      * `method_info`: Metot adı, parametreleri ve docstring ayrıntılarını içeren veri sözlüğü.

  * **`_get_exclusion_reason(self, method_name, method_info)`**
    * **İşlevi:** Metodun neden hariç tutulduğunun açıklamasını döndürür.
    * **Parametreler:**
      * `method_name`: Analiz edilen, aranan veya çağrılan metodun adı.
      * `method_info`: Metot adı, parametreleri ve docstring ayrıntılarını içeren veri sözlüğü.

  * **`analyze_file(self, file_path)`**
    * **İşlevi:** Belirtilen Python dosyasını ve import zincirini analiz eder.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_reset_analysis_data(self)`**
    * **İşlevi:** Analiz verilerini sıfırla.

  * **`_find_project_python_files(self, project_dir)`**
    * **İşlevi:** Proje klasöründeki tüm Python dosyalarını bulur.
    * **Parametreler:**
      * `project_dir`: Analiz edilen Python projesinin ana çalışma dizini.

  * **`_analyze_single_file(self, file_path)`**
    * **İşlevi:** Tek bir Python dosyasını analiz eder.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_search_method_occurrences_in_project(self)`**
    * **İşlevi:** Projedeki tüm Python dosyalarında metod geçişlerini arar.

  * **`_search_method_occurrences_in_analyzed_files(self)`**
    * **İşlevi:** Analiz edilen dosyalarda metod geçişlerini arar.

  * **`_search_method_in_file(self, method_name, file_path)`**
    * **İşlevi:** Belirtilen dosyada metod ismini arar.
    * **Parametreler:**
      * `method_name`: Analiz edilen, aranan veya çağrılan metodun adı.
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_is_method_usage(self, line, method_name)`**
    * **İşlevi:** Satırda metodun gerçekten kullanılıp kullanılmadığını kontrol eder.
    * **Parametreler:**
      * `line`: İncelenen veya işlenen kaynak kod satırı metni.
      * `method_name`: Analiz edilen, aranan veya çağrılan metodun adı.

  * **`_find_local_imports(self, file_path, visited_files, base_dir)`**
    * **İşlevi:** Dosyanın import ettiği yerel Python dosyalarını recursive olarak bulur.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.
      * `visited_files`: Döngüsel içe aktarmaları engellemek için kaydedilen taranmış dosyalar kümesi (set).
      * `base_dir`: Taramaların ve göreli dosya yollarının temel aldığı kök çalışma dizini.

  * **`_resolve_local_import(self, module_name, file_dir, base_dir)`**
    * **İşlevi:** Import adını dosya yoluna çevirir.
    * **Parametreler:**
      * `module_name`: İncelenen veya başvurulan Python modülünün adı.
      * `file_dir`: Dosyanın yer aldığı üst dizin yolu.
      * `base_dir`: Taramaların ve göreli dosya yollarının temel aldığı kök çalışma dizini.

  * **`_find_unused_methods(self)`**
    * **İşlevi:** Tanımlı olduğu halde kullanılmayan metodları bulur.

  * **`get_duplicate_methods(self)`**
    * **İşlevi:** Aynı isimli metodları döndürür.

  * **`show_method_occurrences(self, method_name, highlight_file)`**
    * **İşlevi:** Belirtilen metodun geçtiği tüm yerleri gösteren pencere açar.
    * **Parametreler:**
      * `method_name`: Analiz edilen, aranan veya çağrılan metodun adı.
      * `highlight_file`: Arayüzde veya listede vurgulanacak dosyanın yolu.

  * **`_refresh_method_search(self, method_name, tree)`**
    * **İşlevi:** Metod aramasını yeniler (uyumluluk köprüsü).
    * **Parametreler:**
      * `method_name`: Analiz edilen, aranan veya çağrılan metodun adı.
      * `tree`: Tkinter ttk.Treeview ağaç bileşeni referansı.

  * **`_is_main_file(self, file_path)`**
    * **İşlevi:** Dosyanın projenin ana dosyası olup olmadığını kontrol eder.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_find_project_main_files(self, project_dir)`**
    * **İşlevi:** Projedeki potansiyel ana dosyaları bulur.
    * **Parametreler:**
      * `project_dir`: Analiz edilen Python projesinin ana çalışma dizini.

  * **`show_analysis_window(self, file_path)`**
    * **İşlevi:** Analiz sonuçlarını gösteren pencereyi açar.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_show_project_main_files(self, current_file_path)`**
    * **İşlevi:** Projedeki tüm ana dosyaları gösteren pencere açar.
    * **Parametreler:**
      * `current_file_path`: Üzerinde çalışılan veya düzenleyicide açık olan dosyanın tam yolu.

  * **`_show_excluded_methods(self, file_path)`**
    * **İşlevi:** Hariç tutulan metodları gösteren pencere açar.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_create_duplicate_methods_tab(self, parent)`**
    * **İşlevi:** Aynı isimli metodlar sekmesi.
    * **Parametreler:**
      * `parent`: Üst pencere veya taşıyıcı arayüz bileşeni referansı.

  * **`_create_unused_methods_tab(self, parent)`**
    * **İşlevi:** Kullanılmayan metodlar sekmesi.
    * **Parametreler:**
      * `parent`: Üst pencere veya taşıyıcı arayüz bileşeni referansı.

  * **`_create_all_methods_tab(self, parent)`**
    * **İşlevi:** Tüm metodlar sekmesi.
    * **Parametreler:**
      * `parent`: Üst pencere veya taşıyıcı arayüz bileşeni referansı.

---

### [pm_operations.py](pm_operations.py)

**Modül Tanımı:** pm_operations.py modülü işlevsel görevleri yerine getirir.

#### Bağımsız Fonksiyonlar

* **`_compression_progress_reporter(stop_event, current_folder_ref)`**
  * **İşlevi:** Her 5 saniyede bir terminale hangi klasörün sıkıştırıldığını yazar.
  * **Parametreler:**
    * `stop_event`: İş parçacığını güvenli biçimde sonlandırmak için kullanılan threading.Event bayrağı.
    * `current_folder_ref`: Dosya gezgininde o anda seçili olan klasör referansı.

* **`_compression_esc_monitor(stop_event, cancel_event, current_folder_ref)`**
  * **İşlevi:** ESC tuşunu izler; basılırsa terminalde iptal sorusunu sorar.
  * **Parametreler:**
    * `stop_event`: İş parçacığını güvenli biçimde sonlandırmak için kullanılan threading.Event bayrağı.
    * `cancel_event`: İşlemin kullanıcı tarafından iptal edilip edilmediğini denetleyen threading.Event nesnesi.
    * `current_folder_ref`: Dosya gezgininde o anda seçili olan klasör referansı.

* **`perform_compression_in_thread(app_instance, abs_source_folder_path, include_subfolders, abs_zip_file_path, normcase_abs_zip_file_path, abs_backup_dir_path, normcase_abs_backup_dir_path, folder_name, backup_dir_name, file_pattern, exclusion_pattern, cancel_event)`**
  * **İşlevi:** Sıkıştırma işlemini ayrı bir iş parçacığında gerçekleştirir.
  * **Parametreler:**
    * `abs_source_folder_path`: Sıkıştırılacak kaynak klasörün tam (mutlak) dosya yolu.
    * `include_subfolders`: İşlemin alt klasörleri kapsayıp kapsamayacağını belirten bayrak (bool).
    * `abs_zip_file_path`: Oluşturulan veya açılan ZIP arşiv dosyasının tam dosya yolu.
    * `normcase_abs_zip_file_path`: Küçük/büyük harf uyumu normalize edilmiş mutlak ZIP dosyası yolu.
    * `abs_backup_dir_path`: Yedekleme klasörünün tam (mutlak) dosya yolu.
    * `normcase_abs_backup_dir_path`: Küçük/büyük harf uyumu normalize edilmiş mutlak yedekleme dizini yolu.
    * `folder_name`: İşlem yapılacak veya arşivlenecek klasörün adı.
    * `backup_dir_name`: Oluşturulacak veya hedeflenen yedekleme klasörünün adı.
    * `file_pattern`: Dahil edilecek dosya uzantı veya arama deseni (örn. "*.py").
    * `exclusion_pattern`: Dışlama işlemlerinde kullanılan glob veya regex filtre deseni.
    * `cancel_event`: İşlemin kullanıcı tarafından iptal edilip edilmediğini denetleyen threading.Event nesnesi.

* **`perform_exe_conversion_in_thread(app_instance, py_file_path, pyinstaller_executable)`**
  * **İşlevi:** PyInstaller kullanarak .py dosyasını .exe'ye çevirir.
  * **Parametreler:**
    * `py_file_path`: İşlem yapılacak Python kaynak dosyasının yolu.
    * `pyinstaller_executable`: Sistemde kurulu PyInstaller çalıştırılabilir dosya yolu.

* **`perform_search_in_thread_OLD(app_instance, pattern, root_folder)`**
  * **İşlevi:** Belirtilen desene göre dosyaları arar.
  * **Parametreler:**
    * `pattern`: Eşleştirme veya filtrelemede kullanılan desen (glob/regex).
    * `root_folder`: Arama veya taramanın başlatıldığı kök dizin yolu.

* **`perform_search_in_thread(app, search_pattern, search_root_folder, file_size, size_operator, search_in_excluded)`**
  * **İşlevi:** Dosya aramayı thread içinde gerçekleştirir ve dosya boyutu filtresi uygular.
  * **Parametreler:**
    * `search_pattern`: Aranacak dosya adı veya içerik filtreleme deseni.
    * `search_root_folder`: Arama sürecinin başlatıldığı temel kök klasör yolu.
    * `file_size`: Dosyanın bayt cinsinden boyutu (int).
    * `size_operator`: Boyut filtrelemesinde kullanılan karşılaştırma işleci ("<", ">", "<=", ">=").
    * `search_in_excluded`: True ise hariç tutulan klasör ve dosyalarda da arar.

* **`perform_word_search_in_thread(app, search_word, search_root_folder, file_size, size_operator, search_in_excluded)`**
  * **İşlevi:** Kelime aramayı thread içinde gerçekleştirir ve dosya boyutu filtresi uygular.
  * **Parametreler:**
    * `search_word`: Dosyaların içinde taranan hedef kelime.
    * `search_root_folder`: Arama sürecinin başlatıldığı temel kök klasör yolu.
    * `file_size`: Dosyanın bayt cinsinden boyutu (int).
    * `size_operator`: Boyut filtrelemesinde kullanılan karşılaştırma işleci ("<", ">", "<=", ">=").
    * `search_in_excluded`: True ise hariç tutulan klasör ve dosyalarda da arar.

---

### [pm_aux_dialogs.py](pm_aux_dialogs.py)

**Modül Tanımı:** pm_aux_dialogs.py modülü işlevsel görevleri yerine getirir.

#### Bağımsız Fonksiyonlar

* **`show_json_viewer(app, file_path)`**
  * **İşlevi:** JSON dosyasını formatlı olarak gösteren pencere açar.
  * **Parametreler:**
    * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

* **`format_file_size(size_bytes)`**
  * **İşlevi:** Dosya boyutunu uygun birimle (KB, MB, GB) formatlı string olarak döndürür.
  * **Parametreler:**
    * `size_bytes`: Dosya veya bellek boyutu (bayt cinsinden int).

* **`show_folder_properties(app, folder_path)`**
  * **İşlevi:** Klasör özelliklerini (Python, HTML, ZIP ve MD dosya istatistikleri dahil) hesaplar ve bir bilgi penceresinde görüntüler.
  * **Parametreler:**
    * `app`: Ana uygulama penceresi (`App`) örneği.
    * `folder_path`: Hedef klasörün dosya sistemindeki tam yolu.

* **`open_window_settings_dialog(app)`**
  * **İşlevi:** Pencere geometrisi ayarlarını yönetmek için pencere açar.

* **`apply_saved_sash_position(app, manage_visibility)`**
  * **İşlevi:** Kaydedilmiş PanedWindow splitter konumunu uygular.
  * **Parametreler:**
    * `manage_visibility`: Bileşen görünürlüğünün otomatik ayarlanıp ayarlanmayacağını belirten bayrak (bool).

* **`apply_sash_positions_after_delay(app, sash_info)`**
  * **İşlevi:** Kısa bir gecikmeden sonra sash pozisyonlarını uygular.
  * **Parametreler:**
    * `sash_info`: PanedWindow ayraç (sash) konumu ve boyut bilgilerini tutan demet/sözlük.

* **`sort_file_list_by_column(app, column_id)`**
  * **İşlevi:** Dosya listesini belirtilen sütuna göre sıralar.
  * **Parametreler:**
    * `column_id`: Treeview veya tablodaki hedef sütunun tanımlayıcı kimliği.

* **`update_file_list_header_indicators(app)`**
  * **İşlevi:** Dosya listesi başlıklarındaki sıralama göstergelerini günceller.

---

### [pm_context_menus.py](pm_context_menus.py)

**Modül Tanımı:** pm_context_menus.py modülü işlevsel görevleri yerine getirir.

#### Bağımsız Fonksiyonlar

* **`show_file_context_menu(app, event)`**
  * **İşlevi:** Dosya listesinde sağ tıklandığında içerik menüsünü gösterir.
  * **Parametreler:**
    * `event`: Tkinter fare veya klavye olay nesnesi (Event).

* **`show_dir_context_menu(app, event)`**
  * **İşlevi:** Klasör ağacında sağ tıklandığında içerik menüsünü gösterir.
  * **Parametreler:**
    * `event`: Tkinter fare veya klavye olay nesnesi (Event).

* **`create_right_click_menu_DEPRECATED(app, tree)`**
  * **İşlevi:** Dosya listesi için sağ tık menüsü oluşturur.
  * **Parametreler:**
    * `tree`: Tkinter ttk.Treeview ağaç bileşeni referansı.

---

### [pm_dependency_dialog.py](pm_dependency_dialog.py)

**Modül Tanımı:** pm_dependency_dialog.py modülü işlevsel görevleri yerine getirir.

#### `DependencyAnalysisDialog` (Sınıf)

Python dosyası için dependency analizi yapıp sonuçları 4 sekmeli bir pencerede gösteren sınıf.

  * **`__init__(self, app, file_path)`**
    * **İşlevi:** DependencyAnalysisDialog sınıfını ve gerekli bileşenlerini ilklendirir.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_start_analysis(self)`**
    * **İşlevi:** Proje bağımlılıklarını taramak ve eksik paketleri tespit etmek üzere arka plan iş parçacığını başlatır.

  * **`_show_dependency_analysis_results(self, file_path, results, project_files)`**
    * **İşlevi:** Dependency analizi sonuçlarını 4 sekmeli bir pencerede gösterir.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.
      * `results`: Arama, analiz veya çalıştırma işlemlerinden elde edilen sonuçlar listesi.
      * `project_files`: Projeye dahil olan Python kaynak dosyalarının listesi.

  * **`_create_summary_tab(self, parent, results, project_files)`**
    * **İşlevi:** Özet sekmesini oluşturur.
    * **Parametreler:**
      * `parent`: Üst pencere veya taşıyıcı arayüz bileşeni referansı.
      * `results`: Arama, analiz veya çalıştırma işlemlerinden elde edilen sonuçlar listesi.
      * `project_files`: Projeye dahil olan Python kaynak dosyalarının listesi.

  * **`_create_installed_packages_tab(self, parent, results)`**
    * **İşlevi:** Yüklü paketler sekmesini oluşturur.
    * **Parametreler:**
      * `parent`: Üst pencere veya taşıyıcı arayüz bileşeni referansı.
      * `results`: Arama, analiz veya çalıştırma işlemlerinden elde edilen sonuçlar listesi.

  * **`_create_missing_packages_tab(self, parent, results)`**
    * **İşlevi:** Eksik paketler sekmesini oluşturur.
    * **Parametreler:**
      * `parent`: Üst pencere veya taşıyıcı arayüz bileşeni referansı.
      * `results`: Arama, analiz veya çalıştırma işlemlerinden elde edilen sonuçlar listesi.

  * **`_create_requirements_tab(self, parent, results, project_dir)`**
    * **İşlevi:** Requirements.txt sekmesini oluşturur.
    * **Parametreler:**
      * `parent`: Üst pencere veya taşıyıcı arayüz bileşeni referansı.
      * `results`: Arama, analiz veya çalıştırma işlemlerinden elde edilen sonuçlar listesi.
      * `project_dir`: Analiz edilen Python projesinin ana çalışma dizini.

  * **`_copy_to_clipboard(self, text)`**
    * **İşlevi:** Metni panoya kopyalar.
    * **Parametreler:**
      * `text`: İşlenecek, gösterilecek veya aranacak metin içeriği.

  * **`_save_requirements_file(self, project_dir, requirements)`**
    * **İşlevi:** Requirements.txt dosyasını kaydeder.
    * **Parametreler:**
      * `project_dir`: Analiz edilen Python projesinin ana çalışma dizini.
      * `requirements`: Projenin bağımlılık gereksinimlerini listeleyen veri yapısı veya metin.

---

### [pm_editor_autocomplete.py](pm_editor_autocomplete.py)

**Modül Tanımı:** pm_editor_autocomplete.py modülü işlevsel görevleri yerine getirir.

#### `EditorAutocomplete` (Sınıf)

Python kod editörü için otomatik tamamlama (Autocomplete) yöneticisi.

  * **`__init__(self, editor)`**
    * **İşlevi:** EditorAutocomplete sınıfını ve gerekli bileşenlerini ilklendirir.
    * **Parametreler:**
      * `editor`: PythonEditor örneği veya metin düzenleyici referansı.

  * **`setup(self)`**
    * **İşlevi:** Otomatik tamamlama olaylarını ayarlar.

  * **`_on_focus_out(self, event)`**
    * **İşlevi:** Focus kaybedildiğinde autocomplete'i akıllıca yönetir.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`_delayed_hide_check(self)`**
    * **İşlevi:** Gecikmiş kontrol - focus hala dışarıdaysa kapat.

  * **`_trigger_autocomplete(self, event)`**
    * **İşlevi:** Ctrl+Space ile autocomplete'i manuel tetikler.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`on_key_release(self, event)`**
    * **İşlevi:** Tuş bırakıldığında otomatik tamamlama kontrol et ve satır numaralarını güncelle.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`show_autocomplete(self)`**
    * **İşlevi:** Otomatik tamamlama penceresini gösterir.

  * **`fallback_suggestions(self)`**
    * **İşlevi:** Jedi hata verirse basit öneriler sunar.

  * **`create_autocomplete_window(self)`**
    * **İşlevi:** Otomatik tamamlama penceresini oluşturur ve olayları yönetir.

  * **`_clear_selecting_flag(self)`**
    * **İşlevi:** Seçim flag'ini temizler.

  * **`_apply_listbox_selection(self, listbox)`**
    * **İşlevi:** Listbox'ta seçili öğeyi uygular.
    * **Parametreler:**
      * `listbox`: Tkinter Listbox bileşeni referansı.

  * **`insert_completion(self, listbox)`**
    * **İşlevi:** Seçilen tamamlamayı editöre ekler.
    * **Parametreler:**
      * `listbox`: Tkinter Listbox bileşeni referansı.

  * **`hide_autocomplete(self, event)`**
    * **İşlevi:** Otomatik tamamlama penceresini gizle ve geçici binding'leri temizle.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

---

### [pm_editor_dialogs.py](pm_editor_dialogs.py)

**Modül Tanımı:** pm_editor_dialogs.py modülü işlevsel görevleri yerine getirir.

#### `FindDialog` (Sınıf)

Metin arama penceresi.

  * **`__init__(self, editor)`**
    * **İşlevi:** FindDialog sınıfını ve gerekli bileşenlerini ilklendirir.
    * **Parametreler:**
      * `editor`: PythonEditor örneği veya metin düzenleyici referansı.

  * **`_on_close(self)`**
    * **İşlevi:** Pencere kapatıldığında renklendirmeyi kaldır.

  * **`_setup_ui(self)`**
    * **İşlevi:** Arayüzü oluştur.

  * **`_find_next(self)`**
    * **İşlevi:** Sonraki eşleşmeyi bul.

  * **`_find_all_highlight(self)`**
    * **İşlevi:** Tüm eşleşen satırları renklendir.

  * **`_on_result_double_click(self, event)`**
    * **İşlevi:** Liste öğesine çift tıklanınca ilgili satıra git.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

#### `FindReplaceDialog` (Sınıf)

Bul ve değiştir penceresi.

  * **`__init__(self, editor)`**
    * **İşlevi:** FindReplaceDialog sınıfını ve gerekli bileşenlerini ilklendirir.
    * **Parametreler:**
      * `editor`: PythonEditor örneği veya metin düzenleyici referansı.

  * **`_setup_ui(self)`**
    * **İşlevi:** Arayüzü oluştur.

  * **`_find_next(self)`**
    * **İşlevi:** Sonraki eşleşmeyi bul.

  * **`_replace(self)`**
    * **İşlevi:** Seçili metni değiştir.

  * **`_replace_all(self)`**
    * **İşlevi:** Tüm eşleşmeleri değiştir.

#### `FontDialog` (Sınıf)

Yazı tipi seçim penceresi.

  * **`__init__(self, editor)`**
    * **İşlevi:** FontDialog sınıfını ve gerekli bileşenlerini ilklendirir.
    * **Parametreler:**
      * `editor`: PythonEditor örneği veya metin düzenleyici referansı.

  * **`_setup_ui(self)`**
    * **İşlevi:** Arayüzü oluştur.

  * **`_preview_font(self)`**
    * **İşlevi:** Font önizlemesi göster.

  * **`_apply_font(self)`**
    * **İşlevi:** Seçilen fontu uygula.

---

### [pm_editor_highlighter.py](pm_editor_highlighter.py)

**Modül Tanımı:** pm_editor_highlighter.py modülü işlevsel görevleri yerine getirir.

#### `EditorSyntaxHighlighter` (Sınıf)

Python sözdizimi vurgulayıcısı (Syntax Highlighter).

  * **`__init__(self, text_area)`**
    * **İşlevi:** EditorSyntaxHighlighter sınıfını ve gerekli bileşenlerini ilklendirir.
    * **Parametreler:**
      * `text_area`: Tkinter Text veya ScrolledText metin alanı bileşen referansı.

  * **`highlight(self)`**
    * **İşlevi:** Syntax highlighting uygular.

  * **`_highlight_strings(self, line, line_num)`**
    * **İşlevi:** String'leri vurgular.
    * **Parametreler:**
      * `line`: İncelenen veya işlenen kaynak kod satırı metni.
      * `line_num`: Hedef satır numarası (int).

  * **`_highlight_word(self, word, line, line_num, tag)`**
    * **İşlevi:** Belirli bir kelimeyi vurgular.
    * **Parametreler:**
      * `word`: Aranacak veya vurgulanacak kelime metni.
      * `line`: İncelenen veya işlenen kaynak kod satırı metni.
      * `line_num`: Hedef satır numarası (int).
      * `tag`: Tkinter Text bileşeni metin biçimlendirme etiketi.

---

### [pm_main.py](pm_main.py)

**Modül Tanımı:** pm_main.py modülü işlevsel görevleri yerine getirir.

---

### [pm_markdown_viewer.py](pm_markdown_viewer.py)

**Modül Tanımı:** pm_markdown_viewer.py modülü işlevsel görevleri yerine getirir.

#### `MarkdownViewerWindow` (Sınıf)

Markdown dosyalarını zengin metin ve görsel desteğiyle görüntüleyen pencere.

  * **`__init__(self, app, file_path)`**
    * **İşlevi:** MarkdownViewerWindow sınıfını ve gerekli bileşenlerini ilklendirir.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_show_window(self)`**
    * **İşlevi:** Markdown belgesini render edilmiş zengin metin olarak görüntüleyen pencereyi ekranda açar ve odaklar.

  * **`_configure_markdown_tags(self, text_widget)`**
    * **İşlevi:** Markdown formatlaması için Text widget tag'lerini yapılandırır.
    * **Parametreler:**
      * `text_widget`: Tkinter Text metin bileşeni örneği referansı.

  * **`_format_markdown_content(self, text_widget, content)`**
    * **İşlevi:** Markdown içeriğini Text widget'a formatlanmış olarak ekler.
    * **Parametreler:**
      * `text_widget`: Tkinter Text metin bileşeni örneği referansı.
      * `content`: Dosya içeriği veya metin bileşenine yazılacak metin verisi.

  * **`_render_table(self, text_widget, table_lines)`**
    * **İşlevi:** Markdown tablosunu render eder.
    * **Parametreler:**
      * `text_widget`: Tkinter Text metin bileşeni örneği referansı.
      * `table_lines`: Markdown tablosuna dönüştürülecek satırların listesi.

  * **`_render_image(self, text_widget, alt_text, img_url)`**
    * **İşlevi:** Resim gösterir. Gerçek resim göstermek için PIL/Pillow gerekir.
    * **Parametreler:**
      * `text_widget`: Tkinter Text metin bileşeni örneği referansı.
      * `alt_text`: Görsel yüklenemediğinde veya erişilebilirlik için gösterilecek alternatif açıklama metni.
      * `img_url`: Görüntülenecek görsel dosyasının dosya yolu veya URL adresi.

  * **`_render_html_element(self, text_widget, tag_name, content)`**
    * **İşlevi:** Basit HTML elementlerini render eder.
    * **Parametreler:**
      * `text_widget`: Tkinter Text metin bileşeni örneği referansı.
      * `tag_name`: Metin biçimlendirme etiketinin (tag) adı.
      * `content`: Dosya içeriği veya metin bileşenine yazılacak metin verisi.

  * **`_insert_with_html(self, text_widget, line)`**
    * **İşlevi:** Satır içi HTML içeren metni işler.
    * **Parametreler:**
      * `text_widget`: Tkinter Text metin bileşeni örneği referansı.
      * `line`: İncelenen veya işlenen kaynak kod satırı metni.

  * **`_insert_inline_formatted(self, text_widget, text, base_tag)`**
    * **İşlevi:** Satır içi markdown formatlamalarını uygulayarak text ekler.
    * **Parametreler:**
      * `text_widget`: Tkinter Text metin bileşeni örneği referansı.
      * `text`: İşlenecek, gösterilecek veya aranacak metin içeriği.
      * `base_tag`: Metin etiketleri için temel biçimlendirme tag adı.

  * **`_open_link(self, url)`**
    * **İşlevi:** Link'i varsayılan tarayıcıda açar.
    * **Parametreler:**
      * `url`: Web tarayıcısında açılacak veya bağlantıya atanacak hedef web adresi.

---

### [pm_method_core.py](pm_method_core.py)

**Modül Tanımı:** pm_method_core.py modülü işlevsel görevleri yerine getirir.

#### `MethodVisitor` (Sınıf)

AST visitor to find method definitions and calls.

  * **`__init__(self, file_path)`**
    * **İşlevi:** MethodVisitor sınıfını ve gerekli bileşenlerini ilklendirir.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`visit_ClassDef(self, node)`**
    * **İşlevi:** Visit class definition.
    * **Parametreler:**
      * `node`: AST düğüm nesnesi veya Treeview ağaç düğüm kimliği.

  * **`visit_FunctionDef(self, node)`**
    * **İşlevi:** Visit function definition.
    * **Parametreler:**
      * `node`: AST düğüm nesnesi veya Treeview ağaç düğüm kimliği.

  * **`visit_AsyncFunctionDef(self, node)`**
    * **İşlevi:** Visit async function definition.
    * **Parametreler:**
      * `node`: AST düğüm nesnesi veya Treeview ağaç düğüm kimliği.

  * **`visit_Call(self, node)`**
    * **İşlevi:** Visit function calls.
    * **Parametreler:**
      * `node`: AST düğüm nesnesi veya Treeview ağaç düğüm kimliği.

  * **`visit_Attribute(self, node)`**
    * **İşlevi:** Visit attribute access (method references).
    * **Parametreler:**
      * `node`: AST düğüm nesnesi veya Treeview ağaç düğüm kimliği.

  * **`visit_Name(self, node)`**
    * **İşlevi:** Visit name references.
    * **Parametreler:**
      * `node`: AST düğüm nesnesi veya Treeview ağaç düğüm kimliği.

#### Bağımsız Fonksiyonlar

* **`is_excluded_method(method_name, method_info, excluded_methods)`**
  * **İşlevi:** Metodun analiz dışında bırakılıp bırakılmayacağını kontrol eder.
  * **Parametreler:**
    * `method_name`: Analiz edilen, aranan veya çağrılan metodun adı.
    * `method_info`: Metot adı, parametreleri ve docstring ayrıntılarını içeren veri sözlüğü.
    * `excluded_methods`: Analiz veya raporlama dışı bırakılacak metot adlarının listesi.

* **`get_exclusion_reason(method_name, method_info, excluded_methods)`**
  * **İşlevi:** Metodun neden hariç tutulduğunun açıklamasını döndürür.
  * **Parametreler:**
    * `method_name`: Analiz edilen, aranan veya çağrılan metodun adı.
    * `method_info`: Metot adı, parametreleri ve docstring ayrıntılarını içeren veri sözlüğü.
    * `excluded_methods`: Analiz veya raporlama dışı bırakılacak metot adlarının listesi.

* **`is_method_usage(line, method_name)`**
  * **İşlevi:** Satırda metodun gerçekten kullanılıp kullanılmadığını kontrol eder.
  * **Parametreler:**
    * `line`: İncelenen veya işlenen kaynak kod satırı metni.
    * `method_name`: Analiz edilen, aranan veya çağrılan metodun adı.

* **`search_method_in_file(method_name, file_path)`**
  * **İşlevi:** Belirtilen dosyada metod ismini arar ve bulunan (file, line_num, stripped_line) tuple'larını döndürür.
  * **Parametreler:**
    * `method_name`: Analiz edilen, aranan veya çağrılan metodun adı.
    * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

* **`find_project_python_files(project_dir)`**
  * **İşlevi:** Proje klasöründeki tüm Python dosyalarını recursive olarak bulur.
  * **Parametreler:**
    * `project_dir`: Analiz edilen Python projesinin ana çalışma dizini.

* **`resolve_local_import(module_name, file_dir, base_dir)`**
  * **İşlevi:** Import adını dosya yoluna çevirir - sadece proje dizini içindeki dosyaları bulur.
  * **Parametreler:**
    * `module_name`: İncelenen veya başvurulan Python modülünün adı.
    * `file_dir`: Dosyanın yer aldığı üst dizin yolu.
    * `base_dir`: Taramaların ve göreli dosya yollarının temel aldığı kök çalışma dizini.

* **`find_local_imports(file_path, visited_files, base_dir)`**
  * **İşlevi:** Dosyanın import ettiği yerel Python dosyalarını recursive olarak bulur.
  * **Parametreler:**
    * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.
    * `visited_files`: Döngüsel içe aktarmaları engellemek için kaydedilen taranmış dosyalar kümesi (set).
    * `base_dir`: Taramaların ve göreli dosya yollarının temel aldığı kök çalışma dizini.

* **`is_main_file(file_path)`**
  * **İşlevi:** Dosyanın projenin ana dosyası olup olmadığını kontrol eder.
  * **Parametreler:**
    * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

* **`find_project_main_files(project_dir)`**
  * **İşlevi:** Projedeki potansiyel ana dosyaları bulur.
  * **Parametreler:**
    * `project_dir`: Analiz edilen Python projesinin ana çalışma dizini.

---

### [pm_method_dialogs.py](pm_method_dialogs.py)

**Modül Tanımı:** pm_method_dialogs.py modülü işlevsel görevleri yerine getirir.

#### Bağımsız Fonksiyonlar

* **`show_method_occurrences_dialog(app, method_name, method_occurrences, project_files, search_method_in_file_func)`**
  * **İşlevi:** Belirtilen metodun geçtiği tüm yerleri gösteren pencere açar.
  * **Parametreler:**
    * `method_name`: Analiz edilen, aranan veya çağrılan metodun adı.
    * `method_occurrences`: Metodun kod içinde geçtiği dosya ve satır konumlarının listesi.
    * `project_files`: Projeye dahil olan Python kaynak dosyalarının listesi.
    * `search_method_in_file_func`: Dosya içinde metot taraması yapan fonksiyon referansı.

* **`show_project_main_files_dialog(app, current_file_path, find_project_main_files_func, on_select_main_file)`**
  * **İşlevi:** Projedeki tüm ana dosyaları gösteren pencere açar.
  * **Parametreler:**
    * `current_file_path`: Üzerinde çalışılan veya düzenleyicide açık olan dosyanın tam yolu.
    * `find_project_main_files_func`: Projenin ana giriş dosyalarını tespit eden fonksiyon referansı.
    * `on_select_main_file`: Kullanıcı ana dosya seçtiğinde tetiklenecek geri çağırım (callback) fonksiyonu.

* **`show_excluded_methods_dialog(app, analyzed_files, is_excluded_func, get_exclusion_reason_func)`**
  * **İşlevi:** Hariç tutulan metodları gösteren pencere açar.
  * **Parametreler:**
    * `analyzed_files`: Analiz sürecine dahil edilen veya taranmış dosyalar kümesi/listesi.
    * `is_excluded_func`: Bir dosya veya klasörün hariç tutulup tutulmayacağını denetleyen fonksiyon referansı.
    * `get_exclusion_reason_func`: Dosyanın neden hariç tutulduğunu döndüren yardımcı fonksiyon referansı.

---

### [pm_mp3_controller.py](pm_mp3_controller.py)

**Modül Tanımı:** pm_mp3_controller.py modülü işlevsel görevleri yerine getirir.

#### `MP3Controller` (Sınıf)

MP3 çalma kontrollerini ve arayüz durum döngüsünü yöneten kontrolör sınıfı.

  * **`__init__(self, app)`**
    * **İşlevi:** MP3Controller sınıfını ve gerekli bileşenlerini ilklendirir.

  * **`_format_time(self, seconds)`**
    * **İşlevi:** Saniyeyi MM:SS formatına çevirir.
    * **Parametreler:**
      * `seconds`: Süre veya zaman farkı değeri (saniye cinsinden).

  * **`show_mp3_controls(self, duration_sec, filename)`**
    * **İşlevi:** MP3 kontrol elemanlarını gösterir ve ayarlar.
    * **Parametreler:**
      * `duration_sec`: Medya dosyasının saniye cinsinden toplam oynatma süresi.
      * `filename`: İşlenen dosyanın adı veya dosya yolu.

  * **`hide_mp3_controls(self)`**
    * **İşlevi:** MP3 kontrol elemanlarını gizler.

  * **`update_mp3_play_pause_button_state(self, paused)`**
    * **İşlevi:** Oynat/Duraklat butonunun ikonunu ve metnini günceller.
    * **Parametreler:**
      * `paused`: Medya oynatıcının duraklatılmış olup olmadığını belirten bayrak (bool).

  * **`on_mp3_play_pause(self)`**
    * **İşlevi:** Ses oynatıcı arayüzündeki oynat/duraklat etkileşimini yönetir.

  * **`on_mp3_stop(self)`**
    * **İşlevi:** Ses çalmayı durdurur ve görsel oynatıcı durumunu başlangıca alır.

  * **`on_mp3_seek_start(self, event)`**
    * **İşlevi:** Kullanıcı arama çubuğunu kaydırmaya başladığında durum yoklama döngüsünü geçici duraklatır.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`on_mp3_seek_end(self, event)`**
    * **İşlevi:** Arama çubuğu bırakıldığında hedef saniyeye atlar ve durumu günceller.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`on_mp3_seek_user_initiated(self, value_str)`**
    * **İşlevi:** Scale komutu, sadece kullanıcı sürüklerken değil, set() ile de tetiklenir.
    * **Parametreler:**
      * `value_str`: Veritabanına veya ayara yazılacak dize (string) değer.

  * **`_start_mp3_polling(self)`**
    * **İşlevi:** Arayüzün çalma pozisyonunu canlı takip edebilmesi için yoklama sürecini başlatır.

  * **`_stop_mp3_polling(self)`**
    * **İşlevi:** Ses konumu yoklama zamanlayıcısını iptal eder.

  * **`_poll_mp3_status(self)`**
    * **İşlevi:** Belirli aralıklarla çalışarak MP3 oynatıcı konumunu okur ve kaydırma çubuğunu ilerletir.

---

### [pm_dependency_analyzer.py](pm_dependency_analyzer.py)

**Modül Tanımı:** `pm_dependency_analyzer.py` modülü proje bağımlılık analizi (`DependencyAnalyzer`) işlemlerini yerine getirir.

#### `DependencyAnalyzer` (Sınıf)

Proje bağımlılıklarını (builtin, stdlib, yüklü ve eksik paketler) analiz eder.

  * **`__init__(self)`**
    * **İşlevi:** DependencyAnalyzer sınıfını ve gerekli bileşenlerini ilklendirir.

  * **`analyze_project_dependencies(self, project_files)`**
    * **İşlevi:** Proje dosyalarındaki tüm bağımlılıkları analiz et.
    * **Parametreler:**
      * `project_files`: Projeye dahil olan Python kaynak dosyalarının listesi.

  * **`_is_local_module(self, import_name, base_dir, project_dirs)`**
    * **İşlevi:** Import'ın yerel bir modül olup olmadığını kontrol eder - alt klasörler dahil.
    * **Parametreler:**
      * `import_name`: Python kodunda içe aktarılan modül veya kütüphane adı.
      * `base_dir`: Taramaların ve göreli dosya yollarının temel aldığı kök çalışma dizini.
      * `project_dirs`: Çoklu proje analizinde taranacak proje dizinlerinin listesi.

  * **`_extract_imports_from_file(self, file_path)`**
    * **İşlevi:** Dosyadan import'ları çıkar.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_regex_import_extraction(self, content)`**
    * **İşlevi:** Regex ile import çıkarma (fallback).
    * **Parametreler:**
      * `content`: Dosya içeriği veya metin bileşenine yazılacak metin verisi.

  * **`_get_stdlib_modules(self)`**
    * **İşlevi:** Standart kütüphane modüllerini al.

  * **`_get_installed_packages(self)`**
    * **İşlevi:** Yüklü paketleri al.

  * **`_is_builtin(self, module_name)`**
    * **İşlevi:** Builtin modül mü?.
    * **Parametreler:**
      * `module_name`: İncelenen veya başvurulan Python modülünün adı.

  * **`_is_stdlib(self, module_name)`**
    * **İşlevi:** Standart kütüphane modülü mü?.
    * **Parametreler:**
      * `module_name`: İncelenen veya başvurulan Python modülünün adı.

  * **`_is_installed(self, module_name)`**
    * **İşlevi:** Yüklü paket mi?.
    * **Parametreler:**
      * `module_name`: İncelenen veya başvurulan Python modülünün adı.

  * **`_generate_requirements(self, packages)`**
    * **İşlevi:** requirements.txt formatında liste oluştur.
    * **Parametreler:**
      * `packages`: Kontrol edilecek veya kurulacak paket adlarının listesi.

  * **`_generate_pip_command(self, missing_packages)`**
    * **İşlevi:** Eksik paketler için pip install komutu.
    * **Parametreler:**
      * `missing_packages`: Projede eksik olduğu tespit edilen harici kütüphane/paket listesi.

  * **`generate_requirements_file(self, project_path, requirements)`**
    * **İşlevi:** requirements.txt dosyası oluştur.
    * **Parametreler:**
      * `project_path`: İncelenen projenin tam dosya yolu.
      * `requirements`: Projenin bağımlılık gereksinimlerini listeleyen veri yapısı veya metin.

---

### [pm_analyzer_ui.py](pm_analyzer_ui.py)

**Modül Tanımı:** `pm_analyzer_ui.py` modülü Python proje analizi sonuç penceresi ve sekmelerini oluşturan arayüz mixin sınıfını içerir.

#### `PythonAnalyzerUIMixin` (Sınıf)

PythonAnalyzer için analiz sonuç penceresi ve sekmelerini oluşturan arayüz mixin sınıfı.

  * **`_show_analysis_results(self, file_path, results)`**
    * **İşlevi:** Proje analiz sonuçlarını yeni bir pencerede gösterir.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.
      * `results`: Arama, analiz veya çalıştırma işlemlerinden elde edilen sonuçlar listesi.

  * **`_create_project_summary_tab(self, notebook, results)`**
    * **İşlevi:** Proje özeti sekmesini oluşturur.
    * **Parametreler:**
      * `notebook`: Tkinter ttk.Notebook sekmeli panel bileşeni referansı.
      * `results`: Arama, analiz veya çalıştırma işlemlerinden elde edilen sonuçlar listesi.

  * **`_create_files_tab(self, notebook, results)`**
    * **İşlevi:** Dosyalar sekmesini oluşturur.
    * **Parametreler:**
      * `notebook`: Tkinter ttk.Notebook sekmeli panel bileşeni referansı.
      * `results`: Arama, analiz veya çalıştırma işlemlerinden elde edilen sonuçlar listesi.

  * **`_create_project_imports_tab(self, notebook, results)`**
    * **İşlevi:** Proje import analizi sekmesini oluşturur.
    * **Parametreler:**
      * `notebook`: Tkinter ttk.Notebook sekmeli panel bileşeni referansı.
      * `results`: Arama, analiz veya çalıştırma işlemlerinden elde edilen sonuçlar listesi.

  * **`_create_project_stats_tab(self, notebook, results)`**
    * **İşlevi:** Proje kod istatistikleri sekmesini oluşturur.
    * **Parametreler:**
      * `notebook`: Tkinter ttk.Notebook sekmeli panel bileşeni referansı.
      * `results`: Arama, analiz veya çalıştırma işlemlerinden elde edilen sonuçlar listesi.

  * **`_create_project_structure_tab(self, notebook, results)`**
    * **İşlevi:** Proje yapısal analiz sekmesini oluşturur.
    * **Parametreler:**
      * `notebook`: Tkinter ttk.Notebook sekmeli panel bileşeni referansı.
      * `results`: Arama, analiz veya çalıştırma işlemlerinden elde edilen sonuçlar listesi.

  * **`_create_project_errors_tab(self, notebook, results)`**
    * **İşlevi:** Proje hataları sekmesini oluşturur.
    * **Parametreler:**
      * `notebook`: Tkinter ttk.Notebook sekmeli panel bileşeni referansı.
      * `results`: Arama, analiz veya çalıştırma işlemlerinden elde edilen sonuçlar listesi.

---

### [pm_python_analyzer.py](pm_python_analyzer.py)

**Modül Tanımı:** pm_python_analyzer.py modülü işlevsel görevleri yerine getirir.

#### `PythonAnalyzer` (Sınıf)

Python dosyalarını analiz etmek için sınıf.

  * **`__init__(self, app_instance)`**
    * **İşlevi:** PythonAnalyzer sınıfını ve gerekli bileşenlerini ilklendirir.

  * **`analyze_python_file(self, file_path)`**
    * **İşlevi:** Python dosyasını ve bağımlı kullanıcı dosyalarını analiz eder ve sonuçları bir pencerede gösterir.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_analyze_ast(self, tree, results, base_dir)`**
    * **İşlevi:** AST kullanarak kod yapısını analiz eder.
    * **Parametreler:**
      * `tree`: Python `ast.parse` ile üretilen sözdizimi ağacı nesnesi.
      * `results`: Tek dosya analiz sonuçlarının toplandığı sözlük.
      * `base_dir`: Proje kök dizini yolu (yerel paket importlarını tanımak için opsiyonel).

  * **`_categorize_import(self, module_name, results, base_dir)`**
    * **İşlevi:** Import'u kategorize eder (builtin, third-party, user-defined).
    * **Parametreler:**
      * `module_name`: İçe aktarılan modül veya paket adı.
      * `results`: Tek dosya analiz sonuçlarının toplandığı sözlük.
      * `base_dir`: Proje kök dizini yolu (yerel paket klasörlerini tanımak için opsiyonel).

  * **`_discover_project_files(self, main_file_path)`**
    * **İşlevi:** Ana dosyadan başlayarak tüm kullanıcı tanımlı import dosyalarını keşfeder.
    * **Parametreler:**
      * `main_file_path`: Projenin ana giriş (main) dosyasının tam yolu.

  * **`_get_user_defined_imports(self, file_path, base_dir)`**
    * **İşlevi:** Dosyadaki kullanıcı tanımlı importları bulur (paketler ve göreli importlar dahil).
    * **Parametreler:**
      * `file_path`: Import ifadeleri taranacak Python dosyasının tam yolu.
      * `base_dir`: Projenin kök dizin yolu.

  * **`_resolve_import_path(self, module_name, base_dir, search_root)`**
    * **İşlevi:** Import adını dosya yoluna çevirir; önce en spesifik paket/modül yolunu arar.
    * **Parametreler:**
      * `module_name`: Çözümlenecek noktalı veya tekil modül adı.
      * `base_dir`: Proje sınır kontrolünde kullanılan kök dizin yolu.
      * `search_root`: Göreli importlarda arama başlangıç klasörü (varsayılan `base_dir`).

  * **`_perform_project_analysis(self, main_file_path, all_files)`**
    * **İşlevi:** Proje dosyalarının toplu analizini yapar.
    * **Parametreler:**
      * `main_file_path`: Projenin ana giriş (main) dosyasının tam yolu.
      * `all_files`: İşlem görecek veya taranmış tüm dosyaların listesi.

  * **`_perform_single_file_analysis(self, file_path, base_dir)`**
    * **İşlevi:** Tek dosyanın detaylı analizini yapar (eski _perform_analysis fonksiyonu).
    * **Parametreler:**
      * `file_path`: Analiz edilecek Python dosyasının tam yolu.
      * `base_dir`: Proje kök dizini yolu (yerel paket importlarını sınıflandırmak için opsiyonel).

---

### [pm_python_editor.py](pm_python_editor.py)

**Modül Tanımı:** pm_python_editor.py modülü işlevsel görevleri yerine getirir.

#### `PythonEditor` (Sınıf)

Python kod editörü penceresi.

  * **`__init__(self, app_instance, file_path, read_only)`**
    * **İşlevi:** PythonEditor sınıfını ve gerekli bileşenlerini ilklendirir.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.
      * `read_only`: Dosyanın veya görünümün sadece okunabilir modda açılacağını belirten bayrak (bool).

  * **`autocomplete_window(self)`**
    * **İşlevi:** Kod editörü için otomatik tamamlama öneri listesi açılır penceresini oluşturur veya döndürür.

  * **`suggestions(self)`**
    * **İşlevi:** Mevcut imleç konumundaki sözcüğe uygun kod tamamlama önerilerini üretir.

  * **`setup_autocomplete(self)`**
    * **İşlevi:** Otomatik tamamlama tetikleyici tuşlarını ve olay dinleyicilerini metin alanına bağlar.

  * **`show_autocomplete(self)`**
    * **İşlevi:** İmleç hizasında öneri listesini içeren açılır pencereyi konumlandırıp görüntüler.

  * **`hide_autocomplete(self, event)`**
    * **İşlevi:** Açık olan otomatik tamamlama öneri penceresini ekrandan gizler.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`on_key_release(self, event)`**
    * **İşlevi:** Kullanıcı klavyeden bir tuşa bastıktan sonra sözdizimi vurgulamasını ve öneri filtrelemesini günceller.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`_setup_syntax_highlighting(self)`**
    * **İşlevi:** Python anahtar kelimeleri, dizgiler, yorumlar ve sayılar için metin biçimlendirme etiketlerini tanımlar.

  * **`_syntax_highlight(self)`**
    * **İşlevi:** Editördeki metin içeriğini regex kurallarıyla tarayarak renkli sözdizimi vurgulamasını uygular.

  * **`_setup_ui(self)`**
    * **İşlevi:** Kullanıcı arayüzünü oluşturur.

  * **`_create_menu(self)`**
    * **İşlevi:** Menü çubuğunu oluşturur.

  * **`_create_toolbar(self, parent)`**
    * **İşlevi:** Araç çubuğunu oluşturur.
    * **Parametreler:**
      * `parent`: Üst pencere veya taşıyıcı arayüz bileşeni referansı.

  * **`_create_editor_area(self, parent)`**
    * **İşlevi:** Editör alanını oluşturur.
    * **Parametreler:**
      * `parent`: Üst pencere veya taşıyıcı arayüz bileşeni referansı.

  * **`_on_navigate(self, event)`**
    * **İşlevi:** Klavye navigasyon tuşlarıyla hareket edildiğinde görünümü günceller.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`_sync_line_numbers(self)`**
    * **İşlevi:** Satır numaraları görünümünü metin alanıyla senkronize eder.

  * **`_create_status_bar(self, parent)`**
    * **İşlevi:** Durum çubuğunu oluşturur.
    * **Parametreler:**
      * `parent`: Üst pencere veya taşıyıcı arayüz bileşeni referansı.

  * **`_sync_scroll(self, *args)`**
    * **İşlevi:** Satır numaraları ve ana metin alanının scrolling'ini senkronize eder.
    * **Parametreler:**
      * `args`: Fonksiyona aktarılan ek konfigürasyon argümanları demeti.

  * **`_on_mousewheel(self, event)`**
    * **İşlevi:** Mouse wheel ile scrolling.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`_on_key_press(self, event)`**
    * **İşlevi:** Tuş basma olayını işler.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`_on_key_release(self, event)`**
    * **İşlevi:** Tuş bırakma olayını işler.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`_on_click(self, event)`**
    * **İşlevi:** Mouse tıklama olayını işler.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`_auto_indent(self)`**
    * **İşlevi:** Otomatik girinti yapar.

  * **`_update_line_numbers(self)`**
    * **İşlevi:** Satır numaralarını günceller.

  * **`_update_cursor_position(self)`**
    * **İşlevi:** İmleç konumunu günceller.

  * **`_bind_shortcuts(self)`**
    * **İşlevi:** Klavye kısayollarını bağlar.

  * **`_clear_all_highlighted_lines(self)`**
    * **İşlevi:** F4 ile tüm 'hepsini bul' renklendirmelerini kaldır.

  * **`_goto_next_highlighted_line(self)`**
    * **İşlevi:** F3 ile renklendirilmiş satırlar arasında gez.

  * **`_new_file(self)`**
    * **İşlevi:** Yeni dosya oluşturur.

  * **`_open_file(self)`**
    * **İşlevi:** Dosya açar.

  * **`_load_file(self, file_path)`**
    * **İşlevi:** Belirtilen dosyayı yükler.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_save_file(self)`**
    * **İşlevi:** Dosyayı kaydeder.

  * **`_save_as_file(self)`**
    * **İşlevi:** Dosyayı farklı kaydet.

  * **`_save_to_file(self, file_path)`**
    * **İşlevi:** Belirtilen yola dosyayı kaydeder.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`_undo(self)`**
    * **İşlevi:** Geri al.

  * **`_redo(self)`**
    * **İşlevi:** Yinele.

  * **`_check_modified_state(self)`**
    * **İşlevi:** Mevcut içeriğin orijinal içerikle aynı olup olmadığını kontrol eder.

  * **`_cut(self)`**
    * **İşlevi:** Kes.

  * **`_copy(self)`**
    * **İşlevi:** Kopyala.

  * **`_paste(self)`**
    * **İşlevi:** Yapıştır.

  * **`_select_all(self)`**
    * **İşlevi:** Tümünü seç.

  * **`_find(self)`**
    * **İşlevi:** Metin arama penceresi açar.

  * **`_find_replace(self)`**
    * **İşlevi:** Bul ve değiştir penceresi açar.

  * **`open_file_at_line(self, file_path, line_number)`**
    * **İşlevi:** Dosyayı belirtilen satırda açar.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.
      * `line_number`: İşlem yapılacak veya gidilecek satır numarası (int).

  * **`_run_python(self)`**
    * **İşlevi:** Python kodunu çalıştırır.

  * **`_toggle_line_numbers(self)`**
    * **İşlevi:** Satır numaralarını göster/gizle.

  * **`_change_font(self)`**
    * **İşlevi:** Yazı tipi değiştirme penceresi açar.

  * **`_check_unsaved_changes(self)`**
    * **İşlevi:** Kaydedilmemiş değişiklikleri kontrol eder.

  * **`_update_title(self)`**
    * **İşlevi:** Pencere başlığını günceller.

  * **`find_text(self, search_term, case_sensitive, whole_word)`**
    * **İşlevi:** Metin arama fonksiyonu.
    * **Parametreler:**
      * `search_term`: Aranacak anahtar kelime veya metin parçası.
      * `case_sensitive`: Aramanın büyük/küçük harf duyarlı yapılıp yapılmayacağını belirten mantıksal bayrak (bool).
      * `whole_word`: Aramanın yalnızca tam sözcük eşleşmelerini kapsayıp kapsamayacağını belirten bayrak (bool).

---

### [pm_search_manager.py](pm_search_manager.py)

**Modül Tanımı:** pm_search_manager.py modülü işlevsel görevleri yerine getirir.

#### `SearchManager` (Sınıf)

Dosya ve kelime arama işlemlerini yönetir.

  * **`__init__(self, app_instance)`**
    * **İşlevi:** SearchManager'ı başlatır.

  * **`prompt_search_OLD(self)`**
    * **İşlevi:** Kullanıcıdan arama kriterlerini alır ve dosya aramasını başlatır.

  * **`prompt_search(self)`**
    * **İşlevi:** Kullanıcıdan arama kriterlerini alır ve dosya aramasını başlatır.

  * **`_finalize_search_ui(self)`**
    * **İşlevi:** Arama işlemi bittikten sonra (başarılı veya başarısız) UI'ı sıfırlar.

  * **`_handle_search_error(self, error)`**
    * **İşlevi:** Arama sırasında bir hata oluşursa kullanıcıyı bilgilendirir.
    * **Parametreler:**
      * `error`: Oluşan hata detayını içeren istisna veya mesaj metni.

  * **`_show_search_results(self, found_files_details, pattern, root_folder_searched)`**
    * **İşlevi:** Arama sonuçlarını yeni bir pencerede gösterir.
    * **Parametreler:**
      * `found_files_details`: Arama sonucunda bulunan dosyaların meta veri ayrıntılarını içeren liste.
      * `pattern`: Eşleştirme veya filtrelemede kullanılan desen (glob/regex).
      * `root_folder_searched`: Arama işleminin yürütüldüğü kök klasörün adı veya yolu.

  * **`prompt_word_search(self)`**
    * **İşlevi:** Kullanıcıdan aranacak kelimeyi ve dosya boyutu kriterlerini alır ve .py dosyalarında aramayı başlatır.

  * **`_finalize_word_search_ui(self)`**
    * **İşlevi:** Kelime arama işlemi bittikten sonra UI'ı sıfırlar.

  * **`_handle_word_search_error(self, error)`**
    * **İşlevi:** Kelime arama sırasında bir hata oluşursa kullanıcıyı bilgilendirir.
    * **Parametreler:**
      * `error`: Oluşan hata detayını içeren istisna veya mesaj metni.

  * **`_show_word_search_results(self, found_items, search_word, root_folder_searched)`**
    * **İşlevi:** Kelime arama sonuçlarını yeni bir pencerede gösterir.
    * **Parametreler:**
      * `found_items`: Arama kriteriyle eşleşen satır veya dosya öğelerinin listesi.
      * `search_word`: Dosyaların içinde taranan hedef kelime.
      * `root_folder_searched`: Arama işleminin yürütüldüğü kök klasörün adı veya yolu.

---

### [pm_theme_manager.py](pm_theme_manager.py)

**Modül Tanımı:** pm_theme_manager.py modülü işlevsel görevleri yerine getirir.

#### `ThemeManager` (Sınıf)

Uygulama teması ve renk şeması yönetimini sağlar.

  * **`__init__(self, app_instance)`**
    * **İşlevi:** ThemeManager'ı başlatır.

  * **`apply_custom_theme(self)`**
    * **İşlevi:** Veritabanından özel tema renklerini okur ve uygular.

  * **`_apply_colors(self, colors_config)`**
    * **İşlevi:** Verilen renk sözlüğünü ilgili widget'lara uygular.
    * **Parametreler:**
      * `colors_config`: Tema renk tanımlarını içeren yapılandırma sözlüğü.

  * **`manage_themes(self)`**
    * **İşlevi:** Tema renklerini yönetmek için pencere açar.

---

### [pm_ui_dialogs.py](pm_ui_dialogs.py)

**Modül Tanımı:** pm_ui_dialogs.py modülü dosya/kelime arama sonuç pencereleri ve genel ayarlar penceresini içerir.

#### `SearchResultsWindow` (Sınıf)

Dosya arama sonuçlarını tablo halinde gösteren pencere sınıfı.

  * **`__init__(self, parent, found_files_details, pattern, root_folder_searched)`**
    * **İşlevi:** SearchResultsWindow sınıfını ve gerekli bileşenlerini ilklendirir.
    * **Parametreler:**
      * `parent`: Üst pencere veya taşıyıcı arayüz bileşeni referansı.
      * `found_files_details`: Arama sonucunda bulunan dosyaların meta veri ayrıntılarını içeren liste.
      * `pattern`: Eşleştirme veya filtrelemede kullanılan desen (glob/regex).
      * `root_folder_searched`: Arama işleminin yürütüldüğü kök klasörün adı veya yolu.

  * **`_populate_tree(self)`**
    * **İşlevi:** Treeview'a dosyaları ekler.

  * **`_toggle_excluded_visibility(self)`**
    * **İşlevi:** Hariç tutulanları gizle/göster.

  * **`_is_excluded(self, file_path, file_name)`**
    * **İşlevi:** Dosyanın exclusion list'e uyup uymadığını kontrol eder.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.
      * `file_name`: İşlem yapılacak dosyanın adı.

  * **`show_context_menu(self, event)`**
    * **İşlevi:** Sağ tık menüsünü göster.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`open_file_location(self)`**
    * **İşlevi:** Seçilen dosyanın bulunduğu klasörü aç.

  * **`open_file_in_editor(self)`**
    * **İşlevi:** Arama sonuç listesinde çift tıklanan veya seçilen dosyayı dahili Python editöründe açar.

  * **`open_selected_file(self)`**
    * **İşlevi:** Seçili dosyayı varsayılan uygulamayla aç.

  * **`open_containing_folder(self)`**
    * **İşlevi:** Seçili dosyanın bulunduğu klasörü aç.

  * **`_on_closing(self)`**
    * **İşlevi:** Pencere kapatılırken geometriyi kaydet.

#### `WordSearchResultsWindow` (Sınıf)

Dosya içi kelime arama sonuçlarını gösteren pencere sınıfı.

  * **`__init__(self, app_instance, found_items, search_word, root_folder_searched)`**
    * **İşlevi:** WordSearchResultsWindow sınıfını ve gerekli bileşenlerini ilklendirir.
    * **Parametreler:**
      * `found_items`: Arama kriteriyle eşleşen satır veya dosya öğelerinin listesi.
      * `search_word`: Dosyaların içinde taranan hedef kelime.
      * `root_folder_searched`: Arama işleminin yürütüldüğü kök klasörün adı veya yolu.

  * **`_populate_tree(self)`**
    * **İşlevi:** Treeview'a sonuçları ekler.

  * **`_toggle_excluded_visibility(self)`**
    * **İşlevi:** Hariç tutulanları gizle/göster.

  * **`_is_excluded(self, file_path, file_name)`**
    * **İşlevi:** Dosyanın exclusion list'e uyup uymadığını kontrol eder.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.
      * `file_name`: İşlem yapılacak dosyanın adı.

  * **`_on_double_click(self, event)`**
    * **İşlevi:** Liste öğesine çift tıklandığında dosyayı editörde aç.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`_on_closing(self)`**
    * **İşlevi:** Kelime arama penceresi kapatılırken pencere boyutunu veritabanına kaydeder ve kaynakları temizler.

#### `GeneralSettingsWindow` (Sınıf)

Program geneli ayarlar için pencere sınıfı.

  * **`__init__(self, app_instance)`**
    * **İşlevi:** GeneralSettingsWindow sınıfını ve gerekli bileşenlerini ilklendirir.

  * **`_on_save(self)`**
    * **İşlevi:** Ayarları kaydet ve pencereyi kapat.

  * **`_on_reset(self)`**
    * **İşlevi:** Varsayılan değerlere sıfırla.

  * **`_on_closing(self)`**
    * **İşlevi:** Pencere kapatılırken geometriyi kaydet.

#### Bağımsız Fonksiyonlar

* **`format_file_size(size_bytes)`**
  * **İşlevi:** Dosya boyutunu uygun birimle (KB, MB, GB) formatlı string olarak döndürür.
  * **Parametreler:**
    * `size_bytes`: Dosya veya bellek boyutu (bayt cinsinden int).

---

### [pm_zip_dialog.py](pm_zip_dialog.py)

**Modül Tanımı:** pm_zip_dialog.py modülü ZIP arşiv içeriği görüntüleme ve çıkarma penceresini (`ZipContentsWindow`) içerir.

#### `ZipContentsWindow` (Sınıf)

ZIP arşivi içeriğini görüntüleyen ve dosya çıkarma/çalıştırma işlemleri sunan pencere sınıfı.

  * **`__init__(self, app_instance, zip_items_info, zip_filename, zip_file_path)`**
    * **İşlevi:** ZipContentsWindow sınıfını ve gerekli bileşenlerini ilklendirir.
    * **Parametreler:**
      * `zip_items_info`: ZIP arşivi içindeki dosyaların ad, boyut ve tarih bilgilerini içeren liste.
      * `zip_filename`: Oluşturulan veya taranan ZIP arşiv dosyasının adı.
      * `zip_file_path`: Açılacak veya incelenecek ZIP arşiv dosyasının tam yolu.

  * **`bind_events(self)`**
    * **İşlevi:** ZIP içerik görüntüleme penceresindeki fare tıklaması ve tuş etkileşimlerini bağlar.

  * **`_on_closing(self)`**
    * **İşlevi:** ZIP içerik penceresi kapatılırken geometriyi saklar ve pencereyi yok eder.

  * **`on_double_click(self, event)`**
    * **İşlevi:** ZIP içindeki dosyayı geçici olarak çıkartıp çalıştırır.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`run_python_file(self, file_path)`**
    * **İşlevi:** Python dosyasını çalıştırır.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`open_with_default_app(self, file_path)`**
    * **İşlevi:** Dosyayı sistem varsayılan uygulamasıyla açar.
    * **Parametreler:**
      * `file_path`: İşlem yapılacak veya açılacak dosyanın mutlak dosya yolu.

  * **`show_context_menu(self, event)`**
    * **İşlevi:** Sağ tık menüsünü gösterir.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).

  * **`showPythonFileInEditor(self)`**
    * **İşlevi:** Seçili Python dosyasını Python Editor'de readonly olarak gösterir.

  * **`extract_file(self)`**
    * **İşlevi:** Seçili dosyayı ZIP'den kullanıcının seçtiği konuma çıkartır.

---

### [pm_ui_manager.py](pm_ui_manager.py)

**Modül Tanımı:** pm_ui_manager.py modülü işlevsel görevleri yerine getirir.

#### `UIManager` (Sınıf)

UIManager sınıfı, ilgili işlevleri ve süreçleri yönetir.

  * **`__init__(self, app_instance)`**
    * **İşlevi:** UIManager sınıfını ve gerekli bileşenlerini ilklendirir.

  * **`_setup_ui(self)`**
    * **İşlevi:** Kullanıcı arayüzü elemanlarını oluşturur.

  * **`_setup_menus(self)`**
    * **İşlevi:** Menü çubuğunu ve menüleri oluşturur.

  * **`_refresh_selected_folder(self)`**
    * **İşlevi:** Seçili olan klasörün içeriğini yeniden günceller.

---

### [pm_ui_menus.py](pm_ui_menus.py)

**Modül Tanımı:** pm_ui_menus.py modülü işlevsel görevleri yerine getirir.

#### `DirectoryContextMenu` (Sınıf)

DirectoryContextMenu sınıfı, ilgili işlevleri ve süreçleri yönetir.

  * **`__init__(self, app_instance, root)`**
    * **İşlevi:** Initialize the directory context menu.
    * **Parametreler:**
      * `root`: Tkinter ana (root) pencere nesnesi referansı.

  * **`show(self, event, item_id, folder_path, folder_name)`**
    * **İşlevi:** Show the context menu for the folder.
    * **Parametreler:**
      * `event`: Tkinter fare veya klavye olay nesnesi (Event).
      * `item_id`: Treeview veya liste bileşenindeki hedef öğenin benzersiz kimlik belirteci.
      * `folder_path`: Hedef klasörün dosya sistemindeki tam yolu.
      * `folder_name`: İşlem yapılacak veya arşivlenecek klasörün adı.

---

### [pm_utils.py](pm_utils.py)

**Modül Tanımı:** pm_utils.py modülü işlevsel görevleri yerine getirir.

---

### [pm_test_suite.py](pm_test_suite.py)

**Modül Tanımı:** `pm_test_suite.py` modülü proje için izole regresyon birim testlerini içerir.

#### `TestFolderProperties` (Sınıf)

`show_folder_properties` fonksiyonu için izole regresyon testleri.

  * **`test_show_folder_properties_includes_md_stats(self)`**
    * **İşlevi:** MD dosyaları için dosya sayısı, toplam boyut ve satır sayısını doğrular.

  * **`test_show_folder_properties_omits_md_when_no_md_files(self)`**
    * **İşlevi:** Klasörde MD dosyası yoksa MD istatistik bloğunun eklenmediğini doğrular.

#### `TestPythonAnalyzerDiscovery` (Sınıf)

`PythonAnalyzer` çok klasörlü paket keşfi ve import kategorizasyonu için izole testler.

  * **`test_discovers_nested_packages_submodules_and_relative_imports(self)`**
    * **İşlevi:** Alt klasörlü paketlerde `__init__.py` engelini aşarak tüm bağlı dosyaları bulduğunu doğrular.

  * **`test_categorizes_local_package_imports_as_user_defined(self)`**
    * **İşlevi:** Alt paket importlarının `third_party` yerine `user_defined` olarak sınıflandırıldığını doğrular.

  * **`test_split_submodules_compatibility(self)`**
    * **İşlevi:** Alt modüllere bölünen `DependencyAnalyzer` ve `PythonAnalyzerUIMixin` uyumluluğunu doğrular.

  * **`test_ui_dialogs_split_and_pm_prefix_convention(self)`**
    * **İşlevi:** `ui_dialogs` bölmeleme uyumluluğunu ve tüm `.py` dosyalarının `pm_` ön ekini doğrular.

---
