# Deadbell

A survival game for phones and browsers. The dead hunt by sound: throw a bell, move the crowd, and let the city's drums, cars, trams and live cables do the work. Runs of three stops and a boss, gear and a Power number, a depot to build up, guild halls, guild wars and leaderboards. Portrait and landscape.

TypeScript, Vite and three.js. The Android app is the same web build inside Capacitor. The online service is one Vercel function with a Neon Postgres database.

## Run it

Node 24 or newer (the Capacitor tools need it; the game and tests also run on 22).

| Command | What it does |
| --- | --- |
| `npm ci` | Installs everything |
| `npm run dev` | The game at http://localhost:5173 |
| `npm test` | All tests |
| `npm run typecheck` | Types only |
| `npm run build` | The web build, in `dist/` |
| `npm run sim`, `npm run zones` | Bots play runs, or a look at many generated zones |

The game is complete without a server: boards show targets set by the game, and guilds are practice ones.

## Online play

Build with `VITE_API=https://<service address>/api npm run build`. Players then see "Play online" in their profile. Setting up the service is in [server/README.md](server/README.md).

Raise `GAME_VERSION` in `src/core/boards.ts` whenever a change makes the same inputs play out differently (zones, enemies, weapons, scores). Deploy the service and the game from the same commit.

## Android

The workflow **Android** (`.github/workflows/android.yml`, started by hand in the Actions tab) runs the tests and makes a debug APK and a release bundle. To build on a computer with Android Studio:

```
npm run build
npx cap sync android
cd android && ./gradlew assembleDebug
```

The release bundle is signed when these repository secrets are set. Without them it comes out unsigned.

| Secret | Value |
| --- | --- |
| `ANDROID_KEYSTORE_B64` | The upload keystore, as base64 |
| `ANDROID_KEYSTORE_PASSWORD` | Its password |
| `ANDROID_KEY_ALIAS` | The key's name in it |
| `ANDROID_KEY_PASSWORD` | The key's password |

For an online build, set the repository variable `VITE_API` to the service address.

The app's id is `com.gr0wthhacker.deadbell`. It can't change after the first upload to Google Play. It is written in `capacitor.config.json`, `android/app/build.gradle`, `android/app/src/main/res/values/strings.xml` and the folder and first line of the two Java files. The version name comes from `package.json`, and the version code from the workflow's run number.

## Folders

| Folder | What it holds |
| --- | --- |
| `src/core` | The rules: simulation, zone maker, runs, gear, guilds, boards. No graphics, the same on the phone and the server |
| `src/play` | A zone being played: controls, readouts, sounds |
| `src/render` | three.js: city, crowd, effects, the depot behind the menus |
| `src/ui` | Menus, styles and pictures. The look is described in `src/ui/STYLE.md` |
| `src/audio` | Music and sounds |
| `src/net.ts` | Chooses between the phone and the online service, and handles a lost connection |
| `src/native.ts` | Loaded only in the Android app: back button, splash, screen kept on in a fight |
| `server` | The online service |
| `android`, `store` | The Android project, and the icon and banner for Google Play |
| `art` | Python scripts that make the models and sounds |
| `public` | Finished models, sounds and pictures |
| `tests`, `tools` | Tests, balance bots and picture makers. `tools/store_art.mjs` draws the icon, splash and banner |
