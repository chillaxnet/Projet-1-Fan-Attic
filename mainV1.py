import fltk
IMAGES = ["assets/chat.png", "assets/souris.png", None]
LARGEUR_BOUTON = 150   # taille du bouton valider
HAUTEUR_BOUTON = 40

#COORDONNEES DE L'ACCUEIL
BTN_MOINS = (450, 175, 480, 205)
BTN_PLUS = (550, 175, 580, 205)
BTN_JOUER = (240, 380, 410, 430)
BTN_QUITTER = (440, 380, 610, 430)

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
            if IMAGES[k] is not None:
                fltk.image(x + t/2, y + t/2, IMAGES[k], largeur=t-10, hauteur=t-10, ancrage="center")
            else:
                fltk.texte(x + t/2, y + t/2, " ", couleur="black", ancrage="center")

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

def retourner_cartes(grille, liste_couleurs, taille):
    fltk.efface_tout()   # on retire la zone de sélection, le bouton et les images
    for (ligne, colonne), (couleur, type_carte) in grille.items():
        x = colonne * taille
        y = ligne * taille
        fltk.rectangle(x, y, x + taille, y + taille, couleur="black", remplissage=liste_couleurs[couleur], epaisseur=2)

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

def afficher_interface_accueil(n, m, nb_couleurs, joueurs, actif):
    fltk.efface_tout()
    fltk.rectangle(0, 0, n, m, remplissage="white", epaisseur=0)
    fltk.texte(n / 2, 65, "Chats et souris", couleur="black", ancrage="center", taille=30)
    fltk.texte(n / 2, 110, "Nouvelle partie", couleur="darkgray", ancrage="center", taille=14)
    fltk.texte(125, 190, "Nombre de couleurs", couleur="black", ancrage="w", taille=14)
    fltk.rectangle(*BTN_MOINS, couleur="gray", remplissage="gray", epaisseur=1)
    fltk.texte(465, 190, "-", couleur="white", ancrage="center", taille=16)
    fltk.rectangle(490, 175, 540, 205, couleur="black", remplissage="black", epaisseur=1)
    fltk.texte(515, 190, str(nb_couleurs), couleur="white", ancrage="center", taille=15)
    fltk.rectangle(*BTN_PLUS, couleur="gray", remplissage="gray", epaisseur=1)
    fltk.texte(565, 190, "+", couleur="white", ancrage="center", taille=16)
    fltk.texte(125, 240, "Joueurs", couleur="white", ancrage="w", taille=14)
    zones_champs = []
    zones_suppr = []
    for indice, nom in enumerate(joueurs):
        y = 240 + indice * 40
        fltk.texte(275, y, f"Joueur {indice + 1}", couleur="darkgray", ancrage="w", taille=12)
        rect_champ = (365, y - 15, 665, y + 15)
        fltk.rectangle(*rect_champ, couleur="gray", remplissage="black", epaisseur=1)
        texte = nom + ("|" if actif == indice else "")
        fltk.texte(375, y, texte, couleur="white", ancrage="w", taille=12)
        zones_champs.append((indice, rect_champ))
        if len(joueurs) > 2:
            rect_suppr = (675, y - 10, 705, y + 10)
            fltk.rectangle(*rect_suppr, couleur="gray", remplissage="black", epaisseur=1)
            fltk.texte(690, y, "×", couleur="lightgray", ancrage="center", taille=12)
            zones_suppr.append((indice, rect_suppr))
    zone_ajout = None
    if len(joueurs) < 3:
        y_ajout = 240 + len(joueurs) * 40
        fltk.texte(365, y_ajout, "+ Ajouter un joueur", couleur="blue", ancrage="w", taille=12)
        zone_ajout = (365, y_ajout - 10, 535, y_ajout + 10)
    fltk.rectangle(*BTN_JOUER, couleur="green", remplissage="green", epaisseur=1)
    fltk.texte(325, 405, "Jouer", couleur="white", ancrage="center", taille=15)
    fltk.rectangle(*BTN_QUITTER, couleur="lightgray", remplissage="darkgray", epaisseur=1)
    fltk.texte(525, 405, "Quitter", couleur="white", ancrage="center", taille=15)
    return zones_champs, zones_suppr, zone_ajout

def afficher_accueil(n, m, nb_couleurs=5, joueurs=None):
    if joueurs is None:
        joueurs = ["Alice", "Bob"]
    fltk.cree_fenetre(n, m)
    fltk.__canevas.root.title("Chats et souris - Accueil")
    actif = None
    while True:
        zones_champs, zones_suppr, zone_ajout = afficher_interface_accueil(n, m, nb_couleurs, joueurs, actif)
        fltk.mise_a_jour()
        ev = fltk.donne_ev()
        type_e = fltk.type_ev(ev)
        if type_e == "Quitte":
            return bouton_quitter()
        elif type_e == "ClicGauche":
            x, y = fltk.abscisse(ev), fltk.ordonnee(ev)
            actif = None
            if clic_dans(x, y, BTN_MOINS):
                nb_couleurs = bouton_moins(nb_couleurs)
            elif clic_dans(x, y, BTN_PLUS):
                nb_couleurs = bouton_plus(nb_couleurs)
            elif zone_ajout and clic_dans(x, y, zone_ajout):
                actif = bouton_ajouter_joueur(joueurs)
            elif clic_dans(x, y, BTN_QUITTER):
                return bouton_quitter()
            elif clic_dans(x, y, BTN_JOUER):
                valide, msg_bas, couleur_msg = bouton_jouer(joueurs)
                if valide:
                    fltk.ferme_fenetre()
                    return (nb_couleurs, [j.strip() for j in joueurs])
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

def fenetre(n, m, cases=5, taille = 75):
    liste_couleurs = ["blue", "red", "green", "yellow", "orange", "purple", "cyan", "pink"]
    fltk.cree_fenetre(n, m)
    x0 = cases * taille+20
    t = 50
    dessiner_zone(cases, liste_couleurs, x0, t)
    bx = x0                 # le bouton Valider est placé sous la zone de sélection
    by = cases * t + 20
    dessiner_bouton(bx, by, False)
    valide = False          # devient True une fois la grille validée
    fltk.__canevas.root.title("Chats et souris – Éditeur de plateau")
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
            break
        elif fltk.type_ev(ev) == 'ClicGauche' and not valide:
            fltk.efface("msg")
            x = fltk.abscisse(ev)
            y = fltk.ordonnee(ev)
            choix = clic_selection(x, y, cases, x0, t)
            if choix is not None:
                selection = choix
                fltk.efface("surbrillance")
                i, k = choix
                fltk.rectangle(x0 + k*t, i*t, x0 + k*t + t, i*t + t,couleur="black", epaisseur=4, tag="surbrillance")
            elif clic_bouton(x, y, bx, by):
                if grille_complete(grille, cases):
                    valide = True
                    retourner_cartes(grille, liste_couleurs, taille)
                    fltk.texte(n/2, 480, "Grille validée : les cartes sont face cachée", couleur="green", ancrage="center", tag="msg")
                else:
                    fltk.texte(n/2, 480, f"Grille incomplète : {len(grille)} / {cases * cases} cartes posées", couleur="red", ancrage="center", tag="msg")
            else:
                colonne = x // taille
                ligne = y // taille
                if 0 <= ligne < cases and 0 <= colonne < cases:
                    if selection is None:
                        fltk.texte(n/2, 480, "Choisis d'abord une carte", couleur="red", ancrage="center", tag="msg")
                    elif (ligne, colonne) in grille:
                        fltk.texte(n/2, 480, "Case déjà sélectionnée", couleur="red", ancrage="center", tag="msg")
                    else:
                        erreur = verifie_placement(grille, ligne, colonne, selection[0], selection[1], cases)
                        if erreur is not None:
                            fltk.texte(n/2, 480, erreur, couleur="red", ancrage="center", tag="msg")
                        else:
                            grille[(ligne, colonne)] = selection
                            x1 = colonne * taille
                            y1 = ligne * taille
                            fltk.rectangle(x1, y1, x1 + taille, y1 + taille, couleur="black", remplissage=liste_couleurs[selection[0]])
                            if IMAGES[selection[1]] is not None:
                                fltk.image(x1 + taille/2, y1 + taille/2, IMAGES[selection[1]], largeur=taille-10, hauteur=taille-10, ancrage="center")
                            dessiner_bouton(bx, by, grille_complete(grille, cases))
        elif fltk.type_ev(ev) == 'ClicDroit' and not valide:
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

if __name__ == "__main__":
    resultat = afficher_accueil(850, 500, nb_couleurs=5, joueurs=None)
    if resultat is not None:
        nb_couleurs, joueurs = resultat
        fenetre(850, 500, cases=nb_couleurs)
