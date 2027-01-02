"""Keep integrity checks active in explicitly relocated or instrumented test runtimes."""
import hashlib
import json
from pathlib import Path


def repin_fixture(live, *names):
    source = Path(__file__).resolve().parents[1] / 'src'
    inventory = live / 'lib/runtime-files.json'
    index = live / 'lib/AssetVersions.php'
    entries = json.loads(inventory.read_bytes())
    old_hash = hashlib.sha256(inventory.read_bytes()).hexdigest()
    assert old_hash in index.read_text()
    for rel in names:
        original = (source / rel).read_bytes()
        if live.name == 'crimson-core-login':
            from distribution import companion_source
            original = companion_source(rel, original)
        elif live.name == 'crimson-core' and 'lib/Login.php' not in entries:
            from distribution import select_core
            original = select_core(original)
        assert live.resolve() != source and entries[rel] == hashlib.sha256(original).hexdigest()
        entries[rel] = hashlib.sha256((live / rel).read_bytes()).hexdigest()
    inventory.write_text(json.dumps(entries))
    index.write_text(index.read_text().replace(old_hash, hashlib.sha256(inventory.read_bytes()).hexdigest()))
