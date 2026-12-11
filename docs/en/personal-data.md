[Español](../es/datos-personales.md) | **English**

# Personal data

What Onceo stores about each person, where, and how to view or delete it as an administrator. What players are told is in the [privacy policy](../../frontend/src/legal/privacy.tsx), shown at `/legal/privacidad`.

## What is stored

Everything lives in the `users_onceo` database of the project's MongoDB. It is not sent to any other service.

| Collection | Data | Created when |
|---|---|---|
| `users` | Name, age, email, Google sign-in provider and identifier, accepted versions of the terms with their date | The `/auth/registro` form is sent. Signing in with Google saves nothing by itself |
| `photos` | The photo the person uploaded, as WebP of 512 px at most, without metadata | Only if they upload one from their profile |

Teams are in `my_onceo.teams` and `my_onceo.my-players`, with the account `_id` in `user_id`. They hold no personal data.

Google's photo, passwords and payment data are not stored. On startup, `user_api` removes `image` and `password` from accounts created by earlier versions.

## Who sees it

Each person sees only their own, at `/profile`. No screen or endpoint shows other users' data. Service logs and the browser console include no names, emails, ages, photos, tokens or session data; the tests `microservices/tests/test_no_personal_logs.py` and `frontend/tests/no-logs.test.ts` check it.

## What each person can do

From `/profile` they can view their data, change name and age, upload or remove the photo, and delete the account. Deleting the account removes their teams, squads, photo and account at once. If a step fails, the account is kept and they can repeat it.

## As an administrator

Run the commands from the project folder, with the installation running.

**View the account of an email**:

```powershell
docker compose exec mongo mongosh users_onceo --quiet --eval 'printjson(db.users.findOne({email: ''person@example.com''}))'
```

**Delete an account at its owner's request**, with its teams and photo. Change the email:

```powershell
docker compose exec mongo mongosh --quiet --eval '
const email = ''person@example.com'';
const user = db.getSiblingDB(''users_onceo'').users.findOne({email});
if (!user) { print(''No account with that email''); quit(); }
const teams = db.getSiblingDB(''my_onceo'').teams.find({user_id: user._id}).toArray().map(t => t._id.toString());
print(''squads'', db.getSiblingDB(''my_onceo'')[''my-players''].deleteMany({my_team_id: {$in: teams}}).deletedCount);
print(''teams'', db.getSiblingDB(''my_onceo'').teams.deleteMany({user_id: user._id}).deletedCount);
print(''photo'', db.getSiblingDB(''users_onceo'').photos.deleteOne({_id: user._id}).deletedCount);
print(''account'', db.getSiblingDB(''users_onceo'').users.deleteOne({_id: user._id}).deletedCount);'
```

**Accounts that can no longer sign in**: those created with email and password in earlier versions have no Google sign-in. To list them:

```powershell
docker compose exec mongo mongosh users_onceo --quiet --eval 'db.users.find({provider: {$exists: false}}, {email: 1, name: 1}).forEach(printjson)'
```

Delete them with the previous command, one email at a time, after telling them if appropriate.

**Accounts that have not accepted the terms yet**: they are kept with their teams, but cannot use them until they accept. To count them:

```powershell
docker compose exec mongo mongosh users_onceo --quiet --eval 'print(db.users.countDocuments({''acceptances.0'': {$exists: false}}))'
```

## Backups and logs

- There are no automatic backups today. If they are added, the privacy policy promises to keep them **30 days at most**, and after restoring one the accounts deleted after that backup must be deleted again.
- Copies from before this version still hold Google photos and data of deleted accounts. Delete them before publishing: see [Publishing Onceo](publishing.md).
- Service logs live inside each container and are lost when it is recreated. How to delete the earlier ones is in [Publishing Onceo](publishing.md#3-delete-earlier-logs).
