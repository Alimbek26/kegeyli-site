> **7 Dec 2026: certificates moved into the portal.** The desk is now `kegeyliqm.uz/portal/cert-desk.html` (portal sign-in),
> the register is the Supabase table `issued_certs` (`portal/sql/29-cert-desk.sql`), and the verify page asks Supabase.
> The Google Sheet below is no longer used for certificates. The Apps Script is still needed for **absences** (Absence.gs, AbsBot.gs).
> The old address `cert-desk/` redirects to the portal page.

# Certificates: how to connect the register (one time, about 10 minutes)

The website has two parts:

- **Certificate desk**: `kegeyliqm.uz/cert-desk/`. This is a private tool that isn't in the menu and that search engines don't show. You use it to make, print, confirm, cancel and revoke certificates.
- **Verify page**: `kegeyliqm.uz/verify/`, in 4 languages. Anyone can check a certificate here by scanning its QR code or typing its number and check code.

Both read and write the Google Sheet **"Kegeyli QM – Certificate Register"** through a small script. Until the script is connected, the desk works in **demo mode** (saved only in your browser) and the verify page says "coming soon".

## 1. Put the script into the sheet
1. Open the sheet **Kegeyli QM – Certificate Register**.
2. Go to **Extensions → Apps Script**.
3. Delete everything in `Code.gs`, then paste the whole content of `_src/certs/Code.gs` from this repository. Press **Save** 💾.

## 2. Run setup once
1. At the top, choose the function **setup** and press **Run**.
2. Google asks for permission. Choose your account, then **Advanced → Go to … (unsafe) → Allow**. The warning appears because you wrote this script yourself.
3. Open **Execution log**. It shows your **ADMIN KEY**, for example `K7M2QX-…`. Copy it and keep it secret.

Setup does the following:
- adds new columns: Check code, Language, Template, Created at, Stamped on, Confirmed by, Stamp photo, Status note
- adds **Draft** and **Cancelled** to the Status list (Draft rows turn yellow, Cancelled rows turn grey)
- adds the check code to the Verification link column
- leaves your existing rows and the Stats tab unchanged

## 3. Publish the script as a web app
1. Go to **Deploy → New deployment**, click ⚙ and choose **Web app**.
2. Set **Execute as: Me** and **Who has access: Anyone**.
3. Press **Deploy** and copy the **Web app URL** (`https://script.google.com/macros/s/…/exec`).

"Anyone" only means the verify page can ask for one certificate at a time. Every change needs the ADMIN KEY.

## 4. Connect the website
1. In `_src/certdesk.py`, paste the URL between the quotes: `API_URL = "https://script.google.com/macros/s/…/exec"`.
2. Commit. The site rebuilds in about 3 minutes.
3. Reload the sheet. A new menu, **Certificate desk**, appears. Choose **Add or change a desk user** and set a username and a password (at least 8 characters).
4. Open `kegeyliqm.uz/cert-desk/` and sign in. Tick "Stay signed in" only on your own device. The ADMIN KEY still works as a backup (under "Use the admin key instead").

## Daily use
1. **Create**: fill in the form, or paste a list of students, then press **Save as draft & print**.
2. **Print**: use A4 landscape, scale 100%, Margins: None.
3. **Sign and stamp**: the director signs, and the stamp goes on the light M.O. circle.
4. **Confirm**: open **Register**, find the draft or scan its QR code, then press **Confirm stamped**. You can add a photo of the stamped paper.

## If something goes wrong
- **Mistake before stamping**: use **Edit** and print again, or **Cancel** the draft. The number is never reused.
- **Mistake after stamping**: **Revoke** the certificate. The verify page then shows it as not valid. Make a new certificate.
- **Forgot the password, or lost a phone**: in the sheet, use **Certificate desk → Add or change a desk user** to set a new password, or **Sign out all devices**.
- **Lost or leaked key**: in Apps Script, run **newAdminKey**. The old key stops working immediately.
- **More users**: add one desk user per person (for example the director). Each confirmed certificate records who confirmed it.
- **After changing Code.gs**: go to **Deploy → Manage deployments → ✏ → Version: New version → Deploy**. The URL stays the same.
- **Hiding a certificate**: untick **Public on website** in the sheet. The verify page then says it is in the register but its details are private.
