import json
import os
import re
import runpy
import shlex
import shutil
import subprocess
import sys
import tempfile
import webbrowser
import zipfile
from pathlib import Path

# Same folder the C++ version uses
ultracalc_cfgdir = Path.home() / "UltraCalc" / "extension"
# Record of what was installed, lives inside the extension folder
DB_NAME = "extensions.json"
# UltraCalc.exe --run-extension <script> runs the script instead of the calculator
RUN_FLAG = "--run-extension"


class ExtensionError(ValueError):
    pass


def _convert_value(value):
    if isinstance(value, dict):
        return ManifestNode(value)
    if isinstance(value, list):
        return [_convert_value(item) for item in value]
    return value


def _to_plain(value):
    if isinstance(value, ManifestNode):
        return value.to_dict()
    if isinstance(value, list):
        return [_to_plain(item) for item in value]
    return value


class ManifestNode:

    def __init__(self, data):
        if not isinstance(data, dict):
            raise ValueError("Manifest data must be a JSON object")
        self._data = {k: _convert_value(v) for k, v in data.items()}

    # NOTE: manifest keys named like methods ("items", "keys", "get") only work as manifest["items"]
    def __getattr__(self, name):
        # copy and pickle look attributes up before _data exists
        if name == "_data":
            raise AttributeError(name)
        try:
            return self._data[name]
        except KeyError:
            raise AttributeError(f"'{type(self).__name__}' object has no attribute '{name}'") from None

    def __getitem__(self, key):
        return self._data[key]

    def __contains__(self, key):
        return key in self._data

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)

    def __eq__(self, other):
        if isinstance(other, ManifestNode):
            return self.to_dict() == other.to_dict()
        if isinstance(other, dict):
            return self.to_dict() == other
        return NotImplemented

    def __dir__(self):
        attrs = set(super().__dir__())
        attrs.update(k for k in self._data if isinstance(k, str) and k.isidentifier())
        return sorted(attrs)

    def __repr__(self):
        fields = ", ".join(f"{k}={v!r}" for k, v in self._data.items())
        return f"{type(self).__name__}({fields})"

    def get(self, key, default=None):
        return self._data.get(key, default)

    def keys(self):
        return self._data.keys()

    def values(self):
        return self._data.values()

    def items(self):
        return self._data.items()

    def to_dict(self):
        return {k: _to_plain(v) for k, v in self._data.items()}


def is_safe_path(path):
    """True for relative paths that stay inside their folder, on any OS."""
    path = path.replace("\\", "/")
    return bool(path) and not path.startswith("/") and ":" not in path and ".." not in path.split("/")


class ExtensionManifest(ManifestNode):

    def __init__(self, data):
        super().__init__(data)
        for field in ("name", "version", "main"):
            value = self.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ExtensionError(f"Missing or empty required manifest field: '{field}'")
        if not is_safe_path(self["main"]):
            raise ExtensionError(f"Unsafe 'main' entry point path: {self['main']}")


def parse_json(json_file):
    if isinstance(json_file, (str, os.PathLike)):
        with open(json_file, "rb") as f:
            data = json.load(f)
    else:
        data = json.load(json_file)

    if not isinstance(data, dict):
        raise ExtensionError("Extension manifest root must be a JSON object")

    return ExtensionManifest(data)


def read_db(cfg):
    try:
        with open(cfg, "r", encoding="utf-8") as f:
            config = json.load(f)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as exc:
        raise ExtensionError(f"Can't read {cfg}: {exc}") from exc
    if not isinstance(config, dict):
        raise ExtensionError(f"Can't read {cfg}: expected a JSON object")
    return config


def query_extension(exid, cfg):
    """The saved entry for an extension, or None if it isn't installed."""
    return read_db(cfg).get(exid)


def ext_db(action, exid, cfg, entry=None):
    """Save ("add") or delete ("remove") the entry for an extension."""
    config = read_db(cfg)
    if action == "add":
        config[exid] = entry
    elif action == "remove":
        config.pop(exid, None)
    else:
        raise ExtensionError(f"Unknown database action '{action}'")
    with open(cfg, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)


def validate_extension(file):
    """Check a .uce without extracting it. Returns its manifest or raises ExtensionError."""
    try:
        with zipfile.ZipFile(file) as archive:
            names = archive.namelist()
            for name in names:
                if not is_safe_path(name):
                    raise ExtensionError(f"Archive contains unsafe path: {name}")

            # At the top, or inside a single folder when someone zipped the folder itself
            manifests = [n for n in names if n.split("/")[-1] == "manifest.json" and n.count("/") <= 1]
            if not manifests:
                raise ExtensionError("Archive is missing required manifest.json")
            manifest_name = min(manifests, key=lambda n: n.count("/"))

            with archive.open(manifest_name) as f:
                manifest = parse_json(f)

            root = manifest_name[:-len("manifest.json")]
            main = root + Path(manifest.main.replace("\\", "/")).as_posix()
            if main not in names:
                raise ExtensionError(f"Archive is missing its main file: {manifest.main}")
            return manifest
    except ExtensionError:
        raise
    except FileNotFoundError:
        raise ExtensionError(f"File does not exist: {file}") from None
    except zipfile.BadZipFile:
        raise ExtensionError(f"Not a valid .uce archive: {file}") from None
    except ValueError as exc:
        raise ExtensionError(f"Invalid JSON in manifest: {exc}") from exc
    # RuntimeError: password protected, NotImplementedError: unknown compression
    except (OSError, RuntimeError, NotImplementedError) as exc:
        raise ExtensionError(f"Can't read {file}: {exc}") from exc


def read_installed(folder):
    """(manifest, folder holding it) for one installed extension, or None if it isn't one."""
    for path in [folder / "manifest.json", *sorted(folder.glob("*/manifest.json"))]:
        if path.is_file():
            try:
                return parse_json(path), path.parent
            except (OSError, ValueError):
                return None
    return None


def find_installed(base=None):
    base = Path(base or ultracalc_cfgdir)
    if not base.is_dir():
        return []
    folders = sorted(p for p in base.iterdir() if p.is_dir() and not p.name.startswith("."))
    return [found for found in map(read_installed, folders) if found]


def list_extensions(base=None):
    """Manifests of every installed extension."""
    return [manifest for manifest, _ in find_installed(base)]


def folder_name(name):
    safe = re.sub(r"[^A-Za-z0-9._-]", "", re.sub(r"\s", "_", name)).strip(".")
    return safe or "unnamed_extension"


def install_extension(file, base=None):
    """Install a .uce into its own folder, replacing an older version. Returns the manifest."""
    manifest = validate_extension(file)
    base = Path(base or ultracalc_cfgdir)
    target = base / folder_name(manifest.name)
    cfg = base / DB_NAME
    query_extension(manifest.name, cfg)  # stop here if the database is unreadable

    # Only ever replace the same extension, never some other folder with that name
    if target.exists():
        existing = read_installed(target) if target.is_dir() else None
        if existing is None or existing[0].name != manifest.name:
            raise ExtensionError(f"{target} already exists and isn't '{manifest.name}', not replacing it")

    try:
        base.mkdir(parents=True, exist_ok=True)
        # Extract next to the target first, so a broken archive leaves the old version alone
        with tempfile.TemporaryDirectory(prefix=".install-", dir=base) as tmp:
            extracted = Path(tmp) / "new"
            with zipfile.ZipFile(file) as archive:
                archive.extractall(extracted)
            if target.exists():
                shutil.rmtree(target)
            extracted.rename(target)
        ext_db("add", manifest.name, cfg,
               {"version": manifest.version, "main": manifest.main, "folder": target.name})
    except (OSError, RuntimeError, NotImplementedError, zipfile.BadZipFile) as exc:
        raise ExtensionError(f"Could not install {manifest.name}: {exc}") from exc
    return manifest


def python_command(script):
    """The command that runs a Python script, also from inside the packaged exe."""
    if not getattr(sys, "frozen", False):
        return [sys.executable, str(script)]
    # The exe has no separate Python. UltraCalc.exe has one built in, see run_script
    app = Path(sys.executable).with_name("UltraCalc.exe")
    if not app.is_file():
        raise ExtensionError(f"{app.name} must be in the same folder to start this extension")
    return [str(app), RUN_FLAG, str(script)]


def run_script(script):
    """Run an extension's script inside this process."""
    sys.argv = [script]
    sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
    runpy.run_path(script, run_name="__main__")


def start_extension(name, base=None):
    """Launch an installed extension: .py runs with Python, .html opens in the browser."""
    for manifest, folder in find_installed(base):
        if manifest.name.lower() == name.lower():
            break
    else:
        raise ExtensionError(f"Extension '{name}' is not installed")

    main = (folder / manifest.main.replace("\\", "/")).resolve()
    if not main.is_file():
        raise ExtensionError(f"Main file is missing: {main}")

    suffix = main.suffix.lower()
    if suffix == ".py":
        try:
            # The variable gives a packaged extension its own unpacked files, so it survives us closing
            subprocess.Popen(python_command(main), cwd=main.parent, stdin=subprocess.DEVNULL,
                             env={**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"})
        except OSError as exc:
            raise ExtensionError(f"Could not start {manifest.name}: {exc}") from exc
    elif suffix in (".html", ".htm"):
        if not webbrowser.open(main.as_uri()):
            raise ExtensionError("Could not open a web browser")
    else:
        raise ExtensionError(f"Don't know how to start '{manifest.main}' (expected .py or .html)")
    return manifest


def extension_help():
    print("Extension commands\n"
          " ext install <file.uce> [-o <dir>] - Install an ultracalc extension from a .uce\n"
          " ext list [-d <dir>]               - List installed extensions\n"
          " ext start <name> [-d <dir>]       - Start an installed extension\n"
          " ext validate <file.uce>           - Check a .uce without installing it\n"
          " ext help                          - Show this text\n"
          "Put quotes around paths that contain spaces.")


def split_args(line):
    """Split a typed line on spaces, keeping "quoted parts" together and backslashes intact."""
    lexer = shlex.shlex(line, posix=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    lexer.escape = ""
    lexer.quotes = '"'
    try:
        return list(lexer)
    except ValueError:
        raise ExtensionError("Missing closing quote") from None


def run_command(args):
    """Run `ext <args>`. Raises ExtensionError when it fails."""
    command = args[0].lower() if args else "help"
    rest = []
    base = None
    remaining = iter(args[1:])
    for arg in remaining:
        if arg in ("-o", "--output", "-d", "--dir"):
            folder = next(remaining, None)
            if not folder:
                raise ExtensionError(f"{arg} needs a folder")
            base = Path(folder).expanduser()
        else:
            rest.append(arg)

    if command == "help":
        extension_help()
    elif command == "list":
        extensions = list_extensions(base)
        if not extensions:
            print("No extensions installed.")
        for ext in extensions:
            print(f"{ext.name} v{ext.version} (main: {ext.main})")
    elif command == "start":
        if not rest:
            raise ExtensionError("ext start requires <name>")
        print(f"Started {start_extension(' '.join(rest), base).name}")
    elif command in ("install", "load", "validate"):
        if len(rest) != 1:
            raise ExtensionError(f"ext {command} requires one <file.uce> (put quotes around paths with spaces)")
        file = Path(rest[0]).expanduser()
        if command == "validate":
            ext = validate_extension(file)
            print(f"Valid extension: {ext.name} v{ext.version} (main: {ext.main})")
        else:
            ext = install_extension(file, base)
            print(f"Installed extension: {ext.name} (v{ext.version})")
    else:
        raise ExtensionError(f"Unknown ext subcommand '{command}'. Type 'ext help' for usage")
