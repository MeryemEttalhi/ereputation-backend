# API Routes Refactor — Migration Guide

## Breaking Changes

### 1. URL structure — `/api/v1/` removed

All routes have been moved from `/api/v1/...` to `/api/...`, **except the Google OAuth
callback** (see "Legacy URL" section below).

API versioning will be reintroduced via `Accept-Version` header when the project goes
to production.

### 2. Frontend — update all API calls

Replace the base path `/api/v1` with `/api` everywhere in the frontend client,
**except for `GET /api/v1/google/callback`** which must not be called directly
(Google redirects to it automatically).

See the full mapping below.

---

## URL Legacy Gardée — Google OAuth Callback

**URL conservée :** `GET /api/v1/google/callback`

Cette URL est enregistrée comme **"Authorized redirect URI"** dans les credentials
OAuth2 de la Google Cloud Console. Modifier l'URL côté code sans mettre à jour la
Console en premier provoque une erreur `redirect_uri_mismatch` de Google et casse
l'intégralité du flow OAuth.

**Implémentation :** La route est servie par
`app/api/endpoints/google/OauthCallbackLegacyRoutes.py`, qui délègue immédiatement
à `OauthController.handle_callback` — aucune logique métier dupliquée.

**Plan de suppression future :**
1. Mettre à jour l'Authorized redirect URI dans Google Cloud Console →
   `http://<host>/api/google/oauth/callback`
2. Supprimer `OauthCallbackLegacyRoutes.py`
3. Déplacer `GET /callback` dans `OauthRoutes.py` sous le prefix `/google/oauth`
4. Supprimer la ligne `include_router(oauth_callback_legacy_router, ...)` dans `main.py`

---

## Mapping complet des endpoints

| Ancien chemin | Nouveau chemin |
|---|---|
| `POST /api/v1/register/register` | `POST /api/auth/register` |
| `POST /api/v1/register/verify-email` | `POST /api/auth/verify-email` |
| `POST /api/v1/register/send-email-otp` | `POST /api/auth/resend-verification-otp` |
| `POST /api/v1/auth/login` | `POST /api/auth/login` |
| `POST /api/v1/password/forgot` | `POST /api/auth/forgot-password` |
| `POST /api/v1/password/reset` | `POST /api/auth/reset-password` |
| `POST /api/v1/stores/seed/{company_id}` | `POST /api/dev/seed/stores/{company_id}` ¹ |
| `GET  /api/v1/stores/{company_id}` | `GET  /api/companies/{company_id}/stores` |
| `GET  /api/v1/stores/{store_id}/detail` | `GET  /api/stores/{store_id}` |
| `POST /api/v1/reviews/seed/{store_id}` | `POST /api/dev/seed/reviews/{store_id}` ¹ |
| `GET  /api/v1/reviews/{store_id}` | `GET  /api/stores/{store_id}/reviews` |
| `GET  /api/v1/reviews/{review_id}/detail` | `GET  /api/reviews/{review_id}` |
| `GET  /api/v1/google/auth` | `GET  /api/google/oauth/consent-url` |
| `GET  /api/v1/google/callback` | `GET  /api/v1/google/callback` (**INCHANGÉ — legacy**) |
| `POST /api/v1/google/sync` | `POST /api/google/business-profile/sync` |

> ¹ Routes seed disponibles uniquement quand `APP_ENV != prod` (`settings.DEBUG = True`).

---

## Dette technique documentée

### 1. URL legacy callback Google OAuth
**Fichier :** `app/api/endpoints/google/OauthCallbackLegacyRoutes.py`

L'URL `/api/v1/google/callback` est maintenue pour compatibilité avec la config
Google Cloud Console. Voir la section "URL Legacy Gardée" pour le plan de suppression.

### 2. Ownership check inline dans les routes
**Fichiers :** `CompanyStoreRoutes.py`, `SeedRoutes.py`

Le contrôle d'appartenance (`current_user.company_id != company_id`) est effectué
dans le handler de route plutôt que dans le controller. Couplage de la logique
d'autorisation à la couche HTTP.

**Action requise :** Déplacer ce contrôle dans `StoreController` lors d'une passe
dédiée de refactoring des controllers.

### 3. `except Exception` trop large dans `OauthController.consent_url`
**Fichier :** `app/controllers/google/OauthController.py`

La méthode `consent_url` attrape `Exception` au lieu d'exceptions spécifiques
(`RedisConnectionError`, etc.). Un `# TODO` est déjà présent dans le code.

**Action requise :** Identifier les exceptions levées par `build_consent_url`
et les attraper explicitement.

---

## Google Tokens — Multi-account Refactor

### Breaking changes

#### 1. `POST /api/google/business-profile/sync` → `POST /api/google/business-profile/sync/{token_id}`

Le sync exige désormais un `token_id` dans l'URL. Une company peut avoir plusieurs
comptes Google connectés ; le frontend doit laisser l'utilisateur choisir quel compte
synchroniser.

**Workflow frontend :**
1. `GET /api/google/connections` → liste des connexions disponibles
2. L'utilisateur choisit un compte (par `google_account_email`)
3. `POST /api/google/business-profile/sync/{token_id}`

#### 2. `OauthCallbackResponse` — format changé

```
AVANT : { message: str, google_account: str }
APRÈS : { message: str, connected_accounts: [...], total_accounts: int }
```

`connected_accounts` est une liste de `ConnectedAccount` :
```
{ token_id, google_account_name, google_account_email, was_reactivated }
```

#### 3. Scope OAuth enrichi

Le scope passe de `business.manage` à `business.manage openid email profile`.

Les utilisateurs existants verront un nouvel écran de consentement à leur prochaine
reconnexion ("Voir votre adresse email Google"). C'est attendu et non bloquant.

#### 4. Collections à wiper si données legacy (dev uniquement)

Les collections `stores` et `google_tokens` contiennent des documents dans l'ancien
format (champs manquants). Exécuter avant tout test :

```js
db.google_tokens.deleteMany({})
db.stores.deleteMany({})
db.reviews.deleteMany({})
```

### New endpoints

| Méthode | URL | Description |
|---|---|---|
| `GET` | `/api/google/connections` | Lister toutes les connexions Google de la company |
| `DELETE` | `/api/google/connections/{token_id}` | Soft-disconnect (status → DISCONNECTED) |

### Frontend impact

- Le sync prend désormais un `token_id`. Le frontend doit d'abord appeler
  `GET /connections` pour obtenir la liste, puis proposer à l'utilisateur de choisir
  quel compte synchroniser.
- L'UI doit gérer les statuses (`ACTIVE` / `EXPIRED` / `REVOKED` / `ERROR` /
  `DISCONNECTED`) et afficher les actions appropriées (reconnecter, déconnecter).
- Un token `DISCONNECTED` peut être réactivé automatiquement : re-déclencher le flow
  OAuth pour le même compte Google remet le status à `ACTIVE` (`was_reactivated=true`).

### Database changes

**Collection `google_tokens`** — nouveau schéma (12 champs ajoutés) :

| Champ | Type | Note |
|---|---|---|
| `connection_type` | str (enum) | `BUSINESS_PROFILE` — extensible (SEARCH_CONSOLE…) |
| `status` | str (enum) | `ACTIVE` / `EXPIRED` / `REVOKED` / `ERROR` / `DISCONNECTED` |
| `google_account_email` | str? | Email du compte Google (pour affichage UI) |
| `scopes` | list[str] | Scopes accordés par Google |
| `last_used_at` | datetime? | Dernière utilisation de ce token |
| `last_error` | str? | Message d'erreur si `status=ERROR` |
| `created_at` | datetime | Date de création |
| `updated_at` | datetime | Date de dernière modification |

**Index modifiés sur `google_tokens` :**
- Supprimé : `company_id` UNIQUE
- Ajouté : `(company_id, connection_type, google_account_name)` UNIQUE + `sparse=True`
- Ajouté : `(company_id, connection_type, status)` non-unique

**Collection `stores`** — nouveau champ :

| Champ | Type | Note |
|---|---|---|
| `google_token_id` | ObjectId (requis) | Token OAuth ayant importé ce store — traçabilité multi-compte |

**Index modifiés sur `stores` :**
- Supprimé : `google_location_id` simple
- Ajouté : `(google_token_id, google_location_id)` UNIQUE

### 4. `datetime.utcnow()` déprécié (Python 3.12+)
**Fichiers :** `models/EmailVerification.py`, `models/Company.py`, `models/User.py`,
`models/Review.py`, `models/Store.py`, `models/GoogleToken.py`,
`repositories/UserRepository.py`, `repositories/GoogleTokenRepository.py`,
`repositories/ReviewRepository.py`, `core/Security.py`,
`services/mock/MockReviewService.py`

`datetime.utcnow()` est déprécié depuis Python 3.12. Le nouveau code utilise
`datetime.now(timezone.utc)` (déjà appliqué dans `TokenService.py` et
`OauthController.py`).

**Action requise :** Remplacer tous les `datetime.utcnow()` restants lors d'une
passe de nettoyage dédiée.
