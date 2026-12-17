# Plan chien réactif

Application installable (PWA) pour suivre la rééducation d'un chien réactif.
Fonctionne hors connexion une fois ouverte une première fois.

## Installer
- **iPhone (Safari)** : ouvrir le lien → bouton Partager → « Sur l'écran d'accueil ».
- **Android (Chrome)** : ouvrir le lien → menu ⋮ → « Installer l'application ».
- **Ordinateur (Chrome / Edge)** : icône d'installation dans la barre d'adresse.

## Mettre à jour
Après une modification des fichiers, changer `VERSION` dans `sw.js`.

## Données
Tout reste sur l'appareil (localStorage). Onglet Savoir → Mes données → Sauvegarder / Restaurer.

## Vendre l'app
- **Page de vente** : `decouvrir.html` (à partager sur les réseaux, groupes de propriétaires, etc.).
- **Essai gratuit** : phases 0 à 2, balade, journal, succès, fiche, matériel, savoir.
- **Version complète** (débloquée par un code) : phases 3 à 7, exercices, carnet de lieux.
  Les appareils qui utilisaient déjà l'app gardent tout débloqué.
- **Réglages** : `boutique.js` (prix, lien de paiement, contact, mentions légales, codes acceptés).
- **Nouveaux codes** : ouvrir `outils/codes.html`, garder la liste des codes pour soi,
  coller les empreintes dans `boutique.js`, puis changer `VERSION` dans `sw.js`.
- Le déblocage se vérifie dans le navigateur : il arrête un usage normal, pas quelqu'un
  qui sait lire le code source.
