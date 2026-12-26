"""Project module boundaries shared by the freezer and the frozen bundle audit."""

EXCLUDED_MODULES = (
    "src.backend", "src.server", "src.native_service", "src.social_api",
    "src.store", "src.device", "src.client", "src.terminal", "src.ui", "v2", "rich",
)
REQUIRED_MODULES = (
    "src.gui.main_window", "src.gui.engine_worker", "src.gui.self_check",
    "src.application.session", "src.application.actions", "src.client_core.engine",
    "src.client_core.store", "src.client_core.transport", "src.client_core.device",
    "src.client_core.group_history", "src.client_core.group_invites", "src.client_core.transfers", "src.prekeys",
)


def excluded(name: str) -> bool:
    return any(name == root or name.startswith(root + ".") for root in EXCLUDED_MODULES)
