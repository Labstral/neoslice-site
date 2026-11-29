"""Scènes de capture du guide (chargées par capt.py)."""
import __main__ as C
from pathlib import Path
from PySide6.QtCore import QRect
from PySide6.QtWidgets import QApplication

scene = C.scene
BENCHY = r"D:\Impression 3D\Benchy.stl"


def mw():
    return C.mw


def fenetres(sauf=()):
    return [w for w in QApplication.topLevelWidgets()
            if w.isVisible() and w is not C.mw and w not in sauf and w.width() > 80]


def nouvelle_fenetre(action, attente=8):
    avant = set(fenetres())
    action()
    C.attendre_que(lambda: set(fenetres()) - avant, attente)
    C.attendre(1.5)
    nv = [w for w in fenetres() if w not in avant]
    print("nouvelles fenêtres", [type(w).__name__ for w in nv])
    return nv


def camera(az=-40, el=22, zoom=1.0):
    try:
        v = mw()._viewer._plotter
        v.view_isometric()
        v.camera.azimuth = az
        v.camera.elevation = el
        v.reset_camera()
        v.camera.zoom(zoom)
        v.render()
    except Exception as e:
        print("camera", e)


@scene
def vide():
    C.capture(mw(), "01_fenetre_vide")


@scene
def tutoriel():
    mw()._show_tutorial()
    C.attendre(2)
    t = mw()._tutorial
    for i in range(3):
        C.capture(mw(), f"00_tutoriel_{i}")
        try:
            t._next()
        except Exception as e:
            print("tuto", e)
            break
        C.attendre(1.2)
    try:
        t._finish() if hasattr(t, "_finish") else t.close()
    except Exception:
        pass
    C.attendre(1)


@scene
def bienvenue():
    nv = nouvelle_fenetre(mw()._show_welcome)
    for w in nv:
        C.capture(w, "00_bienvenue")
        w.close()


@scene
def charge():
    ok = C.charger(BENCHY)
    print("chargé", ok)
    camera()
    C.capture(mw(), "02_benchy_charge")


@scene
def valider():
    fs = mw()._filament_selector
    fs._btn_confirm_printer.click()
    C.attendre(1.5)
    fs._btn_confirm_filament.click()
    C.attendre(2)
    camera()
    C.capture(mw(), "03_valide")


@scene
def intention():
    it = mw()._intent_selector
    print("groupes", [getattr(g, "_title", "?") for g in it._groups])
    for g in it._groups[:2]:
        try:
            g._toggle()
        except Exception as e:
            print("toggle", e)
    C.attendre(1.5)
    C.capture(mw(), "04_intention", QRect(0, 50, 360, 910))
    for g in it._groups[:2]:
        g._toggle()
    C.attendre(1)


@scene
def generer():
    it = mw()._intent_selector
    it._on_generate()
    C.attendre_que(lambda: mw()._params_preview._btn_comparer.isVisible(), 90)
    C.attendre(3)
    camera()
    C.capture(mw(), "05_genere")


@scene
def comparateur():
    nv = nouvelle_fenetre(mw()._comparer_reglages, 60)
    C.attendre(8)
    for w in nv:
        C.capture(w, "06_comparateur")
        w.close()


@scene
def orientation():
    mw()._analysis_panel.orientation._open_btn.click()
    C.attendre(2)
    pan = mw()._orient_panel
    C.capture(mw(), "07_orientation_panneau")
    try:
        pan._analyse_btn.click()
    except Exception as e:
        print("analyse", e)
    C.attendre(15)
    C.capture(mw(), "07_orientation_propositions")
    try:
        pan._close_btn.click()
    except Exception:
        pass
    C.attendre(1)


@scene
def export():
    avant = set(fenetres())
    mw()._on_export_requested()
    C.attendre_que(lambda: set(fenetres()) - avant, 60)
    C.attendre(4)
    nv = [w for w in fenetres() if w not in avant]
    for w in nv:
        C.capture(w, "08_export_resultat")
    C.capture(mw(), "08_export_sur_fenetre")
    for w in nv:
        w.close()
    C.attendre(1)
    print("exports", [p.name for p in (C.H / "Downloads").iterdir()])
    C.capture(mw(), "08_barre_export", QRect(0, 940, 1600, 60))


@scene
def serie():
    sb = mw()._statusbar
    try:
        sb._serie_spin.setValue(6)
    except Exception as e:
        print("serie", [a for a in dir(sb) if "serie" in a.lower()], e)
    C.attendre(1)
    try:
        mw()._apercu_serie()
    except Exception as e:
        print("apercu serie", e)
    C.attendre(4)
    camera(-30, 35, 1.0)
    C.capture(mw(), "09_serie")
    try:
        sb._serie_spin.setValue(1)
    except Exception:
        pass


@scene
def reglages():
    from ui.components.settings_dialog import SettingsDialog
    d = SettingsDialog(mw())
    d.show()
    C.attendre(1.5)
    d.resize(d.width(), max(d.height(), 900))
    C.attendre(1)
    C.capture(d, "10_reglages")
    try:
        from PySide6.QtWidgets import QScrollArea
        sa = d.findChildren(QScrollArea)
        if sa:
            inner = sa[0].widget()
            C.capture(inner, "10_reglages_complet")
    except Exception as e:
        print("reglages", e)
    d.close()


@scene
def paywall():
    from ui.components.paywall_dialog import PaywallDialog
    d = PaywallDialog(mw())
    d.show()
    C.attendre(2)
    C.capture(d, "11_activation_pro")
    d.close()


@scene
def modules():
    from ui.components.modules_dialog import ModulesDialog
    nv = nouvelle_fenetre(lambda: ModulesDialog.ouvrir(mw()))
    for w in nv:
        C.capture(w, "12_modules")
        w.close()


@scene
def diagnostic():
    from ui.components.defect_diagnostic import DefectDiagnosticDialog
    d = DefectDiagnosticDialog(mw())
    d.show()
    C.attendre(2)
    C.capture(d, "13_diagnostic")
    d.close()


@scene
def espace_pro():
    from ui.components.pro_hub import ProHubDialog
    for k in ("dashboard", "spools", "purchases", "quote", "orders", "journal", "library",
              "invoice", "clients", "apporteurs", "products"):
        h = ProHubDialog(mw(), devis_context=mw()._devis_context(), initial_tab=k)
        h.show()
        h.resize(1200, 780)
        C.attendre(2)
        C.capture(h, f"14_pro_{k}")
        h.close()
        C.attendre(0.5)


@scene
def neogen():
    mw()._open_neogen()
    C.attendre(3)
    C.capture(mw(), "15_neogen_accueil")
    pan = mw()._neogen_panel
    try:
        pan._input.setText("porte-clé" if __import__("os").environ.get("NS_LANG", "fr") == "fr" else "keychain")
        pan._lancer_recherche()
        C.attendre(3)
        C.capture(mw(), "15_neogen_recherche")
    except Exception as e:
        print("recherche", e)
    for ident, nom in (("porte_cle", "15_neogen_porte_cle"), ("qrcode", "15_neogen_qrcode")):
        try:
            pan._choisir_resultat(ident)
        except Exception as e:
            print("objet", e)
        C.attendre(8)
        camera(-25, 40, 1.0)
        C.capture(mw(), nom)


@scene
def oen():
    v = mw()._viewer
    nv = nouvelle_fenetre(v._open_assistant, 10)
    C.attendre(2)
    for w in nv:
        C.capture(w, "16_oen")
        try:
            if __import__("os").environ.get("NS_LANG", "fr") != "fr":
                raise RuntimeError("pas de question en anglais")
            w._input.setText("Mon PETG fait des fils entre les pièces, que faire ?")
            w._on_send()
            fini = C.attendre_que(lambda: w._worker is not None and not w._worker.isRunning(), 240)
            print("oen fini", fini)
            C.attendre(2)
            C.capture(w, "16_oen_reponse")
        except Exception as e:
            print("oen", e)
        C.capture(mw(), "16_oen_sur_fenetre")
        w.hide()
        C.attendre(1)


@scene
def plusieurs():
    mw()._on_new_piece()
    C.attendre(2)
    ok = C.charger(r"D:\Impression 3D\Benchy Display + Etiquette.3mf", 120)
    print("multi chargé", ok)
    C.attendre(3)
    camera(-30, 30, 1.0)
    C.capture(mw(), "17_plusieurs_pieces")
    try:
        cb = [c for c in mw()._viewer.findChildren(__import__("PySide6.QtWidgets", fromlist=["QCheckBox"]).QCheckBox)
              if "ragil" in c.text()]
        print("cases", [c.text() for c in cb])
        if cb:
            cb[0].setChecked(True)
            C.attendre(4)
            C.capture(mw(), "17_carte_fragilite")
    except Exception as e:
        print("fragilite", e)


@scene
def neoforge():
    from core.neoforge.lanceur import demarrer
    nv = nouvelle_fenetre(lambda: setattr(C, "_forge", demarrer(QApplication.instance())), 60)
    C.attendre(6)
    f = getattr(C, "_forge", None)
    print("forge", type(f).__name__ if f is not None else None)
    cibles = nv or ([f] if f is not None else [])
    for i, w in enumerate(cibles):
        try:
            w.resize(1500, 920)
        except Exception:
            pass
        C.attendre(3)
        C.capture(w, f"18_neoforge_{i}")


@scene
def oen2():
    v = mw()._viewer
    nv = nouvelle_fenetre(v._open_assistant, 10)
    C.attendre(2)
    for w in nv:
        for q in ("Comment éviter les fils (stringing) avec du PETG ?",):
            w._input.setText(q)
            w._on_send()
            C.attendre_que(lambda: w._worker is not None and not w._worker.isRunning(), 240)
            C.attendre(2)
            print("REPONSE_OEN:", w._history[-1]["content"][:1500].replace("\n", " | "))
            C.capture(w, "16_oen_reponse2")


# ── Captures d'éléments ENTIERS (cadrage propre, rien de rogné) ──────────────
@scene
def composants():
    m = mw()
    C.capture(m._left_scroll.widget(), "c_colonne_gauche")
    C.capture(m._filament_selector, "c_config")
    C.capture(m._drop_zone, "c_import")
    it = m._intent_selector
    it._groups[0]._toggle()
    C.attendre(1.5)
    C.capture(it, "c_instruction")
    it._groups[0]._toggle()
    C.attendre(1)
    C.capture(m._analysis_panel, "c_analyse")
    camera(-40, 22, 1.25)
    C.capture(m._viewer, "c_vue3d")
    C.capture(m._params_preview, "c_parametres")
    C.capture(m._statusbar, "c_barre")


@scene
def orient2():
    m = mw()
    m._analysis_panel.orientation._open_btn.click()
    C.attendre(2)
    pan = m._orient_panel
    pan._analyse_btn.click()
    C.attendre(15)
    C.capture(pan, "c_orientation_panneau")
    camera(-40, 22, 1.25)
    C.capture(m._viewer, "c_orientation_vue")
    pan._close_btn.click()
    C.attendre(1)


@scene
def neogen2():
    m = mw()
    m._open_neogen()
    C.attendre(3)
    pan = m._neogen_panel
    pan._input.setText("porte-clé" if __import__("os").environ.get("NS_LANG", "fr") == "fr" else "keychain")
    pan._lancer_recherche()
    C.attendre(3)
    pan._tabs.setCurrentIndex(1)
    C.attendre(2)
    C.capture(pan, "c_neogen_recherche")
    for ident, nom in (("porte_cle", "c_neogen_porte_cle"), ("qrcode", "c_neogen_qrcode")):
        pan._choisir_resultat(ident)
        C.attendre(8)
        from PySide6.QtCore import QEvent
        for _i in range(3):
            QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete.value)
            C.attendre(1)
        C.capture(pan, nom + "_panneau")
        camera(-30, 40, 1.4)
        C.capture(m._viewer, nom + "_vue")
    m._open_neogen()
    C.attendre(1)


@scene
def reglages2():
    from ui.components.settings_dialog import SettingsDialog
    from PySide6.QtWidgets import QScrollArea
    d = SettingsDialog(mw())
    d.show()
    C.attendre(1.5)
    sa = d.findChildren(QScrollArea)
    if sa:
        manque = sa[0].widget().sizeHint().height() - sa[0].viewport().height()
        d.setFixedHeight(d.height() + max(0, manque) + 12)
        C.attendre(1.5)
    C.capture(d, "c_reglages")
    d.close()


@scene
def plusieurs2():
    m = mw()
    m._on_new_piece()
    C.attendre(2)
    C.charger(r"D:\Impression 3D\Benchy Display + Etiquette.3mf", 120)
    C.attendre(3)
    camera(-30, 30, 1.15)
    C.capture(m._viewer, "c_plusieurs_vue")
    from PySide6.QtWidgets import QCheckBox
    cb = [c for c in m._viewer.findChildren(QCheckBox) if "ragil" in c.text()]
    if cb:
        cb[0].setChecked(True)
        C.attendre(4)
        C.capture(m._viewer, "c_fragilite_vue")


@scene
def serie2():
    m = mw()
    sb = m._statusbar
    sb._serie_spin.setValue(6)
    C.attendre(1)
    m._apercu_serie()
    C.attendre(4)
    camera(-30, 35, 1.2)
    C.capture(m._viewer, "c_serie_vue")
    sb._serie_spin.setValue(1)
