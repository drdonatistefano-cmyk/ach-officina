// 30/11/2026 – App Android (Google Play) di achevents.com: una «Trusted Web Activity» che apre il sito a tutto schermo.
// Il sito resta l'unica fonte: ogni aggiornamento del sito arriva da solo nell'app, senza ripubblicarla.
// Uso (dall'officina, app-play.yml): node costruisci.mjs <cartella> <versionCode>
import { TwaManifest, TwaGenerator, ConsoleLog } from '@bubblewrap/core';

const [cartella, codice] = process.argv.slice(2);
const url = 'https://achevents.com/app.webmanifest';
const json = await (await fetch(url)).json();
const m = TwaManifest.fromWebManifestJson(new URL(url), json);

m.packageId = 'com.achevents.app';          // nome fisso su Google Play: non si cambia più dopo la prima pubblicazione
m.name = "Ach's Events Guide";
m.launcherName = 'Ach Events';
m.appVersionCode = Number(codice || 1);
m.appVersionName = '1.0.' + (codice || 1);
m.appVersion = m.appVersionName;
m.signingKey = { path: '../chiave.keystore', alias: 'ach' };
m.minSdkVersion = 24;                     // richiesto da androidbrowserhelper 2.8 (Android 7 e successivi)
m.enableNotifications = false;
m.fallbackType = 'customtabs';
m.navigationColor = m.themeColor;
m.navigationColorDark = m.themeColor;

await new TwaGenerator().createTwaProject(cartella, m, new ConsoleLog('app'));
console.log('progetto pronto:', m.packageId, m.appVersionName);
