from controller import Robot
import numpy as np
import cv2
from ultralytics import YOLO
import sys
import mouvement_bras as bras
import os

# --- Initialisation Globale ---
model = YOLO("best.pt")
# AJOUT 1 : Récupérer le dictionnaire des noms de classes
class_names = model.names
# Exemple : class_names = {0: 'cube', 1: 'balle', ...}

TIMESTEP = 32
timestep = TIMESTEP
robot = Robot()
robot_name = robot.getName() 
print(f"Mon nom de robot est : {robot_name}")


cam = None
m1, m2, m3, m4, m5, l1, l2 = None, None, None, None, None, None, None
cx, cy = None, None

# =================================================================
# === Étape 1 : Initialisation Conditionnelle des Dispositifs ===
# =================================================================

if robot_name == "camera":
 
    try:
        cam = robot.getDevice("CAM_HAUT")
        if cam is not None:
            cam.enable(timestep)
            print("SUCCESS: Caméra trouvée et activée sur 'camera'.")
            cv2.namedWindow("Webots Camera", cv2.WINDOW_NORMAL)
            cv2.resizeWindow("Webots Camera", 1280, 720)
        else:
            print("ERREUR CRITIQUE: 'CAM_HAUT' non trouvé sur 'camera'.")
    except Exception as e:
        print(f"Erreur d'initialisation de la caméra: {e}")

elif robot_name == "ARM":
    try:
 
        m1 = robot.getDevice("m1") 
        m2 = robot.getDevice("m2")
        m3 = robot.getDevice("m3")
        m4 = robot.getDevice("m4")
        m5 = robot.getDevice("m5")
        l1 = robot.getDevice("l1")
        l2 = robot.getDevice("l2")
        if m1 and m2 and m3 and m4 and m5 and l1 and l2 is not None:
            print("SUCCESS: Les moteurs ont été trouvé sur 'ARM'.")
        else:
            print("ATTENTION: Le moteur 'm1' est manquant ou mal nommé sur 'ARM'.")
            
    except Exception as e:
        print(f"Erreur d'initialisation des moteurs: {e}")
        
else:
    print(f"ATTENTION: Robot '{robot_name}' non reconnu. Aucune action ou vision ne sera effectuée.")

# =================================================================
# === Étape 2 : Boucle Principale de Simulation ===
# =================================================================

while robot.step(timestep) != -1:
    
    if robot_name == "camera" and cam is not None:
        image = cam.getImage()
        if image is None:
            continue

        width = cam.getWidth()
        height = cam.getHeight()

        arr = np.frombuffer(image, dtype=np.uint8)
        try:
            img = arr.reshape((height, width, 4))  # BGRA
        except ValueError:
            continue
        bgr = img[:, :, :3].copy()
        
        results = model(bgr, verbose=False, conf = 0.7) 
        cx, cy = None, None 
        
        
        nb_objets = 0
        
        for r in results:
            nb_objets += len(r.boxes)
            
            try:
                with open("shared_data.txt", "w") as f:
                    f.write(str(nb_objets))
            except Exception as e:
                pass
            
            boxes_data = r.boxes.xyxy.cpu().numpy().astype(int)
            confs_data = r.boxes.conf.cpu().numpy()
            clss_data = r.boxes.cls.cpu().numpy().astype(int)

            for i in range(len(boxes_data)):
              
                x1, y1, x2, y2 = boxes_data[i]
                conf = confs_data[i]
                cls = clss_data[i] # L'ID numérique de la classe
                
                # Récupérer le nom de la classe
                nom_objet = class_names.get(cls, "Inconnu")

                cx = int((x1 + x2) / 2)
                cy = int((y1 + y2) / 2)
                cv2.circle(bgr, (cx, cy), 5, (0, 255, 0), -1)

                # MODIFICATION : Afficher le nom de l'objet
                print(f"Robot {robot_name} - Objet {i}: CLASSE = {nom_objet} ({conf:.2f}) : centre = ({cx}, {cy})")
        
        # Affichage de l'image (utilise les annotations automatiques de YOLO)
        annotated_frame = results[0].plot()
        cv2.imshow("Webots Camera", annotated_frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    # --- Travail du Robot "ARM" (ACTION) ---
    elif robot_name == "ARM" and m1 and m2 and m3 and m4 and m5 and l1 and l2 is not None:
    
    
        nb_objets_lus = 0 # Valeur par défaut
        
        # LIRE l'info depuis le fichier
        if os.path.exists("shared_data.txt"):
            try:
                with open("shared_data.txt", "r") as f:
                    content = f.read()
                    if content:
                        nb_objets_lus = int(content)
            except Exception:
                pass
    
        bras.main(m1, m2, m3, m4, m5, l1, l2, nb_objets_lus)



# --- Sortie ---
if robot_name == "camera" and cam is not None:
    cv2.destroyWindow("Webots Camera")