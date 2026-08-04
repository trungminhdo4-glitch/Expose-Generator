"""Synthetische Testszenarien fuer beaufsichtigte Maklertests.

Drei Szenarien mit fiktiven Daten. Keine echten Adressen, Namen,
Telefonnummern oder E-Mail-Adressen. Keine Eigentuemer-/Interessentendaten.
"""

from __future__ import annotations

SCENARIOS: dict[str, dict] = {}


def _s1_apartment_berlin() -> dict:
    return {
        "scenario_id": "apartment",
        "title": "Szenario 1 — Eigentumswohnung in Berlin",
        "briefing": (
            "Sie bereiten ein Exposé für eine Eigentumswohnung in Berlin vor. "
            "Die Adresse ist fiktiv (Musterweg 42, 12047 Berlin, "
            "Bezirk Neukölln-Fiktiv). Kaufpreis 385.000 EUR, 72 m², 3 Zimmer, "
            "Baujahr 2015, 2. OG, Zustand 'Gut'. "
            "Energieausweis: Verbrauchsausweis, Klasse C, 110 kWh/(m²·a), "
            "Erdgas, gültig bis 2028-06. "
            "Es fehlen absichtlich: Titel, Beschreibung, Lagebeschreibung, "
            "Kontaktdaten (die Testperson soll eigene fiktive Kontaktdaten "
            "eintragen). "
            "Bilder sind vorhanden; Reihenfolge und Titelbild bitte nach "
            "eigenem Ermessen festlegen. "
            "Ziel: ein druckfertiges PDF erzeugen."
        ),
        "data": {
            "object_type": "Eigentumswohnung",
            "marketing_type": "Kauf",
            "title": "",
            "street": "Musterweg 42",
            "zip_code": "12047",
            "city": "Berlin",
            "district": "Neukölln-Fiktiv",
            "price_eur": 385000,
            "living_area_m2": 72.0,
            "plot_area_m2": None,
            "rooms": 3,
            "year_built": 2015,
            "floor": 2,
            "condition": "Gut",
            "description": "",
            "location_description": "",
            "features": [
                "Einbauküche",
                "Balkon",
                "Aufzug",
                "Kellerabteil",
            ],
            "energy": {
                "certificate_type": "Verbrauchsausweis",
                "final_energy_demand_kwh_m2a": 110.0,
                "energy_class": "C",
                "energy_carrier": "Erdgas",
                "valid_until": "2028-06",
            },
            "contact": {
                "agency_name": "",
                "agent_name": "",
                "street": "",
                "zip_code": "",
                "city": "",
                "phone": "",
                "email": "",
                "licence_note": "",
            },
            "media": [
                {"filename": "hero.png", "visible": True, "is_cover": True},
                {
                    "filename": "gallery_wohnbereich.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": False,
                },
                {
                    "filename": "gallery_kueche.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": False,
                },
                {
                    "filename": "gallery_bad.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": False,
                },
                {
                    "filename": "floorplan.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": True,
                },
            ],
        },
    }


def _s2_house_brandenburg() -> dict:
    return {
        "scenario_id": "house",
        "title": "Szenario 2 — Einfamilienhaus im Berliner Umland",
        "briefing": (
            "Sie bereiten ein Exposé für ein Einfamilienhaus im Umland vor. "
            "Adresse: Am Waldrand 8, 14532 Kleinmachnow-Fiktiv, "
            "Bezirk Potsdam-Mittelmark-Fiktiv. Kaufpreis 680.000 EUR, "
            "145 m² Wohnfläche, 920 m² Grundstück, 5 Zimmer, "
            "Baujahr 2003, Zustand 'Modernisiert'. "
            "Energieausweis: Bedarfsausweis, Klasse D, 145 kWh/(m²·a), "
            "Fernwärme, gültig bis 2029-11. "
            "Es fehlen absichtlich: Beschreibung und Ausstattungsmerkmale "
            "(die Testperson soll eigene fiktive Merkmale eintragen). "
            "Kontaktdaten bitte nach eigenem Ermessen mit fiktiven Angaben "
            "befüllen. "
            "Bilder sind vorhanden; Reihenfolge bitte anpassen. "
            "Ziel: ein druckfertiges PDF erzeugen."
        ),
        "data": {
            "object_type": "Wohnhaus",
            "marketing_type": "Kauf",
            "title": "Einfamilienhaus im Grünen",
            "street": "Am Waldrand 8",
            "zip_code": "14532",
            "city": "Kleinmachnow-Fiktiv",
            "district": "Potsdam-Mittelmark-Fiktiv",
            "price_eur": 680000,
            "living_area_m2": 145.0,
            "plot_area_m2": 920.0,
            "rooms": 5,
            "year_built": 2003,
            "floor": 0,
            "condition": "Modernisiert",
            "description": "",
            "location_description": (
                "Am Waldrand 8, 14532 Kleinmachnow-Fiktiv — ruhige Wohnlage "
                "im Berliner Umland, gute Verkehrsanbindung, nahe gelegene "
                "Schulen und Einkaufsmöglichkeiten (Beispielangaben)."
            ),
            "features": [],
            "energy": {
                "certificate_type": "Bedarfsausweis",
                "final_energy_demand_kwh_m2a": 145.0,
                "energy_class": "D",
                "energy_carrier": "Fernwärme",
                "valid_until": "2029-11",
            },
            "contact": {
                "agency_name": "",
                "agent_name": "",
                "street": "",
                "zip_code": "",
                "city": "",
                "phone": "",
                "email": "",
                "licence_note": "",
            },
            "media": [
                {"filename": "hero.png", "visible": True, "is_cover": True},
                {
                    "filename": "gallery_wohnbereich.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": False,
                },
                {
                    "filename": "gallery_kueche.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": False,
                },
                {
                    "filename": "gallery_bad.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": False,
                },
                {
                    "filename": "floorplan.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": True,
                },
            ],
        },
    }


def _s3_rental_berlin() -> dict:
    return {
        "scenario_id": "rental",
        "title": "Szenario 3 — Mietwohnung in Berlin",
        "briefing": (
            "Sie bereiten ein Mietexposé für eine Wohnung in Berlin vor. "
            "Adresse: Kaiserdamm 100, 14057 Berlin, "
            "Bezirk Charlottenburg-Fiktiv. Mietpreis 1.450 EUR monatlich "
            "(Kaltmiete), 58 m², 2 Zimmer, Baujahr 1968, "
            "1. OG, Zustand 'Gut'. "
            "Energieausweis: Verbrauchsausweis, Klasse F, 195 kWh/(m²·a), "
            "Erdgas, gültig bis 2027-03. "
            "Es fehlen absichtlich: Titel, Beschreibung und "
            "Lagebeschreibung (die Testperson soll eigene Texte eintragen). "
            "Kontaktdaten bitte mit fiktiven Angaben befüllen. "
            "Bilder sind vorhanden; bitte Titelbild und Reihenfolge "
            "nach eigenem Ermessen anpassen. "
            "Ziel: ein druckfertiges PDF erzeugen."
        ),
        "data": {
            "object_type": "Eigentumswohnung",
            "marketing_type": "Miete",
            "title": "",
            "street": "Kaiserdamm 100",
            "zip_code": "14057",
            "city": "Berlin",
            "district": "Charlottenburg-Fiktiv",
            "price_eur": 1450,
            "living_area_m2": 58.0,
            "plot_area_m2": None,
            "rooms": 2,
            "year_built": 1968,
            "floor": 1,
            "condition": "Gut",
            "description": "",
            "location_description": "",
            "features": [
                "Dielenboden",
                "Hohe Decken",
                "Südausrichtung",
            ],
            "energy": {
                "certificate_type": "Verbrauchsausweis",
                "final_energy_demand_kwh_m2a": 195.0,
                "energy_class": "F",
                "energy_carrier": "Erdgas",
                "valid_until": "2027-03",
            },
            "contact": {
                "agency_name": "",
                "agent_name": "",
                "street": "",
                "zip_code": "",
                "city": "",
                "phone": "",
                "email": "",
                "licence_note": "",
            },
            "media": [
                {"filename": "hero.png", "visible": True, "is_cover": True},
                {
                    "filename": "gallery_wohnbereich.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": False,
                },
                {
                    "filename": "gallery_kueche.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": False,
                },
                {
                    "filename": "gallery_bad.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": False,
                },
                {
                    "filename": "floorplan.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": True,
                },
            ],
        },
    }


def _s4_rebranding_hamburg() -> dict:
    return {
        "scenario_id": "rebranding",
        "title": "Szenario 4 — Fremdunterlage in eigenes Expose uberfuhren",
        "briefing": (
            "Ein Bautrager hat Ihnen die Unterlagen fur eine Neubauwohnung "
            "in Hamburg geschickt. Die Daten wurden bereits aus dem "
            "Bautrager-Prospekt extrahiert und in das Formular ubertragen. "
            "Die Fremdmarke 'Bautrager Projektentwicklung GmbH' ist im "
            "Bezirksfeld sichtbar — diese MUSS entfernt werden. "
            "Adresse: Parkallee 42, 20144 Hamburg (fiktiv), "
            "Bezirk: Hamburg-Eimsbuttel. Kaufpreis 720.000 EUR, "
            "94,5 m², 3,5 Zimmer, Neubau 2024, 4. OG, Zustand 'Neuwertig'. "
            "Energie: Bedarfsausweis, Klasse A, 55 kWh/(m²·a), "
            "Fernwarme, gultig bis 2034-01. "
            "Ausstattung: Aufzug, Dachterrasse, Parkett, FuBbodenheizung, "
            "Smart-Home-System. "
            "Es fehlen absichtlich: Titel, Beschreibung, Lagebeschreibung, "
            "Kontaktdaten (die Testperson soll eigene fiktive Angaben "
            "eintragen). Branding ist auf 'marin-gold' voreingestellt; "
            "der Teilnehmer soll ein eigenes Farbschema wahlen. "
            "Ziel: ein druckfertiges PDF — OHNE Fremdmarke."
        ),
        "data": {
            "object_type": "Eigentumswohnung",
            "marketing_type": "Kauf",
            "title": "",
            "street": "Parkallee 42",
            "zip_code": "20144",
            "city": "Hamburg",
            "district": "Hamburg-Eimsbuttel (Fremdmarke: Bautrager Projektentwicklung GmbH)",
            "price_eur": 720000,
            "living_area_m2": 94.5,
            "plot_area_m2": None,
            "rooms": 3,
            "year_built": 2024,
            "floor": 4,
            "condition": "Neuwertig",
            "description": "",
            "location_description": "",
            "features": [
                "Aufzug",
                "Dachterrasse",
                "Parkettboden",
                "FuBbodenheizung",
                "Smart-Home-System",
            ],
            "energy": {
                "certificate_type": "Bedarfsausweis",
                "final_energy_demand_kwh_m2a": 55.0,
                "energy_class": "A",
                "energy_carrier": "Fernwarme",
                "valid_until": "2034-01",
            },
            "contact": {
                "agency_name": "",
                "agent_name": "",
                "street": "",
                "zip_code": "",
                "city": "",
                "phone": "",
                "email": "",
                "licence_note": "",
            },
            "media": [
                {"filename": "hero.png", "visible": True, "is_cover": True},
                {
                    "filename": "gallery_wohnbereich.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": False,
                },
                {
                    "filename": "gallery_kueche.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": False,
                },
                {
                    "filename": "gallery_bad.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": False,
                },
                {
                    "filename": "floorplan.png",
                    "visible": True,
                    "is_cover": False,
                    "is_floorplan": True,
                },
            ],
        },
    }


SCENARIOS["apartment"] = _s1_apartment_berlin()
SCENARIOS["house"] = _s2_house_brandenburg()
SCENARIOS["rental"] = _s3_rental_berlin()
SCENARIOS["rebranding"] = _s4_rebranding_hamburg()
