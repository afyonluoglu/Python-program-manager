import ast
import os
import re
import sys
from collections import defaultdict

# Analiz dışında bırakılacak standart Python ve kütüphane metodları
EXCLUDED_METHODS = {
    # Python built-in magic methods
    '__init__', '__del__', '__new__', '__str__', '__repr__',
    '__len__', '__getitem__', '__setitem__', '__delitem__',
    '__iter__', '__next__', '__enter__', '__exit__',
    '__call__', '__bool__', '__eq__', '__ne__', '__lt__',
    '__le__', '__gt__', '__ge__', '__hash__', '__contains__',
    '__add__', '__sub__', '__mul__', '__div__', '__truediv__',
    '__floordiv__', '__mod__', '__pow__', '__and__', '__or__',
    '__xor__', '__lshift__', '__rshift__', '__neg__', '__pos__',
    '__abs__', '__invert__', '__getattr__', '__setattr__',
    '__delattr__', '__getattribute__', '__dict__', '__class__',
    
    # GUI event handlers (Tkinter)
    'on_closing', 'on_double_click', 'on_click', 'on_select',
    'on_focus', 'on_key_press', 'on_key_release', 'on_mouse_enter',
    'on_mouse_leave', 'on_resize', 'on_configure', 'on_destroy',
    'on_activate', 'on_deactivate', 'on_map', 'on_unmap',
    'on_visibility', 'on_expose', 'on_button_press',
    'on_button_release', 'on_motion', 'on_enter', 'on_leave',
    
    # Common callback patterns
    'callback', 'on_callback', 'handle_callback', 'event_handler',
    'button_callback', 'menu_callback', 'timer_callback',
    
    # GUI widget event methods
    'on_paint', 'on_draw', 'on_update', 'on_refresh',
    'on_show', 'on_hide', 'on_minimize', 'on_maximize',
    'on_restore', 'on_move', 'on_size_changed',
    
    # Common override methods
    'setup', 'teardown', 'cleanup', 'initialize', 'finalize',
    'validate', 'process', 'handle', 'execute', 'run',
    
    # Test methods
    'setUp', 'tearDown', 'test_', 'setUpClass', 'tearDownClass',
    
    # Django/Flask common methods
    'get', 'post', 'put', 'delete', 'patch', 'head', 'options',
    'dispatch', 'get_context_data', 'get_queryset', 'form_valid',
    'form_invalid', 'get_object', 'get_success_url',
    
    # Common property methods
    'getter', 'setter', 'deleter',
}


def is_excluded_method(method_name, method_info=None, excluded_methods=None):
    """Metodun analiz dışında bırakılıp bırakılmayacağını kontrol eder."""
    active_exclusions = excluded_methods if excluded_methods is not None else EXCLUDED_METHODS
    
    # Exact match kontrolü
    if method_name in active_exclusions:
        return True
    
    # Pattern-based exclusions
    patterns_to_exclude = [
        '__.*__',        # Magic methods
        'test_.*',       # Test methods
        'on_.*',         # Event handlers
        'handle_.*',     # Event handlers
        '_.*_callback',  # Callback methods
        'callback_.*',   # Callback methods
    ]
    
    for pattern in patterns_to_exclude:
        if re.match(pattern, method_name):
            return True
    
    # Class method'ları kontrol et (eğer method_info verilmişse)
    if method_info and method_info.get('class'):
        class_name = method_info['class']
        
        # GUI class'larında common method'lar
        gui_class_patterns = [
            '.*App.*', '.*Window.*', '.*Dialog.*', '.*Frame.*', 
            '.*Panel.*', '.*Widget.*', '.*Button.*', '.*Menu.*'
        ]
        
        for pattern in gui_class_patterns:
            if re.match(pattern, class_name, re.IGNORECASE):
                # GUI class'larında yaygın olan method'ları exclude et
                if method_name in ['close', 'show', 'hide', 'update', 'refresh', 
                                   'resize', 'move', 'focus', 'blur', 'enable', 
                                   'disable', 'bind', 'unbind', 'pack', 'grid',
                                   'place', 'destroy', 'quit', 'mainloop']:
                    return True
    
    return False


def get_exclusion_reason(method_name, method_info=None, excluded_methods=None):
    """Metodun neden hariç tutulduğunun açıklamasını döndürür."""
    active_exclusions = excluded_methods if excluded_methods is not None else EXCLUDED_METHODS
    if method_name.startswith('__') and method_name.endswith('__'):
        return "Python Magic Method"
    elif method_name.startswith('test_'):
        return "Test Method"
    elif method_name.startswith('on_'):
        return "Event Handler"
    elif method_name.startswith('handle_'):
        return "Event Handler"
    elif '_callback' in method_name or method_name.startswith('callback_'):
        return "Callback Method"
    elif method_name in active_exclusions:
        return "Common Framework Method"
    else:
        return "Pattern Match"


def is_method_usage(line, method_name):
    """Satırda metodun gerçekten kullanılıp kullanılmadığını kontrol eder."""
    patterns = [
        rf'\b{method_name}\s*\(',  # method_name(
        rf'\.{method_name}\s*\(',  # .method_name(
        rf'{method_name}\s*=',     # method_name = (assignment)
        rf'={method_name}\b',      # = method_name
        rf'\b{method_name}\b',     # kelime sınırlarında method_name
    ]
    
    for pattern in patterns:
        if re.search(pattern, line):
            return True
    
    return False


def search_method_in_file(method_name, file_path):
    """Belirtilen dosyada metod ismini arar ve bulunan (file, line_num, stripped_line) tuple'larını döndürür."""
    found_occurrences = []
    try:
        # utf-8-sig: BOM karakterini otomatik olarak kaldırır
        with open(file_path, 'r', encoding='utf-8-sig') as f:
            lines = f.readlines()
        
        for line_num, line in enumerate(lines, 1):
            if method_name in line:
                stripped_line = line.strip()
                
                # Metod tanımı satırını atla (def method_name)
                if f"def {method_name}(" in line:
                    continue
                
                # Gerçekten metodun kullanıldığından emin ol
                if is_method_usage(line, method_name):
                    found_occurrences.append((file_path, line_num, stripped_line))
                    
    except Exception as e:
        print(f"❗ UYARI: {file_path} dosyasında arama yapılamadı: {e}")
    
    return found_occurrences


def find_project_python_files(project_dir):
    """Proje klasöründeki tüm Python dosyalarını recursive olarak bulur."""
    project_files = []
    for root, dirs, files in os.walk(project_dir):
        # __pycache__ klasörlerini atla
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for file in files:
            if file.endswith('.py'):
                full_path = os.path.join(root, file)
                project_files.append(full_path)
    return project_files


def resolve_local_import(module_name, file_dir, base_dir):
    """Import adını dosya yoluna çevirir - sadece proje dizini içindeki dosyaları bulur."""
    builtin_modules = set(sys.builtin_module_names)
    stdlib_modules = {
        'os', 'sys', 'datetime', 'json', 'csv', 'sqlite3', 'tkinter', 'threading',
        'subprocess', 'shutil', 'pathlib', 're', 'math', 'random', 'collections',
        'itertools', 'functools', 'operator', 'time', 'urllib', 'http', 'email',
        'html', 'xml', 'zipfile', 'tarfile', 'gzip', 'pickle', 'hashlib', 'hmac',
        'base64', 'uuid', 'logging', 'unittest', 'doctest', 'argparse', 'configparser',
        'io', 'tempfile', 'glob', 'fnmatch', 'platform', 'socket', 'ssl', 'ftplib',
        'smtplib', 'imaplib', 'poplib', 'telnetlib', 'webbrowser', 'ast', 'inspect',
        'typing', 'dataclasses', 'abc', 'copy', 'enum', 'traceback', 'warnings',
        'contextlib', 'decimal', 'fractions', 'statistics', 'struct', 'codecs',
        'textwrap', 'difflib', 'pprint', 'reprlib', 'heapq', 'bisect', 'array',
        'weakref', 'types', 'gc', 'dis', 'atexit', 'queue', 'asyncio', 'concurrent',
        'multiprocessing', 'signal', 'mmap', 'ctypes', 'tkcalendar', 'customtkinter',
        'PIL', 'numpy', 'pandas', 'matplotlib', 'pygame', 'requests', 'bs4',
        'flask', 'django', 'scipy', 'cv2', 'sklearn', 'tensorflow', 'torch'
    }
    
    main_module = module_name.split('.')[0]
    
    if main_module in builtin_modules or main_module in stdlib_modules:
        return None  # Standart kütüphane veya yaygın üçüncü taraf kütüphane
    
    module_parts = module_name.split('.')
    
    # Projeyi sınırla - sadece base_dir altındaki dosyaları kabul et
    def is_within_project(path):
        """Dosyanın proje dizini içinde olup olmadığını kontrol eder."""
        try:
            abs_path = os.path.abspath(path)
            abs_base = os.path.abspath(base_dir)
            if 'site-packages' in abs_path.lower() or 'dist-packages' in abs_path.lower():
                return False
            return abs_path.startswith(abs_base)
        except:
            return False
    
    # 1. Aynı dizinde .py dosyası ara
    possible_paths = [
        os.path.join(file_dir, f"{module_name}.py"),
        os.path.join(file_dir, module_name, '__init__.py'),
        os.path.join(file_dir, main_module + '.py'),
        os.path.join(file_dir, main_module, '__init__.py'),
        os.path.join(base_dir, f"{module_name}.py"),
        os.path.join(base_dir, module_name, '__init__.py'),
        os.path.join(base_dir, main_module + '.py'),
        os.path.join(base_dir, main_module, '__init__.py')
    ]
    
    # 2. Noktalı importlar için (örn: mixins.helper -> mixins/helper.py)
    if len(module_parts) > 1:
        subdir_path = os.path.join(file_dir, *module_parts[:-1], f"{module_parts[-1]}.py")
        possible_paths.append(subdir_path)
        
        subdir_init = os.path.join(file_dir, *module_parts, '__init__.py')
        possible_paths.append(subdir_init)
        
        base_subdir_path = os.path.join(base_dir, *module_parts[:-1], f"{module_parts[-1]}.py")
        possible_paths.append(base_subdir_path)
        
        base_subdir_init = os.path.join(base_dir, *module_parts, '__init__.py')
        possible_paths.append(base_subdir_init)
        
        full_path = os.path.join(file_dir, *module_parts) + '.py'
        possible_paths.append(full_path)
        
        full_path_base = os.path.join(base_dir, *module_parts) + '.py'
        possible_paths.append(full_path_base)
    
    # Önce direkt yolları kontrol et
    for path in possible_paths:
        if os.path.exists(path) and is_within_project(path):
            return os.path.abspath(path)
    
    # 3. Sadece base_dir altında recursive arama yap
    for root, dirs, files in os.walk(base_dir):
        dirs[:] = [d for d in dirs if d not in ['__pycache__', '.git', '.vscode', 'venv', '.venv', 'env', '__pypackages__']]
        
        target_file = main_module + '.py'
        if target_file in files:
            found_path = os.path.join(root, target_file)
            if is_within_project(found_path):
                return os.path.abspath(found_path)
        
        if main_module in dirs:
            if len(module_parts) > 1:
                specific_module = module_parts[-1] + '.py'
                specific_path = os.path.join(root, main_module, specific_module)
                if os.path.exists(specific_path) and is_within_project(specific_path):
                    return os.path.abspath(specific_path)
            
            init_path = os.path.join(root, main_module, '__init__.py')
            if os.path.exists(init_path) and is_within_project(init_path):
                return os.path.abspath(init_path)
    
    return None


def find_local_imports(file_path, visited_files=None, base_dir=None):
    """Dosyanın import ettiği yerel Python dosyalarını recursive olarak bulur."""
    if visited_files is None:
        visited_files = set()
    
    if file_path in visited_files:
        return []
    
    visited_files.add(file_path)
    imported_files = []
    file_dir = os.path.dirname(file_path)
    
    if base_dir is None:
        base_dir = file_dir
    
    try:
        with open(file_path, 'r', encoding='utf-8-sig') as f:
            content = f.read()
        
        tree = ast.parse(content)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    module_name = alias.name
                    potential_file = resolve_local_import(module_name, file_dir, base_dir)
                    if potential_file and potential_file not in visited_files:
                        imported_files.append(potential_file)
                        nested_imports = find_local_imports(potential_file, visited_files.copy(), base_dir)
                        imported_files.extend(nested_imports)
            
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    module_name = node.module
                    potential_file = resolve_local_import(module_name, file_dir, base_dir)
                    if potential_file and potential_file not in visited_files:
                        imported_files.append(potential_file)
                        nested_imports = find_local_imports(potential_file, visited_files.copy(), base_dir)
                        imported_files.extend(nested_imports)

    except Exception as e:
        print(f"❗ HATA: {file_path} import analizi sırasında hata: {e}")
    
    # Mükerrer dosyaları temizle
    unique_imports = []
    for imp in imported_files:
        if imp not in unique_imports:
            unique_imports.append(imp)
    
    return unique_imports


def is_main_file(file_path):
    """Dosyanın projenin ana dosyası olup olmadığını kontrol eder."""
    try:
        with open(file_path, 'r', encoding='utf-8-sig') as f:
            content = f.read()
        
        # 1. __main__ kontrolü - En güvenilir yöntem
        if 'if __name__ == "__main__":' in content:
            return True, "Contains __main__ block"
        
        # 2. Ana dosya isim kalıpları
        filename = os.path.basename(file_path).lower()
        main_file_patterns = ['main.py', 'app.py', 'run.py', 'start.py', 'launcher.py', 'index.py']
        if filename in main_file_patterns:
            return True, f"Main file pattern: {filename}"
        
        # 3. Tkinter mainloop() çağrısı
        if '.mainloop()' in content:
            return True, "Contains mainloop() call"
        
        # 4. Flask/Django app.run() çağrısı
        if 'app.run(' in content or 'application.run(' in content:
            return True, "Contains app.run() call"
        
        # 5. Diğer framework başlatma kalıpları
        startup_patterns = [
            'sys.exit(',
            'QApplication(',
            'app.exec_(',
            'root.mainloop()',
            'pygame.init()',
            'server.serve_forever()',
            'uvicorn.run(',
            'gunicorn'
        ]
        
        for pattern in startup_patterns:
            if pattern in content:
                return True, f"Contains startup pattern: {pattern}"
        
        # 6. Import analizi - Ana dosyalar genelde çok import yapar
        import_count = content.count('import ') + content.count('from ')
        total_lines = len(content.splitlines())
        
        if import_count > 5 and total_lines < 100:
            return True, f"High import ratio: {import_count} imports in {total_lines} lines"
        
        return False, "No main file indicators found"
        
    except Exception as e:
        return False, f"Error analyzing file: {e}"


def find_project_main_files(project_dir):
    """Projedeki potansiyel ana dosyaları bulur."""
    main_files = []
    for root, dirs, files in os.walk(project_dir):
        dirs[:] = [d for d in dirs if d not in ['__pycache__', '.git', '.vscode']]
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                is_main, reason = is_main_file(file_path)
                if is_main:
                    main_files.append({
                        'path': file_path,
                        'reason': reason,
                        'name': file
                    })
    return main_files


class MethodVisitor(ast.NodeVisitor):
    """AST visitor to find method definitions and calls."""
    
    def __init__(self, file_path):
        self.file_path = file_path
        self.methods = []
        self.method_calls = set()
        self.current_class = None
        self.method_references = []
    
    def visit_ClassDef(self, node):
        """Visit class definition."""
        old_class = self.current_class
        self.current_class = node.name
        self.generic_visit(node)
        self.current_class = old_class
    
    def visit_FunctionDef(self, node):
        """Visit function definition."""
        self.methods.append({
            'name': node.name,
            'file': self.file_path,
            'line': node.lineno,
            'class': self.current_class
        })
        self.generic_visit(node)
    
    def visit_AsyncFunctionDef(self, node):
        """Visit async function definition."""
        self.methods.append({
            'name': node.name,
            'file': self.file_path,
            'line': node.lineno,
            'class': self.current_class
        })
        self.generic_visit(node)
    
    def visit_Call(self, node):
        """Visit function calls."""
        if isinstance(node.func, ast.Name):
            self.method_calls.add(node.func.id)
        elif isinstance(node.func, ast.Attribute):
            self.method_calls.add(node.func.attr)
        self.generic_visit(node)
    
    def visit_Attribute(self, node):
        """Visit attribute access (method references)."""
        if isinstance(node.ctx, ast.Load):
            self.method_calls.add(node.attr)
        self.generic_visit(node)
    
    def visit_Name(self, node):
        """Visit name references."""
        if isinstance(node.ctx, ast.Load):
            self.method_calls.add(node.id)

