# TikTok Money Maker — Automatisation de publication

Publie automatiquement tes vidéos finies sur @liona2514 et @animeenvrai via l'API
officielle TikTok (Content Posting API), sans que tu aies besoin d'ouvrir
l'app tous les jours.

## Comment ça marche

1. Tu déposes une vidéo finie (`.mp4`) + un fichier de légende (`.txt`, même nom)
   dans `content-queue/<compte>/pending/`.
2. Chaque jour, un robot GitHub (gratuit) prend la plus ancienne vidéo en attente
   de chaque compte et la publie sur TikTok.
3. La vidéo publiée est déplacée automatiquement dans `content-queue/<compte>/posted/`.

## Checklist de mise en route (dans l'ordre)

### Étape 1 — Créer le dépôt GitHub
- [ ] Crée un dépôt GitHub **public** (nécessaire : TikTok doit pouvoir télécharger
      la vidéo via une URL publique). Nomme-le par exemple `tiktok-automation`.
- [ ] Mets tout ce dossier dedans (`git init`, `git add .`, `git commit`, `git push`).

### Étape 2 — Demander l'audit TikTok (le plus long, lance-le tout de suite)
- [ ] Suis `docs/demande_audit_tiktok.md`.
- [ ] En attendant la validation, tu peux tester en `privacy_level: SELF_ONLY`
      (vidéo postée mais visible seulement par toi).

### Étape 3 — Récupérer les identifiants d'app TikTok
- [ ] Sur https://developers.tiktok.com/, note ton `Client key` et `Client secret`
      de l'app liée au Content Posting API.

### Étape 4 — Obtenir le refresh_token de chaque compte (une fois chacun)
- [ ] En local : `pip install --break-system-packages requests` (si besoin)
- [ ] Lance `python scripts/get_refresh_token.py`
- [ ] Suis les instructions à l'écran (connecte-toi sur @liona2514, autorise,
      colle le code reçu).
- [ ] Recommence pour @animeenvrai (déconnecte-toi de TikTok dans le navigateur
      entre les deux, ou utilise une fenêtre privée).
- [ ] Note les deux `refresh_token` obtenus.

### Étape 5 — Configurer les secrets GitHub
Dans le dépôt GitHub : **Settings > Secrets and variables > Actions > New repository secret**
- [ ] `TIKTOK_CLIENT_KEY`
- [ ] `TIKTOK_CLIENT_SECRET`
- [ ] `TIKTOK_REFRESH_TOKEN__LIONA2514`
- [ ] `TIKTOK_REFRESH_TOKEN__ANIMEENVRAI`

### Étape 6 — Ajouter tes premières vidéos
- [ ] Dépose `ma-recette.mp4` + `ma-recette.txt` (légende + hashtags + lien affilié)
      dans `content-queue/liona2514/pending/`.
- [ ] Idem pour `content-queue/animeenvrai/pending/`.
- [ ] `git add`, `git commit`, `git push`.

### Étape 7 — Tester
- [ ] Onglet **Actions** du dépôt GitHub > sélectionne "Publier sur TikTok" >
      **Run workflow** (déclenchement manuel, sans attendre l'heure programmée).
- [ ] Vérifie les logs : statut `PUBLISH_COMPLETE` = c'est publié.

### Étape 8 — Laisser tourner
- [ ] Une fois l'audit validé et `privacy_level` remis à `PUBLIC_TO_EVERYONE`,
      alimente `pending/` régulièrement (ex: le dimanche, dépose 5-7 vidéos
      pour toute la semaine, comme ton rythme de tournage actuel).
- [ ] Le robot publie automatiquement une vidéo par compte et par jour à 19h30 Paris.

## Limites à connaître

- 25 vidéos max par jour et par compte (largement suffisant ici).
- La vidéo doit être 100% finie avant l'envoi (son, voix off, musique inclus) —
  aucun effet ou son ajouté automatiquement côté TikTok.
- Le dépôt GitHub doit rester public pour que `PULL_FROM_URL` fonctionne.

## Fichiers

- `scripts/post_to_tiktok.py` — le script qui publie (lancé par le robot)
- `scripts/get_refresh_token.py` — à lancer une fois par compte, en local
- `config/accounts.json` — réglages par compte (confidentialité, IA, contenu de marque)
- `.github/workflows/post-tiktok.yml` — le robot programmé
- `docs/demande_audit_tiktok.md` — le texte pour la demande d'audit TikTok
