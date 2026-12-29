class GameNames_de:
    """The names the German game shows. What is missing here is shown and looked for in English."""

    STAGE_TYPES = {
        1: "Gebietspatrouille",
        2: "Basis-Material",
        3: "Agenten-Beförderung",
        4: "W-Motor-Modifizierung",
        5: "Agenten-Fähigkeiten",
        6: "Notorische Jagd",
        7: "Experten-Herausforderung",
    }

    # stage type id -> stage id -> (name, ocrName)
    STAGES = {
        1: {
            1: ("Monster und Sonderling", "Sonderling"),
            2: ("Faust und Waffe", "Faust"),
            3: ("Jäger und Jagdhund", "Jagdhund"),
            4: ("Turm und Kanone", "Turm"),
            5: ("Verrückter und Mitläufer", "Verrückter"),
            6: ("Scharfer Reißzahn und stumpfe Axt", "Reißzahn"),
            7: ("Jäger und Bestie", "Bestie"),
            8: ("Monsterduett", "Monsterduett"),
            9: ("Wanderer und Wächter", "Wanderer"),
            10: ("Worte und Waffen", "Worte"),
            11: ("Gesetze und Gesetzlose", "Gesetze"),
            12: ("Betrug und Bollwerke", "Betrug"),
            13: ("Drache und Streitwagen", "Drache"),
            14: ("Mechaniker und Rebellmecha", "Mechaniker"),
            15: ("Flinkrücken und Reißklaue", "Flinkrücken"),
            16: ("Begleiter und Leibwächter", "Begleiter"),
        },
        2: {
            1: ("Spezialisierung: Ermittlung", "Ermittlung"),
            2: ("Spezialisierung: W-Motor", "W-Motor"),
            3: ("Spezialisierung: Kopfgeld", "Kopfgeld"),
            4: ("Spezialisierung: Beschichtungsmittel", "Beschichtungsmittel"),
        },
        3: {
            1: ("Übung: Schmiedung", "Schmiedung"),
            2: ("Übung: Spaltung", "Spaltung"),
            3: ("Übung: Attacke", "Attacke"),
            4: ("Übung: Durchbruch", "Durchbruch"),
            5: ("Übung: Anomalie", "Anomalie"),
            6: ("Übung: Support", "Support"),
            7: ("Übung: Defensive", "Defensive"),
        },
        4: {
            1: ("Test der Schmiedung-Synergie", "Schmiedung-Synergie"),
            2: ("Test der Spaltung-Resonanzen", "Spaltung-Resonanzen"),
            3: ("Test der Attacke-Polarisatoren", "Attacke-Polarisatoren"),
            4: ("Test der Durchbruch-Membranen", "Durchbruch-Membranen"),
            5: ("Test der Anomalie-Magneten", "Anomalie-Magneten"),
            6: ("Test der Support-Frequenzteilung", "Support-Frequenzteilung"),
            7: ("Test der Defensive-Spulen", "Defensive-Spulen"),
        },
        # without "test": Sturmtest and Stromtest are close enough to be taken for each other
        5: {
            1: ("Lichttest", "Licht"),
            2: ("Sturmtest", "Sturm"),
            3: ("Starrheitstest", "Starrheit"),
            4: ("Hitzetest", "Hitze"),
            5: ("Frosttest", "Frost"),
            6: ("Stromtest", "Strom"),
            7: ("Resonanztest", "Resonanz"),
        },
        6: {
            1: ("Neugeborener Sackgassen-Schlächter", "Sackgassen"),  # the row cuts the end off
            2: ("Unbekannter Korrosionskomplex", "Korrosionskomplex"),
            3: ("Marionette – Zwilling", "Marionette"),
            4: ("Korrodierter Oberherr – Pompey", "Pompey"),
            5: ("Opfergeist – Bringer", "Bringer"),
            6: ("Miasmapriester", "Miasmapriester"),
            7: ("Wanderjäger", "Wanderjäger"),
            8: ("Der Geschundene – Ye Shiyuan", "Geschundene"),
            9: ("Blutjagender Räumer", "Blutjagender"),
            12: ("Neugeborener Knoten", "Knoten"),
        },
        7: {
            1: ("Notorisch – Dullahan", "Dullahan"),
            2: ("Hauptübeltäter – Gesuchter Kämpfer", "Hauptübeltäter"),
            3: ("Notorisch – Gepanzerter Hati", "Gepanzerter"),
            4: ("Hans – Energiegeladen", "Hans"),
            5: ("Typhon – Demolierer", "Typhon"),
            6: ("Zügelloser Bulle", "Zügelloser"),
            7: ("Doppelgänger – Jane", "Doppelgänger"),
            9: ("Holzfäller", "Holzfäller"),
            10: ("Miasmaverwüster – Avarus", "Miasmaverwüster"),
            11: ("Opfergeist – Häretischer Narr", "Häretischer"),
            12: ("Miasmisch – Komano Manato", "Komano"),
            13: ("Miasmawanderer – Scorpse", "Miasmawanderer"),
            14: ("Opfergeist – Hüter der Ordnung", "Hüter"),
            15: ("Luftraumwächter", "Luftraumwächter"),
            17: ("Neugeschrieben – Truvia", "Neugeschrieben"),
        },
    }

    AGENTS = {
        1041: "Soldatin Nr. 11",
        1381: "Soldatin Nr. 0 – Anby",
        1531: "Sternenlicht – Billy",
        1601: "Morgenrot",
    }
