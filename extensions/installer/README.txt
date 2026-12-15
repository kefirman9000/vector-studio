VECTOR STUDIO FOR DREAMSTIME - FIREFOX INSTALL

Unofficial helper for Dreamstime contributors. Not affiliated with Dreamstime.
Works together with Vector Studio (https://github.com/kefirman9000/vector-studio), version 1.80.0 or newer.

1. Unzip this folder anywhere.
2. Double-click Install.bat.
3. Choose an option:
   [1] Regular Firefox, permanent (recommended).
       Regular Firefox only installs add-ons that Mozilla has signed. The installer signs it for you, privately and for free:
       it opens addons.mozilla.org so you can make free API keys, then signs and installs.
       It also saves vector-studio-dreamstime-SIGNED.xpi next to Install.bat. Running Install.bat again later just reinstalls that file.
       Needs Node.js. The installer offers to install it for you.
       (Already made keys for ESP Helper, Pond5 Edit Helper or Coupon Auto-Clipper? The same keys work here; it asks to reuse them.)
   [2] Firefox Developer Edition / Nightly / ESR, permanent, no signing (only shown if you have one).
   [3] Quick test in any Firefox. Removed when Firefox restarts.
4. Click "Add" when Firefox asks.

If Windows SmartScreen warns about Install.bat, click "More info" > "Run anyway".

FIRST-TIME SIGNING: Mozilla asks you to accept its Add-on Distribution Agreement once.
If signing stops with "Please read and accept our Firefox Add-on Distribution Agreement",
the installer opens https://addons.mozilla.org/en-US/developers/addon/api/key/ - tick the boxes to accept, then run Install.bat again.
The scripts are plain text. Open them in Notepad to see exactly what they do.

SET UP (once)
  1. Open Vector Studio. At the bottom of its Upload tab is "Dreamstime browser extension - pairing code" and a Copy button.
  2. Click the extension's icon in the Firefox toolbar, paste the code, click Save.
     If the popup shows "Allow access", click it and choose Allow.
  3. In Vector Studio, Upload > Logins: add your Dreamstime FTP login (the same one the Upload tab uses).

USE
  Open https://www.dreamstime.com/upload. The Vector Studio panel shows at the bottom right with your week:
  how many uploads are left, how many files are ready and how many are unfinished.

  "Fill my week": Vector Studio uploads exactly what's left of your week (minus files already waiting on Dreamstime):
     1. every JPG to your FTP folder
     2. waits until Dreamstime has taken the JPGs in (they move to Unfinished)
     3. every vector EPS into "additional", so each finds its JPG
     4. the CSV with titles, descriptions, keywords and categories
     5. then the extension presses Dreamstime's own "Submit completed" and Confirm until the week is used up.
     The panel and the popup show these steps with a progress bar.
  "Submit ready now": only submits files that are already filled in.
  "Stop": stops both the upload and the submitting.
  "Choose what to upload" (panel or popup): categories, batches, newest / oldest / mixed order, single icons,
     seasonal designs, at most N per run, and slots to keep free each week (for photos). "Preview" shows
     thumbnails of exactly what the next Fill my week sends.
  "Fill each new week by itself" (popup): once per Dreamstime week (it resets on Sunday) it opens the upload page
     and fills the week, while Firefox and Vector Studio are open.
  If Dreamstime asks for a human check, the extension waits for you to solve it, then carries on.

  The extension talks to Vector Studio on this computer only (127.0.0.1), with the pairing code.
  Web pages can't use that link. Nothing is sent anywhere else.

Updating: change "version" in extension\manifest.json and run Install.bat. An older -SIGNED.xpi is moved aside automatically
(Mozilla won't sign the same version number twice). New installers come with each Vector Studio release.

Uninstall: Firefox > Add-ons and themes > Vector Studio for Dreamstime > Remove.
