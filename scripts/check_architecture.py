"""Check runtime imports and both package manifests without starting either app."""

from __future__ import annotations

import ast
from graphlib import TopologicalSorter
from importlib.util import resolve_name
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
SHARED = {"shared", "groups", "pio", "social"}
RELAY = {"backend", "server", "native_service", "social_api"}
CLIENT = {"client_core", "attachments", "call", "desktop_profile", "double_ratchet",
          "prekeys", "protocol", "voice", "x3dh"}
TERMINAL = {"client", "terminal", "ui"}
COMPAT = {"device", "store"}


def module(path: Path) -> str:
    return ".".join(path.with_suffix("").parts).removesuffix(".__init__")


def imports(path: Path, package: str, known: set[str]) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
    result: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and ast.unparse(node.test) in {"TYPE_CHECKING", "typing.TYPE_CHECKING"}:
            node.body = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            result.update(item.name for item in node.names)
        elif isinstance(node, ast.ImportFrom):
            parent = resolve_name("." * node.level + (node.module or ""), package)
            result.add(parent)
            result.update(f"{parent}.{item.name}" for item in node.names
                          if f"{parent}.{item.name}" in known)
    return result


def check_edge(source: str, target: str) -> None:
    layer = source.split(".")[1]
    if target == "src" or layer in COMPAT:
        return
    if not target.startswith("src."):
        external = target.split(".")[0]
        if ((external == "PySide6" and layer != "gui")
                or (external == "rich" and layer not in TERMINAL)
                or (external in {"sqlite3", "websockets"} and layer in SHARED | {"gui"})
                or (external == "keyring" and layer in SHARED | RELAY)):
            raise ValueError(f"Forbidden import: {source} -> {target}")
        return
    dest = target.split(".")[1]
    allowed = SHARED
    if layer in RELAY:
        allowed = SHARED | RELAY
    elif layer in CLIENT:
        allowed = SHARED | CLIENT
    elif layer == "application":
        allowed = SHARED | CLIENT | {"application"}
    elif layer == "gui":
        allowed = SHARED | {"gui", "application", "attachments", "call", "desktop_profile", "prekeys", "voice"}
        if target in {"src.client_core.conversations", "src.client_core.device"}:
            return
    elif layer in TERMINAL:
        allowed = SHARED | CLIENT | TERMINAL
    if dest not in allowed:
        raise ValueError(f"Forbidden import: {source} -> {target}")


def reachable(graph: dict[str, set[str]], entry: str) -> set[str]:
    seen = set()
    todo = [entry]
    while todo:
        name = todo.pop()
        if name not in seen:
            seen.add(name)
            todo.extend(graph[name])
    return seen


def main() -> None:
    files = {module(path.relative_to(ROOT)): path for path in (ROOT / "src").rglob("*.py")}
    known = set(files)
    graph: dict[str, set[str]] = {}
    for name, path in files.items():
        parent = name.rpartition(".")[0]
        package = name if path.stem == "__init__" else parent
        deps = imports(path, package, known)
        for target in deps:
            if name == "src":
                if target != "__future__":
                    raise ValueError("Keep src/__init__.py dependency-free")
            else:
                check_edge(name, target)
        edges = {target for target in deps if target.startswith("src.")}
        if parent:
            edges.add(parent)
        if edges - known:
            raise ValueError(f"{name} imports missing modules: {sorted(edges - known)}")
        graph[name] = edges
    TopologicalSorter(graph).prepare()

    server = reachable(graph, "src.native_service")
    manifest = runpy.run_path(str(ROOT / "deploy/package_server.py"))["MODULES"]
    packaged = {module(Path("src", path + ".py")) for path in manifest}
    if server != packaged:
        raise ValueError(f"Server package missing {sorted(server - packaged)}, extra {sorted(packaged - server)}")

    desktop = reachable(graph, "src.gui.__main__")
    policy = runpy.run_path(str(ROOT / "desktop/bundle_policy.py"))
    forbidden = sorted(name for name in desktop if policy["excluded"](name))
    missing = sorted(set(policy["REQUIRED_MODULES"]) - desktop)
    if forbidden or missing:
        raise ValueError(f"Desktop imports forbidden {forbidden}, missing {missing}")
    print(f"{len(files)} source modules, {len(desktop)} desktop modules, {len(server)} server modules. "
          "No runtime import cycles or packaging conflicts.")


if __name__ == "__main__":
    main()
