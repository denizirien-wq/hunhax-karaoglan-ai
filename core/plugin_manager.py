"""Small optional plugin loader used by the voice assistant.

Missing optional plugins never prevent the main application from starting.
Plugins are loaded only from the local plugins package and must expose a
module-level create_plugin() factory. No arbitrary paths or commands run.
"""
from importlib import import_module


class PluginManager:
    OPTIONAL_PLUGINS = ()

    def __init__(self):
        self._plugins = {}

    def discover(self):
        self._plugins.clear()
        for name in self.OPTIONAL_PLUGINS:
            try:
                module = import_module(f"plugins.{name}")
                factory = getattr(module, "create_plugin", None)
                if callable(factory):
                    self._plugins[name] = factory()
            except Exception:
                # Optional plugin errors must not break voice chat startup.
                continue
        return dict(self._plugins)

    def get(self, name):
        return self._plugins.get(name)
