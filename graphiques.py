# analyse_2_graphiques.py
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# Configuration
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

print("="*80)
print("ANALYSE DE PERFORMANCE - 2 GRAPHIQUES PRINCIPAUX")
print("="*80)

# ==============================================
# 1. CHARGEMENT DES DONNÉES
# ==============================================
try:
    # Charger les fichiers CSV
    df_n = pd.read_csv('acceleration_vs_N.csv')
    df_threads = pd.read_csv('acceleration_vs_threads.csv')
    
    print("✅ Fichiers CSV chargés avec succès")
    
    # Nettoyage des données
    df_n_clean = df_n.replace([np.inf, -np.inf], np.nan).dropna()
    df_threads_clean = df_threads.replace([np.inf, -np.inf], np.nan).dropna()
    
    # Arrondir les valeurs
    df_n_clean['Acceleration'] = df_n_clean['Acceleration'].round(3)
    df_threads_clean['Acceleration'] = df_threads_clean['Acceleration'].round(3)
    
    # Trier les données
    df_n_clean = df_n_clean.sort_values('N')
    df_threads_clean = df_threads_clean.sort_values('NbThreads')
    
except FileNotFoundError as e:
    print(f"❌ Erreur: {e}")
    print("Veuillez d'abord exécuter le programme C pour générer les fichiers CSV")
    exit(1)

# ==============================================
# 2. ANALYSE STATISTIQUE
# ==============================================
print("\n📊 ANALYSE STATISTIQUE DES DONNÉES")
print("-" * 50)

# Analyse par taille N
print("\n1. ACCÉLÉRATION vs TAILLE N (4 threads):")
print("-" * 40)

# Séparer les petites et grandes matrices
df_petites = df_n_clean[df_n_clean['N'] <= 1500]
df_grandes = df_n_clean[df_n_clean['N'] > 1500]

print(f"\nPetites matrices (N ≤ 1500): {len(df_petites)} points")
for methode in ['Blocs', 'Alternance']:
    data = df_petites[df_petites['Methode'] == methode]
    if len(data) > 0:
        mean_acc = data['Acceleration'].mean()
        min_acc = data['Acceleration'].min()
        max_acc = data['Acceleration'].max()
        print(f"   {methode:10s}: {mean_acc:.2f}x (min:{min_acc:.2f}, max:{max_acc:.2f})")

print(f"\nGrandes matrices (N > 1500): {len(df_grandes)} points")
for methode in ['Blocs', 'Alternance']:
    data = df_grandes[df_grandes['Methode'] == methode]
    if len(data) > 0:
        mean_acc = data['Acceleration'].mean()
        min_acc = data['Acceleration'].min()
        max_acc = data['Acceleration'].max()
        print(f"   {methode:10s}: {mean_acc:.2f}x (min:{min_acc:.2f}, max:{max_acc:.2f})")

# Analyse par nombre de threads
print("\n\n2. ACCÉLÉRATION vs NOMBRE DE THREADS (N=2000):")
print("-" * 40)

# Séparer peu vs beaucoup de threads
df_peu_threads = df_threads_clean[df_threads_clean['NbThreads'] <= 4]
df_beaucoup_threads = df_threads_clean[df_threads_clean['NbThreads'] > 4]

print(f"\nPeu de threads (≤4): {len(df_peu_threads)} points")
for methode in ['Blocs', 'Alternance']:
    data = df_peu_threads[df_peu_threads['Methode'] == methode]
    if len(data) > 0:
        mean_acc = data['Acceleration'].mean()
        print(f"   {methode:10s}: {mean_acc:.2f}x")

print(f"\nBeaucoup de threads (>4): {len(df_beaucoup_threads)} points")
for methode in ['Blocs', 'Alternance']:
    data = df_beaucoup_threads[df_beaucoup_threads['Methode'] == methode]
    if len(data) > 0:
        mean_acc = data['Acceleration'].mean()
        print(f"   {methode:10s}: {mean_acc:.2f}x")

# ==============================================
# 3. CRÉATION DES 2 GRAPHIQUES
# ==============================================
print("\n" + "="*80)
print("CRÉATION DES GRAPHIQUES")
print("="*80)

# Créer une figure avec 2 graphiques côte à côte
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Couleurs et marqueurs
colors = {'Blocs': '#2E86AB', 'Alternance': '#A23B72'}
markers = {'Blocs': 'o', 'Alternance': 's'}

# ==============================================
# GRAPHIQUE 1: Accélération vs Taille N (4 threads)
# ==============================================
print("\n📈 Graphique 1: Accélération vs Taille N")
print("-" * 40)

for methode in ['Blocs', 'Alternance']:
    data = df_n_clean[df_n_clean['Methode'] == methode]
    
    if len(data) > 0:
        # Séparer les points pour petites et grandes matrices
        petites = data[data['N'] <= 1500]
        grandes = data[data['N'] > 1500]
        
        # Tracer la ligne principale
        axes[0].plot(data['N'], data['Acceleration'], 
                    marker=markers[methode], label=methode, 
                    linewidth=2.5, color=colors[methode],
                    markersize=8, markerfacecolor='white', 
                    markeredgewidth=2)
        
        # Annoter les points clés
        for idx, row in data.iterrows():
            if row['N'] in [500, 1000, 2000, 3000, 5000]:  # Points importants
                axes[0].annotate(f"{row['Acceleration']:.2f}x", 
                               xy=(row['N'], row['Acceleration']),
                               xytext=(0, 10), textcoords='offset points',
                               ha='center', va='bottom', fontsize=8,
                               bbox=dict(boxstyle="round,pad=0.2", 
                                       facecolor="white", alpha=0.8))
        
        print(f"{methode}: {len(data)} points de données")

# Personnalisation Graphique 1
axes[0].set_xlabel('Taille de la matrice (N)', fontsize=12, fontweight='bold')
axes[0].set_ylabel('Accélération (T_seq / T_par)', fontsize=12, fontweight='bold')
axes[0].set_title('Accélération en fonction de la taille de la matrice\n(4 threads)', 
                  fontsize=14, fontweight='bold', pad=20)

# Ajouter ligne de référence (accélération idéale = 4)
axes[0].axhline(y=4, color='red', linestyle='--', alpha=0.6, 
                linewidth=1.5, label='Idéal (4x)')

# Ajouter zone pour petites/grandes matrices
axes[0].axvline(x=1500, color='gray', linestyle=':', alpha=0.5, linewidth=1)
axes[0].text(800, axes[0].get_ylim()[1]*0.95, 'Petites\nmatrices', 
             ha='center', va='top', fontsize=9,
             bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.3))
axes[0].text(2500, axes[0].get_ylim()[1]*0.95, 'Grandes\nmatrices', 
             ha='center', va='top', fontsize=9,
             bbox=dict(boxstyle="round,pad=0.3", facecolor="lightcoral", alpha=0.3))

axes[0].grid(True, alpha=0.3, linestyle='--')
axes[0].legend(loc='upper left', fontsize=10)
axes[0].set_ylim(bottom=0)

# ==============================================
# GRAPHIQUE 2: Accélération vs Nombre de threads (N=2000)
# ==============================================
print("\n📈 Graphique 2: Accélération vs Nombre de threads")
print("-" * 40)

for methode in ['Blocs', 'Alternance']:
    data = df_threads_clean[df_threads_clean['Methode'] == methode]
    
    if len(data) > 0:
        # Tracer la ligne principale
        axes[1].plot(data['NbThreads'], data['Acceleration'], 
                    marker=markers[methode], label=methode, 
                    linewidth=2.5, color=colors[methode],
                    markersize=8, markerfacecolor='white', 
                    markeredgewidth=2)
        
        # Annoter les points clés
        for idx, row in data.iterrows():
            if row['NbThreads'] in [2, 4, 8, 16]:  # Points importants
                axes[1].annotate(f"{row['Acceleration']:.2f}x", 
                               xy=(row['NbThreads'], row['Acceleration']),
                               xytext=(0, 10), textcoords='offset points',
                               ha='center', va='bottom', fontsize=8,
                               bbox=dict(boxstyle="round,pad=0.2", 
                                       facecolor="white", alpha=0.8))
        
        print(f"{methode}: {len(data)} points de données")

# Ligne idéale (accélération linéaire)
max_threads = df_threads_clean['NbThreads'].max()
x_ideal = np.array([1, max_threads])
y_ideal = x_ideal
axes[1].plot(x_ideal, y_ideal, color='black', linestyle=':', 
             linewidth=1.5, alpha=0.7, label='Linéaire idéale')

# Personnalisation Graphique 2
axes[1].set_xlabel('Nombre de threads', fontsize=12, fontweight='bold')
axes[1].set_ylabel('Accélération (T_seq / T_par)', fontsize=12, fontweight='bold')
axes[1].set_title('Accélération en fonction du nombre de threads\n(N=2000)', 
                  fontsize=14, fontweight='bold', pad=20)

# Ajouter zone pour peu/beaucoup de threads
axes[1].axvline(x=4, color='gray', linestyle=':', alpha=0.5, linewidth=1)
axes[1].text(2.5, axes[1].get_ylim()[1]*0.95, 'Peu de\nthreads', 
             ha='center', va='top', fontsize=9,
             bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgreen", alpha=0.3))
axes[1].text(10, axes[1].get_ylim()[1]*0.95, 'Beaucoup de\nthreads', 
             ha='center', va='top', fontsize=9,
             bbox=dict(boxstyle="round,pad=0.3", facecolor="lightyellow", alpha=0.3))

axes[1].set_xticks(sorted(df_threads_clean['NbThreads'].unique()))
axes[1].grid(True, alpha=0.3, linestyle='--')
axes[1].legend(loc='upper left', fontsize=10)
axes[1].set_ylim(bottom=0)
axes[1].set_xlim(left=0.5, right=max_threads + 0.5)

# ==============================================
# 4. TITRE ET SAUVEGARDE
# ==============================================

# Titre principal
plt.suptitle('ANALYSE DE PERFORMANCE: Parallélisation d\'initialisation de matrice\n'
             'Comparaison BLOCS vs ALTERNANCE • Impact de N et du nombre de threads', 
             fontsize=16, fontweight='bold', y=1.02)

plt.tight_layout()

# Sauvegarde
output_file = '2_graphiques_principaux.png'
plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
print(f"\n✅ Graphique sauvegardé: {output_file}")

# ==============================================
# 5. CONCLUSIONS ET RECOMMANDATIONS
# ==============================================
print("\n" + "="*80)
print("CONCLUSIONS ET RECOMMANDATIONS")
print("="*80)

# Calculer les meilleures performances
def analyser_tendance(df, categorie):
    """Analyser quelle méthode est meilleure pour une catégorie"""
    blocs_mean = df[df['Methode'] == 'Blocs']['Acceleration'].mean()
    alt_mean = df[df['Methode'] == 'Alternance']['Acceleration'].mean()
    
    if blocs_mean > alt_mean:
        gain = ((blocs_mean / alt_mean) - 1) * 100
        return f"Blocs (+{gain:.1f}%)", blocs_mean, alt_mean
    elif alt_mean > blocs_mean:
        gain = ((alt_mean / blocs_mean) - 1) * 100
        return f"Alternance (+{gain:.1f}%)", blocs_mean, alt_mean
    else:
        return "Équivalent", blocs_mean, alt_mean

print("\n📋 RÉSULTATS SYNTHÉTIQUES:")
print("-" * 40)

# Analyse pour petites matrices
if len(df_petites) > 0:
    meilleure_petites, blocs_p, alt_p = analyser_tendance(df_petites, "petites")
    print(f"\n1. PETITES MATRICES (N ≤ 1500, 4 threads):")
    print(f"   • Meilleure méthode: {meilleure_petites}")
    print(f"   • Blocs: {blocs_p:.2f}x, Alternance: {alt_p:.2f}x")

# Analyse pour grandes matrices
if len(df_grandes) > 0:
    meilleure_grandes, blocs_g, alt_g = analyser_tendance(df_grandes, "grandes")
    print(f"\n2. GRANDES MATRICES (N > 1500, 4 threads):")
    print(f"   • Meilleure méthode: {meilleure_grandes}")
    print(f"   • Blocs: {blocs_g:.2f}x, Alternance: {alt_g:.2f}x")

# Analyse par nombre de threads
if len(df_peu_threads) > 0:
    meilleure_peu, blocs_peu, alt_peu = analyser_tendance(df_peu_threads, "peu de threads")
    print(f"\n3. PEU DE THREADS (≤4, N=2000):")
    print(f"   • Meilleure méthode: {meilleure_peu}")
    print(f"   • Blocs: {blocs_peu:.2f}x, Alternance: {alt_peu:.2f}x")

if len(df_beaucoup_threads) > 0:
    meilleure_beaucoup, blocs_beaucoup, alt_beaucoup = analyser_tendance(df_beaucoup_threads, "beaucoup de threads")
    print(f"\n4. BEAUCOUP DE THREADS (>4, N=2000):")
    print(f"   • Meilleure méthode: {meilleure_beaucoup}")
    print(f"   • Blocs: {blocs_beaucoup:.2f}x, Alternance: {alt_beaucoup:.2f}x")

print("\n" + "="*80)
print("💡 RECOMMANDATIONS FINALES")
print("="*80)

# Déterminer les recommandations basées sur les données
if len(df_petites) > 0 and len(df_grandes) > 0:
    # Extraire les moyennes
    blocs_p_mean = df_petites[df_petites['Methode'] == 'Blocs']['Acceleration'].mean()
    alt_p_mean = df_petites[df_petites['Methode'] == 'Alternance']['Acceleration'].mean()
    blocs_g_mean = df_grandes[df_grandes['Methode'] == 'Blocs']['Acceleration'].mean()
    alt_g_mean = df_grandes[df_grandes['Methode'] == 'Alternance']['Acceleration'].mean()
    
    meilleure_petite = "Blocs" if blocs_p_mean > alt_p_mean else "Alternance"
    meilleure_grande = "Blocs" if blocs_g_mean > alt_g_mean else "Alternance"
    
    print(f"""
BASÉ SUR VOS RÉSULTATS EXPÉRIMENTAUX:

1. CHOIX DE LA MÉTHODE:
   • Pour N ≤ 1500 → utiliser {meilleure_petite}
   • Pour N > 1500 → utiliser {meilleure_grande}

2. IMPACT DE LA TAILLE N:
   • Petites matrices: La localité mémoire est moins critique
   • Grandes matrices: La localité devient déterminante

3. IMPACT DU NOMBRE DE THREADS:
   • ≤ 4 threads: Bonne scalabilité pour les deux méthodes
   • > 4 threads: Attention à la saturation mémoire

4. CODE DE DÉCISION:
   if (N <= 1500) {{
       // Petite matrice
       utiliser_{meilleure_petite.lower()}();
   }} else {{
       // Grande matrice  
       utiliser_{meilleure_grande.lower()}();
   }}
""")
else:
    print("\n⚠  Données insuffisantes pour des recommandations précises")

# Générer un rapport simple
with open('rapport_simple.txt', 'w', encoding='utf-8') as f:
    f.write("="*60 + "\n")
    f.write("RAPPORT D'ANALYSE DE PERFORMANCE\n")
    f.write("="*60 + "\n\n")
    
    f.write("GRAPHIQUES GÉNÉRÉS:\n")
    f.write("- 2_graphiques_principaux.png\n\n")
    
    f.write("RÉSUMÉ DES RÉSULTATS:\n")
    if len(df_petites) > 0:
        f.write(f"Petites matrices (N≤1500): {meilleure_petites}\n")
    if len(df_grandes) > 0:
        f.write(f"Grandes matrices (N>1500): {meilleure_grandes}\n\n")
    
    f.write("RECOMMANDATION:\n")
    if len(df_petites) > 0 and len(df_grandes) > 0:
        f.write(f"if (N <= 1500) utiliser {meilleure_petite.split()[0]}\n")
        f.write(f"else utiliser {meilleure_grande.split()[0]}\n")

print(f"\n✅ Rapport simple sauvegardé: rapport_simple.txt")
print("\n" + "="*80)
print("ANALYSE TERMINÉE!")
print("="*80)

# Afficher les graphiques
plt.show()