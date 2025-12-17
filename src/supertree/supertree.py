from __future__ import annotations

from typing import Any, Iterator

from .pathproxy import PathProxy, _is_dot_key, _VALUE, _to_plain_any, _iter_leaves_any


class SuperTree:
    def __init__(self) -> None:
        self._data: dict[str, Any] = {}

    # dot access solo para keys “válidas”
    def __getattr__(self, key: str) -> PathProxy:
        if not _is_dot_key(key):
            raise AttributeError(key)
        return PathProxy(self, (key,))

    def __setattr__(self, key: str, value: Any) -> None:
        # atributos internos normales
        if key.startswith("_"):
            object.__setattr__(self, key, value)
            return
        if not _is_dot_key(key):
            raise AttributeError(key)

        existing = self._data.get(key, None)
        if isinstance(existing, dict):
            existing[_VALUE] = value
        else:
            self._data[key] = value

    def __delattr__(self, key: str) -> None:
        if not _is_dot_key(key):
            raise AttributeError(key)
        del self._data[key]

    # bracket access (top-level) para keys “raras”
    def __getitem__(self, key: str) -> Any:
        return self._data[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self._data[key] = value

    def __delitem__(self, key: str) -> None:
        del self._data[key]

    def k(self, key: str) -> PathProxy:
        return PathProxy(self, (key,))

    # serialización / comparación
    def to_plain(self) -> dict[str, Any]:
        return _to_plain_any(self._data)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, SuperTree):
            return NotImplemented
        return self.to_plain() == other.to_plain()

    def iter_leaves(self) -> Iterator[tuple[tuple[str, ...], Any]]:
        yield from _iter_leaves_any(self._data, ())

    def to_flat_dict(self, sep: str = ".") -> dict[str, Any]:
        return {sep.join(path): v for path, v in self.iter_leaves()}

    def __repr__(self) -> str:
        return f"SuperTree({self.to_plain()!r})"
