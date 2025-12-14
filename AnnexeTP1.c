#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <omp.h>

#define REPETITIONS 5 // Nombre de répétitions pour moyenne

// Fonction pour allouer une matrice N x N
int **allouer_matrice(int N)
{
    int **matrice = (int **)malloc(N * sizeof(int *));
    if (matrice == NULL)
        return NULL;

    for (int i = 0; i < N; i++)
    {
        matrice[i] = (int *)malloc(N * sizeof(int));
        if (matrice[i] == NULL)
        {
            // Libérer ce qui a déjà été alloué
            for (int j = 0; j < i; j++)
                free(matrice[j]);
            free(matrice);
            return NULL;
        }
    }
    return matrice;
}

// Fonction pour libérer une matrice
void liberer_matrice(int N, int **matrice)
{
    for (int i = 0; i < N; i++)
    {
        free(matrice[i]);
    }
    free(matrice);
}

// Version séquentielle (référence)
double initialiser_matrice_seq(int N, int **matrice)
{
    double debut = omp_get_wtime();

    for (int i = 0; i < N; i++)
    {
        for (int j = 0; j < N; j++)
        {
            matrice[i][j] = i + j; // Valeur d'initialisation
        }
    }

    return omp_get_wtime() - debut;
}

// Méthode 1 : Répartition par blocs de lignes contiguës
double initialiser_matrice_blocs(int N, int **matrice, int nb_threads)
{
    double debut = omp_get_wtime();

#pragma omp parallel num_threads(nb_threads)
    {
        int thread_id = omp_get_thread_num();
        int num_threads = omp_get_num_threads();

        // Calcul des indices pour ce thread (méthode blocs)
        int debut_ligne = (thread_id * N) / num_threads;
        int fin_ligne = ((thread_id + 1) * N) / num_threads;

        for (int i = debut_ligne; i < fin_ligne; i++)
        {
            for (int j = 0; j < N; j++)
            {
                matrice[i][j] = i + j;
            }
        }
    }

    return omp_get_wtime() - debut;
}

// Méthode 2 : Répartition par alternance de lignes
double initialiser_matrice_alternance(int N, int **matrice, int nb_threads)
{
    double debut = omp_get_wtime();

#pragma omp parallel num_threads(nb_threads)
    {
        int thread_id = omp_get_thread_num();
        int num_threads = omp_get_num_threads();

        // Calcul des indices pour ce thread (méthode alternance)
        for (int i = thread_id; i < N; i += num_threads)
        {
            for (int j = 0; j < N; j++)
            {
                matrice[i][j] = i + j;
            }
        }
    }

    return omp_get_wtime() - debut;
}

// Fonction principale
int main()
{
    // Ouvrir les fichiers CSV pour les résultats
    FILE *csv1 = fopen("acceleration_vs_N.csv", "w");
    FILE *csv2 = fopen("acceleration_vs_threads.csv", "w");

    if (!csv1 || !csv2)
    {
        printf("Erreur création fichiers CSV\n");
        return 1;
    }

    // En-têtes CSV
    fprintf(csv1, "N,Methode,Temps_seq,Temps_par,Acceleration\n");
    fprintf(csv2, "NbThreads,Methode,Temps_seq,Temps_par,Acceleration\n");

    printf("Génération des données pour graphiques...\n\n");

    // === TEST 1: nbTH fixé (4), N variable ===
    printf("Test 1: Accélération en fonction de N (4 threads)\n");
    printf("-------------------------------------------------\n");

    int threads_fixes = 4;
    int N_liste[] = {500, 1000, 1500, 2000, 3000, 5000}; // Petites et grandes tailles
    int nb_N = sizeof(N_liste) / sizeof(N_liste[0]);

    for (int i = 0; i < nb_N; i++)
    {
        int N = N_liste[i];
        int **matrice = allouer_matrice(N);

        if (!matrice)
        {
            printf("Erreur allocation N=%d\n", N);
            continue;
        }

        // Temps séquentiel
        double temps_seq = 0;
        for (int r = 0; r < REPETITIONS; r++)
        {
            temps_seq += initialiser_matrice_seq(N, matrice);
        }
        temps_seq /= REPETITIONS;

        // Temps parallèles
        double temps_blocs = 0, temps_alt = 0;
        for (int r = 0; r < REPETITIONS; r++)
        {
            temps_blocs += initialiser_matrice_blocs(N, matrice, threads_fixes);
            temps_alt += initialiser_matrice_alternance(N, matrice, threads_fixes);
        }
        temps_blocs /= REPETITIONS;
        temps_alt /= REPETITIONS;

        // Calcul accélérations avec protection contre division par zéro
        double accel_blocs = 0, accel_alt = 0;

        if (temps_blocs > 0.000001)
        { // Éviter division par zéro
            accel_blocs = temps_seq / temps_blocs;
        }

        if (temps_alt > 0.000001)
        { // Éviter division par zéro
            accel_alt = temps_seq / temps_alt;
        }

        // Écrire dans CSV
        fprintf(csv1, "%d,Blocs,%.6f,%.6f,%.3f\n", N, temps_seq, temps_blocs, accel_blocs);
        fprintf(csv1, "%d,Alternance,%.6f,%.6f,%.3f\n", N, temps_seq, temps_alt, accel_alt);

        // Afficher pour les petites et grandes matrices
        if (N <= 1500)
        {
            printf("PETITE N=%5d: Blocs=%.2fx (%.6fs), Alternance=%.2fx (%.6fs)\n",
                   N, accel_blocs, temps_blocs, accel_alt, temps_alt);
        }
        else
        {
            printf("GRANDE N=%5d: Blocs=%.2fx (%.6fs), Alternance=%.2fx (%.6fs)\n",
                   N, accel_blocs, temps_blocs, accel_alt, temps_alt);
        }

        liberer_matrice(N, matrice);
    }

    // === TEST 2: N fixé (2000), nbTH variable ===
    printf("\n\nTest 2: Accélération en fonction du nombre de threads (N=2000)\n");
    printf("---------------------------------------------------------------\n");

    int N_fixe = 2000;
    int threads_list[] = {1, 2, 3, 4, 6, 8, 12, 16};
    int nb_threads = sizeof(threads_list) / sizeof(threads_list[0]);

    int **matrice = allouer_matrice(N_fixe);
    if (!matrice)
    {
        printf("Erreur allocation N=%d\n", N_fixe);
        fclose(csv1);
        fclose(csv2);
        return 1;
    }

    // Temps séquentiel
    double temps_seq_fixe = 0;
    for (int r = 0; r < REPETITIONS; r++)
    {
        temps_seq_fixe += initialiser_matrice_seq(N_fixe, matrice);
    }
    temps_seq_fixe /= REPETITIONS;

    for (int i = 0; i < nb_threads; i++)
    {
        int nb_threads_test = threads_list[i];

        if (nb_threads_test == 1)
        {
            fprintf(csv2, "1,Blocs,%.6f,%.6f,1.000\n", temps_seq_fixe, temps_seq_fixe);
            fprintf(csv2, "1,Alternance,%.6f,%.6f,1.000\n", temps_seq_fixe, temps_seq_fixe);
            printf("1 thread: Référence (temps seq: %.6fs)\n", temps_seq_fixe);
            continue;
        }

        // Temps parallèles
        double temps_blocs = 0, temps_alt = 0;
        for (int r = 0; r < REPETITIONS; r++)
        {
            temps_blocs += initialiser_matrice_blocs(N_fixe, matrice, nb_threads_test);
            temps_alt += initialiser_matrice_alternance(N_fixe, matrice, nb_threads_test);
        }
        temps_blocs /= REPETITIONS;
        temps_alt /= REPETITIONS;

        // Calcul accélérations avec protection
        double accel_blocs = 0, accel_alt = 0;

        if (temps_blocs > 0.000001)
        {
            accel_blocs = temps_seq_fixe / temps_blocs;
        }

        if (temps_alt > 0.000001)
        {
            accel_alt = temps_seq_fixe / temps_alt;
        }

        // Écrire dans CSV
        fprintf(csv2, "%d,Blocs,%.6f,%.6f,%.3f\n", nb_threads_test, temps_seq_fixe, temps_blocs, accel_blocs);
        fprintf(csv2, "%d,Alternance,%.6f,%.6f,%.3f\n", nb_threads_test, temps_seq_fixe, temps_alt, accel_alt);

        // Catégoriser par nombre de threads
        if (nb_threads_test <= 4)
        {
            printf("PEU de threads (%2d): Blocs=%.2fx, Alternance=%.2fx\n",
                   nb_threads_test, accel_blocs, accel_alt);
        }
        else
        {
            printf("BEAUCOUP de threads (%2d): Blocs=%.2fx, Alternance=%.2fx\n",
                   nb_threads_test, accel_blocs, accel_alt);
        }
    }

    liberer_matrice(N_fixe, matrice);

    // Fermer les fichiers
    fclose(csv1);
    fclose(csv2);

    printf("\n=== FICHIERS CSV CRÉÉS ===\n");
    printf("1. acceleration_vs_N.csv : Accélération vs taille N (4 threads)\n");
    printf("2. acceleration_vs_threads.csv : Accélération vs nombre threads (N=2000)\n");

    printf("\n=== CLASSIFICATION ===\n");
    printf("Petites matrices: N ≤ 1500\n");
    printf("Grandes matrices: N ≥ 2000\n");
    printf("Peu de threads: ≤ 4 threads\n");
    printf("Beaucoup de threads: ≥ 6 threads\n");

    return 0;
}