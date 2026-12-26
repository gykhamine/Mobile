# -*- coding: utf-8 -*-

# %%
# Cellule 1 : Imports et Génération des Données
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Configuration pour un affichage net dans le notebook
# %matplotlib inline

# 1. Création d'un axe temporel (de 0 à 10 secondes, 1000 points)
x = np.linspace(0, 10, 1000)

# 2. Création d'un signal mathématique complexe
# Formule : Sinus amorti + Bruit aléatoire
noise = np.random.normal(0, 0.1, x.shape) # Bruit gaussien
y = np.exp(-0.5 * x) * np.sin(2 * np.pi * x) + noise

# 3. Structuration dans un DataFrame Pandas (Format tableau)
df = pd.DataFrame({
    'temps': x,
    'valeur_signal': y
})

print("Données générées avec succès.")
print(f"Nombre de points : {len(df)}")
df.head() # Affiche les 5 premières lignes

# %%
# Cellule 2 : Analyse Statistique Descriptive

# Calcul des statistiques de base sur la colonne 'valeur_signal'
stats = df['valeur_signal'].describe()

print("--- Résumé Statistique ---")
print(stats)

# Extraction de valeurs spécifiques pour votre rapport
mean_val = df['valeur_signal'].mean()
std_val = df['valeur_signal'].std()
max_val = df['valeur_signal'].max()
min_val = df['valeur_signal'].min()

print(f"\n--- Détails pour le rapport ---")
print(f"Moyenne (Mean) : {mean_val:.4f}")
print(f"Écart-type (Std) : {std_val:.4f}")
print(f"Valeur Max : {max_val:.4f} (à t = {df.loc[df['valeur_signal'].idxmax(), 'temps']:.4f})")
print(f"Valeur Min : {min_val:.4f} (à t = {df.loc[df['valeur_signal'].idxmin(), 'temps']:.4f})")

# %%
# Cellule 3 : Visualisation Graphique Professionnelle

fig, ax = plt.subplots(figsize=(12, 6))

# 1. Tracé du signal brut (les données réelles)
ax.plot(df['temps'], df['valeur_signal'], 
        label='Signal Mesuré (Bruité)', 
        color='#1f77b4', alpha=0.5, linewidth=1)

# 2. Tracé du modèle théorique (pour comparaison)
y_theory = np.exp(-0.5 * df['temps']) * np.sin(2 * np.pi * df['temps'])
ax.plot(df['temps'], y_theory, 
        label='Modèle Théorique', 
        color='red', linewidth=2, linestyle='--')

# 3. Ajout des repères statistiques (calculés précédemment)
ax.axhline(mean_val, color='green', linestyle='-.', linewidth=1.5, label=f'Moyenne ({mean_val:.2f})')
ax.axhline(mean_val + std_val, color='orange', linestyle=':', alpha=0.7)
ax.axhline(mean_val - std_val, color='orange', linestyle=':', alpha=0.7, label=f'±1 Écart-type')

# 4. Mise en forme pour un rendu "Rapport Académique"
ax.set_title('Analyse Mathématique : Signal Amorti et Statistiques', fontsize=14, fontweight='bold')
ax.set_xlabel('Temps (t)', fontsize=12)
ax.set_ylabel('Amplitude', fontsize=12)
ax.legend(loc='upper right', framealpha=0.9)
ax.grid(True, linestyle=':', alpha=0.6)

# Ajustement automatique pour éviter que les textes ne se chevauchent
plt.tight_layout()
plt.show()

# %%
# Cellule 1 : Le Cercle Trigonométrique
import numpy as np
import matplotlib.pyplot as plt

# 1. Définition de l'angle (en degrés puis conversion en radians)
angle_deg = 45  # 👈 Changez cette valeur pour tester (0 à 360)
theta = np.deg2rad(angle_deg)

# 2. Calcul des coordonnées sur le cercle unitaire (rayon = 1)
x = np.cos(theta)  # Cosinus = abscisse
y = np.sin(theta)  # Sinus = ordonnée
t = np.tan(theta)  # Tangente = y/x

print(f"Angle θ = {angle_deg}° = {theta:.4f} rad")
print(f"cos(θ) = {x:.4f}")
print(f"sin(θ) = {y:.4f}")
print(f"tan(θ) = {t:.4f}")

# 3. Vérification de l'identité fondamentale : cos² + sin² = 1
identite = x**2 + y**2
print(f"\n✅ Vérification : cos²(θ) + sin²(θ) = {identite:.6f} (doit valoir 1)")

# 4. Dessin du cercle
fig, ax = plt.subplots(figsize=(7, 7))

# Cercle unitaire
cercle = plt.Circle((0, 0), 1, color='gray', fill=False, linestyle='--', linewidth=1.5)
ax.add_patch(cercle)

# Axes
ax.axhline(0, color='black', linewidth=0.8)
ax.axvline(0, color='black', linewidth=0.8)

# Rayon (vecteur de l'angle)
ax.plot([0, x], [0, y], 'b-', linewidth=2, label=f'Rayon (θ={angle_deg}°)')

# Projection cosinus (axe X)
ax.plot([0, x], [0, 0], 'g-', linewidth=3, label=f'cos(θ) = {x:.3f}')

# Projection sinus (axe Y)
ax.plot([x, x], [0, y], 'r-', linewidth=3, label=f'sin(θ) = {y:.3f}')

# Tangente (segment vertical à x=1)
if abs(np.cos(theta)) > 0.01:  # Évite la division par zéro à 90°
    ax.plot([1, 1], [0, t], 'm-', linewidth=3, label=f'tan(θ) = {t:.3f}')
    ax.plot([0, 1], [0, t], 'm:', linewidth=1, alpha=0.5)

# Point sur le cercle
ax.plot(x, y, 'ko', markersize=8)

# Mise en forme
ax.set_xlim(-1.5, 1.5)
ax.set_ylim(-1.5, 1.5)
ax.set_aspect('equal')
ax.grid(True, alpha=0.3)
ax.legend(loc='upper left', fontsize=9)
ax.set_title(f'Cercle Trigonométrique — θ = {angle_deg}°', fontsize=13)

plt.tight_layout()
plt.show()

# %%
# Cellule 2 : Courbes trigonométriques et valeurs remarquables
import numpy as np
import matplotlib.pyplot as plt

# 1. Axe des angles sur [0, 2π]
x = np.linspace(0, 2*np.pi, 1000)
y_sin = np.sin(x)
y_cos = np.cos(x)

# 2. Tangente avec MASQUAGE des asymptotes (sinon matplotlib trace des traits verticales moches)
y_tan = np.tan(x)
y_tan[np.abs(np.cos(x)) < 0.02] = np.nan  # casse la courbe là où cos(x) → 0

# 3. Tracé
fig, ax = plt.subplots(figsize=(12, 6))
ax.plot(x, y_sin, 'r-', linewidth=2, label='sin(x)')
ax.plot(x, y_cos, 'b-', linewidth=2, label='cos(x)')
ax.plot(x, y_tan, 'g-', linewidth=1.5, label='tan(x)')

# Lignes verticales aux asymptotes de tan
for a in [np.pi/2, 3*np.pi/2]:
    ax.axvline(a, color='green', linestyle=':', alpha=0.4)

# 4. Axe X en fractions de π (rendu académique propre)
ticks = [0, np.pi/6, np.pi/4, np.pi/3, np.pi/2, 2*np.pi/3, 3*np.pi/4, 5*np.pi/6,
         np.pi, 7*np.pi/6, 5*np.pi/4, 4*np.pi/3, 3*np.pi/2, 5*np.pi/3, 7*np.pi/4,
         11*np.pi/6, 2*np.pi]
labels = ['0', 'π/6', 'π/4', 'π/3', 'π/2', '2π/3', '3π/4', '5π/6',
          'π', '7π/6', '5π/4', '4π/3', '3π/2', '5π/3', '7π/4', '11π/6', '2π']
ax.set_xticks(ticks)
ax.set_xticklabels(labels, fontsize=9)

# 5. Valeurs remarquables (tableau pour votre rapport PDF)
angles_deg = [0, 30, 45, 60, 90]
print("--- Valeurs remarquables ---")
print(f"{'θ':>4} | {'sin':>8} | {'cos':>8} | {'tan':>8}")
print("-" * 35)
for d in angles_deg:
    r = np.deg2rad(d)
    s, c, t = np.sin(r), np.cos(r), np.tan(r)
    t_str = "∞" if abs(c) < 1e-9 else f"{t:.4f}"
    print(f"{d:>3}° | {s:>8.4f} | {c:>8.4f} | {t_str:>8}")

# 

# %%
# Cellule 3 : Identités trigonométriques (vérification + visualisation)
import numpy as np
import matplotlib.pyplot as plt

# ============================================================
# 1. LES FORMULES (rappel pour votre rapport)
# ============================================================
print("=== IDENTITES FONDAMENTALES ===")
print("Addition   : sin(a+b) = sin a·cos b + cos a·sin b")
print("Addition   : cos(a+b) = cos a·cos b - sin a·sin b")
print("Duplication: sin(2x)  = 2·sin x·cos x")
print("Duplication: cos(2x)  = cos²x - sin²x = 2cos²x - 1 = 1 - 2sin²x")
print("Linearisat : sin²x    = (1 - cos 2x)/2")
print("Linearisat : cos²x    = (1 + cos 2x)/2")

# ============================================================
# 2. VERIFICATION NUMERIQUE (tirage Monte-Carlo léger)
#    On teste chaque identité sur 100 000 angles aléatoires.
#    L'écart max doit être ~1e-15 (bruit du flottant IEEE-754).
# ============================================================
N = 100_000
a = np.random.uniform(-2*np.pi, 2*np.pi, N)
b = np.random.uniform(-2*np.pi, 2*np.pi, N)
x = np.random.uniform(-2*np.pi, 2*np.pi, N)

erreurs = {
    "sin(a+b)": np.max(np.abs(np.sin(a+b) - (np.sin(a)*np.cos(b) + np.cos(a)*np.sin(b)))),
    "cos(a+b)": np.max(np.abs(np.cos(a+b) - (np.cos(a)*np.cos(b) - np.sin(a)*np.sin(b)))),
    "sin(2x)":  np.max(np.abs(np.sin(2*x) - 2*np.sin(x)*np.cos(x))),
    "cos(2x)":  np.max(np.abs(np.cos(2*x) - (np.cos(x)**2 - np.sin(x)**2))),
    "sin²(x)":  np.max(np.abs(np.sin(x)**2 - (1 - np.cos(2*x))/2)),
    "cos²(x)":  np.max(np.abs(np.cos(x)**2 - (1 + np.cos(2*x))/2)),
}

print("\n=== VERIFICATION (écart max vs formule) ===")
for nom, e in erreurs.items():
    statut = "✅ OK" if e < 1e-12 else "⚠️ ECHEC"
    print(f"{nom:>10} : écart = {e:.2e}  {statut}")

# Assertion globale : si une identité échoue, le code plante bruyamment
# (pas d'échec silencieux — cohérent avec votre exigence de robustesse)
assert all(e < 1e-12 for e in erreurs.values()), "Une identité trigonométrique est violée !"
print("\n✅ Toutes les identités sont vérifiées à la précision machine près.")

# ============================================================
# 3. VISUALISATION : linéarisation + forme R·cos(x-φ)
# ============================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
xx = np.linspace(0, 2*np.pi, 800)

# --- Graphe gauche : sin²(x) = (1 - cos 2x)/2 ---
ax1.plot(xx, np.sin(xx)**2, 'r-', linewidth=2, label='sin²(x)  [forme carrée]')
ax1.plot(xx, (1 - np.cos(2*xx))/2, 'b--', linewidth=2, label='(1 - cos 2x)/2  [linéarisée]')
ax1.set_title('Linéarisation : sin²(x) = (1−cos 2x)/2', fontsize=12)
ax1.set_xlabel('x (rad)'); ax1.set_ylabel('f(x)')
ax1.legend(); ax1.grid(True, alpha=0.3); ax1.set_ylim(-0.2, 1.2)

# --- Graphe droite : a·cos(x) + b·sin(x) = R·cos(x - φ) ---
a_coef, b_coef = 3.0, 4.0
R = np.hypot(a_coef, b_coef)            # R = sqrt(a² + b²)
phi = np.arctan2(b_coef, a_coef)        # φ = atan2(b, a)
somme = a_coef*np.cos(xx) + b_coef*np.sin(xx)
forme = R*np.cos(xx - phi)

ax2.plot(xx, somme, 'k-', linewidth=2, label=f'{a_coef}·cos x + {b_coef}·sin x')
ax2.plot(xx, forme, 'm--', linewidth=2, label=f'R·cos(x−φ),  R={R:.2f}, φ={np.rad2deg(phi):.1f}°')
ax2.set_title('Mise sous forme : a·cos x + b·sin x = R·cos(x−φ)', fontsize=12)
ax2.set_xlabel('x (rad)'); ax2.set_ylabel('f(x)')
ax2.legend(loc='upper right'); ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

print(f"\nForme R·cos(x-φ) :  R = √(a²+b²) = {R:.4f},  φ = atan2(b,a) = {phi:.4f} rad ({np.rad2deg(phi):.2f}°)")

# %%
# Cellule 4 : Résolution d'équations trigonométriques (Détection de seuils)
import numpy as np
import matplotlib.pyplot as plt

# 1. Fonction utilitaire pour trouver les racines (intersections) automatiquement
def trouver_racines(x, y, seuil):
    """Trouve les x où y croise le seuil par interpolation linéaire."""
    diff = y - seuil
    # On cherche les changements de signe
    indices = np.where(np.diff(np.sign(diff)))[0]
    racines = []
    for i in indices:
        # Interpolation linéaire pour une précision accrue
        x0, x1 = x[i], x[i+1]
        y0, y1 = diff[i], diff[i+1]
        racine = x0 - y0 * (x1 - x0) / (y1 - y0)
        racines.append(racine)
    return np.array(racines)

# 2. Données
x = np.linspace(0, 4*np.pi, 1000) # Deux tours complets
y_sin = np.sin(x)
y_cos = np.cos(x)

seuil_sin = 0.5   # On cherche quand sin(x) = 0.5
seuil_cos = -0.5  # On cherche quand cos(x) = -0.5

# 3. Détection automatique
racines_sin = trouver_racines(x, y_sin, seuil_sin)
racines_cos = trouver_racines(x, y_cos, seuil_cos)

print(f"--- Résolution de sin(x) = {seuil_sin} ---")
for i, r in enumerate(racines_sin):
    print(f"Solution {i+1} : x = {r:.4f} rad  ({np.rad2deg(r):.2f}°)")

print(f"\n--- Résolution de cos(x) = {seuil_cos} ---")
for i, r in enumerate(racines_cos):
    print(f"Solution {i+1} : x = {r:.4f} rad  ({np.rad2deg(r):.2f}°)")

# 4. Visualisation
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))

# Graphe 1 : sin(x) = 0.5
ax1.plot(x, y_sin, 'b-', linewidth=2, label='sin(x)')
ax1.axhline(seuil_sin, color='r', linestyle='--', label=f'Seuil y = {seuil_sin}')
ax1.scatter(racines_sin, [seuil_sin]*len(racines_sin), color='green', zorder=5, s=100, label='Solutions détectées')
ax1.set_title('Résolution de sin(x) = 0.5', fontsize=13)
ax1.legend(); ax1.grid(True, alpha=0.3)
ax1.set_ylim(-1.5, 1.5)

# Graphe 2 : cos(x) = -0.5
ax2.plot(x, y_cos, 'm-', linewidth=2, label='cos(x)')
ax2.axhline(seuil_cos, color='orange', linestyle='--', label=f'Seuil y = {seuil_cos}')
ax2.scatter(racines_cos, [seuil_cos]*len(racines_cos), color='green', zorder=5, s=100, label='Solutions détectées')
ax2.set_title('Résolution de cos(x) = -0.5', fontsize=13)
ax2.legend(); ax2.grid(True, alpha=0.3)
ax2.set_ylim(-1.5, 1.5)

plt.tight_layout()
plt.show()
