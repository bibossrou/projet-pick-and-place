import math

#m1 rotation autour de  Z
#m2 rotation autour de X


#m3 rotation autour de X deuxième partie du corps

#m4 rotation autour de X troisième partie du corps

#m5 rotation autour de Y des pinces

#l1 et L2 moteur pince, valeur ouverture 0 valeur fermeture l1=-0.03 ; l2 = 0.03


compteur_temps = 0

def main(m1, m2, m3, m4, m5, l1, l2, nb_objets_lus):
    # On précise qu'on veut modifier la variable définie en haut du fichier
    global compteur_temps 
    m1.setVelocity(0.75)

    # --- CAS 1 : AUCUN OBJET DÉTECTÉ ---
    if nb_objets_lus == 0:
        # On remet le chronomètre à zéro pour être prêt pour la prochaine fois
        compteur_temps = 0 
        
        # Position de repos (Reset)
        m1.setPosition(math.pi)
        m2.setPosition(math.pi/4)
        m3.setPosition(math.pi/4)
        m4.setPosition(math.pi/8)
        # Ouvrir la pince
        l1.setPosition(0)
        l2.setPosition(0)
    
    # --- CAS 2 : OBJET DÉTECTÉ -> SÉQUENCE D'ACTIONS ---
    elif nb_objets_lus >= 1:

        compteur_temps += 1

        # Supposons que TIMESTEP = 4ms

        # === ÉTAPE 1 : APPROCHE ===
        if compteur_temps < 300:
            m1.setPosition(-math.pi/2)
            m2.setPosition(0)
            m3.setPosition(0)
            m4.setPosition(0)
            
            # Pince ouverte
            l1.setPosition(0)
            l2.setPosition(0)

        # === ÉTAPE 2 : FERMETURE PINCE ===
        elif 300 <= compteur_temps < 400:
            m3.setPosition(-math.pi/12)
            # On ferme juste la pince
            l1.setPosition(-0.03)
            l2.setPosition(0.03)

        # === ÉTAPE 3 : DÉPLACEMENT FINAL  ===
        elif 400 <= compteur_temps <= 600:
            # Maintenant que c'est fermé, on bouge le bras ailleurs
            m3.setPosition(math.pi/12)
            m1.setPosition(math.pi/2) 
            
        elif 600 < compteur_temps < 850:
            m3.setPosition(-math.pi/12)
        
        elif 850 < compteur_temps < 1050:
            l1.setPosition(0)
            l2.setPosition(0)
            m3.setPosition(0)
        
        elif compteur_temps >= 1050:
            m1.setPosition(math.pi)
            