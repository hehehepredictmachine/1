"""Test environment: isolated data dir per test case, backend on sys.path, synthetic MT5."""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# the terminal simulator closes the market at the weekend; offline tests must not depend on the day they are run
os.environ.setdefault("MQ_FAKE_MARKET_ALWAYS_OPEN", "1")
os.environ.setdefault("MQ_BASKETS_OFFLINE", "1")          # 1.41: no Hyperliquid calls from the test suite
sys.path.insert(0, str(ROOT / "backend"))

UTC = timezone.utc

# ------------------------------------------------------------------------------------------- 1.46.1: what this copy of the program is
# The same suite runs in the repository (git, OWNER edition) and in the unpacked release packages (05_TESTY_OFFLINE.bat). A package is
# built from tools/build_release.tracked(): no .git, no release/ archive/ update_charts/ tools/research/ ...; the CLIENT package also
# without verify_release.OWNER_ONLY, with the licensing/_edition.py marker and a licence-locked API. Tests that need what a package does
# not have are skipped there with a reason (the shared conditions below) - in the repository none of them skips anything.
_LICENSING = ROOT / "backend" / "masterquo" / "licensing"
CLIENT_MARKER = _LICENSING / "_edition.py"         # written only into the client package (tools/build_release.client_marker)
GIT_REPO = (ROOT / ".git").exists()                # a directory in the repository, a file in a git worktree; a package has none
OWNER_FILES = (_LICENSING / "owner.py").is_file()  # verify_release.OWNER_ONLY are present (repository / OWNER package)
# as masterquo.licensing.edition.edition(), read ONCE at import (test discovery): a test that sets PMW_EDITION=CLIENT for its own
# client-edition case (test_license_client - with the PMW_TEST_* overrides of the repository) does not switch the other tests
CLIENT_EDITION = (os.environ.get("PMW_EDITION", "").strip().upper() == "CLIENT" or CLIENT_MARKER.exists() or not OWNER_FILES)


def skip_client(why: str):
    """The test needs the unlocked API / engine / panel. The CLIENT edition without a licence answers 402 LICENSE_REQUIRED (api/app.py
    Guard), does not start the engine (runtime.py: start after activation) and the panel shows the licence screen - intended product
    behaviour; the client edition has no test bypass (licensing/edition.dev_overrides() is False there)."""
    return unittest.skipIf(CLIENT_EDITION, f"edycja KLIENTA bez licencji (402 LICENSE_REQUIRED, silnik nie startuje): {why}")


def needs_owner_files(why: str):
    """The test imports / reads a file of verify_release.OWNER_ONLY (licensing/owner.py, signing.py, api/owner_routes.py,
    LicenseGeneratorPanel.tsx ...) - removed from the client package."""
    return unittest.skipUnless(OWNER_FILES, f"brak plików wersji właściciela (verify_release.OWNER_ONLY) w paczce klienta: {why}")


def needs_git(why: str):
    """The test lists files with git (git ls-files) - a release package has no .git."""
    return unittest.skipUnless(GIT_REPO, f"brak repozytorium git (paczka wydania nie ma .git): {why}")


def repo_only(path: str, why: str = ""):
    """The test reads `path`, which exists only in the repository (tools/build_release.tracked() never packages it)."""
    return unittest.skipUnless((ROOT / path).exists(), f"{path} jest tylko w repozytorium – nie wchodzi do paczki wydania"
                               + (f": {why}" if why else ""))


def api_sources() -> str:
    """Source text of the bot API routes: api/app.py + api/schemas.py + api/routes/*.py. Etap 4 krok B moved the handlers of
    create_app from api/app.py to api/routes/<domain>.py unchanged - tests that read the handler source read all of it."""
    api = ROOT / "backend" / "masterquo" / "api"
    files = [api / "app.py", api / "schemas.py", *sorted((api / "routes").glob("*.py"))]
    return "\n".join(f.read_text(encoding="utf-8") for f in files)


class TempData:
    def __init__(self):
        self.dir = tempfile.mkdtemp(prefix="mq_test_")
        self.prev = os.environ.get("MASTERQUO_DATA_DIR")
        os.environ["MASTERQUO_DATA_DIR"] = self.dir

    def close(self):
        if self.prev is None:
            os.environ.pop("MASTERQUO_DATA_DIR", None)
        else:
            os.environ["MASTERQUO_DATA_DIR"] = self.prev
        shutil.rmtree(self.dir, ignore_errors=True)


class Clock:
    """Mutable clock for deterministic time tests."""

    def __init__(self, start: datetime | None = None):
        self.t = start or datetime.now(UTC)

    def __call__(self) -> datetime:
        return self.t

    def advance(self, seconds: float) -> None:
        self.t = self.t + timedelta(seconds=seconds)


def wait_for(pred, timeout: float = 30.0, step: float = 0.1) -> bool:
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if pred():
            return True
        time.sleep(step)
    return False


def core(fake_kwargs: dict | None = None, symbol: str = "XAUUSD-"):
    """Build config/db/bus/log/worker/bridge on a FakeMT5 (not started)."""
    from masterquo.config import ConfigStore
    from masterquo.db.database import Database
    from masterquo.events import AppLog, EventBus
    from masterquo.mt5.bridge import MarketBridge
    from masterquo.mt5.fake import FakeMT5
    from masterquo.mt5.worker import MT5Worker
    cfg = ConfigStore()
    if symbol != cfg.get().mt5.symbol:
        cfg.update({"mt5": {"symbol": symbol}, "assets": {"mappings": {"XAUUSD": {"broker_symbol": symbol, "status": "USER_SPECIFIED"}}}})
    db = Database()
    bus = EventBus()
    log = AppLog(db, bus)
    fake = FakeMT5(**(fake_kwargs or {}))
    worker = MT5Worker(lambda: fake)
    worker.start()
    bridge = MarketBridge(cfg, worker, db, bus, log)
    return cfg, db, bus, log, fake, worker, bridge


def bar(t_open: datetime, o, h, l, c, closed=True, available=None, tv=100):
    iso = lambda d: d.astimezone(UTC).isoformat().replace("+00:00", "Z")  # noqa: E731
    conf = t_open + timedelta(minutes=15)
    return {"t_raw": int(t_open.timestamp()), "open_utc": iso(t_open), "o": o, "h": h, "l": l, "c": c, "tv": tv, "rv": 0,
            "spread": 10, "closed": closed, "close_confirmed_utc": iso(conf) if closed else None,
            "available_at": iso(available or conf) if closed else None, "basis": "OBSERVED", "revision": 0}
