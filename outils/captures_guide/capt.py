"""Captures du guide neoSlice, SANS aucune fenêtre visible et SANS toucher aux vraies données.

- Dossier personnel de démonstration (USERPROFILE) : réglages, Espace Pro, exports isolés.
- Toute fenêtre reçoit WA_DontShowOnScreen avant d'être affichée (jamais à l'écran).
- La vue 3D (VTK) est rendue hors écran puis recollée dans la capture.
- Aucun logiciel externe lancé (slicer, navigateur, explorateur).

Usage : python capt.py scene1 scene2 ...   (sans argument : toutes)
"""
import os, sys, json, time, traceback
from pathlib import Path

S = Path(__file__).resolve().parent
H = S / "home"
OUT = S / ("captures" if os.environ.get("NS_LANG", "fr") == "fr" else "captures_" + os.environ["NS_LANG"])
OUT.mkdir(exist_ok=True)
os.environ["USERPROFILE"] = str(H)
os.environ["HOME"] = str(H)
os.environ["QT_QPA_PLATFORM"] = "windows"
os.environ["VTK_DEFAULT_RENDER_WINDOW_OFFSCREEN"] = "1"
os.environ["QT_SCALE_FACTOR"] = "2"
os.environ.setdefault("NS_THEME", "dark")

PREFS = H / ".neoslice" / "prefs.json"
p = json.loads(PREFS.read_text(encoding="utf-8"))
p.update({"theme": os.environ["NS_THEME"], "lang": os.environ.get("NS_LANG", "fr"),
          "autobk_dir": str(H / "Downloads").replace("\\", "/"), "autobk_enabled": False,
          "last_seen_version": "2.5.8", "tutorial_done": True, "pro_tutorial_done": True,
          "skip_welcome": True, "last_stl": r"D:\Impression 3D\Benchy.stl",
          "cost_country": "France", "cost_currency": "EUR", "auto_rotate": False})
p.pop("export_folder", None)
p.pop("export_mode", None)
PREFS.write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")

sys.path.insert(0, r"C:\neoSlice")
sys.path.insert(0, str(S))
os.chdir(r"C:\neoSlice")

# ── Garde-fous : rien ne sort du processus ──────────────────────────────────
import subprocess, webbrowser
_popen = subprocess.Popen
class _Popen(_popen):
    def __init__(self, args, *a, **k):
        txt = " ".join(map(str, args)) if isinstance(args, (list, tuple)) else str(args)
        if not any(m in txt.lower() for m in ("ollama", "llama", "git", "nvidia-smi", "wmic", "powershell", "reg ")):
            print("[BLOQUE] Popen", txt[:160])
            args = [sys.executable, "-c", "pass"]
        super().__init__(args, *a, **k)
subprocess.Popen = _Popen
os.startfile = lambda *a, **k: print("[BLOQUE] startfile", a[:1])
webbrowser.open = lambda *a, **k: print("[BLOQUE] navigateur", a[:1])

from PySide6.QtCore import Qt, QObject, QEvent, QPoint, QTimer, QRect
from PySide6.QtGui import QFont, QDesktopServices, QImage, QPainter, QPixmap, QColor
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox, QFileDialog, QWidget

QDesktopServices.openUrl = staticmethod(lambda *a, **k: print("[BLOQUE] url", a[:1]) or True)
for _n in ("getOpenFileName", "getExistingDirectory", "getOpenFileNames"):
    setattr(QFileDialog, _n, staticmethod(lambda *a, **k: ("", "")))
# Enregistrement : on accepte le nom proposé SEULEMENT s'il est dans le dossier de démonstration
QFileDialog.getSaveFileName = staticmethod(
    lambda *a, **k: ((str(a[2]), "") if len(a) > 2 and str(H) in str(a[2]) else ("", "")))
for _n in ("information", "warning", "critical", "question"):
    setattr(QMessageBox, _n, staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok))
QMessageBox.exec = lambda self, *a, **k: QMessageBox.StandardButton.Ok

def _exec_sans_blocage(self, *a, **k):
    self.show()
    return 0
QDialog.exec = _exec_sans_blocage


class _Invisible(QObject):
    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Type.Show and isinstance(obj, QWidget) and obj.isWindow():
            obj.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
        return False

app = QApplication(sys.argv)
app.setApplicationName("neoSlice")
_inv = _Invisible()
app.installEventFilter(_inv)

from ui.styles.theme import FONT_MAIN, MANAGER as THEME
app.setFont(QFont(FONT_MAIN, 10))
from PySide6.QtGui import QPalette
_tp = THEME.palette(); _qp = QPalette()
for role, key in ((QPalette.ColorRole.Window, "BG_VOID"), (QPalette.ColorRole.Base, "BG_SURFACE"),
                  (QPalette.ColorRole.AlternateBase, "BG_ELEVATED"), (QPalette.ColorRole.WindowText, "TEXT_PRIMARY"),
                  (QPalette.ColorRole.Text, "TEXT_PRIMARY"), (QPalette.ColorRole.Button, "BG_PANEL"),
                  (QPalette.ColorRole.ButtonText, "TEXT_PRIMARY")):
    _qp.setColor(role, QColor(_tp[key]))
app.setPalette(_qp)
try:
    from ui.styles.theme import apply_tooltip_style
    apply_tooltip_style()
except Exception:
    pass

import demo
demo.seed()

import ui.main_window as mwmod
mwmod.should_show_welcome = lambda: False
mwmod.should_show_tutorial = lambda: False
M = mwmod.MainWindow
for _n in ("_check_for_updates", "_check_base_updates", "_check_brands_update", "_demarrer_pont_neoforge"):
    if hasattr(M, _n):
        setattr(M, _n, lambda self, *a, **k: None)


def attendre(sec=0.5):
    fin = time.time() + sec
    while time.time() < fin:
        app.processEvents()
        time.sleep(0.015)


def attendre_que(cond, maxi=60):
    fin = time.time() + maxi
    while time.time() < fin:
        app.processEvents()
        try:
            if cond():
                return True
        except Exception:
            pass
        time.sleep(0.05)
    return False


def _vtk_children(w):
    from pyvistaqt import QtInteractor as Q
    res = [c for c in w.findChildren(QWidget) if isinstance(c, Q) and c.isVisibleTo(w) and c.width() > 20]
    if isinstance(w, Q):
        res.append(w)
    return res


def _coller_vtk(w, pa, origine=QPoint(0, 0)):
    for v in _vtk_children(w):
        try:
            v.render()
            dpr = w.devicePixelRatioF() or 1.0
            arr = v.screenshot(return_img=True, window_size=(int(v.width() * dpr), int(v.height() * dpr)))
            h, ww, _c = arr.shape
            q = QImage(arr.copy().data, ww, h, ww * 3, QImage.Format.Format_RGB888).copy()
            pos = v.mapTo(w, QPoint(0, 0)) + origine
            pa.drawImage(QRect(pos.x(), pos.y(), v.width(), v.height()), q)
        except Exception as e:
            print("vtk", e)


def capture(w, nom, rect=None, scale=1.0, superposer=True):
    """Capture `w` (widget), recolle la vue 3D et, pour la fenêtre principale, les
    petites fenêtres posées dessus (tutoriel, sphère d'Oen). Recadrage optionnel."""
    attendre(0.4)
    pix = w.grab()
    dpr = pix.devicePixelRatio() or 1.0
    img = pix.toImage().convertToFormat(QImage.Format.Format_RGB32)
    img.setDevicePixelRatio(dpr)
    pa = QPainter(img)
    _coller_vtk(w, pa)
    if superposer and w is mw:
        base = w.mapToGlobal(QPoint(0, 0))
        for t in QApplication.topLevelWidgets():
            if t is w or not t.isVisible() or t.width() < 10:
                continue
            o = t.mapToGlobal(QPoint(0, 0)) - base
            if not QRect(o, t.size()).intersects(w.rect()):
                continue
            ti = t.grab().toImage()
            sous = QPainter(ti)
            _coller_vtk(t, sous)
            sous.end()
            pa.drawImage(o, ti)
    pa.end()
    if rect is not None:
        img = img.copy(QRect(int(rect.x() * dpr), int(rect.y() * dpr), int(rect.width() * dpr), int(rect.height() * dpr)))
    if scale != 1.0:
        img = img.scaledToWidth(int(img.width() * scale), Qt.TransformationMode.SmoothTransformation)
    img.save(str(OUT / f"{nom}.png"))
    print("capture", nom, img.width(), "x", img.height())
    return img


def _ancien_capture(w, nom, rect=None, scale=1.0):
    attendre(0.4)
    pix = w.grab()
    img = pix.toImage().convertToFormat(QImage.Format.Format_RGB32)
    pa = QPainter(img)
    for v in _vtk_children(w):
        try:
            v.render()
            arr = v.screenshot(return_img=True, window_size=(v.width(), v.height()))
            h, ww, _c = arr.shape
            q = QImage(arr.copy().data, ww, h, ww * 3, QImage.Format.Format_RGB888).copy()
            pos = v.mapTo(w, QPoint(0, 0))
            pa.drawImage(QRect(pos.x(), pos.y(), v.width(), v.height()), q)
        except Exception as e:
            print("vtk", e)
    pa.end()
    if rect is not None:
        img = img.copy(rect)
    if scale != 1.0:
        img = img.scaledToWidth(int(img.width() * scale), Qt.TransformationMode.SmoothTransformation)
    img.save(str(OUT / f"{nom}.png"))
    print("capture", nom, img.width(), "x", img.height())
    return img


mw = None


def fenetre():
    global mw
    mw = M()
    mw.resize(1600, 1000)
    mw.show()
    attendre(3)
    return mw


def charger(chemin, attente=60):
    mw._on_stl_dropped(Path(chemin))
    ok = attendre_que(lambda: "ANALYSE OK" in mw._statusbar._msg.text().upper()
                      if hasattr(mw._statusbar, "_msg") else False, attente)
    attendre(2)
    return ok


SCENES = {}
def scene(f):
    SCENES[f.__name__] = f
    return f


if __name__ == "__main__":
    import scenes  # noqa: F401  (déclare les scènes)
    fenetre()
    noms = sys.argv[1:] or list(SCENES)
    for n in noms:
        try:
            print("== scène", n)
            SCENES[n]()
        except Exception:
            traceback.print_exc()
    os._exit(0)
