import json
import zipfile
import os

ultracalc_cfgdir = os.path.join("~", "config", "ultracalc", "extensions")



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
    def __getattr__(//self, name):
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


# TODO: validate the manifest: name, version and main must be non-empty strings, and main must not be absolute or contain `..`
class ExtensionManifest(ManifestNode):
    pass


def parse_json(json_file):
    if isinstance(json_file, (str, os.PathLike)):
        with open(json_file, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = json.load(json_file)

    if not isinstance(data, dict):
        raise ValueError("Extension manifest root must be a JSON object")

    return ExtensionManifest(data)


# TODO: return the result, callers can't use a print. extcfg is unused, and `as cfg` overwrites the parameter
# TODO: handle a config file that is missing or isn't valid JSON
def query_extension(exid, cfg, extcfg):
    with open(cfg, "r", encoding="utf-8") as cfg:
        config = json.load(cfg)
    # FIXME: this compares the whole config to exid. Look exid up among the installed extensions instead
    if config != exid:
        new_status = True
    elif config == exid:
        new_status = False

    # TODO: new_status is just a bool, so this can be a plain if/else
    if new_status == True:
        print("Extension not found, continuing")
    elif new_status == False:
        print("Extensions pre-existing")


# TODO: actually save/remove the entry, this only prints. Also reject unknown actions, and rename id (shadows the builtin)
def ext_db(ar, id):
    if ar == "add":
        print(f"Adding entry for {id}")
    elif ar == "remove":
        print(f"Removing entry for {id}")


# TODO: add list_extensions() and validate_extension() (both are in extensionparser.cpp)
# TODO: catch FileNotFoundError and zipfile.BadZipFile, a bad path or file crashes right now
# TODO: return one kind of thing. It's a manifest on success but the int 33 on failure, raising would be cleaner
# TODO: cfg is unused. Call query_extension/ext_db here once they work
def install_extension(file, cfg):
    # FIXME: validate the manifest inside the zip BEFORE extracting, so bad archives never touch the disk
    # FIXME: extract to a subfolder per extension (sanitized name). They all share one folder now, so each install overwrites
    # the last manifest.json, and an archive with no manifest passes by using the old one
    with zipfile.ZipFile(file, "r") as zip_ref:
        zip_ref.extractall(ultracalc_cfgdir)

    files = os.listdir(ultracalc_cfgdir)
    # TODO: remove debug print
    print(files)
    if "manifest.json" in files:
        print("Config found")
        manifest_path = os.path.join(ultracalc_cfgdir, "manifest.json")
        try:
            manifest = parse_json(manifest_path)
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            print(f"Invalid manifest: {exc}")
            statcode = 33
            return statcode
        return manifest
    else:
        print("Invalid extension")
        statcode = 33
        return statcode
