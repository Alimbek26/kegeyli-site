# Student photo inbox

Put compressed student photos here; `.github/workflows/student-photos.yml` copies them to Cloudflare R2
(`kegeyli-public/students/`), saves the addresses in `_src/student_photos.json` and deletes them from this folder.

Two WebP files per student, named after the last part of the student's page address
(`classes/7-c/muxanov-alisher/` → `muxanov-alisher`):

- `muxanov-alisher.webp`: 320×320 square cropped to the face (round avatar on the class page, portal)
- `muxanov-alisher-p.webp`: 720×960 head-and-shoulders portrait (profile page, opens larger)

Keep each pair small (about 45 KB together). Files whose name matches no current student are skipped and stay here.
