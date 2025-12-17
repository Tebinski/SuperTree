from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterator
import keyword

_VALUE = object()                 # sentinel interno (no colisiona con strings)
PLAIN_VALUE_KEY = "__value__"     # clave serializable para to_plain()


def _is_dot_key(k: str) -> bool:
    """True si k se puede usar con sintaxis .k (identificador válido y no keyword)."""
    return k.isidentifier() and not keyword.iskeyword(k) and not k.startswith("_")


def _to_plain_any(x: Any) -> Any:
    """Convierte recursivamente la estructura interna (con sentinel) a una serializable."""
    if isinstance(x, dict):
        out: dict[str, Any] = {}
        if _VALUE in x:
            out[PLAIN_VALUE_KEY] = _to_plain_any(x[_VALUE])
        for k, v in x.items():
            if k is _VALUE:
                continue
            # k debería ser str si viene de tu TXT, pero lo forzamos por seguridad
            out[str(k)] = _to_plain_any(v)
        return out
    return x


def _iter_leaves_any(x: Any, path: tuple[str, ...]) -> Iterator[tuple[tuple[str, ...], Any]]:
    """Itera hojas. Incluye el valor propio del nodo como hoja en la ruta del nodo."""
    if isinstance(x, dict):
        if _VALUE in x:
            yield path, x[_VALUE]
        for k, v in x.items():
            if k is _VALUE:
                continue
            yield from _iter_leaves_any(v, path + (str(k),))
    else:
        yield path, x


@dataclass(frozen=False)
class PathProxy:
    root: "SuperTree"
    path: tuple[str, ...]

    # --------- navegación / resolución ---------

    def _resolve(self) -> Any:
        cur: Any = self.root._data
        for k in self.path:
            cur = cur[k]
        return cur

    def _ensure_dict_at_path(self) -> dict[str, Any]:
        """
        Garantiza que en cada segmento de path hay un dict.
        Si encuentra una hoja, la convierte en dict guardando el valor previo en _VALUE.
        """
        cur: dict[str, Any] = self.root._data
        for k in self.path:
            nxt = cur.get(k, None)

            if isinstance(nxt, dict):
                cur = nxt
                continue

            if nxt is None:
                nxt = {}
            else:
                # keep_value: hoja -> nodo con valor propio + hijos
                nxt = {_VALUE: nxt}

            cur[k] = nxt
            cur = nxt

        return cur

    # --------- dot access ---------

    def __getattr__(self, key: str) -> "PathProxy":
        if not _is_dot_key(key):
            raise AttributeError(key)
        return PathProxy(self.root, self.path + (key,))

    def __setattr__(self, key: str, value: Any) -> None:
        # permitir set de campos del dataclass
        if key in ("root", "path"):
            object.__setattr__(self, key, value)
            return

        if not _is_dot_key(key):
            raise AttributeError(key)

        parent = self._ensure_dict_at_path()
        existing = parent.get(key, None)

        if isinstance(existing, dict):
            # si ya era nodo, ponemos/actualizamos su valor propio
            existing[_VALUE] = value
        else:
            # si era hoja o no existía, lo dejamos como hoja
            parent[key] = value

    def __delattr__(self, key: str) -> None:
        if not _is_dot_key(key):
            raise AttributeError(key)
        parent = self._resolve()
        if not isinstance(parent, dict):
            raise TypeError("Cannot delete a child from a leaf node.")
        del parent[key]

    # --------- keys “raras” ---------

    def k(self, key: str) -> "PathProxy":
        """Añade una key cualquiera (espacios, guiones, puntos…) a la ruta."""
        return PathProxy(self.root, self.path + (key,))

    # --------- API explícita para valor propio / hijos ---------

    def value(self, default: Any = None) -> Any:
        """Devuelve el valor propio del nodo (si existe), o default."""
        try:
            x = self._resolve()
        except KeyError:
            return default

        if isinstance(x, dict):
            return x.get(_VALUE, default)
        return x  # hoja simple

    def set_value(self, value: Any) -> None:
        """Fuerza a que la ruta sea nodo y asigna su valor propio (_VALUE)."""
        if not self.path:
            raise ValueError("Empty path.")
        *parents, last = self.path
        parent_dict = PathProxy(self.root, tuple(parents))._ensure_dict_at_path()
        existing = parent_dict.get(last, None)
        if isinstance(existing, dict):
            existing[_VALUE] = value
        elif existing is None:
            parent_dict[last] = {_VALUE: value}
        else:
            parent_dict[last] = {_VALUE: value}  # hoja -> nodo con valor

    def children(self) -> dict[str, Any]:
        """Devuelve solo los hijos (sin el valor propio)."""
        x = self._resolve()
        if not isinstance(x, dict):
            return {}
        return {str(k): v for k, v in x.items() if k is not _VALUE}

    def path_str(self, sep: str = ".") -> str:
        """Devuelve la ruta actual en formato "A.B.C" (configurable)."""
        return sep.join(self.path)

    def to_plain(self) -> Any:
        """Versión serializable del subárbol en esta ruta."""
        try:
            x = self._resolve()
        except KeyError:
            return None
        return _to_plain_any(x)

    def __repr__(self) -> str:
        # que print(d.A.B) sea informativo
        return repr(self.to_plain())


