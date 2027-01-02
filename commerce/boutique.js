// Réglages de vente : c'est le seul fichier à modifier pour vendre l'app.
// Après une modification : relancer outils/construire_vente.py, puis remettre le dossier vente/ en ligne.
var BOUTIQUE = {
  // Prix affiché sur la page de vente et dans l'app.
  prix: "14,90 €",
  // Lien de paiement (Stripe Payment Link, Gumroad, Lemon Squeezy, Ko-fi…).
  // Laisse vide tant que la boutique n'est pas prête : les boutons « Acheter » sont alors masqués.
  lien: "",
  // E-mail affiché pour le support et sur la page de vente (laisse vide pour le masquer).
  contact: "",
  // Mentions légales, obligatoires pour vendre en France : nom ou nom commercial, statut
  // (ex. micro-entrepreneur), SIRET, adresse, e-mail. Affichées en bas de la page de vente.
  mentions: "",
  // Empreintes SHA-256 des codes de déblocage acceptés (jamais les codes eux-mêmes).
  // Fabrique de nouveaux codes avec outils/codes.html, puis colle ici la ligne qu'il te donne.
  codes: [
    "1aa6f0ce838917d2e6f2d7ccea9670c6e7ccb7aa93e3a87dd004afee5c42499e"
  ]
};
