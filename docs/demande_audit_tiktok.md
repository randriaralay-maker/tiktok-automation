# Texte à utiliser pour la demande d'audit de l'app TikTok Developer

À soumettre dans TikTok for Developers > ton app > Content Posting API > demander l'audit
(passage de "unaudited" à "audited", nécessaire pour publier directement en public).

## Description de l'usage (à coller/adapter dans le formulaire)

> Cette application est utilisée en interne, par le propriétaire des comptes lui-même,
> pour automatiser la publication de son propre contenu original (recettes de cuisine
> et contenu de divertissement basé sur l'IA) sur ses propres comptes TikTok
> (@liona2514 et @animeenvrai). Aucune donnée d'un tiers n'est traitée. Le contenu est
> entièrement produit, revu et validé par le créateur avant chaque publication
> programmée. L'application ne permet pas à d'autres utilisateurs externes de
> s'authentifier ou de publier — elle est un outil de gestion personnelle mono-utilisateur.

## Points à cocher / préciser si demandés

- **Type d'usage** : outil personnel / gestion de son propre compte (pas une app grand public)
- **Scope demandé** : `video.publish`, `user.info.basic`
- **Flux utilisé** : Direct Post (publication directe), source PULL_FROM_URL
- **Fréquence** : environ 1 à 2 vidéos par jour et par compte
- **Modération du contenu** : chaque vidéo est écrite et validée par le créateur avant
  la mise en file d'attente ; aucun contenu n'est généré ni publié sans supervision humaine
- **Divulgation** : les vidéos IA (@animeenvrai) sont marquées `is_aigc: true`
  (étiquette "contenu généré par IA" TikTok) ; les vidéos avec lien affilié (@liona2514)
  sont marquées comme contenu de marque (`brand_content_toggle`)

## Étapes pratiques

1. Va sur https://developers.tiktok.com/ > ta ou tes apps.
2. Onglet **"Manage apps"** > sélectionne l'app liée à @liona2514.
3. Section **Products > Content Posting API** > vérifie que le produit est ajouté.
4. Clique sur **"Apply for audit"** (ou équivalent) et colle la description ci-dessus.
5. Répète pour une seconde app (ou le même app avec plusieurs comptes autorisés,
   selon ce que propose l'interface au moment où tu t'y connectes — l'interface
   TikTok Developer change régulièrement, donc vérifie les libellés exacts).
6. Le délai de review est variable (plusieurs jours à quelques semaines). En attendant,
   tu peux déjà tout configurer et tester en mode Sandbox / Upload to Inbox.

## En attendant la validation

Tant que l'audit n'est pas passé, mets `"privacy_level": "SELF_ONLY"` dans
`config/accounts.json` pour tester le pipeline sans publier publiquement, ou utilise
le flux "Upload to Inbox" (la vidéo arrive dans ta boîte de réception TikTok, tu
appuies juste sur Publier depuis l'app — déjà un gain de temps énorme).
