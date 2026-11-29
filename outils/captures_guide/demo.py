"""Données d'atelier FICTIVES pour les captures du guide (écrites dans le faux dossier personnel)."""
from datetime import date, timedelta


def j(n):
    return (date(2026, 11, 28) - timedelta(days=n)).isoformat()


def seed():
    from core.business import store as s
    if s.list_clients():
        return
    s.save_company({
        "nom": "Atelier Lumen 3D", "forme": "EI", "adresse": "12 rue des Tanneurs",
        "cp": "69002", "ville": "Lyon", "pays": "France", "email": "contact@atelier-lumen.fr",
        "tel": "+33 4 78 00 00 00", "id_fiscal": "", "iban": "FR76 3000 6000 0112 3456 7890 189",
        "reg_number": "912 345 678 00011", "regime": "franchise",
        "conditions": "Paiement à 30 jours.",
    })
    clients = [
        ("Claire Martin", "Boutique Fil & Bois", "8 place Bellecour", "69002", "Lyon", "France"),
        ("Hugo Bernard", "", "3 rue Neuve", "38000", "Grenoble", "France"),
        ("Sophie Keller", "Keller Design GmbH", "Bahnhofstrasse 21", "8001", "Zürich", "Suisse"),
        ("Lucas Dubois", "Restaurant Le Comptoir", "15 avenue Louise", "1050", "Bruxelles", "Belgique"),
        ("Emma Rossi", "", "Via Roma 4", "6900", "Lugano", "Suisse"),
        ("Nathan Girard", "Club modélisme Rhône", "22 quai Saint-Antoine", "69002", "Lyon", "France"),
    ]
    ids = []
    for nom, soc, adr, cp, ville, pays in clients:
        c = s.add_client({"nom": nom, "societe": soc, "adresse": adr, "cp": cp, "ville": ville,
                          "pays": pays, "email": nom.lower().replace(" ", ".") + "@exemple.com"})
        ids.append(c["id"])
    app = s.add_apporteur({"nom": "Marché des créateurs", "commission": 10.0})
    s.update_client(ids[0], {"apporteur_id": app["id"], "apporteur_debut": j(120), "apporteur_duree_mois": 12})

    bobines = [
        ("PLA", "Bambu Lab", "#1A1A1A", "Noir", 1000, 640, 22.99),
        ("PLA", "Bambu Lab", "#F5F5F0", "Blanc", 1000, 120, 22.99),
        ("PLA", "Bambu Lab", "#E0262E", "Rouge", 1000, 810, 22.99),
        ("PLA Silk", "Polymaker", "#C9A227", "Or", 1000, 455, 27.50),
        ("PETG", "Prusament", "#2E6FD8", "Bleu", 1000, 930, 29.90),
        ("PETG", "Bambu Lab", "#3A8F3A", "Vert", 1000, 90, 24.99),
        ("TPU", "Bambu Lab", "#FF8A00", "Orange", 1000, 700, 41.99),
        ("ASA", "Polymaker", "#8C8C8C", "Gris", 1000, 520, 31.00),
        ("PLA", "eSun", "#7B3FBF", "Violet", 1000, 300, 19.90),
    ]
    sp = []
    for mat, marque, hexa, nom, tot, rest, prix in bobines:
        sp.append(s.add_spool({"materiau": mat, "marque": marque, "couleur_hex": hexa, "couleur_nom": nom,
                               "poids_total_g": tot, "poids_restant_g": rest, "cout_total": prix,
                               "fournisseur": marque, "date_achat": j(60), "emplacement": "Étagère A"}))
    s.add_purchase({"date": j(200), "nature": "investissement", "categorie": "machine",
                    "designation": "Bambu Lab P1S Combo", "montant": 949.0, "fournisseur": "Bambu Lab"})
    s.add_purchase({"date": j(90), "nature": "consommable", "categorie": "autre",
                    "designation": "Plaque Textured PEI", "montant": 39.0, "fournisseur": "Bambu Lab"})

    produits = [("Porte-clés logo", 6.0, 9, 0.4), ("Support de téléphone", 14.0, 48, 2.1),
                ("Lithophanie 10 x 15", 29.0, 62, 4.5), ("Plaque de table numérotée", 8.5, 22, 1.2)]
    for nom, prix, g, h in produits:
        s.add_product({"nom": nom, "prix": prix, "grams": g, "duree_h": h})

    devis = [
        (ids[3], "Plaques de table numérotées", 30, 7.9, 22, "open", j(3)),
        (ids[0], "Présentoirs à bijoux", 12, 18.5, 85, "open", j(8)),
        (ids[2], "Boîtiers capteur IP54", 6, 42.0, 140, "converted", j(25)),
        (ids[5], "Pièces de maquette", 1, 64.0, 310, "open", j(1)),
    ]
    for cid, piece, qty, pu, g, st, d in devis:
        s.add_quote({"part_name": piece, "qty": qty, "currency": "EUR", "unit_cost": round(pu * 0.55, 2),
                     "unit_price": pu, "total_price": round(pu * qty, 2), "grams": g, "client_id": cid,
                     "channel": "direct", "status": st, "date": d})

    def facture(ci, items, d, statut, pays="France", cur="EUR", tva=0.0):
        cl = s.get_client(ids[ci])
        return s.add_invoice({"client": {"nom": cl["nom"], "societe": cl["societe"], "adresse": cl["adresse"],
                                         "cp": cl["cp"], "ville": cl["ville"], "pays": cl["pays"]},
                              "client_id": cl["id"], "country": pays, "currency": cur, "date": d,
                              "vat_rate": tva, "discount_pct": 0, "items": items, "status": statut})
    f1 = facture(0, [{"designation": "Présentoirs à bijoux", "qty": 12, "unit_price_ht": 18.5}], j(70), "paid")
    facture(2, [{"designation": "Boîtiers capteur IP54", "qty": 6, "unit_price_ht": 42.0}], j(24), "sent", "Suisse", "CHF")
    facture(1, [{"designation": "Support de téléphone", "qty": 2, "unit_price_ht": 14.0},
                {"designation": "Porte-clés logo", "qty": 10, "unit_price_ht": 6.0}], j(52), "sent")
    facture(3, [{"designation": "Plaques de table numérotées", "qty": 30, "unit_price_ht": 7.9}], j(15), "paid", "Belgique")
    facture(5, [{"designation": "Pièces de maquette", "qty": 1, "unit_price_ht": 64.0}], j(110), "paid")
    facture(4, [{"designation": "Lithophanie 10 x 15", "qty": 3, "unit_price_ht": 29.0}], j(40), "paid", "Suisse", "CHF")

    commandes = [
        (ids[3], "Plaques de table numérotées", 30, "printing", sp[0]["id"], 660),
        (ids[0], "Présentoirs à bijoux", 12, "todo", sp[3]["id"], 1020),
        (ids[5], "Pièces de maquette", 1, "todo", sp[7]["id"], 310),
        (ids[1], "Support de téléphone", 2, "done", sp[4]["id"], 96),
        (ids[4], "Lithophanie 10 x 15", 3, "delivered", sp[1]["id"], 186),
        (ids[2], "Boîtiers capteur IP54", 6, "paid", sp[4]["id"], 840),
    ]
    for cid, piece, qty, st, spid, g in commandes:
        cl = s.get_client(cid)
        s.add_order({"client_id": cid, "client_label": cl["nom"],
                     "items": [{"designation": piece, "qty": qty}], "status": st, "currency": "EUR",
                     "echeance": j(-5), "consumptions": [{"spool_id": spid, "grams": g}]})
    for p, m, f, st, g, h, d in [("Support de téléphone", "P1S", "PETG", "ok", 48, 2.1, j(2)),
                                 ("Présentoir", "P1S", "PLA Silk", "echec", 30, 1.0, j(4)),
                                 ("Lithophanie", "X1 Carbon", "PLA", "ok", 62, 4.5, j(6)),
                                 ("Plaque numérotée", "P1S", "PLA", "ok", 22, 1.2, j(9))]:
        s.add_print({"date": d, "piece": p, "machine": m, "filament": f, "statut": st,
                     "defaut": "Décollement" if st == "echec" else "", "grams": g, "duree_h": h})
