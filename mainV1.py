import fltk
import random
IMAGES = ["assets/chat.png", "assets/souris.png", None]
SKINS = {
"Classique" : IMAGES,
 "Coloré" :["assets/chat_gris.png", "assets/souris_orange.png", None],
 "Réaliste" : ["assets/chat_realiste.png", "assets/souris_realiste.png", None]}
SKIN = "Classique"
LETTRES = ["C", "S", "V"]
MODE = "images"        # "images" = mode normal, "lettres" = mode accessible (changeable à l'accueil)
LARGEUR_BOUTON = 150   # taille du bouton valider
HAUTEUR_BOUTON = 40
VIES_DEPART = 3        # nombre de vies par défaut, modifiable à l'accueil
VIES_MAX = 6
DEMANDE_RETOUR = False
COULEURS_JETONS = ["green", "grey", "white"]   # vert = souris ?, gris = chat ?, blanc = vide ?
CHAT, SOURIS, VIDE = 0, 1, 2
NOMS_TYPES = ["chat", "souris", "vide"]
COULEURS = ["blue", "red", "green", "yellow", "orange", "purple", "cyan", "pink"]
THEMES = {
    "Clair":  {"fond": "white",   "texte": "black", "discret": "darkgray", "champ": "white",   "champ_texte": "black"},
    "Sombre": {"fond": "#1e1e1e", "texte": "white", "discret": "gray",     "champ": "black",   "champ_texte": "white"},
    "Bleu":   {"fond": "#dbe9ff", "texte": "#10243f", "discret": "#4a6a96", "champ": "white",  "champ_texte": "black"},
    "Rose" : {"fond": "#ffd1dc", "texte": "#c2185b", "discret": "#e91e63", "champ": "white",  "champ_texte": "black"}
}
NOMS_THEMES = list(THEMES)


#COORDONNEES DE L'ACCUEIL
BTN_SKINS = [(20 + i * 100, 15, 110 + i * 100, 45) for i in range(len(SKINS))]
BTN_MOINS = (450, 170, 480, 200)
BTN_PLUS = (550, 170, 580, 200)
BTN_VIES_MOINS = (450, 210, 480, 240)
BTN_VIES_PLUS = (550, 210, 580, 240)
BTN_JOUER = (240, 400, 410, 450)
BTN_QUITTER = (440, 400, 610, 450)
Y_JOUEURS = 275        # ordonnée du premier champ "Joueur 1"
BTN_THEMES = [(450 + i * 80, 125, 520 + i * 80, 155) for i in range(len(NOMS_THEMES))]

# Choix du mode d'affichage (normal = images, accessible = lettres)
BTN_MODES = [(600, 15, 700, 45), (710, 15, 810, 45)]
NOMS_MODES = ["Normal", "Accessible"]
MODES = ["images", "lettres"]

def dessiner_symbole(cx, cy, k, taille):
    if MODE == "lettres":
        fltk.texte(cx, cy, LETTRES[k], couleur="black", ancrage="center", taille=int(taille / 2))
    elif IMAGES[k] is not None:
        fltk.image(cx, cy, IMAGES[k], largeur=taille-10, hauteur=taille-10, ancrage="center")

def clic_selection(x, y, cases, x0, t):
    if x >= x0:
        k = (x - x0) // t
        i = y // t
        if 0 <= i < cases and 0 <= k < 3:
            return (i, k)
    return None

def dessiner_zone(cases, liste_couleurs, x0, t):
    for i in range(cases):
        for k in range(3):
            x = x0 + k*t
            y = i * t
            fltk.rectangle(x, y, x+t, y+t, couleur="black", remplissage=liste_couleurs[i])
            dessiner_symbole(x + t/2, y + t/2, k, t)

def verifie_placement(grille, ligne, colonne, couleur, type_carte, cases):
    if type_carte < 2:
        maximum = 1          # un seul chat / une seule souris par couleur
    else:
        maximum = cases - 2  # le reste est vide
    deja = 0
    for carte in grille.values():
        if carte == (couleur, type_carte):
            deja += 1
    if deja >= maximum:
        return "Plus de carte de ce type"

    if type_carte < 2:
        for (l, c), (coul, typ) in grille.items():
            if typ == type_carte and (l == ligne or c == colonne):
                return "Deux chats (ou deux souris) sur la même ligne ou colonne"
            if typ == 1 - type_carte and coul == couleur and abs(l - ligne) <= 1 and abs(c - colonne) <= 1:
                return "Un chat et une souris de même couleur sont voisins"
    return None

def grille_complete(grille, cases):
    return len(grille) == cases * cases

def dessiner_bouton(x, y, actif):
    fltk.efface("bouton")   # on efface l'ancien bouton avant de le redessiner
    if actif:
        fond = "green"
        couleur_texte = "white"
    else:
        fond = "lightgrey"
        couleur_texte = "grey"
    fltk.rectangle(x, y, x + LARGEUR_BOUTON, y + HAUTEUR_BOUTON, couleur="black", remplissage=fond, epaisseur=2, tag="bouton")
    fltk.texte(x + LARGEUR_BOUTON / 2, y + HAUTEUR_BOUTON / 2, "Valider", couleur=couleur_texte, ancrage="center", taille=18, tag="bouton")

def clic_bouton(x, y, bx, by):
    return bx <= x <= bx + LARGEUR_BOUTON and by <= y <= by + HAUTEUR_BOUTON

# Dessine une carte : face cachée = seulement la couleur,
# face retournée = un carré blanc avec le chat, la souris ou "vide"
def dessiner_carte(ligne, colonne, carte, retournee, taille):
    couleur, type_carte = carte
    x = colonne * taille
    y = ligne * taille
    fltk.rectangle(x, y, x + taille, y + taille, couleur="black", remplissage=COULEURS[couleur], epaisseur=2)
    if retournee:
        fltk.rectangle(x + 8, y + 8, x + taille - 8, y + taille - 8, couleur="black", remplissage="white")
        if MODE == "lettres":
            dessiner_symbole(x + taille/2, y + taille/2, type_carte, taille)
        elif IMAGES[type_carte] is not None:
            fltk.image(x + taille/2, y + taille/2, IMAGES[type_carte], largeur=taille-20, hauteur=taille-20, ancrage="center")
        else:
            fltk.texte(x + taille/2, y + taille/2, "vide", couleur="gray", ancrage="center", taille=11)

# Dessine toute la grille : les cartes de "retournees" sont face visible, les autres face cachée
def retourner_cartes(grille, retournees, taille):
    for (ligne, colonne), carte in grille.items():
        dessiner_carte(ligne, colonne, carte, (ligne, colonne) in retournees, taille)

def clic_dans(x, y, rect):
    x1, y1, x2, y2 = rect
    return x1 <= x <= x2 and y1 <= y <= y2

def bouton_moins(nb_couleurs):
    if nb_couleurs > 3:
        return nb_couleurs - 1
    return nb_couleurs

def bouton_plus(nb_couleurs):
    if nb_couleurs < 8:
        return nb_couleurs + 1
    return nb_couleurs

def bouton_ajouter_joueur(joueurs):
    if len(joueurs) < 3:
        joueurs.append(f"Joueur {len(joueurs) + 1}")
        return len(joueurs) - 1
    return None

def bouton_supprimer_joueur(joueurs, indice):
    if len(joueurs) > 2:
        joueurs.pop(indice)

def bouton_jouer(joueurs):
    noms = [j.strip() for j in joueurs]
    if any(nom == "" for nom in noms):
        return False, "Veuillez saisir un nom pour chaque joueur.", "red"
    return True, "", "lightgrey"

def bouton_quitter():
    fltk.ferme_fenetre()
    return None


def saisir_nom(touche, joueurs, actif):
    if touche == "BackSpace":
        joueurs[actif] = joueurs[actif][:-1]
    elif touche in ("Return", "Escape"):
        return None
    elif touche == "space" and len(joueurs[actif]) < 18:
        joueurs[actif] += " "
    elif len(touche) == 1 and len(joueurs[actif]) < 18:
        joueurs[actif] += touche
    return actif

def afficher_interface_accueil(n, m, nb_couleurs, nb_vies, joueurs, actif, theme, message):
    th = THEMES[theme]
    fltk.efface_tout()
    fltk.rectangle(0, 0, n, m, remplissage=th["fond"], epaisseur=0)
    fltk.texte(n / 2, 65, "Chats et souris", couleur=th["texte"], ancrage="center", taille=30, police="Segoe UI")
    fltk.texte(n / 2, 110, "Nouvelle partie", couleur=th["discret"], ancrage="center", taille=14)

    # --- mode d'affichage ---
    fltk.texte(480, 30, "Affichage", couleur=th["texte"], ancrage="w", taille=12)
    for nom_mode, mode, rect in zip(NOMS_MODES, MODES, BTN_MODES):
        x1, y1, x2, y2 = rect
        epaisseur = 3 if mode == MODE else 1     # contour épais sur le mode actif
        fltk.rectangle(x1, y1, x2, y2, couleur=th["texte"], remplissage=th["champ"], epaisseur=epaisseur)
        fltk.texte((x1 + x2) / 2, (y1 + y2) / 2, nom_mode, couleur=th["champ_texte"], ancrage="center", taille=11)
    for nom_skin, rect in zip(SKINS,BTN_SKINS):
        x1, y1, x2, y2 = rect
        epaisseur = 3 if nom_skin == SKIN else 1   # contour épais sur le skin actif
        fltk.rectangle(x1, y1, x2, y2, couleur=th["texte"], remplissage=th["champ"], epaisseur=epaisseur)
        fltk.texte((x1 + x2) / 2, (y1 + y2) / 2, nom_skin, couleur=th["champ_texte"], ancrage="center", taille=11)
    # --- section thèmes ---
    fltk.texte(125, 140, "Thème", couleur=th["texte"], ancrage="w", taille=14)
    for nom_theme, rect in zip(NOMS_THEMES, BTN_THEMES):
        x1, y1, x2, y2 = rect
        epaisseur = 3 if nom_theme == theme else 1   # contour épais sur le thème actif
        fltk.rectangle(x1, y1, x2, y2, couleur=th["texte"],
                       remplissage=THEMES[nom_theme]["fond"], epaisseur=epaisseur)
        fltk.texte((x1 + x2) / 2, (y1 + y2) / 2, nom_theme,
                   couleur=THEMES[nom_theme]["texte"], ancrage="center", taille=11)

    # --- nombre de couleurs ---
    fltk.texte(125, 185, "Nombre de couleurs", couleur=th["texte"], ancrage="w", taille=14)
    fltk.rectangle(*BTN_MOINS, couleur="gray", remplissage="gray", epaisseur=1)
    fltk.texte(465, 185, "-", couleur="white", ancrage="center", taille=16)
    fltk.rectangle(490, 170, 540, 200, couleur="black", remplissage="black", epaisseur=1)
    fltk.texte(515, 185, str(nb_couleurs), couleur="white", ancrage="center", taille=15)
    fltk.rectangle(*BTN_PLUS, couleur="gray", remplissage="gray", epaisseur=1)
    fltk.texte(565, 185, "+", couleur="white", ancrage="center", taille=16)

    # --- nombre de vies ---
    fltk.texte(125, 225, "Nombre de vies", couleur=th["texte"], ancrage="w", taille=14)
    fltk.rectangle(*BTN_VIES_MOINS, couleur="gray", remplissage="gray", epaisseur=1)
    fltk.texte(465, 225, "-", couleur="white", ancrage="center", taille=16)
    fltk.rectangle(490, 210, 540, 240, couleur="black", remplissage="black", epaisseur=1)
    fltk.texte(515, 225, str(nb_vies), couleur="white", ancrage="center", taille=15)
    fltk.rectangle(*BTN_VIES_PLUS, couleur="gray", remplissage="gray", epaisseur=1)
    fltk.texte(565, 225, "+", couleur="white", ancrage="center", taille=16)

    # --- joueurs ---
    fltk.texte(125, Y_JOUEURS, "Joueurs", couleur=th["texte"], ancrage="w", taille=14)
    zones_champs = []
    zones_suppr = []
    for indice, nom in enumerate(joueurs):
        y = Y_JOUEURS + indice * 40
        fltk.texte(275, y, f"Joueur {indice + 1}", couleur=th["discret"], ancrage="w", taille=12)
        rect_champ = (365, y - 15, 665, y + 15)
        fltk.rectangle(*rect_champ, couleur="gray", remplissage=th["champ"], epaisseur=1)
        texte = nom + ("|" if actif == indice else "")
        fltk.texte(375, y, texte, couleur=th["champ_texte"], ancrage="w", taille=12)
        zones_champs.append((indice, rect_champ))
        if len(joueurs) > 2:
            rect_suppr = (675, y - 10, 705, y + 10)
            fltk.rectangle(*rect_suppr, couleur="gray", remplissage="black", epaisseur=1)
            fltk.texte(690, y, "×", couleur="lightgray", ancrage="center", taille=12)
            zones_suppr.append((indice, rect_suppr))

    zone_ajout = None
    if len(joueurs) < 3:
        y_ajout = Y_JOUEURS + len(joueurs) * 40
        fltk.texte(365, y_ajout, "+ Ajouter un joueur", couleur="blue", ancrage="w", taille=12)
        zone_ajout = (365, y_ajout - 10, 535, y_ajout + 10)

    # --- boutons du bas ---
    fltk.rectangle(*BTN_JOUER, couleur="green", remplissage="green", epaisseur=1)
    fltk.texte(325, 425, "Jouer", couleur="white", ancrage="center", taille=15)
    fltk.rectangle(*BTN_QUITTER, couleur="lightgray", remplissage="darkgray", epaisseur=1)
    fltk.texte(525, 425, "Quitter", couleur="white", ancrage="center", taille=15)

    # --- message en bas (par exemple si un nom est vide) ---
    if message != "":
        fltk.texte(n / 2, 478, message, couleur="red", ancrage="center", taille=12)
    return zones_champs, zones_suppr, zone_ajout

def afficher_accueil(n, m, nb_couleurs=5, joueurs=None, theme="Clair", nb_vies=VIES_DEPART):
    global MODE, SKIN,THEMES
    if joueurs is None:
        joueurs = ["Alice", "Bob"]
    fltk.cree_fenetre(n, m)
    fltk.__canevas.root.title("Chats et souris - Accueil")
    actif = None
    message = ""
    while True:
        zones_champs, zones_suppr, zone_ajout = afficher_interface_accueil(n, m, nb_couleurs, nb_vies, joueurs, actif, theme, message)
        fltk.mise_a_jour()
        ev = fltk.donne_ev()
        type_e = fltk.type_ev(ev)
        if type_e == "Quitte":
            return bouton_quitter()
        elif type_e == "ClicGauche":
            x, y = fltk.abscisse(ev), fltk.ordonnee(ev)
            for nom_theme, rect in zip(NOMS_THEMES, BTN_THEMES):
                if clic_dans(x, y, rect):
                    theme = nom_theme
            for mode, rect in zip(MODES, BTN_MODES): #le zip sert à parcourir les deux listes en parallèle
                if clic_dans(x, y, rect):
                    MODE = mode
                    for nom_skin, rect in zip(SKINS,BTN_SKINS):
                        if clic_dans(x, y, rect):
                            SKIN = nom_skin
                            IMAGES = SKINS[nom_skin]
            actif = None
            message = ""
            if clic_dans(x, y, BTN_MOINS):
                nb_couleurs = bouton_moins(nb_couleurs)
            elif clic_dans(x, y, BTN_PLUS):
                nb_couleurs = bouton_plus(nb_couleurs)
            elif clic_dans(x, y, BTN_VIES_MOINS) and nb_vies > 1:
                nb_vies -= 1
            elif clic_dans(x, y, BTN_VIES_PLUS) and nb_vies < VIES_MAX:
                nb_vies += 1
            elif zone_ajout and clic_dans(x, y, zone_ajout):
                actif = bouton_ajouter_joueur(joueurs)
            elif clic_dans(x, y, BTN_QUITTER):
                return bouton_quitter()
            elif clic_dans(x, y, BTN_JOUER):
                valide, msg_bas, couleur_msg = bouton_jouer(joueurs)
                if valide:
                    fltk.ferme_fenetre()
                    return (nb_couleurs, [j.strip() for j in joueurs], theme, nb_vies)
                message = msg_bas       # nom vide : on l'affiche en bas
            else:
                for indice, rect in zones_champs:
                    if clic_dans(x, y, rect):
                        actif = indice
                        break
                for indice, rect in zones_suppr:
                    if clic_dans(x, y, rect):
                        bouton_supprimer_joueur(joueurs, indice)
                        break
        elif type_e == "Touche" and actif is not None:
            actif = saisir_nom(fltk.touche(ev), joueurs, actif)


def fenetre(n, m, cases=5, taille=75, theme="Clair", createur=""):
    global DEMANDE_RETOUR
    th = THEMES[theme]
    liste_couleurs = COULEURS
    x0 = cases * taille + 20
    n = x0 + 3 * taille + 20
    m = max(cases * taille, cases * taille + 20 + HAUTEUR_BOUTON) + 50
    fltk.cree_fenetre(n, m)
    fltk.rectangle(0, 0, n, m, remplissage=th["fond"], epaisseur=0)   # <- fond, à dessiner EN PREMIER
    t = 50
    dessiner_zone(cases, liste_couleurs, x0, t)
    bx = x0                 # le bouton Valider est placé sous la zone de sélection
    by = cases * t + 20
    dessiner_bouton(bx, by, False)
    dessiner_bouton_texte((bx, by + 55, bx + 150, by + 95), "Retour", "darkgray")
    fltk.__canevas.root.title(f"Chats et souris – {createur} crée la grille")
    grille = {}
    for i in range(cases):
        for j in range(cases):
            x = j * taille
            y = i * taille
            fltk.rectangle(x, y, x+taille, y+taille, couleur="black", remplissage="white")
    selection = None
    while True:
        ev = fltk.donne_ev()
        if fltk.type_ev(ev) == 'Quitte':
            fltk.ferme_fenetre()
            return None
        elif fltk.type_ev(ev) == 'ClicGauche':
            fltk.efface("msg")
            x = fltk.abscisse(ev)
            y = fltk.ordonnee(ev)
            if clic_dans(x, y, (bx, by + 55, bx + 150, by + 95)):
                fltk.ferme_fenetre()
                DEMANDE_RETOUR = True
                return None
            choix = clic_selection(x, y, cases, x0, t)
            if choix is not None:
                selection = choix
                fltk.efface("surbrillance")
                i, k = choix
                fltk.rectangle(x0 + k*t, i*t, x0 + k*t + t, i*t + t,couleur="black", epaisseur=4, tag="surbrillance")
            elif clic_bouton(x, y, bx, by):
                if grille_complete(grille, cases):
                    fltk.ferme_fenetre()
                    return grille       # la grille est prête : on passe au défi
                else:
                    fltk.texte(n/2, m - 25, f"Grille incomplète : {len(grille)} / {cases * cases} cartes posées", couleur="red", ancrage="center", taille=12, tag="msg")
            else:
                colonne = x // taille
                ligne = y // taille
                if 0 <= ligne < cases and 0 <= colonne < cases:
                    if selection is None:
                        fltk.texte(n/2, m - 25, "Choisis d'abord une carte", couleur="red", ancrage="center", taille=12, tag="msg")
                    elif (ligne, colonne) in grille:
                        fltk.texte(n/2, m - 25, "Case déjà sélectionnée", couleur="red", ancrage="center", taille=12, tag="msg")
                    else:
                        erreur = verifie_placement(grille, ligne, colonne, selection[0], selection[1], cases)
                        if erreur is not None:
                            fltk.texte(n/2, m - 25, erreur, couleur="red", ancrage="center", taille=12, tag="msg")
                        else:
                            grille[(ligne, colonne)] = selection
                            x1 = colonne * taille
                            y1 = ligne * taille
                            fltk.rectangle(x1, y1, x1 + taille, y1 + taille, couleur="black", remplissage=liste_couleurs[selection[0]])
                            dessiner_symbole(x1 + taille/2, y1 + taille/2, selection[1], taille)
                            dessiner_bouton(bx, by, grille_complete(grille, cases))
        elif fltk.type_ev(ev) == 'ClicDroit':
            fltk.efface("msg")
            x = fltk.abscisse(ev)
            y = fltk.ordonnee(ev)
            colonne = x // taille
            ligne = y // taille
            if (ligne, colonne) in grille:
                del grille[(ligne, colonne)]
                x1 = colonne * taille
                y1 = ligne * taille
                fltk.rectangle(x1, y1, x1 + taille, y1 + taille, couleur="black", remplissage="white")
                dessiner_bouton(bx, by, False)   # une case est libre : la grille n'est plus complète
        fltk.mise_a_jour()

# Dessine un bouton rectangulaire avec un texte centré
def dessiner_bouton_texte(rect, texte, fond, tag=""):
    x1, y1, x2, y2 = rect
    fltk.rectangle(x1, y1, x2, y2, couleur="black", remplissage=fond, epaisseur=2, tag=tag)
    fltk.texte((x1 + x2) / 2, (y1 + y2) / 2, texte, couleur="white", ancrage="center", taille=15, tag=tag)

# Écran de transition entre deux phases : un titre, quelques lignes et un bouton.
# Renvoie True si on clique sur le bouton, False si on ferme la fenêtre.
def ecran_message(titre, lignes, texte_bouton, theme):
    global DEMANDE_RETOUR
    th = THEMES[theme]
    n, m = 850, 500
    fltk.cree_fenetre(n, m)
    fltk.__canevas.root.title("Chats et souris")
    fltk.rectangle(0, 0, n, m, remplissage=th["fond"], epaisseur=0)
    fltk.texte(n / 2, 80, titre, couleur=th["texte"], ancrage="center", taille=26)
    for k in range(len(lignes)):
        fltk.texte(n / 2, 150 + k * 32, lignes[k], couleur=th["texte"], ancrage="center", taille=14)
    bouton = (n / 2 - 110, 400, n / 2 + 110, 450)
    retour = (10, 10, 130, 45)
    dessiner_bouton_texte(bouton, texte_bouton, "green")
    dessiner_bouton_texte(retour, "Retour", "darkgray")
    while True:
        ev = fltk.donne_ev()
        if fltk.type_ev(ev) == 'Quitte':
            fltk.ferme_fenetre()
            return None
        elif fltk.type_ev(ev) == 'ClicGauche':
            x = fltk.abscisse(ev)
            y = fltk.ordonnee(ev)
            if clic_dans(x, y, bouton):
                fltk.ferme_fenetre()
                return "ok"
            if clic_dans(x, y, retour):
                fltk.ferme_fenetre()
                DEMANDE_RETOUR = True
                return None
        fltk.mise_a_jour()

# Les 3 boutons d'annonce (Chat, Souris, Vide), placés à droite de la grille
def zones_annonce(x0):
    return [(x0, 150 + k * 50, x0 + 150, 190 + k * 50) for k in range(3)]

# Compte les chats et les souris déjà retournés
def compter_trouves(grille, retournees):
    trouves = 0
    for position in retournees:
        if grille[position][1] != VIDE:
            trouves += 1
    return trouves

# Panneau de droite pendant le défi : équipe, joueur dont c'est le tour, vies, cartes trouvées et boutons
def dessiner_panneau(createur, equipe, joueur, vies, nb_vies, trouves, total, x0, fin, theme):
    th = THEMES[theme]
    fltk.efface("panneau")
    fltk.texte(x0, 15, f"Défi de {createur}", couleur=th["texte"], ancrage="nw", taille=14, tag="panneau")
    fltk.texte(x0, 40, "Équipe : " + ", ".join(equipe), couleur=th["discret"], ancrage="nw", taille=11, tag="panneau")
    if not fin:
        fltk.texte(x0, 60, f"Tour de : {joueur}", couleur="darkorange", ancrage="nw", taille=13, tag="panneau")
    fltk.texte(x0, 88, "Vies :", couleur=th["texte"], ancrage="nw", taille=12, tag="panneau")
    for k in range(nb_vies):
        remplissage = "red" if k < vies else "lightgrey"   # cœur plein ou vide
        fltk.cercle(x0 + 70 + k * 22, 98, 8, couleur="black", remplissage=remplissage, tag="panneau")
    fltk.texte(x0, 116, f"Trouvés : {trouves} / {total}", couleur=th["texte"], ancrage="nw", taille=12, tag="panneau")
    boutons = zones_annonce(x0)
    if fin:
        dessiner_bouton_texte(boutons[0], "Continuer", "green", tag="panneau")
    else:
        for k in range(3):
            dessiner_bouton_texte(boutons[k], NOMS_TYPES[k].capitalize(), "#4a6a96", tag="panneau")
        fltk.texte(x0, 305, "Clic gauche : choisir une carte,", couleur=th["discret"], ancrage="nw", taille=10, tag="panneau")
        fltk.texte(x0, 322, "puis annoncer ce qu'elle cache", couleur=th["discret"], ancrage="nw", taille=10, tag="panneau")
        fltk.texte(x0, 344, "Clic droit : poser un jeton", couleur=th["discret"], ancrage="nw", taille=10, tag="panneau")
        fltk.texte(x0, 361, "vert = souris ?  gris = chat ?", couleur=th["discret"], ancrage="nw", taille=10, tag="panneau")
        fltk.texte(x0, 378, "blanc = vide ?", couleur=th["discret"], ancrage="nw", taille=10, tag="panneau")
    dessiner_bouton_texte((x0, 397, x0 + 150, 423), "Retour", "darkgray", tag="panneau")

# Dessine le jeton posé sur une carte (petit rond dans le coin), ou l'efface s'il n'y en a plus
def dessiner_jeton(ligne, colonne, jetons, taille):
    tag = f"jeton_{ligne}_{colonne}"
    fltk.efface(tag)
    if (ligne, colonne) in jetons:
        x = colonne * taille + taille - 15
        y = ligne * taille + 15
        fltk.cercle(x, y, 9, couleur="black", remplissage=COULEURS_JETONS[jetons[(ligne, colonne)]], epaisseur=2, tag=tag)

# Phase de défi : l'équipe retourne les cartes en annonçant ce qu'elles cachent.
# Renvoie (gagne, vies_restantes), ou None si on ferme la fenêtre.
def jouer_defi(grille, cases, createur, equipe, theme, nb_vies):
    global DEMANDE_RETOUR
    th = THEMES[theme]
    taille = 75
    x0 = cases * taille + 20
    n = x0 + 420
    m = max(cases * taille, 400) + 60
    fltk.cree_fenetre(n, m)
    fltk.__canevas.root.title(f"Chats et souris – Défi de {createur}")
    fltk.rectangle(0, 0, n, m, remplissage=th["fond"], epaisseur=0)

    # le créateur dévoile un chat et une souris (ici tirés au hasard)
    chats = [pos for pos, carte in grille.items() if carte[1] == CHAT]
    souris = [pos for pos, carte in grille.items() if carte[1] == SOURIS]
    retournees = {random.choice(chats), random.choice(souris)}

    total = 2 * cases          # un chat et une souris par couleur
    vies = nb_vies
    joueur = 0                 # position dans equipe du joueur dont c'est le tour
    jetons = {}                # (ligne, colonne) -> numéro du jeton dans COULEURS_JETONS
    choisie = None             # carte cliquée, en attente d'une annonce
    fin = False
    gagne = False
    retourner_cartes(grille, retournees, taille)
    dessiner_panneau(createur, equipe, equipe[joueur], vies, nb_vies, compter_trouves(grille, retournees), total, x0, fin, theme)
    fltk.texte(n / 2, m - 25, f"Un chat et une souris ont été dévoilés. À {equipe[joueur]} de jouer", couleur=th["texte"], ancrage="center", taille=13, tag="msg")

    while True:
        ev = fltk.donne_ev()
        if fltk.type_ev(ev) == 'Quitte':
            fltk.ferme_fenetre()
            return None
        elif fltk.type_ev(ev) == 'ClicGauche':
            x = fltk.abscisse(ev)
            y = fltk.ordonnee(ev)
            boutons = zones_annonce(x0)
            if clic_dans(x, y, (x0, 397, x0 + 150, 423)):
                fltk.ferme_fenetre()
                DEMANDE_RETOUR = True
                return None
            if fin:
                if clic_dans(x, y, boutons[0]):      # bouton Continuer
                    fltk.ferme_fenetre()
                    return gagne, vies
            else:
                fltk.efface("msg")
                colonne = x // taille
                ligne = y // taille
                if 0 <= ligne < cases and 0 <= colonne < cases:
                    # 1re étape : choisir une carte
                    if (ligne, colonne) in retournees:
                        fltk.texte(n / 2, m - 25, "Cette carte est déjà retournée", couleur="red", ancrage="center", taille=13, tag="msg")
                    else:
                        choisie = (ligne, colonne)
                        fltk.efface("choix")
                        fltk.rectangle(colonne * taille + 3, ligne * taille + 3, colonne * taille + taille - 3, ligne * taille + taille - 3, couleur="black", epaisseur=6, tag="choix")
                else:
                    # 2e étape : annoncer chat, souris ou vide
                    for annonce in range(3):
                        if clic_dans(x, y, boutons[annonce]):
                            if choisie is None:
                                fltk.texte(n / 2, m - 25, "Choisis d'abord une carte", couleur="red", ancrage="center", taille=13, tag="msg")
                            else:
                                vrai_type = grille[choisie][1]
                                retournees.add(choisie)
                                fltk.efface("choix")
                                if choisie in jetons:          # la carte est retournée : on enlève son jeton
                                    del jetons[choisie]
                                    dessiner_jeton(choisie[0], choisie[1], jetons, taille)
                                dessiner_carte(choisie[0], choisie[1], grille[choisie], True, taille)
                                joueur = (joueur + 1) % len(equipe)   # au tour du joueur suivant de l'équipe
                                if annonce == vrai_type:
                                    fltk.texte(n / 2, m - 25, f"Bien vu ! À {equipe[joueur]} de jouer", couleur="green", ancrage="center", taille=13, tag="msg")
                                else:
                                    vies -= 1
                                    fltk.texte(n / 2, m - 25, f"Raté, c'était : {NOMS_TYPES[vrai_type]}. À {equipe[joueur]} de jouer", couleur="red", ancrage="center", taille=13, tag="msg")
                                choisie = None
                                trouves = compter_trouves(grille, retournees)
                                if trouves == total:          # tout est trouvé : gagné
                                    fin = True
                                    gagne = True
                                elif vies == 0:               # plus de vies : perdu
                                    fin = True
                                if fin:
                                    for position in jetons:                         # on enlève les jetons restants
                                        fltk.efface(f"jeton_{position[0]}_{position[1]}")
                                    retourner_cartes(grille, set(grille), taille)   # on dévoile tout
                                    fltk.efface("msg")
                                    if gagne:
                                        fltk.texte(n / 2, m - 25, "Défi gagné !", couleur="green", ancrage="center", taille=18, tag="msg")
                                    else:
                                        fltk.texte(n / 2, m - 25, "Défi perdu !", couleur="red", ancrage="center", taille=18, tag="msg")
                                dessiner_panneau(createur, equipe, equipe[joueur], vies, nb_vies, trouves, total, x0, fin, theme)
                            break
        elif fltk.type_ev(ev) == 'ClicDroit' and not fin:
            # clic droit sur une carte cachée : jeton suivant (aucun -> vert -> gris -> blanc -> aucun)
            colonne = fltk.abscisse(ev) // taille
            ligne = fltk.ordonnee(ev) // taille
            if 0 <= ligne < cases and 0 <= colonne < cases and (ligne, colonne) not in retournees:
                if (ligne, colonne) not in jetons:
                    jetons[(ligne, colonne)] = 0
                elif jetons[(ligne, colonne)] < len(COULEURS_JETONS) - 1:
                    jetons[(ligne, colonne)] += 1
                else:
                    del jetons[(ligne, colonne)]
                dessiner_jeton(ligne, colonne, jetons, taille)
        fltk.mise_a_jour()

# Lignes de texte avec le score de chaque joueur
def lignes_scores(joueurs, scores):
    return [f"{joueurs[k]} : {scores[k]} point(s)" for k in range(len(joueurs))]

# Une partie complète : chaque joueur crée une grille à son tour, les autres relèvent le défi.
# Renvoie True pour revenir à l'accueil, None si on a fermé une fenêtre.
def partie(nb_couleurs, joueurs, theme, nb_vies):
    scores = [0] * len(joueurs)
    for i in range(len(joueurs)):
        createur = joueurs[i]
        equipe = [joueurs[k] for k in range(len(joueurs)) if k != i]

        # phase 1 : le créateur construit sa grille en cachette
        if not ecran_message(f"Manche {i + 1} / {len(joueurs)}", [f"Au tour de {createur} de créer la grille.", "Les autres joueurs ne regardent pas l'écran !"], "Commencer", theme):
            return None
        grille = fenetre(850, 500, cases=nb_couleurs, theme=theme, createur=createur)
        if grille is None:
            return None

        # phase 2 : l'équipe relève le défi
        if not ecran_message("Grille prête !", [f"{createur} a caché ses chats et ses souris.", "Équipe : " + ", ".join(equipe), f"Vous avez {nb_vies} vie(s) pour tout trouver."], "Relever le défi", theme):
            return None
        resultat = jouer_defi(grille, nb_couleurs, createur, equipe, theme, nb_vies)
        if resultat is None:
            return None
        gagne, vies = resultat

        # scores selon les règles du jeu
        if gagne:
            for k in range(len(joueurs)):
                if k != i:
                    scores[k] += vies
            titre = "Défi réussi !"
            lignes = ["L'équipe a trouvé tous les chats et toutes les souris.", f"Chaque joueur de l'équipe gagne {vies} point(s)."]
        else:
            points = nb_vies * len(equipe)
            scores[i] += points
            titre = "Défi perdu !"
            lignes = ["L'équipe n'a plus de vies.", f"{createur} gagne {points} points."]
        if not ecran_message(titre, lignes + [""] + lignes_scores(joueurs, scores), "Continuer", theme):
            return None

    # fin de la partie : on affiche le gagnant puis on revient à l'accueil
    meilleur = max(scores)
    gagnants = [joueurs[k] for k in range(len(joueurs)) if scores[k] == meilleur]
    if len(gagnants) == 1:
        phrase = f"Bravo {gagnants[0]}, tu as gagné !"
    else:
        phrase = "Égalité entre " + " et ".join(gagnants) + " !"
    if not ecran_message("Fin de la partie", lignes_scores(joueurs, scores) + ["", phrase], "Retour à l'accueil", theme):
        return None
    return True

if __name__ == "__main__":
    nb_couleurs = 5
    joueurs = None
    theme = "Clair"
    nb_vies = VIES_DEPART
    while True:
        resultat = afficher_accueil(850, 500, nb_couleurs=nb_couleurs, joueurs=joueurs, theme=theme, nb_vies=nb_vies)
        if resultat is None:            # on a cliqué sur Quitter
            break
        nb_couleurs, joueurs, theme, nb_vies = resultat
        if partie(nb_couleurs, joueurs, theme, nb_vies) is None:
            if not DEMANDE_RETOUR:
                break
            DEMANDE_RETOUR = False                      # une fenêtre a été fermée pendant la partie
