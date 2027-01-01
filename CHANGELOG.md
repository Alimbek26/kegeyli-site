# Changelog

Newest first. Each entry: what changed, and how to check it yourself.

## 2027-01-02 (3): voice recorder: no wrong "too quiet", louder recordings (no SQL)
- The recorder takes the raw microphone, and a MacBook gives that very quietly. The warning now looks at how far the voice stands above the noise of the room, and every recording is saved at the same good loudness.
- **How to check**: read one sentence in a normal voice: no warning, and it plays back loud.

## 2027-01-02 (2): the voice recorder is in the administrators' menu too (no SQL)
- The link was only in the teachers' menu.
- **How to check**: open the portal as an administrator who is in `vo_readers`; the menu has "Record your voice" in the group "Staff work".

## 2027-01-02 (1): voice recorder (sql/216, function "files")
- New page "Record your voice" (voice.html), seen only by people in `vo_readers`: one sentence, one big button, stops by itself, checks the sound, saves a private WAV with its sentence. A short permission form first (name, age, voice, district, use, name in the list). Helpers check each other's recordings; points; list of helpers.
- Run `portal/sql/216-voice.sql` first, then deploy the function "files", then publish the pages.
- **How to check**: open the page, sign the form, be silent for 5 seconds, read one sentence and press Save; it appears under "My recordings". `python3 portal/tests/ui/check_voice.py`.

## 2026-12-27 (36): clearer accreditation lines on the Cognia page (no SQL)
- The notice at the top of cognia/ and the first answer in its questions said the school is not accredited. Both now say that the school, as a state school, counts as accredited under the laws of Uzbekistan and is preparing for the international Cognia accreditation (the owner approved this text). Text: `honest` and `FAQ` in `_src/cognia.py`.
- The same in all four languages (the owner's decision, 27 Dec 2026).
- **How to check**: open kegeyliqm.uz/cognia/, read the notice near the top and open the first question at the bottom.

## 2026-12-27 (35): YouTube in the footer, both as round icons (no SQL)
- At the bottom of every page Telegram and YouTube are now two round icons without words (the owner's choice; the name shows when the mouse rests on it). YouTube leads to the school's channel (address `URL` in `_src/ytpost.py`, opens in a new tab). The channel is also named in the school's data for search engines (`sameAs`).
- **How to check**: open any page of kegeyliqm.uz, go to the bottom and press the round YouTube icon.

## 2026-12-27 (34): "Shejire", third part of the translation (no SQL)
- The last four chapters of the third episode (parts 4 to 7: the Uzbeks and Karakalpaks in Khorezm, the wars for Khiva, Eltuzar and Muhammad Rahim Khan, the make-up of the Qońırat) are now in English, Uzbek and Russian: 11 of the 16 chapters in `_src/data/adebiyat/berdaq-shejire.tr.json`. The other 5 are still in Karakalpak only.
- Slips in the printed book are translated as printed, for example "1630 – 1539" in part 4 and "Muhammad Rahim Khan II" (I is meant) near the end of part 6.
- **How to check**: open kegeyliqm.uz/en/adebiyat/berdaq-shejire/ ("11 of 16"). `python3 portal/tests/ui/check_adebiyat.py` (needs a build).

## 2026-12-27 (33): "Shejire", second part of the translation (no SQL)
- The second episode (Chinggis Khan) and the first three chapters of the third episode (the Qońırat) are now in English, Uzbek and Russian: 7 of the 16 chapters in `_src/data/adebiyat/berdaq-shejire.tr.json`. The other 9 are still in Karakalpak only.
- The author compares three versions of the Chinggis legend, so the names are spelled differently in each one on purpose: do not make them the same.
- **How to check**: open kegeyliqm.uz/en/adebiyat/berdaq-shejire/ ("7 of 16"). `python3 portal/tests/ui/check_adebiyat.py` (needs a build).

## 2026-12-27 (32): the first three chapters of "Shejire" in English, Uzbek and Russian (no SQL)
- The introduction and both parts of the first episode of Saǵınbay Ibragimov's essay are translated, block for block: `_src/data/adebiyat/berdaq-shejire.tr.json`. The other 13 chapters are still in Karakalpak only; the book's page says how many are ready.
- Slips in the printed book (for example "the 1490s" beside the name of Edige) are translated as printed, not corrected.
- **How to check**: open kegeyliqm.uz/en/adebiyat/berdaq-shejire/ and the first three chapters. `python3 portal/tests/ui/check_adebiyat.py` (needs a build).

## 2026-12-27 (31): the Berdaq legends in English, Uzbek and Russian (no SQL)
- All 18 chapters of "Berdaq shayır haqqında legendalar, ápsanalar hám haqıyqatlıqlar" are translated, block for block, and each has its own page for search engines in four languages. Text: `_src/data/adebiyat/berdaq-apsanalar.tr.json`.
- Under two chapters a line explains a rare word ("gewirek", "agari"). In the translated languages the Latin/Cyrillic switch is not shown, and the cartoon's link says "Read this story".
- **How to check**: open kegeyliqm.uz/en/adebiyat/berdaq-apsanalar/: every title is in English. `python3 portal/tests/ui/check_adebiyat.py` (needs a build).

## 2026-12-27 (30): news post about the school's YouTube channel (no SQL)
- A post in four languages tells that the school has its own channel, youtube.com/@kegeyliqm_uz, with a button to open it and subscribe. The text is in `_src/ytpost.py`.
- **How to check**: open kegeyliqm.uz/news/, then the post "Mektebimizdiń YouTube kanalı ashıldı!", and press the button.

## 2026-12-27 (29): the staff video on the Our teachers page (no SQL)
- teachers/ has the video "Meet Our Staff" (just over a minute, English) under the row of numbers. The text beside it says "December 2026", because names and faces in a video cannot change: when somebody leaves or joins, replace the video.
- **How to check**: open kegeyliqm.uz/teachers/ and press the play button. `python3 portal/tests/ui/check_heroplay_site.py` (needs a build).

## 2026-12-27 (28): book titles of the literature section in the visitor's language (no SQL)
- In English, Uzbek and Russian the literature page, the books' own pages and the block on the home page show the titles translated, with the Karakalpak title in small letters under them. Each book also says which language its text is in.
- A new book needs `tt` (its title in three languages) in `BOOKS`, `_src/adebiyat.py`; `ts` = a short one for the path at the top.
- **How to check**: open kegeyliqm.uz/en/adebiyat/. `python3 portal/tests/ui/check_adebiyat.py` (needs a build).

## 2026-12-27 (27): the school's story as a video on the Our story page (no SQL)
- history/ has the video "A School, Built Year by Year" (just over a minute, English) under the box with the main numbers. The text beside it says 2022 to 2026, because later years are not in the video.
- **How to check**: open kegeyliqm.uz/history/ and press the play button. `python3 portal/tests/ui/check_heroplay_site.py` (needs a build).

## 2026-12-27 (26): the graduates' video on the Graduate outcomes page (no SQL)
- graduates/ opens with the video "Where Our Graduates Go" (1 minute, English). The text beside it says "Classes of 2023 to 2026", because the numbers inside the video cannot change: when the class of 2027 is added, replace the video.
- **How to check**: open kegeyliqm.uz/graduates/ and press the play button. `python3 portal/tests/ui/check_heroplay_site.py` (needs a build).

## 2026-12-27 (25): the video for parents on the Admission page (no SQL)
- admission/ opens with the school's Karakalpak video "Mektebimizge qalay kiriwge boladı?" (1:50) instead of the promo, with a line about what it explains. The promo stays on the home and About pages.
- **How to check**: open kegeyliqm.uz/admission/ and press the play button. `python3 portal/tests/ui/check_heroplay_site.py` (needs a build).

## 2026-12-27 (24): two more videos: student projects and the CERN guide (no SQL)
- projects/ has the video "What Our Students Make" (1 minute, English) under the first box, with a link to the magazine. The news post about CERN Beamline for Schools 2027 has the school's own video above the countdown.
- Both use `HPV.picture()` in `_src/heroplay.py`: a frame of the video as picture, YouTube only after a press.
- **How to check**: open kegeyliqm.uz/projects/ and the CERN post in News, press the play buttons. `python3 portal/tests/ui/check_heroplay_site.py` (needs a build).

## 2026-12-27 (23): all 32 folk tales in English, Uzbek and Russian (no SQL)
- The last eight: the golden bowl; the boy on the black horse; the rich man's son and the poor man's son; Aldar Kóse, Muxtar Kóse and Duxtar Kóse; the baker's son; Jartıbas; Bala Batır; the three hero brothers.
- The contents page of the book is now also offered to search engines in four languages. The tale on the home page shows its title in the language of the page.
- Karakalpak text: four leftover page numbers and scan signs removed (108, 106, 102, "W UFF", "B").
- **How to check**: open kegeyliqm.uz/en/adebiyat/xaliq-ertekleri/: every title is in English. `python3 portal/tests/ui/check_adebiyat.py` (needs a build).

## 2026-12-27 (22): cartoon "Berdaq and the Governor" in the literature section (no SQL)
- The Berdaq stories book has the school's English cartoon (YouTube, 1:56): on the book's page with a link to the story, and above the text of the story itself. The picture is a frame of the cartoon; YouTube is loaded only after a press.
- Another video of a story = a row in `VIDEOS` in `_src/adebiyat.py` + its picture.
- **How to check**: open kegeyliqm.uz/adebiyat/berdaq-apsanalar/ and press the play button, then the link under the picture. `python3 portal/tests/ui/check_heroplay_site.py`, `check_adebiyat.py` (need a build).

## 2026-12-27 (21): nine more folk tales in English, Uzbek and Russian (no SQL)
- 24 of the 32 tales are now translated. New: the gazelle with the golden horns; Arıq the Hunter; Mójenetas; two brothers in search of a trade; Ádil Qutlıq; the Fighting Four; the ox, the goat and the rooster at the cave; fun at the threshing floor; a father's advice.
- **How to check**: open kegeyliqm.uz/en/adebiyat/xaliq-ertekleri/, it says 24 of 32. `python3 portal/tests/ui/check_adebiyat.py` (needs a build).

## 2026-12-27 (20): ten more folk tales in English, Uzbek and Russian (no SQL)
- 15 of the 32 tales are now translated. New: the ox, the goat and the rooster; the lion and the fox; the sheep and the cat; the sly jackal; the crafty donkey; the giant and the boy; the clever boy and the two kings; my tale began in early days; why elephants are afraid of mice; the pious farmer.
- A page number of the printed book (115) was removed from the end of "Taqıwa diyqan".
- **How to check**: open kegeyliqm.uz/en/adebiyat/xaliq-ertekleri/, it says 15 of 32. `python3 portal/tests/ui/check_adebiyat.py` (needs a build).

## 2026-12-27 (19): the promo video in high quality (no SQL)
- The play button on the home, About and Admission pages opens the new 4K upload (`VIDEO` in `_src/heroplay.py`). The owner deleted the old low-quality one from YouTube.
- **How to check**: open kegeyliqm.uz, about/ and admission/, press the play button on the photo. `python3 portal/tests/ui/check_heroplay_site.py` (needs a build).

## 2026-12-27 (18): no "translated with AI" line under the tales (no SQL)
- The line under each translated tale was removed, as the owner asked. The link to the Karakalpak original stays.
- **How to check**: open kegeyliqm.uz/en/adebiyat/xaliq-ertekleri/tulki-menen-bodene/ and look under the text.

## 2026-12-27 (17): folk tales in English, Uzbek and Russian, the first five (no SQL)
- A translated tale now has a real page in each language of the website, and search engines are told about all four. Before, every language showed the Karakalpak text and only the Karakalpak page was offered to Google.
- The first five: the fox and the quail, the sparrow and the fox, the strongest in the world, the girl with the golden hair, the clever boy. Each page says that it was translated with AI and has a link to the original. The other 27 tales stay as they were; a new translation only needs to be added to `_src/data/adebiyat/xaliq-ertekleri.tr.json`.
- Three misprints corrected in the Karakalpak text (shetindegi, etegine, a colon).
- **How to check**: open kegeyliqm.uz/en/adebiyat/xaliq-ertekleri/ and a tale with an English title, change the language with the flags, press "Read the Karakalpak original". `python3 portal/tests/ui/check_adebiyat.py` (needs a build).

## 2026-12-27 (16): the video in the School Profile PDF (no SQL)
- "Contact for universities" on page 1 has the line "Video: Meet our school (1:25) · kegeyliqm.uz/school-profile", a link that opens the page with the video. Every PDF made in the portal ("Mektep profili") has it now.
- The PDF on the website is the same saved version with the same code 57H4-6QEM-YNYF; only this line is new.
- **How to check**: kegeyliqm.uz/school-profile/, "Download PDF", press the last line of page 1. `node portal/tests/unit/school_profile_test.js`, `python3 portal/tests/ui/check_schoolprofile.py`, `python3 portal/tests/ui/check_school_profile_page.py`.

## 2026-12-27 (15): School profile web page in the new design (no SQL)
- school-profile/ now looks like the new PDF and shows the same saved version: same texts and numbers, a button for the PDF and a link that checks the code. It fits a phone. The address is the same, so every button on the website opens it. The video "Meet our school" is now a button on the school photo.
- Only on the page: language of instruction and fields of study. Left out (as in the PDF): QS rankings, office hours, certificates by year of graduation. To print, use the PDF.
- `_src/make_profile_pdf.py` (the maker of the old PDF) was removed.
- **How to check**: open kegeyliqm.uz/school-profile/ on a computer and a phone, press "Download PDF", "Check that this profile is genuine" and the video. `python3 portal/tests/ui/check_school_profile_page.py`.

## 2026-12-27 (14): the video "Meet our school" on the School Profile page (no SQL)
- A strip with the school photo and the button "Watch: Meet our school (1:25)" above the profile, in English like the page. It is on screen only: the printed profile stays two A4 pages. The PDF is not changed.
- **How to check**: open kegeyliqm.uz/school-profile/, press the button, then "Close". `python3 portal/tests/ui/check_heroplay_site.py` (needs a build).

## 2026-12-27 (13): new school profile PDF on the website (no SQL)
- The PDF behind the "PDF" buttons (School profile, About the school, Documents) is now the one made in the portal: new design, two pages, with a QR code that shows it is genuine. Same file name, so all old links work.
- When the College Board code arrives: make a new version in the portal and replace this file.
- **How to check**: open kegeyliqm.uz/school-profile/, press "Download PDF", scan the QR code at the bottom of page 1: it must say the profile is genuine.

## 2026-12-27 (12): the school's video on the Aral Sea page (no SQL)
- "Aral teńiziniń tariyxı: video" at the top of space/aral/, before "Eki jıldı salıstır", in four languages (the video is in English). It opens in the same window as the promo video.
- **How to check**: open kegeyliqm.uz/space/aral, press "Videonı kóriw", then "Jabıw". `python3 portal/tests/ui/check_heroplay_site.py` (needs a build).

## 2026-12-27 (11): the school's promo video on the home, About and Admission pages (no SQL)
- A play button on the school photo at the top of the home page and of "Mektep haqqında", and on a photo strip at the top of "Qabıllaw", in four languages. The video opens in a large window over the page; YouTube is loaded only after the press.
- **How to check**: open kegeyliqm.uz, press "Mektebimiz haqqında video" on the photo, then "Jabıw"; the same on kegeyliqm.uz/about and kegeyliqm.uz/admission. `python3 portal/tests/ui/check_heroplay_site.py` (needs a build).

## 2026-12-27 (10): Karakalpak literature on the home page (no SQL)
- A block "Qaraqalpaq ádebiyatı" after "School life": the three newest books with their authors, the picture of the tale "Qara atlı bala" and a link to the whole section, in four languages. The menu did not grow. A new book appears there by itself.
- **How to check**: open kegeyliqm.uz and scroll to just above the questions; press a book, the picture and "Barlıq kitaplar". `python3 portal/tests/ui/check_adebiyat.py` (needs a build).

## 2026-12-27 (9): "Berdaqtıń «Shejire» dástanı hám qaraqalpaqlar tariyxı" (no SQL)
- Third book in adebiyat/: the essay of Saǵınbay Ibragimov (Bilim, 2021), 16 chapters, taken from the electronic copy and compared with it letter by letter. Latin and Cyrillic. No AI pictures: it is a history book.
- The author's long episodes are divided into parts (the page says so).
- **How to check**: kegeyliqm.uz/adebiyat, open the book. `python3 portal/tests/ui/check_adebiyat.py` (needs a build).

## 2026-12-27 (8): Kitap reads Latin and phone photos better (no SQL)
- Uneven light on a photo is evened out before reading (`light()` in files/kitap/app.js). Before, the dark side of a page could be skipped. Evenly lit scans are not touched.
- The Karakalpak Latin model learned from a born-digital school textbook (lines made to look like scans and photos, exact text known). The older Latin test pages read the same as before.
- **How to check**: kegeyliqm.uz/kitap, "Qaraqalpaqsha, latın", a phone photo of a textbook page with a shadow. `python3 portal/tests/ui/check_kitap.py`.

## 2026-12-27 (7): sharper pictures in the folk tales (no SQL)
- The 32 colour pictures of "Qaraqalpaq xalıq ertekleri" are now 1280 pixels wide (they were 547) and fill the width of the text on a computer. The contents list uses small copies, so it opens faster.
- **How to check**: kegeyliqm.uz/adebiyat/xaliq-ertekleri/ on a computer, open any tale.

## 2026-12-27 (6): "Qaraqalpaq xalıq ertekleri", 32 folk tales with pictures (no SQL)
- Second book in adebiyat/: all 32 tales of the 2018 book («Bilim»), proofread page by page against the scan. A colour picture for every tale (made with AI, the page says so) and the eight black-and-white drawings of the book at their places.
- The section now takes books printed in Latin letters (no Cyrillic switch) and pictures.
- **How to check**: kegeyliqm.uz/adebiyat, open "Qaraqalpaq xalıq ertekleri", read "Altın kese". `python3 portal/tests/ui/check_adebiyat.py` (needs a build).

## 2026-12-27 (5): Karakalpak literature section with the first book, and better reading of plain type (no SQL)
- New section adebiyat/ ("Qaraqalpaq ádebiyatı"), opened from Resources, tab Books. First book: "Berdaq shayır haqqında legendalar, ápsanalar hám haqıyqatlıqlar" (Á. Paxratdinov, K. Paxratdinov, 1997), all 18 chapters, proofread page by page against the scan. Latin by default, one press for Cyrillic; the page remembers the chapter read last.
- The Karakalpak Cyrillic model of Kitap learned plain (sans serif) type in poor 150 dpi scans: on three pages of this book kept aside, 28 words wrong instead of 101 (of 876). On the older test books almost the same as before (159 against 153, of 2,938).
- **How to check**: kegeyliqm.uz/adebiyat, open the book, press "Kirill" and "Keyingi". `python3 portal/tests/ui/check_adebiyat.py`, `python3 portal/tests/ui/check_kitap.py` (both need a build).

## 2026-12-27 (4): Kitap turns Cyrillic text into Latin (no SQL)
- A Cyrillic Karakalpak book has two buttons above the text, Cyrillic and Latin. In Latin, "Copy", "Copy all the text", Word and the text file are Latin too. Corrections are made in Cyrillic; the searchable PDF and the lines sent for training stay Cyrillic.
- The page says what it does in its title ("Kitap: qaraqalpaqsha kitaptı tekstke aylandırıw") and in one line at the top ("Biypul. Kirill hám latın.").
- The letters follow the spelling rules of 2016, checked against the school spelling dictionary (2017). Old spellings of words are not changed. The program is `files/kitap/latin.js`.
- **How to check**: kegeyliqm.uz/kitap, open a Cyrillic page, press "Latın", then "Nusqa alıw" and paste. `node portal/tests/unit/kitap_latin_test.js`, `python3 portal/tests/ui/check_kitap.py`.

## 2026-12-27 (3): QR code on the School Profile PDF (SQL 215)
- "PDF júklew" on the page "Mektep profili" now saves the version by itself and puts a QR code and a 12-character code on page 1. Downloading the same profile again gives the same code. "Qaralama" makes a PDF without a code and saves nothing.
- The QR code opens the new page verify/profile/ in English: issued by the school, school year, date, counsellor, students, classes, grade 11, SAT and IELTS, and a note when a newer version exists. No student and no name of the person who pressed the button.
- The box "Check another document" on verify/ knows this code too.
- `portal/sql/215-school-profile-qr.sql` was run on 27 December 2026.
- **How to check**: download the PDF, scan the code with a phone, compare the figures. Tests: `portal/tests/rls/215-school-profile-qr.sql`, `check_schoolprofile.py`, `check_profile_verify_site.py` (needs a build).

## 2026-12-27 (2): School profile for universities is made in the portal (SQL 214)
- New portal page "Mektep profili" (`schoolprofile.html`, menu group Counselling & universities; administrators and counsellors): a two-page English PDF for universities, in A4 or US Letter, with a live preview.
- Filled in by itself: students, classes and teachers; lessons a week in grades 9–11 from the timetable; grade 11 grades from the journal; SAT, IELTS and national certificates (best result of each person); graduates, destinations, offers, ChSB and olympiads as published on the website. Totals only, never a student's name.
- The page says what is missing or does not agree (no College Board code, graduates of a new year, website and portal give different numbers). Nothing is guessed: what is not known is left out.
- Texts can be changed, parts can be switched off, and a version can be saved with its numbers so the same PDF can be made again later.
- The hand-made profile on the website (school-profile/) stays as it is.
- Saved versions are kept in the database (`portal/sql/214-school-profile.sql`, run on 27 December 2026).
- **How to check**: portal, "Mektep profili", compare two or three numbers with the Students and Certificates pages, press "PDF júklew". Tests: `node portal/tests/unit/school_profile_test.js`, `portal/tests/ui/check_schoolprofile.py`, `portal/tests/rls/214-school-profile.sql`.

## 2026-12-27 (1): School profile of the website: biology and chemistry in class 10-C (no SQL)
- The page school-profile/ and its PDF said that biology and chemistry are only taught in the lower grades. Now they name class 10-C with its weekly periods, taken from the timetable.
- The PDF was remade, so it also has the newer numbers the page already showed: IELTS 11, certificates of the class of 2026 126, SAT 990-1440 with median 1270.
- **How to check**: open kegeyliqm.uz/school-profile/, the small text under the table "Curriculum"; press "Download PDF" and look at the same place.

## 2026-12-26 (61): Choose which reviews stand on the home page (SQL 213)
- Portal, Reviews: every published review has the button "Show on the home page". Three at most; a fourth is refused in words. The line above the list says what stands on the home page now.
- Chosen reviews appear on the home page at once, in the order they were chosen, under the words "Reviews chosen by the school". If nobody is chosen, the newest three are shown from three published reviews on, as before.
- The average still counts every published review, and all of them stay on the page reviews/. Taking a review off the website also takes it off the home page.
- To switch on: run `portal/sql/213-reviews-home.sql`. Until then the button is not shown and nothing changes.
- **How to check**: portal, Reviews, "On the website", press the button on a review, open kegeyliqm.uz and scroll to the reviews under the map. Tests: `portal/tests/rls/213-reviews-home.sql`, `portal/tests/ui/check_reviews.py`.

## 2026-12-26 (60): News post about Kitap (no SQL)
- A long post in 4 languages: what Kitap is, five ways a teacher can use it, the steps, tips for a good photo, how well it reads, how it was made and what it can't do yet. Pictures are real screenshots with an invented text.
- It does not say that Kitap is the first or the only Karakalpak reader: other developers have published models (checked on 26 December 2026).
- **How to check**: open kegeyliqm.uz/news/ and the post "Kitap" at the top.

## 2026-12-26 (59): Timetable, bell times and school calendar are changed in the portal (SQL 212)
- New portal page "Sabaq kestesi hám kalendar" (`sitetime.html`, administrators only) with four tabs.
- **Changes for a day**: choose the teacher who is away, and for every lesson who takes it (only teachers who are free then) or that it is cancelled. The website and the portal show it at once. A ready message for the teachers' group can be copied.
- **Timetable**: by class, by teacher or the whole school. Move a lesson by dragging it, or press it and press the new place; the page colours where the teacher is busy. Clashes, empty lessons and hours a week are listed. Lessons can be loaded from Excel and saved to Excel. A new timetable can be prepared quietly and starts by itself on its day. Classes and subjects can be added.
- **Bell times**: change one time and the later lessons move too.
- **School calendar**: terms, holidays (the days between the terms) and days off; the next school year can be prepared early.
- Every sent version stays in the history and can be brought back. Before sending, the page shows what was and what will be.
- Changes for a day are shown at once. The rest needs about 5 minutes; if GitHub does not answer, the nightly build after 00:05 does it.
- The ready PDF timetables were made by hand: once the timetable changes, the Documents page links to the timetable page instead.
- With the timetable of today the website looks the same as before.
- To switch on: run `portal/sql/212-site-time.sql`.
- **How to check**: portal, "Sabaq kestesi hám kalendar", "Bir kúnlik ózgerisler", choose the next school day, cancel one lesson, open that class on kegeyliqm.uz/timetable/: the lesson is crossed out. Remove the change again. Tests: `portal/tests/ui/check_sitetime.py`, `check_sitetime_site.py`, `portal/tests/rls/212-site-time.sql`.

## 2026-12-26 (58): Kitap: better Karakalpak Latin reading, pages with columns (no SQL)
- New Latin model, trained for the first time on lines of a real printed book. On 4 of its pages kept aside for the test, 21 of 583 words are missed (before: 69).
- Pages with two columns are read one column after the other. Before, the two columns were mixed and many words were lost. "Nusqa alıw" (Copy) carries a sentence on from one column to the next.
- Cyrillic books read as well as before (11 test pages). Lines that bend near the spine are still the weak place: press the book flat.
- **How to check**: open kegeyliqm.uz/kitap/, choose "Qaraqalpaqsha, latın", add a scan of a page with two columns. Test: `portal/tests/ui/check_kitap.py`.

## 2026-12-26 (57): Olympiad results are kept in the portal (SQL 210)
- New portal page "Olympiads" (`portal/olympiads.html`, menu group Counselling): the list behind achievements/olympiads/ on the website. Add, change, delete and restore results; choose students from the school list (the class of that school year is worked out); see how the result will look on the website in 4 languages while typing.
- Teachers send in results with the diploma, an administrator checks and accepts them. Nothing goes on the website before that. The menu, the Approvals page and one notice tell administrators that something is waiting.
- Diplomas are private. For the website the page makes a second picture with the chosen places covered; a QR code is found and covered by itself. Switching the names off also deletes that picture.
- The website reads the results at every build (nightly 00:05). The six results typed in `_src/achieve.py` are copied into the portal by the SQL file; that list stays only as a spare.
- **How to check**: open the portal page as an administrator: six results. Change a score, press Save; after 00:05 (or "Run workflow" on Build site) achievements/olympiads/ shows it. Sign in as a teacher: send a test result, then find it under "Waiting" as an administrator and delete it. Tests: `portal/tests/rls/210-olympiads.sql`, `node portal/tests/unit/olympiads_test.js`, `python3 portal/tests/ui/check_olympiads.py`.

## 2026-12-26 (56): Teachers and staff of the website are managed in the portal (SQL 211)
- New portal page "Muǵallimler hám xızmetkerler" (`sitestaff.html`, administrators only) with four tabs: teachers, leadership and staff, class teachers, people who left.
- A person has a name (Latin and Cyrillic), photo, subject or position, category, education, training, birthday, contacts and achievements, in up to 4 languages. Only Karakalpak is required. Beside the form you see how the page will look; before saving, the page shows what was and what will be.
- The photo is placed with a finger or the mouse: one cut for the person's page, one round cut for the lists.
- One change reaches every page: lists, personal pages, classes, timetable, footer, contact page, birthdays, counselling pages, clubs, and the teacher list of the portal. It takes about 5 minutes; if GitHub does not answer, the nightly build after 00:05 does it.
- "Mektepten ketti": the page and photo leave the website, the old address leads to the list, the class gets another class teacher and the portal account can be closed. Journals, certificates, seminars and older news stay. Nothing is deleted, the person can be brought back.
- A new director or counsellor is shown everywhere by position, so nobody has to change the code.
- With the people of today the website looks the same as before.
- If neither the portal nor the copy on the website (`portal/data/site-staff.json`) can be read, the build stops and the website stays as it is.
- Not changed by itself: who teaches which lesson (timetable), older news, the printed booklet.
- To switch on: run `portal/sql/211-site-staff.sql`.
- **How to check**: portal, "Muǵallimler hám xızmetkerler", open your own page, change the phone or Telegram, press "Saytqa jiberiw". When it says that the website shows exactly this, open your page on kegeyliqm.uz. Put it back through "Ózgerisler tariyxı". Tests: `portal/tests/ui/check_sitestaff.py`, `check_sitestaff_site.py`, `portal/tests/unit/staff_lists_test.js`, `portal/tests/rls/211-site-staff.sql`.

## 2026-12-26 (55): Kitap: better Karakalpak Cyrillic reading, Copy, Pause and Resume (no SQL)
- New Cyrillic model, trained on corrected lines from three printed books. Words read wrong on pages it had never seen: an old book with slanted letters 51 → 9 of 100, a book of 1984 29 → 1, a modern book 5 → 1; an ordinary old book stays at about 9.
- "Nusqa alıw" (Copy page) under the text, and "Barlıq teksttiń nusqasın alıw" in the Save menu: lines are joined into paragraphs, a word cut at the end of a line becomes whole.
- "Toqtatıw" / "Dawam etiw" (Pause / Resume) at the top while a book is being read. A paused book stays paused after the page is closed.
- Books read before keep their text. To read one with the new model, add its scan again.
- **How to check**: open kegeyliqm.uz/kitap/, add a scan with several pages, press "Toqtatıw", then "Dawam etiw", then "Nusqa alıw" and paste into Telegram or Word. Test: `portal/tests/ui/check_kitap.py`.

## 2026-12-26 (54): Recommendation letter helper (SQL 209, new function `letter-helper`)
- In "Recommendation letters" a teacher can press "Óz tilimde jazıw" and answer six questions in Karakalpak, Uzbek or Russian. Claude writes the English letter from those answers only, with a translation beside every paragraph. If there is no real story in the answers, it asks for one and writes nothing.
- The teacher reads the translation and approves first; then a counsellor checks the English or returns it with a reason. Any change of the text asks for both approvals again. Then the letter opens on the school letterhead (PDF, number, QR code as before).
- The student sees nothing of it. The student's name is not sent to Claude. It uses the monthly money limit of the essay coach, at most 15 runs per teacher per day.
- To switch on: run `portal/sql/209-letter-helper.sql`, deploy the function `letter-helper`. Until then nothing new is shown.
- **How to check**: as a teacher open a request sent to you, press "Óz tilimde jazıw", answer, read, approve; as a counsellor open the same letter.

## 2026-12-26 (53): Contact details and admission dates of the website are changed in the portal (SQL 208, function `assistant`)
- New portal page "Baylanıs hám qabıllaw" (`siteinfo.html`, administrators only) with two parts:
  - Contact details: phone, e-mail, Telegram, address in 4 languages, the point on the map, office hours, the Agency's helpline, the mailbox of the website's forms.
  - Admission dates: opening and closing, entrance test, results, "official" or "expected", links to apply. After the season one button prepares the dates of the next year.
- Beside the form you see how it will look on the website, in every language, and before, during and after admission. Before saving, the page shows what was and what will be.
- One change reaches every page: header and footer, contact page, admission countdown, the 3 steps on the home page, the thin line at the top, calendar files, data for Google, letterheads of the portal's papers and the answers of the AI assistant. It takes about 5 minutes; if GitHub does not answer, the nightly build after 00:05 does it. The page says when the change is online.
- "Ózgerisler tariyxı" keeps every version; an older one can be put back.
- The admission card now names the test and results days when they are known. On the home page only dates that are not official yet have a star.
- Not changed by itself: texts of older news, the personal pages of the leaders, the printed school booklet (`_src/make_booklet.py`) and the School Profile PDF.
- If neither the portal nor the copy on the website (`portal/data/site-info.json`) can be read, the build stops and the website stays as it is.
- To switch on: run `portal/sql/208-site-info.sql`, deploy the function `assistant`. After running 151 again, run 208 again.
- **How to check**: portal, "Baylanıs hám qabıllaw": change the closing time of the office, look at the preview, press "Saytqa jiberiw". When the page says "Saytta tap usınday", open kegeyliqm.uz/contact/. Put it back through "Ózgerisler tariyxı". Tests: `portal/tests/ui/check_siteinfo.py`, `portal/tests/ui/check_siteinfo_site.py`, `portal/tests/rls/208-site-info.sql`.

## 2026-12-26 (52): Kitap: "1 page" or "2 pages" in a photo (no SQL)
- A wide photo of one page was taken for an open book and cut in the middle. Over the picture there is now a choice: "Súwrette 1 bet" or "Súwrette 2 bet". Kitap cuts that photo again and reads it; the other pages keep their corrections and ticks.
- If that photo already has corrections, Kitap asks first. Books added before this change do not have the choice: add the scan again.
- The original scan now stays on the person's device together with the book (it is needed for cutting again) and goes away when the book is removed.
- **How to check**: open kegeyliqm.uz/kitap/, add a wide photo of one page, choose "Súwrette 1 bet": the lines become whole.

## 2026-12-26 (51): News and announcements of the website are written in the portal (SQL 207, function `storage-monitor`)
- New portal page "Sayt jańalıqları" (`sitenews.html`): write news with photos in up to 4 languages, or a short announcement with a beginning and an end. Beside the form you see how it will look on the website. Only Karakalpak is required; an empty language shows the Karakalpak text.
- Administrators publish. "Kim jaza aladı": staff chosen there can write, and their text waits for an administrator, who publishes it or returns it with a reason. The menu shows how many wait.
- News gets its own page, like the older ones, about 5 minutes after "Saytqa shıǵarıw" (the button starts the website build). If GitHub does not answer, it appears with the nightly build after 00:05. A date in the future waits for its day.
- Announcements appear at once on the home page and on announcements/, and go away by themselves when they end. The line at the top of every page follows with the build.
- Nothing gets lost: "Sayttan alıw" keeps the text in the portal, "Ózgerisler tariyxı" keeps every saved version, and unsaved text comes back after the page was closed.
- Older news and the automatic posts stay as they were (`_src/news.py`). If the portal cannot be read, the build uses the copy on the website (`portal/data/site-news.json`).
- To switch on: run `portal/sql/207-site-news.sql`, then deploy the function `storage-monitor`. After running 186, 204 or 205 again, run 207 again.
- **How to check**: portal, "Sayt jańalıqları", "Xabarlandırıw jazıw", "Búgin keshke shekem", publish, then open kegeyliqm.uz/announcements/. Take it off the website again with "Sayttan alıw". Tests: `portal/tests/ui/check_sitenews.py`, `portal/tests/ui/check_sitenews_site.py`, `portal/tests/rls/207-site-news.sql`.

## 2026-12-26 (50): Kitap: scanned Karakalpak books become text (SQL 206)
- New page kitap/ in 4 languages, opened from Resources on the home page (tab Tools). A person drops a scan (PDF or photo); the page splits double pages, straightens them and reads them. Everything happens in the browser: the scan is not sent anywhere, and the book is kept on that device only.
- Reads Karakalpak in Cyrillic and Latin letters with our own trained models, and Uzbek, Russian and English with the general ones. Words the program is not sure of are marked red; the piece of the scan stands above the line being corrected.
- Saves as Word, text or a PDF that can be searched.
- "Help Kitap read better": a signed-in member of staff may send corrected lines (small pictures of single lines + the text) for the next training. New table `kt_lines` in the database (`portal/sql/206-kitap-lines.sql`).
- The two Karakalpak models can be downloaded from the page (Apache 2.0).
- **How to check**: open kegeyliqm.uz/kitap/, drop a scan of two or three pages, press a red word, correct it, save as Word.

## 2026-12-26 (49): Achievements pages: mistakes corrected, names, expired IELTS results (no SQL)
- One number of certificates on every page of the website: the certificates the website shows (421 today). Before, some pages said 427, which also counted 4 records without a file and 2 students who moved to another school. Nothing was changed in the portal.
- Corrected: "B+ or higher" on National certificates is 23% (language certificates have another scale and no longer count in it); Turebaev's SAT date is 22 March 2025; the SAT world average is 1043; "61st percentile"; the home page counts IELTS graduates (11) and SAT results of 1200+ (4) by itself.
- Corrected: one Turkish certificate was listed under another student's name, because both had the same score on the same day. Results typed by hand are now joined by name too.
- IELTS results: every result says until which day it is valid; expired ones are marked (10 of 16 today) and counted at every build.
- Olympiads: name and subject at the AKHU STEM bronze medal, and pictures from the News page that lead to the article. Two results without details stay until the teachers send the documents.
- All lists of results write the surname first, in the spelling of the portal (`CL.short`).
- The school booklet PDFs still show an older number (338): make them again with `_src/make_booklet.py`.
- **How to check**: the number on the home page, on achievements/ and on certificates/ (at "Progress over time") is the same. On achievements/ielts/ look for "Múddeti ótken"; on achievements/olympiads/ press a picture.

## 2026-12-26 (48): New design of the achievements pages (no SQL)
- All 8 achievements pages in 4 languages now look like a results register: lines divided by thin rules, large scores, names that link to the student's page. The cards, icon squares, coloured edges, rings and badges are gone.
- Colours have a meaning: red = the highest results (A+, A, C1, IELTS 9.0, SAT 1400 and more), teal = the other levels.
- The main page starts with the best results themselves. National certificates: one line per certificate, a list of levels to press, every score as a dot on the scale, search and three lists to choose from; the first 40 lines are shown, then "Show more".
- Taken away: the filter buttons and the stage ladder of the olympiads, the IELTS bar chart, the "Top N%" badges. No result was taken away.
- The look is in one file, `_src/honours.py` (prefix `hb-`). Certificate downloads and the search work as before.
- **How to check**: open kegeyliqm.uz/achievements/ and go through the eight tabs on a phone and on a computer. On National certificates press a level, a dot and "Show more".

## 2026-12-26 (47): Teachers on certificates: a simpler tab (no SQL)
- Portal, "Sertifikat baqlawı", tab "Muǵallimler": one card per teacher with the photo and the students the portal suggests. One press on "Barlıǵı durıs" saves the whole card, and "Biykarlaw" takes it back.
- The pencil beside a student changes the teacher; "Bilmeymen, keyin" leaves that certificate empty for now. Certificates with two possible teachers, or none, stand first in their own box.
- A ring shows how many of this year's certificates already have a teacher. The full list with search is under "Barlıq sertifikatlar".
- As before, nothing is saved or shown on the website until a person presses a button.
- **How to check**: open portal/certs.html#teachers, press the button on one card, then "Biykarlaw": the card comes back.

## 2026-12-26 (46): Certificate statistics page (no SQL)
- New page certificates/statistics/ in 4 languages: certificates per school year, each year by type (national, IELTS, SAT), and by subject. Totals only, no names. Links from the Hall of Fame on the home page and from the certificates page.
- `_src/certstats.py` (prefix `cst-`) counts every portal certificate (`certlive.ROWS`) at every build. The page says what is counted, how many certificates have no date, and why the first years may be incomplete.
- How to check: kegeyliqm.uz/certificates/statistics/ -> this school year and "same point last year" agree with kegeyliqm.uz/certificates/#progress.

## 2026-12-26 (45): Students send in their own certificates; page "Approvals" (SQL 205, function `files`)
- My profile, "My certificates": a student adds a certificate as a PDF or a photo (up to 10 MB). A PDF fills the form by itself. It waits until an administrator answers; the student sees "Waiting", "Approved" or "Returned" with the reason, can take a waiting one back and can send a returned one again.
- New page Approvals (`approvals.html`, administrators): the file beside the details, the checks of the Import tab (duplicates, names, similar names), what differs from the PDF, a warning for new accounts. Approve, correct and approve, or return with a reason. Only an approved certificate gets into the records and, after the next build, on the website. Links to work that waits on other pages. More kinds can be added (`AP.kinds` in `approvals.js`).
- Rules on the server (`portal/sql/205-cert-uploads.sql`): a student sends only for the own record, sees only the own uploads, changes nothing after the answer. At most 10 waiting and 20 files a day. The function `files` checks the real kind of the file and keeps it in the private bucket.
- SQL 205 was run and the function `files` was deployed on 26 Dec 2026. After running 186 or 204 again, run 205 again.
- How to check: sign in as a student, My profile, My certificates, "Add a certificate"; then as an administrator open Approvals. Tests: `portal/tests/ui/check_approvals.py`, `portal/tests/rls/205-cert-uploads.sql`, `portal/tests/functions/files_test.mjs`.

## 2026-12-26 (44): Certificates can be downloaded on the achievements pages (no SQL)
- National certificates, SAT results, IELTS results and the certificate search now have a "Download PDF" button on each certificate, as on students' pages. The search is now on the main Achievements page too.
- The files stay private: the buttons appear only after portal sign-in. Teachers and admins can download all, a student only their own.
- In the search, "Show more" no longer stays visible when there is nothing more to show.
- **How to check**: sign in to the portal, open kegeyliqm.uz/achievements/national/ and press "PDF júklep alıw" on a card. Signed out, the same page shows only a line with a sign-in link.

## 2026-12-26 (43): Reviews of the school on our own website (SQL 204)
- Google has switched reviews off for schools that teach children of 6–18, so the "Rate us on Google" card led nowhere. It is gone; a block of our own stands in its place under the map.
- **New page reviews/** in 4 languages: average rating, reviews of parents, students, graduates and visitors, and a short form. No account is needed. A student gives the first name and grade only.
- Home page: the invitation is always there; the rating and the three newest reviews appear once three are published.
- **Portal → Sayt → Pikirler** (admins): publish, reply, do not publish (five fixed reasons; criticism is not one of them, the page promises this), a number in the menu, a Telegram notice without the name or the text, a printable QR poster.
- Database: `portal/sql/204-reviews.sql` (one new table; `menu_counts()` gets one more number). Run it before publishing the site.
- **How to check**: open kegeyliqm.uz/reviews/, send a review; portal → Pikirler → "Saytqa shıǵarıw"; reload the page: the review is there.

## 2026-12-26 (42): Automatic congratulations for new certificates
- Every Monday the website makes one News post in 4 languages for the certificates added to the portal in the week before: every international certificate, national ones with A or A+. It names the student, the class, the result and all the teachers who teach the student that subject. With a picture (students' photos).
- Portal → Control panel → Automatic posts has a new card: all on/off, international / national on/off, lowest SAT and IELTS score, lowest national level, teachers' names on/off, a switch for each student of the next post, and a switch to take a result out of a post already made.
- Old certificates that are added late, results without a PDF and the same paper added twice never get a post. The first week begins on 28 December 2026, the first post can come on 4 January 2027.
- Database: `portal/sql/203-auto-cert-posts.sql` (two new tables, one weekly job; nothing old is changed).
- How to check: add a new certificate with its PDF in the portal, open Control panel → Automatic posts: it is under "Next post". On Monday morning the post is in News.

## 2026-12-26 (41): Control panel: tab "Avtomat postlar" (SQL 202)
- **New tab in the control panel**: one switch for all birthday posts and a switch for every teacher, the next birthdays first, a preview of each post in 4 languages, who has no birthday or photo, the posts already made and who changed what.
- A change made before midnight works from that night. Posts already on the website stay.
- Admins with a limited list of tools do not see it until you tick "Avtomat postlar" for them on the Team tab.
- Database: `portal/sql/202-auto-posts.sql` (one new table; no old data is changed). Until it is run the tab is hidden and all posts are on.
- **How to check**: Control panel → Avtomat postlar → switch a teacher off: the line goes grey and the change is listed at the bottom.

## 2026-12-26 (40): Teachers' birthday posts appear by themselves (no SQL)
- Just after midnight on a teacher's birthday the nightly build adds a News post in 4 languages, with a picture made from the teacher's photo (`_src/bdaypost.py`). The birthday card on the home page links to it.
- Only facts from the teacher's profile: education, years of teaching, up to three achievements. Never the age.
- A teacher without a photo gets the initials in the ring. No post for Atashov Aziz and Begdullaev Dastanbek until their birthdays are in `_src/birthdays.py`.
- A post written by hand for the same teacher and day is used instead. Switch off: `ON = False` in `_src/bdaypost.py`.
- **How to check**: on 12 January 2027 the News page has the post for Gúlshexra Qarlıbaeva. Any other day: `KQ_TODAY=2027-01-12 python3 _src/build.py`.

## 2026-12-26 (39): Birthday post for Abduǵaniy Keunimjaev (no SQL)
- News post in 4 languages with a festive picture made from his profile photo (`photos/news/2026-12-26-tuwilgan-kun/hero.jpg`). The birthday card on the home page links to it by itself.
- **How to check**: News page: the post is at the top; on 26 December the birthday card on the home page has the button "Qutlıqlaw jańalıǵın oqıw".

## 2026-12-26 (38): Milliy dástúr: students send their own documents (SQL 201, files function)
- **Student's page → Jetiskenlikler → "Hújjet jiberiw"**: a certificate, diploma or marks as a PDF or photo. Above the button: how to make a clear file, and how to scan to PDF with an iPhone or Android. A small, dark or blurry photo gets a warning before it is sent.
- **Your side**: "Hújjet jiberdi: tekseriń" on the first page of Milliy dástúr and a yellow box on the student's page. Open the file, then "Qabıl etiw" (it goes to the student's documents) or "Qaytarıw" with a reason the student reads; a returned file is deleted from the storage.
- The student sees: being checked, accepted, or returned with the reason. The Telegram notice has no name and comes at most once an hour.
- Database: `portal/sql/201-milliy-sent.sql` (one new table, nothing old is changed). The files function lets programme students use this one folder and nothing else.
- **How to check**: open a student → "Oqıwshı kózi menen" → Jetiskenlikler: the card "Hújjetlerim" is there.

## 2026-12-26 (37): Both footer counters the same size (no SQL)
- LiveInternet and TopSayt now sit in the same 72×22 frame (LiveInternet was 94×21, TopSayt 56×21). Both are grey and get their colour when touched (`.lvi`, `.tsv` in `_src/style.css`).
- **How to check**: home page, very bottom: two small grey boxes of one size.

## 2026-12-26 (36): Smaller, calmer TopSayt badge in the footer (no SQL)
- The badge is now 56×21, as tall as the LiveInternet one next to it, and greyish; it turns full blue when touched or pointed at (`.tsv` in `_src/style.css`).
- Do not make it smaller or fainter: TopSayt's script reports a badge under 20×8 or nearly transparent as hidden, and hiding it is against their rules.
- **How to check**: home page, very bottom: the badge is small and grey; point at it and it turns blue.

## 2026-12-26 (35): Page "Useful websites" (no SQL)
- **New page websites/** in 4 languages: 66 websites in 12 categories, each with a short explanation, its language, a note when part of it costs money, and its own drawn icon (`_src/websites.py`).
- **"What is your goal?"** at the top: choose "Study in the US", "Raise my IELTS score" and so on, and see which sites to open first, second and third.
- Search, and a switch for students who do not read English yet.
- The folder "Resurslar" on the home page has a link to the page under four of its tabs.
- In the folder, Crash Course now opens its YouTube channel and IMSLP replaces Musopen: their old addresses did not open from Uzbekistan.
- **How to check**: home page → Resurslar → "All useful websites"; choose a goal, type "sat" in the search.

## 2026-12-26 (34): Milliy dástúr: an archive for students who are not active (no SQL)
- On the Oqıwshılar tab, paused, finished and former students are now in a closed "Arxiv" at the bottom. Nothing is deleted; changing the status to active brings a student back.
- **How to check**: Milliy dástúr → Oqıwshılar → press "Arxiv" at the bottom.

## 2026-12-26 (33): TopSayt.uz rating counter in the footer (no SQL)
- The site was sent to the TopSayt.uz catalogue. Its small counter badge (88×33, the only size they offer) stands next to the LiveInternet one at the bottom of the public pages.
- Not in the portal, not on the document check pages (verify/) and not on the absence form: the counter sends the full page address to TopSayt.
- The "Website privacy" policy now says what this counter records. Code: `topsayt()` in `_src/build.py`. Their rules: never hide the badge.
- **How to check**: open the home page and scroll to the very bottom: the TopSayt badge is there. Open verify/: it is not there.

## 2026-12-26 (32): Milliy dástúr: documents on each student's page (SQL 200)
- **New card "Hújjetler"** on a student's page: photo, passport or birth certificate, marks, IELTS/SAT, achievements, other. Press a line to open the file.
- **"Hújjetler papkası"** (Oqıwshılar tab): choose the folder that has one folder per student. The page finds the student and the type of each file by itself, shows the list, and sends only after "Júklew". Choosing the same folder again doubles nothing. The photo also appears on the student's card.
- Files live privately in Cloudflare R2; only administrators can open them, through a link that works for 10 minutes. Scans saved without compression are made smaller with no visible difference.
- Passports are kept by the owner's decision, in this place only. Database: `portal/sql/200-milliy-docs.sql` (one new table, nothing old is changed).
- **How to check**: Milliy dástúr → Oqıwshılar → a student → Hújjetler → "Fayl qosıw".

## 2026-12-26 (31): News post: EducationUSA, free advice on studying in the US (no SQL)
- New post in 4 languages with its own picture: what EducationUSA is, a road of five steps with dates for grades 9, 10 and 11, a map and contacts of the four centres in Uzbekistan, how to begin from Kegeyli, a ready English letter, programmes, visa facts, questions.
- **Tech Youth 2027** (free 20-day trip to the US, ages 15–18, apply by 12 January 22:00) has its own yellow box with the days left, and is also on the Opportunities page.
- Facts were read on 26 December 2026 on the embassy website and other official pages. Code: `_src/edusapost.py`, picture: `_src/tools/edusa_poster.py`.
- **How to check**: News → first post. Press 9, 10 or 11: the dates of the steps change. Press "Copy" at the letter. Opportunities → "Tech Youth 2027".

## 2026-12-26 (30): Dástúr page: the students' address of the official platform (no SQL)
- The line under the students' page now names milliydastur.uz (students' address) instead of the counsellors' address, in 4 languages.
- **How to check**: open kegeyliqm.uz/dastur and read the small line at the bottom.

## 2026-12-26 (29): "Milliy dástúr" in the Admissions menu of the website (no SQL)
- New line in the menu Admissions, on every page and in 4 languages: it opens the programme students' own page (portal/dastur.html) in the same language. Code: `DASTUR_NAME` in `_src/build.py`.
- **How to check**: website → menu "Qabıllaw" → "Milliy dástúr" → the blue sign-in page opens.

## 2026-12-26 (28): News post: guide to International ACAC, the counsellors' association (no SQL)
- New post in 4 languages with its own picture: what the association is, a world map centred on Kegeyli with true distances, two ways to join (free until 14 April 2027, or $61 a year), a list of papers to tick, a ready English letter for asking a member to be your reference, grants, calendar, questions.
- Facts were read on internationalacac.org on 26 December 2026. Their logo is not used. Code: `_src/acacpost.py`, picture: `_src/tools/acac_poster.py`.
- **How to check**: News → first post. Press a city on the map: the distance changes. Tick a paper and open the page again: the tick is still there. Press "Copy" at the letter.

## 2026-12-26 (27): Weather page (no SQL)
- **New page weather/** in 4 languages; pressing the small weather label on the home page opens it.
- The next 24 hours over the colours of the sky (night, dawn, day), with lesson times marked; slide along it to see each hour. Seven days: press a day and the chart shows it.
- **On the way to school**: temperature and what to wear at the next way to school and home; in the holidays "Going outside" instead.
- Wind, humidity, pressure, sunrise and sunset, sun strength, air quality and dust. The source and the time are at the bottom.
- **How to check**: home page → press the weather label → slide along the chart, press a day.

## 2026-12-26 (26): Weather label: fresh number when you come back, right picture at night (no SQL)
- A page left open (a phone tab, for example) asks for the weather again when you return to it; before, it kept the old number. New numbers every 15 minutes instead of 30. If the service does not answer for over an hour, the label goes away instead of showing an old number.
- At night with few clouds it shows the moon, not a cloud (like the portal).
- **How to check**: leave the home page open, come back later: the number is new.

## 2026-12-26 (25): Resources on the home page (no SQL)
- **New block "Resurslar"** under "Who are you?": a folder with five tabs (websites, tools, exams, books, video and music), six things in each, in 4 languages, with our own drawn icons (`_src/resources.py`).
- Our own pages and outside sites are together; an outside site shows its address (on computers) and opens in a new tab. The menu does not change.
- **How to check**: home page → Resurslar → press each tab; on a phone the tabs slide sideways.

## 2026-12-26 (24): Data check: graduates' certificates without a score (no SQL)
- **New list** "Graduates and former students: certificate without a score" among the important findings (administrators): name, year, subject and level, with the flag "Make it a task", "It is right" and "Fix".
- "Fix" now opens the graduate's certificate itself, not the student page. A record without a score is no longer repeated in the list "no PDF".
- **How to check**: Certificates → Data check → the new list near the top; press "Fix" in a row, add the score and the PDF, save: the row is gone.

## 2026-12-26 (23): Dástúr: the community's emblem on the sign-in page (no SQL)
- kegeyliqm.uz/dastur opens with the emblem of the "Prezident iqtidorli farzandlari" community and its dark blue pattern. The line about the official platform stays at the foot.
- After signing in the page looks as before.
- **How to check**: open kegeyliqm.uz/dastur in a private window.

## 2026-12-26 (22): Milliy dástúr: students sign in with their Gmail, no code needed (SQL 199)
- A student's profile has a Gmail box (administrators only). A student who signs in on kegeyliqm.uz/dastur with that Gmail goes straight to their own page.
- It works only for an address Google (or the confirmation e-mail) has proved. Codes stay for a student who uses another Gmail.
- "Sign-in codes" has one message for all students with a Gmail. "Disconnect" also removes the Gmail, so the page stays closed.
- **How to check**: Milliy dástúr → Students → "Sign-in codes": students with a Gmail show "Can sign in with Gmail".

## 2026-12-26 (21): "Make it a task" beside findings, and one "Done" button (no SQL)
- **Flag button** beside every finding of the Data check, the warnings of the Indicator tables and each graduate in table 9: it opens a task that is already filled in (what, who, a week's time) with a link back. Change anything, then save.
- The task goes to you, or to another member of staff with a portal account. "Copy message" gives the text for somebody without one.
- A finding with an open task shows "Task given" and leads to it; no doubles.
- **Tasks**: a task you gave yourself needs one line and "Done", no accepting or sending. It is kept in the archive like the others, with a report number.
- **How to check**: Certificates → Data check → press the flag in a row → save → Tasks → open it → write a line → "Done".

## 2026-12-26 (20): Tiny weather label on the home page, footer button on computers (no SQL)
- **"❄️ Kegeyli −5°"**: a small label in the corner of the school photo, in 4 languages, with a little picture for sun, moon, cloud, fog, rain, snow or storm (`_src/homewx.py`). The numbers come from Open-Meteo at most every 30 minutes; if it does not answer, the label is simply not there.
- **Footer on computers**: the same free space as on phones, so the chat button no longer covers the last line.
- **How to check**: open the home page and look at the top left corner of the photo; then scroll to the very end on a computer.

## 2026-12-26 (19): Milliy dástúr, part 5: the students' own page (SQL 198)
- **New page kegeyliqm.uz/dastur** for the programme's students, with its own name, mark and colours: what to do next, tasks ("I have done it"), meetings, announcements, scores and targets, lessons, universities, achievements. 4 languages, light and dark, can be put on the phone's home screen.
- **Sign-in**: Google or e-mail, then a one-time code from the counsellor (Milliy dástúr → Students → "Sign-in codes"; 14 days, once, ready message to copy). "See as the student" shows the counsellor the same page; "Disconnect" closes it.
- **Privacy**: a student gets only their own data through one function; never notes, reviewers' comments or other students. The mark is our own, not the programme's official logo, and the foot of the page names the official platform.
- When a student says a task is done, it shows on the dashboard and next to the task; the counsellor closes it.
- SQL 198: a new kind of account (`dastur`), three small tables, one new column.
- **How to check**: Milliy dástúr → a student → "See as the student".

## 2026-12-26 (18): Reports: indicator tables, filled by themselves (no SQL)
- **New tab "Indicator tables"** in Reports (administrators): the agency's key-indicator tables 1, 2, 3, foreign language, 6 and 9, and the summary, for four school years of graduates, with the lists of names in Uzbek Cyrillic.
- **Choose** the last school year, the tables, with or without lists, and the director's name. Download Excel or print (A4, one table per page).
- **"Check before sending"** says what the portal does not know: graduates without a current status, certificates without a level or in another subject.
- Table 6 (olympiads) and the job details in table 9 are typed on the page and are kept only on that device for now.
- **How to check**: Reports → Indicator tables; compare table 1 with your own workbook, then press "Download Excel".

## 2026-12-26 (17): Postal index in the school address, footer buttons on phones (no SQL)
- **230500** is now at the end of the full address in all 4 languages: the footer of every page, the Contact page and the contact part of the home page (one text, `addr_full` in `_src/texts.py`).
- **Phones and tablets**: free space under the last footer line, so the round chat and snow buttons no longer cover the text at the end of the page (end of `_src/style.css`).
- **How to check**: open any page on a phone and scroll to the very end: the address ends with 230500, and both round buttons are below the last line.

## 2026-12-26 (16): Milliy dástúr, part 4: reports and alerts (SQL 197)
- **New tab "Report"**: the counsellor's report for a month, a school year or a year, always in Uzbek: totals, students' results, meetings, tasks, university applications and rating. The numbers come from the portal; three boxes are for your own words (work done, problems, plan). Word file, or print / PDF.
- Applications and the rating are shown as they are today, and the report says so.
- **Alerts** (switch at the bottom of the Milliy dástúr dashboard, each administrator for themself): one message at 08:20 to the portal bell and Telegram, only on days that need it: meetings today and tomorrow, tasks, university deadlines and exams that are near; on Mondays also what is late. Numbers and dates only, never a name.
- SQL 197: two small new tables, a daily timer `md-alerts`.
- **How to check**: Milliy dástúr → Report → choose a month → "Word file"; dashboard → "Alerts".

## 2026-12-26 (15): Milliy dástúr, part 3: the 100-point rating (SQL 196)
- **New tab "Rating"** and its link in the Milliy dástúr menu: every student and the programme's 10 categories (IELTS, SAT, olympiads, startups, exchange, volunteering, courses, sport, art, hackathons), with the state on the platform and the points it gave.
- **"What to do now"**: rejected entries, dates that cannot be right, a score that is not in the rating yet, missing documents, entries ready to send, and entries in review for over 30 days.
- Each category keeps a list of achievements with "Have the document". The student's page has a rating card and the dashboard a new alert.
- Points are copied by hand from the platform; the portal never works them out. No certificate numbers or scans are kept. Nothing is sent to the platform.
- SQL 196: one new table, administrators only.
- **How to check**: Milliy dástúr → Rating; press any square in the table, add an achievement, save, then open the student.

## 2026-12-26 (14): News post and guide: CERN Beamline for Schools 2027 (no SQL)
- **New post** in 4 languages (`_src/cernpost.py`, prefix `cbl-`): days left, a bending-magnet demo with energy, field and particle, prizes, rules, the three laboratories, ideas, the 2026 winners, what the proposal contains, a plan and questions.
- The yellow dates in the plan are the school's suggestion; the blue ones are CERN's. The picture is our own drawing (`_src/tools/cern_poster.py`); CERN's logo is protected and is not used.
- **Opportunities**: the competition is in the list, with a link to the guide.
- **How to check**: News → the CERN post. Move both sliders: more field bends the line more, more energy bends it less; "Positron" bends it the other way.

## 2026-12-26 (13): "Keyingi qádem": my universities, with IELTS and SAT (SQL 195)
- **New part of the tab**: a student chooses up to three universities from the portal's list. Each card shows the valid IELTS and SAT result next to the needed score, and when applications close.
- **Needed score** = the minimum saved for the university, or the student's own higher target. Most US colleges name no minimum, so then the page says that nothing is saved and an own target can be set. Nothing is guessed.
- **Steps for this week** (tab and dashboard) now also know: an application that closes within 45 days and is not marked as sent (grade 11), and the IELTS or SAT score the chosen universities need.
- The student, the class teacher and admins can choose; other teachers and students see nothing of it. SQL 195 adds one small table and changes no other; it was run on 26 Dec.
- **How to check**: Students → a student of grade 9–11 → "Next step" → "Choose universities".

## 2026-12-26 (12): Russian school calendar page: a clearer title for Google (no SQL)
- **calendar/ in Russian**: the title now names the years, Uzbekistan, the holidays and the quarters, the words people search for. The heading, the page and the other languages are the same as before.
- **How to check**: open ru/calendar/ and look at the name of the browser tab.

## 2026-12-26 (11): "Keyingi qádem" on the student dashboard (no SQL)
- **New card at the top** of the dashboard for students of grades 9–11: the goal with its ring and the same steps for this week as on the student page, in the same order. Each line opens the place where the step is done.
- Not shown to teachers, admins, grades 5–8, or accounts that are not joined to a student record yet.
- It only reads, and is switched off together with the tab (`nextstep: false` in config.js).
- **How to check**: sign in as a student of grade 9–11. The steps on the dashboard and in "My school record" → "Next step" must be the same.

## 2026-12-26 (10): Hungary page for Google, and a link to the CHSB platform (no SQL)
- **Hungary page** (4 languages): the title in Google now says 2027/28 and that it is about applying from Uzbekistan. The heading on the page is the same as before.
- **New deadline**: Stipendium Hungaricum was extended to 1 February 2027 (official news of 22 December 2026). Corrected on the Hungary page and in the deadline calendar.
- **CHSB results page**: a button to the test platform chsb.piima.uz, because many people look for it in Google.
- **How to check**: open abroad/hungary/ (countdown and "1 February 2027") and results/ (button at the top).

## 2026-12-26 (9): Milliy dástúr: students' photos (SQL 194)
- A photo can be added in the student's "Edit" form; it shows on the cards, on Progress and on the student's page instead of the initials, never on the large screen.
- The browser cuts it to a small square before saving; only administrators can see it. Parents' permission is needed first.
- SQL 194 was run on 26 Dec: one empty column.
- **How to check**: Milliy dástúr → Students → a student → Edit → "Add photo", save.

## 2026-12-26 (8): "Keyingi qádem": the next step for each student, grades 9–11 (no SQL)
- **New tab** on the student page: the goal (field and target of the "DTM points" tab), how much of it the certificates already give, and at most three steps for this week, the most important first, each with one button.
- Steps come from: a booked exam, a certificate that ends soon or has expired, certificates that add the most points, grades that dropped by a point or more in the last month, no field chosen.
- The student, class teachers, teachers and admins see the same page; journal grades only for people who may see them.
- It only reads. A step disappears by itself when the portal gets the certificate, the result or better grades.
- To switch it off: `nextstep: false` in `FEATURES` (config.js).
- **How to check**: Students → a student of grade 9–11 → "Next step". The points must be the same as in the tab "DTM points".

## 2026-12-26 (7): Milliy dástúr, part 2: university applications (SQL 193)
- **New tab "Universities"** (also in the menu): each student's own list with programme, deadline, stage, documents, essay, fee waiver, result and the part of the tuition a grant pays.
- Choosing a university from the portal's list fills in the deadline, the link and the documents, and shows its IELTS / SAT requirement next to the student's score. A university that is not in the list is added with its country.
- **Dashboard**: next deadlines; a deadline within 14 days that is not sent yet stands first under "Needs attention". The student's page has the list too.
- Kept apart from our own pupils' applications. SQL 193 was run on 26 Dec: one new table, no old one changed.
- **How to check**: Milliy dástúr → Universities → "Add university", choose a student and a university, save.

## 2026-12-26 (6): Milliy dástúr: progress with rings (no SQL)
- **New tab "Progress"** (also in the menu): one card per student with a ring for IELTS, SAT Math and SAT English, the change since about a week ago, and the reasons why somebody needs help. Those who need help come first.
- **Target line**: score now, target, and how many lessons a week are left until the exam. It needs the target and the exam date in the student's profile.
- **Side by side**: all students in one table. **Large screen**: only totals of the group, never a name, for showing at a meeting.
- The dashboard shows the group's average, the student's page has the same rings. Cards of students now show the next task, the last meeting (red after 21 days) and "Open profile".
- **How to check**: Milliy dástúr → Progress. The change and "Most improved" appear after the second "Update from the platform" on another day.

## 2026-12-26 (5): "It is right" in the Data check counts for the whole school (SQL 191)
- **Shared**: when an admin or the class teacher presses ✓ or "All are right", the finding is hidden for everyone, not only on that phone. The list "Hidden" says who checked it and when, and can bring it back.
- It still comes back by itself when the certificate changes. Marks made earlier on a device are handed over when the Data check is opened there.
- Teachers who are not the class teacher see the findings without ✓. A class teacher no longer gets a "Fix" button on records copied from EduERP, which only an admin may change.
- `portal/sql/191-cert-check-ok.sql` was run on 26 Dec. It adds one new table and changes no certificate.
- **How to check**: Data check → press ✓ on a line, then open the page on another phone with another staff account: the line is gone there too. "Hidden" shows your name.

## 2026-12-26 (5): Milliy dástúr, part 1: own section for programme students (SQL 192)
- **New menu group "Milliy dástúr"** (only administrators): dashboard, students, meetings, tasks, announcements. These students come from other schools, so they are kept apart from our own pupils and numbers.
- **Dashboard**: who needs attention (missed the last two meetings, overdue task, not on the platform for 30 days, no meeting for 30 days, exam soon), next meetings, lessons on the platform.
- **Student page**: scores with dates and targets, tasks, meetings with private notes, lessons on the platform and their growth.
- **Update from the platform**: copy the Dashboard page of advisor.milliydastur.uz, paste it, check the names, save. No password is asked or kept. One copy per day stays as history.
- **Announcements**: written here, then "Copy for Telegram". Students cannot sign in yet (part 5).
- **Spelling**: "maslahatshı" and similar are now "másláhátshi" on the Karakalpak pages of the portal and the website. Telegram notices of the counsellor page still have the old word: they change with the next deploy of `notify`.
- **How to check**: sign in, open "Milliy dástúr" in the menu, press "Add meeting", mark who came, save: the student's page shows it.

## 2026-12-26 (4): Fee waiver on applications; Claude can read the application tracker (SQL 190)
- **Universities**: every application has a "Fee waiver" field: requested, yes or no. It shows on the application's card until the application is sent.
- **Claude connector**: new questions: "who has a deadline this week?", "which 11th graders have not started?", "do we have this book?" and "who has overdue books?" (loans: only the librarian and administrators). A student's summary also lists the applications. It still only reads, and class teachers see only their own class.
- `portal/sql/190-fee-waiver.sql` was run on 26 Dec. It adds one empty column and changes no data.
- **How to check**: Universities → open an application → "Fee waiver". In Claude ask "which 11th graders have not started applying?".

## 2026-12-26 (3): Data check, new design and more checks (no SQL)
- **New look** of the tab "Data check" (Certificates → Tracker): share of certificates without a found mistake, five filter tiles, search, class filter, view by problem or by student, Excel.
- **New checks**: score and level do not match, impossible score, one number at two students, issue date in the future, SAT with a letter level, unusual end date, expired with no newer certificate, empty fields. "Expiring" now looks 90 days ahead.
- **Fix** opens the certificate itself. The page never corrects anything by itself. "PDF" opens the file to compare.
- **It is right** (✓) hides a finding on this device only; it comes back when the record changes. Three or more certificates with the same unusual dates are one line.
- **How to check**: open kegeyliqm.uz/portal/certs.html#check, press "Looks wrong", then "Fix" on a line: the certificate opens with its present values. Close it without saving.

## 2026-12-26 (2): Google sign-in returns to the page you came from (no SQL)
- **Fixed**: when another page sent you to the login page, signing in with Google always opened the dashboard. Now it returns you to that page, for example "Connect Claude to the portal?" or a library QR code. Signing in with a password already did this.
- New Google accounts still go to the dashboard first, which asks for their role and class.
- **How to check**: log out, open kegeyliqm.uz/portal/index.html?next=/portal/library.html, press "Google": the library opens.

## 2026-12-26 (1): Claude connector for the portal, read only (no SQL)
- **New**: staff can ask Claude about students, absences (PIIMA journal) and exam certificates. Claude signs in with the person's own portal account and sees only what that account may see. It can only read. Students and parents are refused.
- Edge Function `portal-mcp` (Verify JWT OFF, it checks the sign-in itself) and the approval page `portal/connect.html`.
- Supabase → Authentication → OAuth Server must be on, authorization path `/portal/connect.html`, dynamic registration on. The page approves only addresses on claude.ai and claude.com.
- To switch it off: turn off the OAuth Server in Supabase, or delete the function `portal-mcp`.
- **How to check**: in Claude add the connector `https://giktgjvhfsijthmogjna.supabase.co/functions/v1/portal-mcp`, press Allow on the portal page, then ask "how many students are in each class?".

## 2026-12-25 (3): DTM question bank: the check is finished (data only, no SQL file)
- **Checked**: 43,656 questions, now also those with a picture, matching and written ones. Only the 3 essay questions have no key to check.
- **Corrected or put on hold**: 2,424 (each language version counted), 153 of them got another answer key. 44 are kept out of tests (status "needs fixing"). The old text and key of each one are in `qb_text_fixes`.
- **Still open**: 470 questions (795 with their language versions), mostly history 247, mother tongue 142 and biology 70. No source was found, so they keep the printed key and can appear in tests. School textbooks as PDF would settle more of them.
- Two maths questions wait for a new picture (the angle is drawn wrongly).
- They are AI checks: a mistake is possible.
- **How to check**: Question bank, tab "AI": the results of model `claude-opus-5-6`; list "needs fixing": the questions on hold.

## 2026-12-25 (2): DTM question bank: every question checked, faulty ones repaired (data only, no SQL file)
- **Checked**: all 42,861 multiple-choice questions without a picture. Uzbek, English and mother tongue questions were solved without seeing the key; Karakalpak and Russian versions were compared with their checked Uzbek originals.
- **Repaired**: wrong keys, lost or broken text, questions with two right options or none, words that a translation got wrong. The old text and the old key of each one are kept in `qb_text_fixes`.
- **Doubtful facts** (mostly history, biology, mother tongue) are being looked up in sources. Without proof the printed key stays; with a strong doubt the question is kept out of tests (status "needs fixing").
- They are AI checks: a mistake is possible. Not checked: questions with pictures, matching and written ones.
- CLAUDE.md now says where the marks are, so that another chat does not repeat or overwrite this work.
- **How to check**: Question bank, tab "AI": the results of model `claude-opus-5-6`.

## 2026-12-25 (1): News archive: all posts translated, old translations checked, repeats joined (no SQL)
- **Translated**: 733 more Telegram posts (agency news, announcements, quotes, older school posts) now have titles in 4 languages, and texts where the post has a real text. Poems and long literary extracts keep only a translated title. 7 posts have almost no text and stay as they were.
- **Checked**: all 1,173 earlier translations were read next to the original post; 302 got corrections (names, numbers, places, missing facts, grammar), and style was evened out in others (463 posts changed in all). One spelling for class letters in Russian (9-А), for English names (no accents) and for the Student Union.
- Four posts got titles only on purpose: 3949, 3883 and 129 contain wrong facts in the original (Venus, a black hole, a tortoise's birth year), 4943 is an advertisement for a private course.
- **Repeats**: 25 repeated posts are joined with their twin (`_src/data/tg/same.txt`), with the photos and videos of both; 8 archive posts that repeat an article of the News page are left out of the archive (`SAME_AS_NEWS` in `_src/tgfeatured.py`). Old addresses forward, in 4 languages. No post or photo was deleted.
- They are AI translations: a mistake in a name is possible, the original is on every page. To correct one: find its number (the end of the page address) in `_src/data/tg/translations.txt`.
- **How to check**: kegeyliqm.uz/en/news/archive/2025-06/ → every title is in English. kegeyliqm.uz/news/archive/8241/ opens post 8186. kegeyliqm.uz/news/archive/8934/ opens the article on the News page.

## 2026-12-24 (107): The teacher who prepared the student, on each certificate (SQL 189)
- **Portal**: every certificate can name one of our teachers, or another person (typed, seen only in the portal). Certificates → Import has a "Prepared by" column with a suggestion; the new tab **Teachers** lists the older certificates.
- **Suggestions are never saved by themselves.** They come from the PIIMA journal (the teacher whose journal has the student's own marks this school year) and from the preparation groups, and only for certificates issued from 45 days after the school year began. Older certificates and graduates stay empty until a person chooses.
- **Website**: a confirmed name shows as "Prepared by" on student and graduate pages, in the certificates table and in the certificate search. A list with a number on each teacher's own page is ready but switched off (`TEACHER_COUNTS` in `_src/certlive.py`).
- `portal/sql/189-cert-teachers.sql` was run on 24 Dec (after 188). It fills in no names. The owner chose names only: no public count per teacher.
- **How to check**: Certificates → Teachers → "Suggested", confirm one name, rebuild the website, open that student's page.

## 2026-12-24 (106): QR codes in the certificates report, a report for each student (no SQL)
- certificates/sertifikatlar-esabati.pdf: every student in the list by class has a QR code that opens the student's page on the website (only students who have a page). The list is 7-8 pages now, because smaller codes do not scan well from paper.
- Student pages (classes/<class>/<student>/) with certificates have a button "Certificate report (PDF)": one page with the letterhead, photo, certificates and a QR code back to the page, in the language of the page. It is drawn in the visitor's browser from the portal's current data (`portal/cert-one.js`). Same facts as the page: no personal code, no certificate number, no file; no signature or stamp.
- "Page not found" (404.html): an old address of a student's page (last year's class) opens the page of the new class, so printed QR codes keep working.
- How to check: open a student with certificates on kegeyliqm.uz/classes/, press the button, scan the QR code with a phone.

## 2026-12-24 (105): Warnings before a certificate is imported (no SQL)
- Certificate tracker, tab "Import" (`warnsOf` in `portal/certs-import.js`): a row waits, with the reason under it, when the same certificate is twice in the list, is already in the portal, has a number that belongs to another student, or may be an old record without a PDF; when another student has a very similar name; and when the name in the PDF is not the chosen student or not the name in the file name. "It is right, import it" lets the row through: a warning, never a block.
- A repeat test on another date is only a note and is imported as before.
- The portal is read again for every batch and once more before saving. Before, a page left open used old data and made a second record.
- Tab "Data check": new lines "Graduates and former students: no PDF" (administrators) and "IELTS expiring within 90 days" (other certificates stay at 30 days).
- How to check: Certificate tracker, Import, drop one PDF twice: the second row says "This certificate is twice in this list". Test `portal/tests/ui/check_certs.py`.

## 2026-12-24 (104): Hall of Fame on the home page (no SQL)
- New section under the achievements: the three best SAT and IELTS results, and the best national certificate (A or A+) in each subject, in 4 languages. Equal results share a place.
- `_src/hall.py` (prefix `hof-`) works it out at every build (every push and nightly 00:05) from the portal certificates (`certlive.ROWS`), the same rows as achievements/certificates/.
- Records without a score or a date (they have no PDF) and national certificates whose score does not fit the level are left out. Only name, class or graduation year, and result are shown.
- The SAT page has the details of the 1320 result (5 December 2026) in place of the same student's older 970.
- How to check: kegeyliqm.uz -> below "Achievements", in each language; the top three agree with kegeyliqm.uz/achievements/certificates/.

## 2026-12-24 (103): Every certificate number and list comes from the portal (SQL 188)
- `_src/certlive.py` reads `cert_public()` (`portal/sql/188-cert-public.sql`) at every build. From these rows come: the graduates' numbers (achievements/, achievements/certificates/, graduates/, school profile), achievements/national/ (now every student's best certificate in each of 11 subjects, before 124 typed by hand), SAT and IELTS lists, the SAT and IELTS club pages, subject teachers' pages, and the certificates on students' and graduates' pages. The lists in the source stay for the parts of a result (test, written work, sections), which the portal does not have, and as a spare when the portal can't be reached.
- A record without a PDF is left out when the same student has the same subject with a PDF.
- Graduates' pages (alumni/) show all certificates with score and date; after sign-in the graduate and staff can download the PDFs, as on students' pages.
- achievements/certificates/ has "Find a certificate": search by name or subject (`_src/certsearch.py`).
- How to check: import a certificate in the portal; the next morning it is in the search on kegeyliqm.uz/achievements/certificates/ and on the person's page.

## 2026-12-24 (102): Graduates' certificate numbers corrected (no SQL)
- Compared with the portal after today's import: graduates hold 180 certificates (was 171): 2025/26 126 (was 118), 2024/25 48 (was 47); 11 graduates took IELTS (was 10). One certificate per subject is counted for each graduate, the best one.
- Three graduates of 2026 who are not in the list of university places now have their certificates too (`CERT_UNPLACED` and `cert_lists()` in `_src/graduates.py`), also on their own pages. Russian is a subject there now (code `R`).
- The box "National certificates" on achievements/certificates/ says "in 7 subjects": it lists only the certificates shown on achievements/national/.
- How to check: kegeyliqm.uz/achievements/certificates/ -> first number 180, last column 126.

## 2026-12-24 (101): The certificate post now has 25 certificates (no SQL)
- Xabibullaev Ulasbek (10-A, mathematics, C) added to the post of 23 December; title, text, numbers and cover picture say 25 (21 in mathematics).
- The address of the post stays the same (`slug` in `_src/newscerts.py`, read by `slug()` in `_src/news.py`), so shared links and comments keep working.
- How to check: kegeyliqm.uz/news/ -> first card: 25 certificates, Ulasbek is on the wall.

## 2026-12-24 (100): Import tab reads language certificates better (no SQL)
- CEFR certificates (English, Turkish) whose labels are only a picture are now read in full: number, name, level, overall score, dates (`parseLang` in `portal/certs-import.js`). Before, these had to be typed by hand.
- National certificates of 2024 ("to'plangan bali") give their score too, and graduates stored with their father's name are found.
- How to check: Certificate tracker, Import, drop a CEFR certificate: all columns are filled in. Test `portal/tests/ui/check_certs.py`.

## 2026-12-24 (99): Import tab takes graduates' certificates (no SQL)
- Certificate tracker, tab "Import" (`portal/certs-import.js`): administrators can now add certificates of graduates and students who left; class teachers still see their own class only.
- An old record with only a subject and a level takes the PDF when both agree (IELTS and CEFR are kept apart), so no doubles are made.
- Scanned certificates have no text: then the file name is read, for example "2025-05-20 - National certificate Maths B+ - Surname Name.pdf".
- How to check: sign in as administrator, Certificate tracker, Import, drop a graduate's certificate: the row says "Attach file" or "Ready". Nothing is saved before "Import". Test `portal/tests/ui/check_certs.py`.

## 2026-12-24 (98): Certificates report to download on the website (no SQL)
- certificates/ (4 languages) has a button "Download the report (PDF)" with the date and size. The PDF is made on GitHub's servers after every build (every push and every night 00:05) by `_src/certpdf.py` from `cert_matrix()`, the public data of that page. The file is never committed.
- Public version of the illustrated report: without "next steps" and without the list that ranks everybody by score; former students only as a number. `robots.txt` keeps the PDF out of search engines.
- If the PDF cannot be made, the website is published as usual and the button stays hidden.
- How to check: kegeyliqm.uz/certificates/ -> Download the report. Import a certificate, next morning it is in the PDF.

## 2026-12-24 (97): Illustrated certificates report from the portal (no SQL)
- Certificate tracker -> tab "Report" has a button "Illustrated report". It opens `portal/cert-mag.html`: the 21-page Karakalpak report about the certificates of current students (cover with one star per certificate, main numbers, classes, subjects, levels, months, newest certificates, best results, retakes, IELTS/SAT, next steps, full lists by class and by subject), worked out from the database at that moment. "Save as PDF" uses the browser's own print window. Headings and sentences can be changed by clicking on them before saving; nothing is written to the database.
- Only signed-in staff: the page reads `students`, `student_exam_certificates` and `classes` with the same row rules as the tab "Report". No student data is in the files.
- Current student = `students.status = 'studying'` with a class of this school year; others count only in the total since the school opened, without names.
- SAT records that hold only the Maths part (`CERT.satMath`) are marked "M" and listed above the report, together with records without a date or a score. Certificate pictures are not shown, because the personal code, number and QR code would be visible.
- `portal/cert-mag-core.js` (`CMAG`, plain JS), `cert-mag.js`, `cert-mag.css`; labels `mg_*` in `certs-i18n.js`. Test: `node portal/tests/unit/cert_mag_test.js`.
- How to check: portal -> Certificates -> Report -> Illustrated report -> Save as PDF.

## 2026-12-24 (96): News post: 24 national certificates of 23 December (no SQL)
- New post (kaa/en/uz/ru): text, numbers by subject and level, and a wall of all 24 certificates (tap to enlarge, name opens the student page). New file `_src/newscerts.py` (prefix `nc24-`), pictures `photos/news/2026-12-23-milliy-sertifikatlar/`.
- On every picture the personal code, the certificate number and the QR code are covered. The QR code opens the original certificate, so it must stay covered too.
- How to check: kegeyliqm.uz/news/ -> first card -> tap a certificate; switch the language.

## 2026-12-24 (95): Suggest universities (sql/187, new function uni-suggest)
- A card "Suggest universities" on the student page (tab "University match") and on `portal/match.html` for counsellors of other schools: field of study, countries, scholarship, with a live number of fitting universities; then about 8 universities from the school's own list, sorted safety / match / reach, each with a reason. Tick and "Add to the list": they go into the tracker (or the guest's list) with the category, deadline and document list.
- "Suggest others" leaves out what was suggested before. A university whose requirements are not fully recorded says "based on general knowledge".
- The database chooses the candidates (`us_pool`), the function drops every university that was not a candidate, and the student's name is never sent. Suggestions count in the same day limits and the same monthly money limit as the match.
- `portal/uni-suggest.js|css`, `uni-suggest-i18n.js`, `portal/sql/187-uni-suggest.sql`, `portal/functions/uni-suggest` (Verify JWT OFF). A block of labels that stood twice in `essay-i18n.js` was removed.
- Tests: `tests/rls/187-uni-suggest.sql`, `tests/functions/uni_suggest_test.mjs`, `tests/ui/check_uni_suggest.py`.
- How to check: portal -> a student -> University match -> Suggest universities -> choose -> Get suggestions -> tick two -> Add. They appear in Universities for that student.

## 2026-12-23 (94): Website menu item for the university match (no SQL)
- Owner's wish: the menu "Admissions" of every website page has "University match (for counsellors)" after the counsellor course; it opens `portal/match.html` in the visitor's language. Name `MATCH_NAME` in `_src/counseling.py`, key `unimatch` in `NAVKEYS`/`NAV_ICON`/`navitems` (build.py).
- Phones: a long Russian word in this menu made the page slide sideways; the two columns now stay inside the screen; the school name in Russian fits too.
- `portal/match.html`: the line about what Claude sees is removed (owner's wish); the note box says "no names", because the note is sent.
- How to check: kegeyliqm.uz -> menu Admissions, on a computer and a phone, in 4 languages.

## 2026-12-23 (93): Portal menu "Other schools", approval in one step (sql/186)
- New admin page `portal/guests.html` (`guests.js` + the list in `bank-guests.js`), menu group Management: all accounts of other schools (DTM tests and university match), links to send, DTM settings. It replaces the tab bank.html#guests, which now opens the new page. The menu and the dashboard card show how many accounts wait.
- `portal/sql/186-guests-menu.sql`: `gx_accounts.match_asked` = signed up on match.html; approving such an account the first time switches the university match on at once (before: two buttons). DTM accounts stay as they were. Notices to admins open guests.html.
- The long "More" menu of admins on tablets was cut off on the right: four columns from 960 px and tighter rows.
- How to check: portal -> Management -> Other schools. Sign up a test account on portal/match.html: a 1 appears in the menu, "Approve" is enough, and the match page opens for it.

## 2026-12-23 (92): One-page guide for the librarian (no SQL)
- `portal/mag-guide.html`: an A4 page in Karakalpak with pictures (hand out, take back, stickers, monthly check), opened with the button "Guide" in the Jıldırım section. Prints on one page; on a phone it is one column. Pictures `portal/app/mag-guide/` show invented names.
- How to check: Library -> Jıldırım -> Guide -> Print: one page.

## 2026-12-23 (91): Shelf check for the magazine by scanning (sql/185)
- Library -> Jıldırım, card "Shelf check": the librarian scans the QR stickers one after another (or taps a copy without a sticker), sees "14 of 16", and at the end the missing copies with the person who had each one last. Missing copies can be marked as lost; copies found on the shelf although they were recorded as lent, in a classroom or lost go back to the shelf. Every check is saved with its date, numbers and who did it. After 30 days the card says it is time for a new one.
- `portal/library-mag-check.js` (`LMK`): Android Chrome reads the codes itself, iPhones and computers use jsQR (the same library as the DTM scanner). No picture leaves the phone. An unfinished check stays on the device until the end of the day.
- `portal/sql/185-library-mag-check.sql`: table `library_mag_checks` (no grants), functions `lib_mag_last`, `lib_mag_checks`, `lib_mag_check_save` (the database works out what should be there). Without it the card does not appear.
- Tests: `portal/tests/rls/185-library-mag-check.sql`, `portal/tests/ui/check_library_mag_check.py` (with a pretend camera that shows a real sticker).
- How to check: add copies, print stickers, open the Jıldırım tab on a phone -> Start check -> allow the camera -> scan.

## 2026-12-23 (90): Reminders for late magazines (sql/184)
- Every day 09:15 Tashkent (pg_cron `library-mag-late` -> `lib_mag_remind()`): the reader is told the day before the return date and then every 3 days while the copy is late; the librarians get one list of late copy numbers (Mon-Sat, only when there are any). Portal bell, and Telegram for people who connected it. No names in the notices.
- Kinds `library_mag_soon` / `library_mag_late` / `library_mag_list` belong to the "library" group, so the mute switch in the profile works. In Telegram they come under the general heading; the notify function was not changed.
- A person typed by hand or a pupil without a portal account gets no notice: the librarian's list still has the copy.
- Tests: `portal/tests/rls/184-library-mag-remind.sql`.
- How to check: lend a copy with tomorrow as the return date to somebody with an account; the next morning after 09:15 the bell shows "Return the magazine tomorrow". Control panel -> Jobs lists "Library: late magazines".

## 2026-12-23 (89): The magazine «Jıldırım» in the library: every printed copy tracked (sql/183)
- Owner: only 1-2 copies of the old issues are left, copies must not get lost. New tab "Jıldırım" in the library (`library.html#jildirim`), made for magazines: every printed copy has its own number (J5-07 = issue 5, copy 7) and a history.
- `portal/library-mag.js` (`LMG`, labels `library-mag-i18n.js` prefix `lm_`, styles `library-mag.css` prefix `lm-`): shelf of issues, wall of copies (choose several, one bar of actions), hand out (lend with a date / classroom / give away, several people at once), print run (numbers made by themselves, cost per copy, a note from 100 copies), history of a copy, QR stickers (24 on A4) for the inside of the cover. The QR code opens that copy after login (`#j5-7`).
- Rules in the database: only the librarian and admins see names; archive copies are locked; the last copy of an issue cannot leave the school; a new issue is hidden from students until "Show to students and teachers" is ticked.
- `portal/sql/183-library-magazine.sql` adds four tables (`library_mag_*`), changes nothing old. Until it is run the tab does not appear and the library works as before.
- Tests: `portal/tests/rls/183-library-magazine.sql`, `portal/tests/ui/check_library_mag.py`.
- How to check: run 183 in the SQL Editor. Library -> Jıldırım -> №4 "Add copies" -> 1 copy, 1 to the archive. "Add a print run" -> New issue 5, 25 copies, 2 to the archive -> 25 numbered tiles. Tap 3 tiles -> Hand out -> add three names. "QR stickers" -> Print. Open the library with a student account: only covers and numbers of free copies, no names.
- Next (one at a time): monthly check of the shelf, printed report, waiting list.

## 2026-12-23 (88): Link to the university match for other schools' counsellors (no SQL)
- Owner's choice: link `portal/match.html` from the public website, because he approves every account himself.
- `_src/counseling.py`: `match_card()` ("Are you a counsellor at another school?") on counseling/ and at the end of the counsellor course hub course/ (`_src/course.py`). Buttons: Create an account (`#signup`) and Sign in. "What's new" entry added.
- How to check: kegeyliqm.uz/counseling/ (near the bottom) and kegeyliqm.uz/course/ (also /en/, /uz/, /ru/): the card opens the sign-up form. A new account waits for approval in bank.html -> Other schools, and the match stays off until it is switched on.

## 2026-12-23 (87): University match for counsellors of other schools (sql/182)
- A counsellor from another region asked whether she can use the university match. Owner's choice: a guest login, one person at a time, switched on and off by an admin; her students stay apart from the school's.
- `portal/match.html` + `match.js` (labels `match-i18n.js`, prefix `gm_`; styles `match.css`, prefix `gm-`): a page apart from the portal, like dtm.html. The counsellor signs up with the same guest account as the DTM tests (`gx_register`, role `guest`, no school data). When approved AND switched on, she keeps her own small records: a student = full name (owner's choice; only she sees it, it is never sent to Claude), grade, certificates (IELTS / SAT / TOEFL / national certificates / other), average marks out of 10, a note; universities picked from the school's list (`gm_unis`: name, country, whether requirements are recorded). "Sort the list" runs the same Claude match as the school's counsellors (Edge Function `essay-coach`, action `match` with `guest: true` → `gm_begin`, the same prompt with a note that the record was typed in by a counsellor of another school → `um_finish`). Claude only proposes; she saves a category to her own list (`gm_apply`).
- `portal/sql/182-uni-match-guests.sql`: `gx_accounts.match_on` (the per-person switch), `gm_students`, `gm_apps` (no grants, only functions, `gm_can()` = approved guest with the switch on), `um_runs.gm_student` (her runs live in the same table, so the school's monthly money limit `ec_month_spent()` counts them too; her day limit is `gx_settings.match_per_day` = 5). Replaces `gx_admin()` of 116 (+ `match_on`, students, runs and cost this month): re-run 182 after 116.
- Admin: bank.html → Other schools: a "Switch the match on / off" button on every approved account (asks once when switching on), the match line (students · runs this month · $) and the link to match.html to copy. Labels `qb_g_match*` in bank-i18n.js.
- Tests: `portal/tests/rls/182-uni-match-guests.sql` (rights: off / waiting / member / another guest; cleaning of certificates and averages; run + cost; cascade) on its own copy in run.sh; `portal/tests/ui/check_match_guests.py` (4 languages, 2 widths, sign-up → off → students → universities → run → save → admin switch); the guest prompt in `essay_coach_test.mjs`.
- How to check: run 182 in the SQL Editor, deploy `essay-coach`. Open bank.html → Other schools: the counsellor's account (after she signed up on kegeyliqm.uz/portal/match.html) → Approve → "Switch the match on". She opens match.html, adds a student (full name, grade, IELTS 6.0, averages), adds two universities from the list and presses "Sort the list": a summary, safety / match / reach per university and the missing requirements appear; "Save to the list" keeps the category. In bank.html the account's line shows "Match on · 1 students · 1 runs this month · $0.00x". "Switch the match off" → her page says the match is not switched on for her.

## 2026-12-23 (86): One accent colour on the home page (no SQL)
- Owner: the subject cards (blue, purple, teal, orange) and the achievement numbers (green, blue, purple, orange) had too many colours. The home page now uses amber only; everything else is navy, white and grey.
- `_src/homeplus.py`, end of `CSS` (block "One accent on the home page"): quick-link icons, subject cards, achievements, teacher numbers, news cards and tags, "About" icons, questions, coming events, admission countdown, new certificates, blog card. On the light theme amber text is a darker amber (`--hpa`), because bright amber on white is hard to read.
- Not changed: the header menu and footer (shared by all pages), other pages, the New Year block, photos, magazine covers, partner logos. An urgent announcement stays red on purpose.
- How to check: kegeyliqm.uz (also /en/, /uz/, /ru/), light and dark with the sun/moon button: "Pánler" and "Jetiskenliklerimiz" show only amber.

## 2026-12-22 (85): Karakalpak partners heading is now "Birge islesiw" (no SQL)
- Owner asked to change "Hámkarlarımız" to "Birge islesiw" in Karakalpak. English, Uzbek and Russian stay the same.
- `_src/partners.py`: the first value of `H` (heading on the home page and title of the partners page).
- How to check: kegeyliqm.uz -> the row of partner logos, and kegeyliqm.uz/partners/: both say "Birge islesiw".

## 2026-12-22 (84): Certificates page shows the same total as the home page (no SQL)
- The home page said 338 certificates, the certificates page said 250 "in total". Both read the portal, which holds 338. The certificates page left out 84 graduate certificates without an issue date and 4 Turkish-language ones (no column in the table).
- `_src/certmatrix.py`: the "in total" card now counts every certificate from `cert_matrix()`. The monthly chart and the school-year numbers still use only certificates with an issue date.
- How to check: kegeyliqm.uz/certificates/ -> "Nátiyjeler dinamikası": the third card shows the same number as the home page.

## 2026-12-22 (83): Photos of two maths teachers (no SQL)
- Owner sent photos of Alpisbay Pirimbetov and Jenisbay Daurxanov; their pages only had initials.
- `photos/teachers/pirimbetov-alpisbay*.jpg` and `davirxanov-jenisbay*.jpg` (portrait, square, small), cut like the other teachers' photos. "What's new" entry added.
- How to check: kegeyliqm.uz/teachers/pirimbetov-alpisbay/ and kegeyliqm.uz/teachers/davirxanov-jenisbay/, and both cards on kegeyliqm.uz/teachers/.

## 2026-12-22 (82): Photo on the accountant's profile (no SQL)
- Owner sent a photo of the accountant, Qabil Orazbaev; his page only had initials.
- `photos/leaders/qabil-orazbaev-p.jpg` (3:4 portrait), `.jpg` (square) and `-s.jpg` (small), cut like the other leadership photos and made slightly brighter. The build picks them up by name, so there is no page code to change. "What's new" entry added.
- How to check: kegeyliqm.uz/leadership/qabil-orazbaev/ and kegeyliqm.uz/leadership/ show his photo (also in /en/, /uz/, /ru/).

## 2026-12-22 (81): The lesson bar and the bell timer know the school holidays (no SQL)
- On 22 December, in the winter holiday, the bar at the top of every page still counted down to lesson 1. It only knew the bells and the weekday.
- `CAL.closed()` in `_src/schoolcal.py` gives the holidays (`BREAKS`) and days off (`DAYS_OFF`) to `_src/bell.py`. The bar now says "Winter holiday · lessons from 18 January" in 4 languages and opens the school calendar. An announcement with bar=True still goes first. The bell timer on the timetable page counts to the real next lesson, also on the Friday before a holiday. For the summer no return date is shown (the next school year is not in the calendar).
- New test `portal/tests/ui/check_bell_site.py` (needs a build): 15 dates.
- How to check: until 17 January open any page: the bar shows the holiday; kegeyliqm.uz/timetable/ shows the days left until 18 January. On 18 January from 8:30 the bar counts down to lesson 1 again.

## 2026-12-22 (80): Teacher card on the en/uz/ru home pages opens the portal (no SQL)
- The "Teacher: sign in to the portal" card pointed to /en/portal/, /uz/portal/ and /ru/portal/, which do not exist (page not found). The portal is one page for all languages: the card now opens /portal/. Karakalpak was right already.
- `_src/build.py`: the address given to `HPL.who()`.
- How to check: kegeyliqm.uz/en/ (also /uz/, /ru/) -> "Who are you?" -> Teacher: the portal login opens.

## 2026-12-22 (78): Home page opens faster (small stylesheet first; no SQL)
- Google's Core Web Vitals for the home page: main content after 2.6 s, the limit is 2.5 s. The whole website's stylesheet (about 837 KB, 159 KB compressed) had to arrive before anything was shown.
- New `_src/homecss.py`, run by build.py after slim.py: makes `home.<hash>.css` (about 104 KB, 21 KB compressed) with only the rules the 4 home pages use. They load it first and the full stylesheet in the background. Other pages are unchanged and nothing was removed from the design.
- Compared with the old page: 1,240 elements, 4 languages, phone and computer, light and dark: no difference, also with only the small file. Simulated slow phone: 2.2 s -> 1.5 s.
- How to check: open kegeyliqm.uz and /en/, /uz/, /ru/ on a phone, switch the theme, open the menus: all looks as before. PageSpeed Insights: "Render-blocking requests" is much smaller. The real-visitor figures cover 28 days, so they change slowly.
## 2026-12-22 (79): "Rate our school on Google" card on the home page (no SQL)
- Owner asked for a button on the home page that opens the school's Google review window.
- New `_src/greview.py` (build alias `GRV`, prefix `grv-`): card under the map in the contact block, 4 languages, light and dark: five stars that fill once, "Write a review" (Google's own review window for our listing), "Share the link" (share sheet on phones, copies on computers) and a QR code on wide screens. `HPL.contact()` got `after`. No rating is shown, because the site has no live figure from Google.
- "What's new" entry added.
- How to check: home page → bottom, under the map → "Pikir jazıw" opens Google with "Kegeyli Qánigelestirilgen mektebi"; scan the QR code with a phone: the same window. Same in /en/, /uz/, /ru/.

## 2026-12-21 (75): DTM paper tests for staff and typed-in guests
**Live since 21 Dec 2026** (owner said yes; `portal/sql/181-dtm-staff-guests.sql` was run in Supabase, after 120, 166, 167; it replaces qx_check, qx_make, qx_get, qx_list and qb_answer_rows: re-run 181 after any of those files).
- Owner: "Tańlanǵan oqıwshılar" found only students; he wants to pick other staff and to type any name.
- Test builder: the "Chosen people" box now finds students, staff (every teacher on the website, also without an account, and every teacher/admin account) and, for any name typed, offers "Add «name» as a guest" (a pupil of another school, a new pupil not in the portal yet, a trial person). Students, staff and guests can be mixed; a test of only staff and guests works too.
- Staff and guests have no certificates or subject plans: they sit every chosen part in the test language of the form, with the Block I/II subjects chosen by name. Without those they are left out with a clear reason.
- Their answer sheets have no student: `qx_sheets.who` = staff | guest, `person` = the name (staff names always come from the database), `person_ref` = the staff id; `qx_exams.others` keeps the list. Where a class is printed they show "Xızmetker / Xodim / Сотрудник" or "Mehman / Mehmon / Гость" in the test language. They sit after the students.
- They are scanned and appear in the results table and Excel like everybody else, but are kept out of the results average (page and test list), out of the question statistics (`qb_answer_rows`), and never reach a student page or a notice. Report drafts still list them as their own "class".
- Files: `portal/sql/181-dtm-staff-guests.sql` (new `qx_staff`, `qx_others_clean`, `qx_people`, `qx_who_word`), `portal/bank-tests.js`, `portal/bank-scan.js`, `portal/bank-i18n.js` (`qb_x_staff`, `qb_x_guest*`, `qb_x_oth_*`, `qb_x_w_oblk/olang`, "Chosen people"), `portal/bank.css` (`.qb-strow-g`). Tests `portal/tests/rls/181-dtm-staff-guests.sql` (18 checks), `check_bank.py`.
- Before 181 is run the page works as before (no guest button, staff list empty).
- How to check: Question bank → Tests → New test → "Chosen people" → type your own name → pick it (tag "Xızmetker"); type "Test Mehman" → "Add as a guest"; choose Uzbek as the test language and, for Block I/II, the subjects by name → Check → Make. The seating list shows both after the students, with "Xodim" / "Mehmon" in the class column.

## 2026-12-21 (77): News: «Mektep chempionları» seminar in Tashkent (16–17 Dec)
- Owner: put the Telegram post about Ziyada Nazbergenova and Quralay Amanbaeva at the British Council «Mektep chempionları» (stage 6) workshop on the website, in 4 languages, with a good design.
- `_src/news.py`: new post dated 2026-12-17 (longer text in kaa/en/uz/ru), hero + 3 photos in `photos/news/2026-12-17-mektep-chempionlari/`, and `_champions_block()` (styles prefix `mch-`): facts cards (dates, place, project, length), the two teachers with face photo + profile link + their certificate (tap to enlarge); the certificate photos were straightened and cleaned like a scan (frame found from its lines, perspective corrected, paper made white), and the list of organisers/partners as read from the certificate.
- `_src/profiles.py`: the seminar added to both teachers' achievements.
- How to check: kegeyliqm.uz/news/ → first card; open it, tap a certificate (opens large), switch the language flags; open teachers/nazbergenova-ziyada/ and teachers/amanbaeva-quralay/ → the new achievement line.
## 2026-12-21 (76): News — Xurliman Paraxatova's SAT 1320 (no SQL)
- Owner asked for a congratulation post and said publish directly. New entry at the top of `NEWS` in `_src/news.py` (4 languages, tag `result`, no photo): SAT of 5 Dec 2026, total 1320 (87th percentile), Math 770 (97th percentile), Reading and Writing 550. Class written as 10-«A» from the portal (the College Board report says Grade 11). The record locator is not in the post.
- Same day, in the portal: her SAT certificate record got the score report PDF (private file), the end date 4 Dec 2029 and "checked".
- How to check: kegeyliqm.uz/news/ (newest card) and /en/news/2026-12-21-xurliman-paraxatova-scores-1320-on-the/.

## 2026-12-21 (76): «Jıldırım» card on the home page (no SQL)
- Owner chose to link the magazine page from the home page.
- `_src/homeplus.py`: `HPL.mag()` = dark blue card with three fanned covers under "School life" (`life()` got `mag_html`; styles `hp-mag`); build.py passes the jildirim/ address and the covers of `MAG.ISSUES`.
- How to check: home page → "Mektep turmısı": the «Jıldırım» card under the photos and video opens kegeyliqm.uz/jildirim/ (same in en/uz/ru).

## 2026-12-21 (75): «Jıldırım» magazine archive page jildirim/ (no SQL)
- Owner asked for a web page for the school magazine "with great design and functionality"; issue №5 is left out until he says it is published.
- New `_src/magazine.py` (build alias `MAG`, prefix `jl-`, styles in style.css): hero with the latest cover, counters, all issues with covers (`photos/jildirim/jildirim-N.webp`) and a year filter, a PDF reader in a dialog (‹ › and arrow keys switch issues, links `#nN`), editorial team, "Send your work" (Telegram), Periodical JSON-LD. Menu: Student life, next to Events (key `magazine`).
- PDFs are not uploaded yet: every issue shows "PDF coming soon". Put `files/jildirim/jildirim-N.pdf` in the repo or fill `PDF_URL[N]` (e.g. an R2 link) and the Read/Download buttons switch on.
- How to check: open kegeyliqm.uz/jildirim/ (and /en/jildirim/): 4 covers (№1–4), the year chips filter them, the page is in the "Student life" menu.

## 2026-12-21 (74): AI check "Add job" lists only models of switched-on computers (no SQL)
- Owner: the Model list showed only `web:qwen2.5-1.5b`, a model of the iPhone that was switched off on 19 Dec.
- `portal/bank-ai.js`: `aiModels()` now takes models only from computers that are switched on (`active`); a paused computer still counts (its jobs wait until it is resumed).
- How to check: AI check → "Add job": `web:qwen2.5-1.5b` is gone; once the Lenovo or the MacBook reports qwen3.5:9b, it appears in the list.

## 2026-12-21 (73): Incoming letters keep the letter's own language (no SQL)
- Owner: Claude's Karakalpak translation of Uzbek letters is weak, so an Uzbek letter stays Uzbek.
- Edge Function `essay-coach` (action `inbox`): tasks, dates and references are now written in the letter's own language (Uzbek letter → Uzbek Latin, also from Cyrillic; Karakalpak letter → Karakalpak; other languages → the page language). The three summaries (QQ / UZ / EN) are still made.
- `portal/inbox.js`: `LETLANG(l)` guesses the letter's language from its title and full text (ı ń á ó ú ǵ = Karakalpak, else Latin or ў қ ғ ҳ = Uzbek); `SUMOF(l)` shows that summary first in the list and on the letter page.
- How to check: read an Uzbek letter with "Read with Claude" while the portal is in Karakalpak: the tasks come out in Uzbek, and the saved letter opens on the UZ summary.

## 2026-12-21 (72): Incoming letters, part 2 — reminders, answers, full text, announcements, orders, calendar, deputies, monthly report
**Live since 21 Dec 2026** (owner said publish): `portal/sql/180-inbox-plus.sql` run in Supabase (after 179; it replaces ix_office/ix_json/ix_home/ix_save/ix_settings_set of 179 and ord_file; pg_cron `ix-remind` 03:10 UTC Mon–Sat), Edge Function `essay-coach` redeployed (version 5).
- Owner asked for all eight ideas at once, "with great design and functionality".
- **Deadline reminders**: every morning at 08:10 (Monday–Saturday) the responsible person gets a portal + Telegram notice the day before a task is due, on the day and on the first late day (each once; on Saturday "tomorrow" means Monday). Everyone in the office gets one short list when something is late or due today; the notice opens the "Overdue" list. Admins can switch it off in "Claude settings". Timer `ix-remind` → `ix_remind()`.
- **The school's answer**: a letter that asks for an answer, a report or documents (Claude marks it; "Asks for data" and "Report to send" are marked by themselves; a switch on the letter) gets an "Answer" card: outgoing number, date, what was sent and a copy (PDF or photo). The register has an "Awaiting reply" filter and an "Answered 24.12" chip; the CSV has an answer column.
- **Full text**: Claude now also writes out the whole letter. It is shown under "Full text" (copy button, Times New Roman) and the register search looks inside it, marking the word. Reading costs a little more (about 4–6 cents a letter with Sonnet).
- **Announcement**: "Announcement" on a letter makes a ready Telegram text for teachers, parents or both, in Karakalpak or Uzbek (summary, coming dates, open tasks for teachers, the source line). Edit it, copy it or press "Send to Telegram". No AI, nothing saved.
- **Make an order**: opens a new "Other order" draft on the Orders page with the letter as the basis, its open tasks as points (with the responsible person and deadline) and the usual control point; a note links back to the letter. Admins, the director and the HR specialist.
- **School calendar**: the letter's dates and open task deadlines appear in the portal calendar (purple), with a link to the letter. Only for people who may see that letter.
- **Deputy directors** (teachers with task level "deputy") now see and manage all letters, like the director and the HR specialist.
- **Monthly report** (button on the register): letters received, closed, still open, answers; tasks due that month split into on time / late / not done / not due yet, with an on-time ring; a table by responsible person; the list of late tasks; senders and kinds. Print and CSV.
- Files: `portal/sql/180-inbox-plus.sql` (columns body, reply_*, rem*_at, ix_settings.remind/digest_on; `ix_reply`, `ix_remind`, `ix_calendar`; pg_cron `ix-remind`; notice kinds `task_ix_due`, `task_ix_digest`), `portal/functions/essay-coach/index.ts` (text + reply_needed, 16,000 tokens for reading), `portal/inbox.js`/`inbox-i18n.js`/`inbox.css`/`inbox.html`, `portal/orders.js` (+ `or_from_ix*` in orders-i18n.js, sessionStorage `kq-ix-order`), `portal/calendar.js`/`calendar.css`/`calendar.html`, `portal/i18n.js` (`tk_n_task_ix_due`, `tk_n_task_ix_digest`), `portal/control-i18n.js` (`cp_n_ix_remind`). Tests `portal/tests/rls/180-inbox-plus.sql`, `essay_coach_test.mjs`, `check_inbox.py`.
- How to check: open a letter that asks for an answer → "Answer" card → number, date, a photo of the answer → Save: the card turns green. "Announcement" → choose Teachers + UZ → "Send to Telegram". "Make an order" → the Orders page opens a filled draft. Calendar → the holiday dates of the letter are purple. Register → "Monthly report".

## 2026-12-21 (71): Incoming letters — a register of the letters the school receives; Claude reads the photographed pages
**Live since 21 Dec 2026** (owner said publish): `portal/sql/179-inbox-letters.sql` was run and the Edge Function `essay-coach` redeployed (version 4, action `inbox`). For a new copy: run 179 after 107 (it replaces `ord_file()`), deploy `portal/functions/essay-coach`.
- Owner's wish: keep letters like the Agency's letter No. 03-15-4354 (winter holiday) in the portal, with useful extras. New page **Incoming letters** (`portal/inbox.html`) in the "Office papers" group, next to Orders.
- Add a letter: take a photo of each page (or choose a PDF, up to 8 pages), press "Read with Claude". Claude reads the letterhead, number, date, addressee, signer and executor, writes a summary in Karakalpak, Uzbek and English, picks out the key dates (holidays, start of term, deadlines), the earlier letters it names ("disregard letter No. …"), and every task for the school with a suggested person. Fields Claude filled are marked yellow until a person checks them; what Claude could not read is listed. NOTHING is saved before Save.
- Register: incoming number per year (Kiris № 1, 2 … each year from 1), tiles (open letters, open tasks, overdue, due in 7 days), filters, search, CSV download for Excel. Overdue letters are marked red; the most urgent deadline comes first.
- One letter: summary in three languages, tasks with the responsible person and deadline ("3 days left", "2 days late"), "Mark done" with a note, "close the letter?" when the last task is done, status New / In progress / Done, key dates with a calendar file (.ics) for the phone, linked letters (a letter named as cancelled is linked by its number by itself; links can be added or removed by hand; a cancelled letter shows a red warning and is crossed out in the register), the pages.
- Who: the same people as Orders (admins, the director, the HR specialist) see and write everything. A staff member named as responsible for a task gets a portal + Telegram notice (kind `task_ix`, group "tasks"), sees ONLY the letters with own tasks and marks own tasks done. Nobody else sees the page.
- Money: Sonnet 5.5 by default (reads photos more accurately; about 2–4 cents a letter), limits 30 readings per person a day and $3 a month (admins change them under "Claude settings" on the page; Haiku is cheaper). Only the cost is kept, never Claude's text (`ix_reads`).
- Files: `portal/sql/179-inbox-letters.sql` (`ix_letters`, `ix_tasks`, `ix_links`, `ix_reads`, `ix_settings`, no grants; `ix_home`, `ix_save`, `ix_task_set`, `ix_status`, `ix_link`, `ix_delete`, `ix_settings_set`, `ix_read_begin`, `ix_read_finish`, `ix_role`; `ord_file()` also knows letter pages), `portal/functions/essay-coach/index.ts` (`inboxSystem`, `cleanInbox`, action `inbox`), `portal/inbox.html`, `inbox.js`, `inbox-i18n.js` (`ix_*`), `inbox.css` (`ix-`), `portal/config.js` (`FEATURES.inbox`, menu, `ixRole`/`ixAccess`, icon `inbox`), `portal/i18n.js` (`ix_title`, `tk_n_task_ix`), all portal pages (`config.js`/`i18n.js` versions). Tests `portal/tests/rls/179-inbox-letters.sql` (in run.sh), `portal/tests/functions/essay_coach_test.mjs`, `portal/tests/ui/check_inbox.py`.
- How to check: Office papers → Incoming letters → "Add a letter" → "Take a photo" of the two pages of the Agency's letter → "Read with Claude" → after 20–40 s the form is filled: check the yellow fields, choose a person for each task → Save. The letter opens with its tasks and dates; "Add to calendar" puts the holiday on the phone. The responsible deputy gets a notice and sees only that letter.

## 2026-12-21 (70): Report drafts with Claude — "Draft with Claude" in the report builder
**Live since 21 Dec 2026** (owner said publish): `portal/sql/178-report-drafts.sql` was run and the Edge Function `essay-coach` redeployed (version 3, action `report`). For a new copy: run 178 after 174/175 and deploy `portal/functions/essay-coach`.
- Owner's wish: drafts of the reports he writes again and again, from the real numbers in the portal, in Karakalpak, Uzbek, Russian or English. Four kinds: counselling work report (meetings, university applications, recommendation letters, new certificates, grade 11 readiness), career guidance for grades 10–11 (per class: chosen exam subjects, certificates, applications, meetings; where last year's graduates went), school key indicators (pupils by grade, graduates by year and what they do now, admissions by year with grant / contract / quota, valid certificates by subject and level) and the analysis of one paper test (points, bands, classes, parts, block subjects).
- Report builder → new report (or a draft) → "Draft with Claude": pick the kind, the period (this month, last month, since 1 September, other dates) or the test, the language and the model. "The numbers Claude gets" shows exactly what is sent. The draft (title, headings, paragraphs, lists) goes into the editor; where the document needs something the portal does not know (an event, a name, a date), Claude leaves "__" to fill. A report that already has text asks first: Replace, or Cancel = add the draft below. Then edit, sign and send as before.
- Privacy: only numbers, class names ("10-A"), subjects and countries are sent; never a pupil's or teacher's name, birth date or phone (`rd_facts()` is the one place that decides; the table `rd_runs` keeps what was sent, no grants).
- Same people and limits as the essay coach: counsellors and admins only; a daily count of its own (`ec_settings.day_n`), the monthly money limit is shared with essays and matches. Sonnet costs about 4–6 cents per draft, Haiku about 1 cent.
- Files: `portal/sql/178-report-drafts.sql` (`rd_runs`; `rd_facts`, `rd_subj`, `rd_cert_kind`, `rd_begin`, `rd_finish`, `rd_me`, `rd_preview`, `rd_day_left`), `portal/functions/essay-coach/index.ts` (`reportSystem`, `reportText`, `cleanReport`), `portal/report-draft.js` (new, `RDX`), `portal/report-draft-i18n.js` (new, `rd_*`), `portal/reports.js` (button `#eDraft`), `portal/reports.css` (`rdx-`), `portal/reports.html` (versions). Tests: `portal/tests/functions/essay_coach_test.mjs`, `portal/tests/ui/check_report_draft.py`.
- How to check: Reports → New report → "Draft with Claude" → "Career guidance, grades 10–11", "Since 1 September", O‘zbekcha → open "The numbers Claude gets" → "Write the draft" → after 30–60 s the text is in the editor; fill the "__" blanks, choose who accepts it, sign and send.

## 2026-12-21 (69): Question bank — reading texts up to 6,000 characters
**Live since 21 Dec 2026** (owner said go ahead: `portal/sql/177-qb-passage-length.sql` was run). For a new copy: run 177 (replaces nothing).
- A reading text may now be 6,000 characters long (was 3,000). The national certificate language samples have story and novel extracts of 5,000–6,000 characters; they had been split into parts, and a question linked to one part showed the student only that part. The split texts were joined back into one text each, and their questions point to it again.
- Paper booklets need no change: a text is printed paragraph by paragraph and runs on into the next column.
- Files: `portal/sql/177-qb-passage-length.sql`, `portal/bank.js` (text editor `maxlength` 6000), `portal/bank.html` (`bank.js?v=`).
- How to check: Question bank → a subject with reading texts → edit a text: it takes up to 6,000 characters; a question of the Russian sample (Turgenev, "Бирюк") shows the whole story.
## 2026-12-21 (68): Solutions for the paper tests — Claude solves and explains every question; a Solutions paper next to the keys
**Live since 21 Dec 2026** (owner's yes): `portal/sql/176-qb-explain.sql` was run (pg_cron `qb-xpl-tick` every 5 minutes), the Edge Function `qb-rate-claude` was redeployed (version 7, actions `xsubmit` / `xcollect`). Solutions start with the next test that is made; tests made before can be filled with the button on the test page.
- Owner's wish: when a test is made, a separate Solutions paper comes with it (printing it is the owner's choice), and students see the same explanations on their page.
- Making a test (school or guest school) queues its questions. Every 5 minutes the timer sends the queue to Claude (Message Batches, half price; usually ready within an hour). Claude solves the question itself, then writes 2–6 sentences in the question's language (Karakalpak / Uzbek / Russian), with steps and $formulas$ for calculations. It never names a letter, because every booklet has the options in its own order.
- The database compares Claude's answer with the key: only when they are the same and Claude is sure is the explanation kept for printing and students ("ok"). Otherwise the question is "flagged": nothing is printed or shown, and the test page lists the bank numbers so an admin can check the key (the existing "mistakes after a test was made" card fixes a test). So the same job also checks the answer keys of every test.
- Test page (bank.html#tests/<id>): new row "Solutions" with how many questions have a checked explanation, how many are on the way, the flagged numbers (each opens the question) and "Ask for the other N". The paper: one part per booklet, each question with this booklet's letter and the right option, then the explanation; flagged or picture questions print the letter only.
- Student page, tab "Paper tests": under each wrong answer, "Why:" with the explanation (only "ok" ones, only when the results are published, same people as before: `qx_student_explain`).
- Money: model Sonnet 5.5 by default (better explanations; about 1 cent a question), limit $30 a month for solutions (`qb_xpl_set(on, model, cap)` in the SQL Editor; the AI tab can get a card later). Prices are `qb_rcl_price()` of sql/173.
- Files: `portal/sql/176-qb-explain.sql` (`qb_xpl`, `qb_xpl_queue`, `qb_xpl_batches`, `qb_xpl_settings`, no grants), `portal/functions/qb-rate-claude/index.ts` (`xplSystem`, `xplUser`, `xplParse`, `xsubmit`, `xcollect`), `portal/bank-paper.js` (kind `solutions`, words `sol`/`ans`/`solp`/`nosol`/`void`), `portal/bank-tests.js` (`solLine`), `bank-i18n.js` (`qb_xs_*`), `bank.css`, `portal/student-qx.js` (`EX`, label `sqx_why`), `records.css`. Tests `portal/tests/functions/qb_explain_test.mjs`, `check_bank.py` (Solutions paper), `check_student_qx.py`.
- How to check: make a test → its page shows "Solutions: 0 of N … on the way" → about an hour later the numbers fill in → open Solutions → each booklet lists the letters and explanations. Publish the results → a student's page shows "Why:" under wrong answers.

## 2026-12-21 (67): University match — Claude sorts a student's applications into safety / match / reach (student page tab "Match")
**Live since 21 Dec 2026** (owner said publish: `portal/sql/175-uni-match.sql` was run, the Edge Function `essay-coach` redeployed with the match job, then merged). For a new copy: run 175 after 174 (it replaces `ec_month_spent()` of 174) and deploy `portal/functions/essay-coach`. Note: on 21 Dec all 52 saved applications were last year's results (enrolled / rejected), so the tab says "no open applications" until this year's applications are added on the Universities page.
- Same people as the essay coach: counsellors and admins only, same daily and monthly limits (each kind has its own daily count, the money limit is shared).
- New tab "Match" next to "Essay" on a student's page. "What Claude sees" lists exactly what is sent: grade, valid certificates (IELTS, SAT, national certificates with level), journal averages per subject (out of 10, subjects with 3+ marks) and every open application with the requirements from your university list (IELTS/SAT minimum, tests text, languages, scholarship, cost, note, deadline). Never the student's name.
- "Sort the list" (feedback language + model like the essay coach): a mix of Safety / Match / Reach / Not enough info, a summary of the whole list, and one card per application with the reason, what is missing, the next step (with a date when there is a deadline) and the value in the tracker now. Claude is told never to guess a cutoff that is not in your list: those become "Not enough info".
- Claude only proposes. "Save to tracker" (one) or "Save all" writes the category into the application (`uni_applications.category`, the same column the Universities page uses; its guard and audit log run as usual).
- Files: `portal/sql/175-uni-match.sql` (`um_runs` no grants; `um_facts`, `um_begin`, `um_finish`, `um_home`, `um_apply`, `um_day_left`), `portal/functions/essay-coach/index.ts` (`matchSystem`, `matchText`, `cleanMatch`), `portal/student-match.js` (new, `UMX`), `essay-i18n.js` (`um_*`, `sp_tab_match`), `essay.css` (`um-`), `student.js`, `student.html`. Tests `portal/tests/functions/essay_coach_test.mjs`, `portal/tests/ui/check_student_match.py`.
- How to check: open a student who has applications on the Universities page → tab "Match" → open "What Claude sees" → "Sort the list" → the cards appear in 10–40 s → "Save all" → the Universities page shows the same categories.

## 2026-12-21 (66): Essay coach — Claude's feedback on application essays (student page tab "Essay")
**Live since 21 Dec 2026** (owner said publish: `portal/sql/174-essay-coach.sql` was run, the Edge Function `essay-coach` deployed with "Verify JWT" OFF, `FEATURES.essay` = true, `config.js?v=` bumped on all portal pages). For a new copy: run `portal/sql/174-essay-coach.sql` (replaces nothing) and deploy `portal/functions/essay-coach` (it uses the `ANTHROPIC_API_KEY` secret the assistant already has).
- Owner's decision (21 Dec 2026): only counsellors (`cns_staff`) and admins use it; students do not see the tab yet. Opening it to students later = a small change in `ec_can()` + a daily limit per student.
- New tab "Essay" on a student's page (studying pupils only): pick one of the student's university applications (or none), paste the essay question, the word limit and the essay (live word count, red when over the limit), choose the feedback language (English, Karakalpak, Uzbek, Russian) and the model (Haiku: fast, about 0.2 cents; Sonnet: deeper, about 3 cents), press "Check the essay". The unsent form is kept on the device until a check succeeds.
- The result: a score out of 25 (5 parts: answers the question, specific story, structure, own voice, language, each 1–5) with the change against the previous draft of the same question, whether it answers the question, what works, the 3 things to fix first with a next step each, notes pinned to the exact phrases in the essay (click a note to jump to it), and questions for the next draft. Buttons: copy as text for the student (Telegram), print, check a new draft (fills the form with this essay), delete (asks first).
- Claude coaches and never rewrites the essay. It gets only the essay, the question, the word limit and the university/programme, never the student's name. Essays and feedback stay in our database (`ec_reviews`, no grants: only the `ec_*` functions read it).
- Limits (admins change them in "Settings" at the bottom of the tab): 40 checks per counsellor per day, $5 per month for everybody together; prices only in `ec_price()`.
- Files: `portal/sql/174-essay-coach.sql`, `portal/functions/essay-coach/index.ts`, `portal/student-essay.js` (new, `ECO`, loaded before student.js), `portal/essay-i18n.js` (`ec_*`), `portal/essay.css` (`ec-`), `portal/student.js` (tab), `portal/student.html`, `portal/config.js` (switch). Tests `portal/tests/functions/essay_coach_test.mjs`, `portal/tests/ui/check_student_essay.py`.
- How to check: after switching on, open a student of grade 10–11 as a counsellor → tab "Essay" → paste an essay of a few paragraphs → "Check the essay" → the result opens in 10–40 seconds; "Earlier checks" lists it; a teacher who is not a counsellor sees no tab.

## 2026-12-21 (65): AI tab — "Difficulty by Claude" card (control the Claude rating from the portal)
**Live since 21 Dec 2026** (owner said publish; `portal/sql/173-qb-rcl-panel.sql` was run and the Edge Function `qb-rate-claude` deployed). For a new copy: run `portal/sql/173-qb-rcl-panel.sql` (replaces `qb_rcl_pick` and `qb_rcl_call` of 172; the timer `qb-rcl-collect` becomes `qb-rcl-tick`; re-run 173 after 172), then deploy the Edge Function `qb-rate-claude` from `portal/functions/qb-rate-claude/index.ts` (Verify JWT OFF).
- New card in the AI tab (admins only): tiles Rated / In progress / Left / Spent (with the dollar limit as a bar), a progress bar, the easy/medium/hard split of Claude's levels with the DTM target marks at 30 % and 80 %, a table by subject and the recent batches (time, size, model, rated / not rated, cost, the error of a failed batch).
- "Rate questions" opens a window: subjects (with how many are left in each), how many (500 / 2,000 / 5,000 / all), model (Haiku 5.5 recommended, Sonnet 5.5 sharper and about 20× the price, each with its price per 1,000 questions), a spending limit in dollars, and a live estimate of questions, cost and time. A limit at or under what is already spent is refused.
- "Stop sending" (batches already running finish), "Cancel running" (asks first; what Claude finished is kept, the rest can be sent again), "Refresh" (collects at once). The card reloads itself every 15 s while work runs, every minute otherwise, and keeps its place over the tab's 30-second redraw.
- How it works: the page only calls `qb_rcl_panel` / `qb_rcl_start` / `qb_rcl_stop` / `qb_rcl_refresh`. The timer `qb_rcl_tick()` (pg_cron every 5 minutes, and once at Start) collects finished batches and sends the next portion of up to 5,000 questions while some are left and the money spent is under the limit; it stops with "limit reached" when the limit is hit. Prices live only in `qb_rcl_price()` (Batch API: Haiku 5.5 $0.05 / $0.25, Sonnet 5.5 $1 / $5 per million tokens, checked 20 Dec 2026). Only ordinary A–D questions are rated (not the national-certificate match/write/essay kinds), never pictures.
- The Edge Function takes `subjects` and a new `cancel` action. The API key still never leaves Supabase.
- Files: `portal/sql/173-qb-rcl-panel.sql`, `portal/functions/qb-rate-claude/index.ts`, `portal/bank-ai-claude.js` (new, `ACL`), `portal/bank-ai.js` (slot + mount), `bank-i18n.js` (`qb_acl_*`), `bank.css` (`qb-acl-`), `bank.html`, test `portal/tests/ui/check_bank_claude.py`.
- **How to check:** Question bank → AI tab: the card shows the numbers of the 100-question test. Press "Rate questions", choose Law and 500, keep the limit at $10, press Start: "In progress" shows 500 and the first batch appears in Recent batches; within about half an hour it turns into "rated" with its cost.

## 2026-12-20 (64): Question bank — Claude rates the difficulty through the API
**Live since 20 Dec 2026** (`portal/sql/172-qb-difficulty-claude.sql` was run; Edge Function `qb-rate-claude` deployed with Verify JWT OFF). Test of 100 questions done; the full run waits for the owner's go-ahead.
- Edge Function `portal/functions/qb-rate-claude`: sends questions to Claude Haiku 5.5 with the Message Batches API (half price), using the `ANTHROPIC_API_KEY` secret the website assistant already has (the key never leaves Supabase). Claude sees the subject, reading text, question, options and the right answer, and answers LEVEL 1–5 with the same DTM checklist as the local AI. 1–2 easy, 3 medium, 4–5 hard, `diff_by = 'claude'` (above `ai`, below real answers and teachers).
- Called only through `qb_rcl_call('submit', '{"n": 100}')` / `qb_rcl_call('collect')` in the SQL Editor (secret `cron_secrets` 'qb_rate', never shown); pg_cron `qb-rcl-collect` collects finished batches every 10 minutes. A rated question's waiting local-AI rating job is removed. A question with no readable level is sent again next time.
- The local-AI rating queue (170) was paused so the two don't do the same work.
- Test (100 questions): 98 rated; 37 % easy, 40 % medium, 23 % hard; about 50,000 input and 20,000 output tokens, under 1 US cent. Haiku 5.5 does not accept `temperature` and thinks before answering, so `max_tokens` is 1024.
- **How to check:** in the SQL Editor `select * from qb_rcl_batches order by created_at;` (tokens, saved, failed, note) and `select difficulty, count(*) from qb_questions where diff_by = 'claude' group by 1;`.
## 2026-12-20 (63): Question bank: National certificate questions (step 1)
**Live since 20 Dec 2026** (owner said go ahead; ran `portal/sql/171-qb-national-cert.sql` (replaces `qb_set`, `qb_list`, `qb_nokey_count`, `qb_ai_jobs_need_key` of 139 and `qb_spot_next` of 127: re-run 171 after any of them).
- The Questions tab gets a switch **DTM | National certificate** next to the subject. DTM stays exactly as it is.
- National certificate places are `qb_topics` with level `c` (1–45). Tests (`qx_`/`gx_`) only take places of level m/b, so a certificate question can never reach a DTM booklet; a trigger (`qb_kind_guard`) also refuses a non-A–D question on a DTM place.
- Four kinds of task (`qb_questions.kind`): **A–D**, **matching (A–F, six options)**, **written answer** (no options; key in `key_text` = parts a and b, b may be empty) and **essay** (a teacher marks it; no key needed). `qb_questions.points` = points of the task (comma or point both accepted on the page).
- Saving on certificate places goes through the new `qb_save_kind`; the DTM editor (`qb_save`) is unchanged. `qb_has_key(kind, answer, key_text)` is the one rule for "has a key" (approving, the no-key list and count, the table check).
- The AI answer check, the AI key proposals and the key spot-check only take A–D questions.
- Editor: a new question takes the usual kind of its place (1–32 A–D, 33–35 matching, 36–45 written; place 45 of a language subject = essay); switching the kind keeps what was typed.
- Files: `portal/sql/171-qb-national-cert.sql`, `portal/bank.js` (`QB_NC`, `kindOf`, `hasKey`, `defKind`, `editC`, card), `bank-i18n.js` (`qb_ex_*`, `qb_k_*`, `qb_c_plan_p`), `bank.css` (`.qb-o.six`, `.qb-kd`, `.qb-pts`, `.qb-wk`), tests `tests/rls/171-qb-national-cert.sql`, `tests/ui/check_bank_cert.py`, `tests/run.sh`.
- Next steps (one at a time, each after the owner says yes): the 45-place plans per subject, loading the 11 official sample tests (with their Russian versions linked), then certificate booklets, answer sheets with number boxes, typing in written answers and essay scores, results.
- **How to check:** after running 171: Question bank → Questions → **National certificate**; as an admin add a place (e.g. 33 "Sample"), then **New question** → the kind is Matching with six options A–F. A written-answer question without part a is refused unless "No answer key yet" is ticked. Switch back to **DTM**: everything as before.

## 2026-12-20 (62): Question bank — the local AI rates how hard each question is
**Live since 20 Dec 2026** (`portal/sql/170-qb-difficulty-ai.sql` was run; replaces nothing). Computers start rating after the update to bridge 2.9 from the AI tab.
- Why: 84 % of approved questions only had the "rule" level of 165 (a guess from the look: length, numbers, lists), so the 30/50/20 mix of a DTM test (167) rested on weak labels. No test has been scanned yet, so real answers (166) cannot help.
- New queue `qb_rate_jobs` (no grants) worked by the local-AI computers in the same short-jobs lane as topic tagging (topics first, then ratings). The model (default qwen3.5:9b, `qb_rate_settings`) reads the subject, the reading text if any, the question and options — **never the key** — and answers LEVEL 1–5 against a fixed DTM checklist (steps, grade of the knowledge, format, how close the wrong options are), without thinking. 1–2 = easy, 3 = medium, 4–5 = hard → `qb_questions.difficulty`, `diff_by = 'ai'`.
- Order of trust: teacher > data (real answers, 166) > claude > ai > rule. The AI only changes levels that are `rule` or `ai`; 166 still overwrites `ai` once 20+ students answered; the weekly rule refresh touches only `rule`. Questions with a picture are left out (the model cannot see it).
- AI tab: new row "How hard each question is (AI rating)" in the Queue card (progress, failed, the easy/medium/hard share of the AI levels, Start/Stop, empty) and a third kind "Rate the difficulty" in "Add work" (per subject, 200 / 1,000 / 5,000 / all; approved questions first). Setting "Only topic tagging" is now "Only short jobs (topics, difficulty)".
- Bridge 2.9: `rate()`, `claim_rates()`, `claim_short()`; answers go to `qb_rate_finish`.
- Files: `portal/sql/170-qb-difficulty-ai.sql`, `_src/tools/ai-bridge/qb_bridge.py` (+ `test_bridge.py`), `portal/bank-ai.js`, `bank-i18n.js` (`qb_rt_*`), `bank.css`, `bank.html`, test `portal/tests/ui/check_bank_ai.py`.
- **How to check:** after running 170, AI tab → Add work → "Rate the difficulty" → Mathematics, 200 → the new row shows 200 waiting; update the MacBook to 2.9; a few minutes later the row counts rated questions and shows the easy/medium/hard share. In the SQL Editor: `select difficulty, count(*) from qb_questions where diff_by = 'ai' group by 1;`.

## 2026-12-20 (61): Question bank: "other language" button on every card, maths twins
**Live since 20 Dec 2026** (`portal/sql/169-qb-twins-links.sql` was run; needs 168, replaces nothing).
- A bank card whose question has a twin shows **"Qaraqalpaqsha nusqası: № …"** / **"O‘zbekcha nusxasi: № …"**; tapping it opens the twin in a window (text, options, key) with Approve / To fix. Only twins you may see (`qb_can`).
- Translations (`tr-kaa:<id>`, `tr-uz:<id>`) now take the `twin_key` of the question they were translated from: trigger `qb_twin_tr` for new ones, `qb_link_twins()` (SQL Editor, no grants) for old ones. It also pairs maths questions from different booklets that have the same numbers/formulas and options (the Uzbek row takes the Karakalpak key, as in 168). Now 3,916 maths pairs and 752 Law pairs.
- Files: `portal/sql/169-qb-twins-links.sql` (`qb_twin_tr`, `qb_link_twins`, page `qb_twins(ids)`), `portal/bank.js` (`twins`, slot `.qb-twb` in `card`), `bank-i18n.js` (`qb_tw_btn`, `qb_tw_t`), `bank.css`, test `check_bank.py`.
- **How to check:** Question bank → Mathematics → Approved: a card shows the other-language button at the top right; tap it and the twin opens.

## 2026-12-20 (60): DTM question bank — Karakalpak and Uzbek twins
**Live since 20 Dec 2026** (`portal/sql/168-qb-twins.sql` was run; replaces nothing).
- New column `qb_questions.twin_key`: the Karakalpak and Uzbek versions of one question share it. Booklet numbers stay as they are (they match the printed papers). New questions get it by themselves from `import_key` without `-kaa`/`-uz` (trigger `qb_twin_fill`); old questions from different printed booklets were matched by hand in the SQL Editor (59 Law pairs; the pairs are not kept in git).
- `qb_twin_gaps(subject)`: approved questions whose twin in the other language is missing or not approved.
- Law: the one Uzbek question with no Karakalpak version was translated; now 746 approved in each language, every one with its twin.
- **How to check:** signed in as an admin, `select * from qb_twin_gaps('huq');` gives no rows. In the SQL Editor (no login) count directly: approved `huq` questions with no approved twin in the other language = 0 for both languages.

## 2026-12-20 (59): AI chat: new look, quick questions, it can do things, tappable question numbers
- **Look:** Telegram-like: a big chat window, your messages on the right (teal), answers on the left, times on every message.
- **Quick questions** above the box: questions without a topic, questions waiting for a teacher, queues, by subject, "what next?" (one tap sends it).
- **It can do things:** the model may answer with an action (a fixed list: add to / start / stop / empty the topic queue, add answer checks, empty the check queue, re-check the unanswered, pause / resume a computer, open a list). It shows as a card with a **Run** button; nothing happens until the admin presses it (emptying a queue asks once more), and it runs with the admin's own rights. Anything not on the list stays plain text.
- **Tappable numbers:** #12345 in an answer opens that question in a window (text, options, key, place, topic) with Approve / To fix.
- The chat already remembers the conversation (the last 20 messages go to the model with each new one).
- Files: `portal/sql/166-ai-chat-actions.sql` (replaces `qb_ai_chat_facts` of 165: question numbers of the work lists + the action list; new `qb_one(id)` with `qb_can`), `portal/bank-ai-chat.js` (`fmt`, `parse`, `card`, `runAct`, `showQ`, `QUICK`; done actions in localStorage `kq-ai-chat-done`), labels `qb_ach_*`, styles `qb-ach-`.
- **How to check:** AI tab → chat → tap "Questions without a topic"; ask "add 200 Physics questions to the topic queue": a card with Run appears; tap a #number in an answer. Test `check_bank_ai.py`.

## 2026-12-20 (58): The AI chat knows the question bank (live numbers)
- Every chat message now reaches the model together with a short text of LIVE NUMBERS about the bank: per subject (questions, approved / draft / to fix, no answer key, languages, with a topic and %, curriculum topics with no question), the AI answer check, the topic queue, the computers and the paper tests. So "how many Physics questions still have no topic?" gets a real answer.
- Numbers only: never question text, answers, names of people or anything about students. The saved chat keeps the admin's own words; the numbers are added only in what goes to the model. No bridge update needed (works with 2.8).
- Files: `portal/sql/165-ai-chat-facts.sql` (`qb_ai_chat_facts()`, no grants; replaces `qb_ai_chat_claim` of 164: re-run 165 after 164).
- **How to check:** AI tab → chat → ask "Fizikada nechta savolga mavzu qo'yilgan?": the answer gives the same number as the Topics tab.

## 2026-12-20 (57): Chat with the school's own AI (admins, AI tab)
- Question bank → AI tab → card **"Chat with the AI"**: an admin writes a message, the model on the school computer (qwen3.5 / phi4) answers; the answer appears while it is written. Model choice, "Think first (slower)", Stop, Clear (asks first). Free, nothing leaves our own computers; it can be wrong.
- Admins only (owner's choice); each admin sees only their own chat. Works also while the computer is paused for bank work. A question nobody picks up in 3 minutes is closed with "the computer did not answer".
- The computer asks for new messages every ~1.5 s only while the chat is open, otherwise every ~15 s.
- Files: `portal/sql/164-ai-chat.sql` (tables `qb_ai_chat`, `qb_ai_chat_state`, no grants; page `qb_ai_chat_list/_send/_stop/_clear`, bridge `qb_ai_chat_claim/_put`; replaces nothing), `_src/tools/ai-bridge/qb_bridge.py` 2.8 (`chat_loop`, `chat_answer`), `portal/bank-ai-chat.js` (`ACH`, labels `qb_ach_*`, styles `qb-ach-`).
- **How to check:** update the computer to 2.8 (Update button), open the AI tab, write "Salem" and press Enter: the answer comes in a few seconds. Tests `test_bridge.py` (chat), `check_bank_ai.py`.

## 2026-12-20 (56): AI bridge 2.7: a computer can do topic tagging and answer checks together
- AI tab → computer card → **Settings** → "What this computer does": **Both, in turn** (default: N topic jobs, then one answer check, and so on; "Topics per one check", default 20), **Only topic tagging**, **Only answer checks**. When one kind has no work, the other is taken in full.
- Before 2.7 the bridge did topic jobs only, as long as there were any.
- Files: `portal/sql/163-ai-mix.sql` (replaces `qb_ai_clean_settings` of 145: keys `mix`, `mix_n`; re-run 163 after 145), `_src/tools/ai-bridge/qb_bridge.py` 2.7 (`claim_work`, `claim_tags`, `claim_checks`), `bank-ai.js` settings dialog, labels `qb_ai_mix*`.
- **How to check:** update the computer to 2.7 (Update button); with both queues filled the log shows "took 20 topic-tagging jobs", then "took 1 new jobs", in turn. Tests `test_bridge.py` (mix), `check_bank_ai.py`.

## 2026-12-20 (55): Topic tagging: empty the queue
- AI tab → Queue → row "A topic on every question" → **Empty the queue** (asks first): removes every waiting/taken topic job. Topics already chosen stay; questions can be added again with "Add work".
- Why: the old Start button (an earlier copy of the page) put all ~21,000 questions in at once, and there was no way to take them out.
- Files: `portal/sql/162-qb-tag-clear.sql` (`qb_tag_clear()`, admins; replaces nothing), `bank-ai.js` (`#aiTagClr`), labels `qb_ai_tag_clr_q`/`qb_ai_tag_cleared`.
- **How to check:** press it, say yes: "waiting" in the row goes to 0; the MacBook drops the jobs it held. Test `check_bank_ai.py`.

## 2026-12-20 (54): Topic tagging moved to the AI tab (one place for all AI work)
- Owner: the AI work should be in ONE place. The "A topic on every question" card left the Topics tab (which now only shows the topics and how many questions each has).
- AI tab → **Queue** card: a row "A topic on every question" (model, waiting, tagged / all, failed, running or stopped) with a Start / Stop button.
- AI tab → **Add work**: first choose the kind of work, "Check the answer" (as before) or "Tag the topic" (subjects + how many; only questions without a topic, never twice; the tag queue is switched on by itself).
- Files: `bank-ai.js` (`aiAdmin` tag row `.qb-ai-tagq`, `#aiTagOn`; `aiQueueDlg` radio `kind`, `qb_tag_add` per subject), `bank-topics.js` (card removed), labels `qb_ai_kind*`, `qb_ai_tag_added`, `qb_ai_tagline`. No SQL.
- **How to check:** Question bank → AI → Queue shows the topic row; Add work → Tag the topic → Maths, 200 → Save: the topic row's waiting number grows. Tests `check_bank_ai.py`, `check_bank_topics.py`.

## 2026-12-20 (53): DTM tests — easy, medium and hard in every version (step 3)
**Live since 20 Dec 2026** (`portal/sql/167-dtm-level-mix.sql` was run; it REPLACES `qx_make` and `gx_make` of 127: re-run 167 after 127).
- Every part of a test now aims at 30 % easy, 50 % medium, 20 % hard questions (30 places = 9/15/6, 10 places = 3/5/2), for school tests AND other schools' tests. `qx_level_plan` shares the places out by chance; `qx_pick` picks one question per place: a reading text already begun, then a question not yet in this test (the versions still differ), then a level whose share is not used up, then the planned level, then the least used.
- The topic plan always comes first, so with a small bank the mix is the best the bank allows. Checked on the live bank: Biology / Maths / History give exactly 9/15/6 and 3/5/2 in all 4 versions; Law (about 7 approved questions per place) gives 6–9 easy, 5–6 hard.
- Levels come from 165 (first guess) and 166 (real answers). `qx_level_mix(items)` counts the levels of a frozen booklet.
- Nothing changes on the pages; tests made before today keep their questions.
- **How to check:** run `portal/tests/rls/167-dtm-level-mix.sql` in the SQL Editor (it only reads) and look at the easy/medium/hard numbers per version.

## 2026-12-20 (52): Question bank — difficulty from real answers (step 2)
**Live since 20 Dec 2026** (`portal/sql/166-qb-difficulty-data.sql` was run; the owner approved it).
- Every night at 02:30 Tashkent (pg_cron `qb-stats-refresh`) `qb_stats_refresh()` reads all scanned answer sheets (school tests and other schools' tests) and keeps, per bank question, in `qb_stats` (no grants, no names): how many students had it, how many got it right, how many left it blank, `p` (share right) and `d` (strong 27 % minus weak 27 %).
- From 20 students on, the level comes from the answers (`diff_by = 'data'`): more than 70 % right = easy, less than 30 % = hard, else medium. A level set by a teacher is never changed.
- From 30 students on, a question that strong students get wrong more often than weak ones (`d` below 0) gets a "needs checking" line ("Kilti durıs pa?") in the bank: that is usually a wrong key or two right options.
- Cancelled questions and parts a student did not sit are not counted; blank answers count as wrong (as in the DTM). No results are scanned yet, so nothing has changed so far.
- **How to check:** run `portal/tests/rls/166-qb-difficulty-data.sql` in the SQL Editor: it builds a pretend test with 40 sheets, shows easy / medium (flagged) / hard, and rolls everything back. After real tests: `select * from qb_stats order by seen desc limit 20;`.

## 2026-12-20 (51): Question bank — difficulty levels (step 1)
**Live since 20 Dec 2026** (`portal/sql/165-qb-difficulty.sql` was run; the owner approved the new columns).
- Every bank question now has a level: `difficulty` 1 easy / 2 medium / 3 hard, and `diff_by` = where it came from (`rule` now; later `claude`, `data` from scanned answers, `teacher`).
- First guess (`qb_diff_score`): lists of statements, matching options, long text, "which is NOT", long options, many numbers, a picture or reading text. Inside each subject the lowest 30 % are easy and the highest 20 % hard (`qb_diff_refresh`, pg_cron `qb-diff-refresh` Sun 03:40 Tashkent; it never touches levels from claude/data/teacher). New questions get a rough level at once (trigger `qb_diff_new`).
- The guess works well for Law and History (statement lists, matching); for Maths and Physics it is weak, because a short problem can be hard. Step 2 (real answers from scanned sheets) will correct it.
- Nothing on the pages yet; the test builder does not use the level yet (step 3).
- **How to check:** SQL Editor: `select t.subject, q.difficulty, count(*) from qb_questions q join qb_topics t on t.id = q.topic_id where q.status <> 'out' group by 1, 2 order by 1, 2;` shows about 30 / 50 / 20 % per subject.
## 2026-12-20 (50): Topic tagging: add work in portions
- Topics tab → card "A topic on every question" → admins choose a subject (or all) and how many questions (200 / 1,000 / 5,000 / all) and press **Add to the queue**. Works while the queue is running; questions already waiting or done are never added twice, failed ones are added again; a portion of "all subjects" is mixed over the subjects.
- **Start** now only switches the queue on (it no longer puts every question in at once); a line reminds when there is work but the queue is stopped.
- Files: `portal/sql/161-qb-tag-add.sql` (`qb_tag_add(subject, n)`, admins; replaces nothing), `bank-topics.js` (`#tgAs`, `#tgAn`, `#tgAdd`), labels `qb_tg_add`/`_alls`/`_n`/`_nall`/`_added`/`_hint`.
- **How to check:** choose Maths and 200 → Add: the queue number grows by 200 and the message says how many are left. Test `check_bank_topics.py`.

## 2026-12-20 (49): AI bridge 2.6: topic answers read more reliably
- Bridge 2.5 lost the topic when the model wrote "TOPIC 5", "Topic 5 — …" or "topic number 5" (only "TOPIC: 5" was read); 2.6 reads these too (still only a number from the list).
- A model (or an older Ollama) that cannot switch thinking off answered every topic job with an error; 2.6 asks once more without that setting.
- sql/160 is live (20 Dec 2026): 1,368 one-topic questions filled, 200 questions queued as a trial.
- **How to check:** Question bank → AI → the MacBook card offers "Update" to 2.6; after it, the MacBook log shows "topic of question …: N".

## 2026-12-20 (48): Question bank: a topic on every question, by the local AI (Topics step 3)
Live since 20 Dec 2026 (trial of 200 first).
- Every bank question gets ONE curriculum topic, chosen among the topics of its place. Questions whose place has one topic get it at once (about 1,360); the other ~21,200 go to a new **tag queue** that the local-AI computers work through (qwen3.5:9b, without thinking: a few seconds a question, ~18 h of MacBook time in all, no API money).
- Topics tab: a card **"A topic on every question"** with progress (whole bank and the chosen subject, queue, failures), **Start / Stop** for admins; every topic in the tree shows how many questions it has.
- The existing answer-check queue is not touched (own table and functions). While tagging is on, the bridge takes tag jobs first; Stop gives the computers back to the answer check.
- A question moved to another place, or a topic removed from its place, loses a topic that no longer fits.
- Files: `portal/sql/160-qb-topic-tags.sql` (columns `qb_questions.mz_id`/`mz_by`, triggers `qb_mz_fit`/`qb_mz_unlinked`, tables `qb_tag_jobs`/`qb_tag_settings` (no grants), `qb_tag_start`, `qb_tag_pause`, `qb_tag_claim`, `qb_tag_finish`, `qb_tag_stats`, `qb_mz_qcounts`; replaces nothing), `_src/tools/ai-bridge/qb_bridge.py` 2.5 (`tag()`, files `tag_*.json`), `bank-topics.js` (`tagCard`), `bank-i18n.js` (`qb_tg_*`), `bank.css` (`.qb-tg*`, `.qb-mz-qn`).
- **How to check:** Question bank → Topics → the card shows 0 %; press Start: questions of one-topic places are filled at once, the rest are queued; the MacBook log shows "topic of question …" lines; the percentage grows.
  Tests: `python3 _src/tools/ai-bridge/test_bridge.py`, `python3 portal/tests/ui/check_bank_topics.py`.

## 2026-12-20 (47): Leftovers removed from the portal
**Live since 20 Dec 2026** (no SQL, nothing deleted from the database; the owner approved merging).
- Step 4 of the portal plan. Page code of features that had been switched off for good is gone: the old university applications tracker (admin tab "Applications", its dialog, the student dashboard card, the "Apps" column), the SAT / IELTS tiles and fields (dashboard, People table, edit dialog), the admin "Overview" tab, and the login-page line about applications. Switches `applications`, `scores`, `overview` and `storage` left `FEATURES`.
- The admin page now opens on People; the People tab still shows the number of accounts waiting for approval (`renderPendingDot` in admin.js).
- Kept on purpose: the Lessons library (`FEATURES.lessons`, off), `storage.html` (12 lines that send old links and bookmarks to Control panel → Storage), and the database tables (`applications`, `profiles.sat_score`/`ielts_score`): the data is still there. The university tracker (Universities) replaced the old applications tracker; certificates replaced the score fields.
- Files: `portal/admin.html`, `admin.js`, `dashboard.html`, `dashboard.js`, `index.html`, `login.js`, `config.js`, `style.css`; `?v=` bumped on every portal page.
- **How to check:** Admin panel opens on People with no Overview or Applications tab; editing a person shows name, class and role only; the dashboard and login page look as before.
  Test: `python3 portal/tests/ui/check_pages.py`.

## 2026-12-20 (46): Question bank: every test place linked to its topics (data only)
**Live since 20 Dec 2026** (no code, no new SQL file; rows loaded from the SQL Editor).
- The owner asked Claude to do the matching himself because teachers cannot: all 323 places of 9 subjects (Maths, Physics, Chemistry, Biology, English, History, Mother tongue, Russian, Law) are linked to their topics (1,205 links) and marked confirmed. The 140 Maths proposals were confirmed too.
- Gaps filled with new topics written for this school (source `kegeyliqm` in `qb_curriculum`): Maths section "Statistics, probability and units" (6 topics, for M3 and M4) and a Law tree (13 sections, 49 topics; the source list had no Law).
- Teachers can still change any link on Topics → Test places (× / Add topic).
- **How to check:** Question bank → Topics → any subject → "Test places": no place says "No topic linked yet" and no dashed proposals are left.


## 2026-12-20 (45): Question bank: test places linked to topics (Topics step 2)
**Live since 20 Dec 2026** (sql/159 run; 140 Maths proposals loaded for 38 places, waiting for the Maths teacher).
- Each place of a test (compulsory M1–M10, block B1–B30) is now linked to the curriculum topics its questions may come from. A link loaded by Claude is a **proposal** (dashed, "proposal") until the subject teacher or an admin confirms it; people can also add and remove links themselves.
- "Topics" tab: a switch **Topics / Test places**. Topics: each topic shows the places it belongs to (B12, M3; dashed = proposal), so topics no place uses stand out. Test places: every place with its topics, **Confirm (n)**, × to remove a link, **Add topic** (search in the tree). Teachers see and change only their own subjects.
- First proposals: Maths only (40 places), made by Claude from the place names; other subjects one at a time after the owner's yes. Two compulsory places (statistics/probability, units) have no matching topic in the list and stay empty.
- Files: `portal/sql/159-qb-topic-links.sql` (table `qb_topic_mz`, no grants, trigger `qb_topic_mz_guard` = same subject; `qb_mz_links`, `qb_mz_places`, `qb_mz_link_set`, `qb_mz_link_confirm`; replaces nothing), `bank-topics.js` (`placesView`, `addDlg`, tags in `tree`), `bank-i18n.js` (`qb_mz_*`), `bank.css` (`.qb-mz-tag`, `.qb-mz-p*`, `.qb-mz-c`, `.qb-mz-pick`), versions in bank.html.
- **How to check:** Question bank → Topics → Maths → "Test places": B12 shows "Kvadrat tenglamalar" and "Viyet teoremasi" as proposals; press Confirm: they turn solid. Back on "Topics" the two topics carry the tag B12.
  Test: `python3 portal/tests/ui/check_bank_topics.py`.


## 2026-12-20 (44): Question bank: "Topics" tab (list of curriculum topics, step 1)
**Live since 20 Dec 2026** (sql/158 run; 1,265 topic names loaded for 9 subjects and checked against the source list).
- The 1–30 "topics" of the bank are really the PLACES of a DTM part. This adds a second, finer layer: the curriculum as a tree (section → sub-section → topic), so that later every question can get its own topic, results can be shown per topic and practice can be done by topic.
- Step 1 (this entry) = the tree and a read-only tab **Topics** on the question bank page: subject list with the number of topics, the tree (sections fold open), "Open all" / "Close all", search (a hit inside a closed section opens it). Admins see every subject, teachers only their own.
- The topic names are NOT in this repository: they are loaded straight into `qb_curriculum` from the SQL Editor (first list: 9 subjects, 1,265 rows, from the topic lists of a public test-practice site; only the names, no questions).
- Next steps, each asked for first: links place ↔ topics, a topic on every question (local AI proposes, a teacher confirms), editing the tree in the page, Karakalpak names.
- Files: `portal/sql/158-qb-curriculum.sql` (table `qb_curriculum`, no grants; `qb_mz_list(subject)`, `qb_mz_counts()`; replaces nothing), `portal/bank-topics.js` (`viewTopics`, loaded before bank.js), `bank.js` (tab `topics`), `bank-i18n.js` (`qb_tab_topics`, `qb_mz_*`), `bank.css` (`.qb-mz-*`), versions in bank.html.
- **How to check:** Question bank → "Topics" → choose Biology: sections such as "Plant structure" open to their topics; type a word in "Search": only matching topics stay.
  Tests: `python3 portal/tests/ui/check_bank_topics.py` (also `check_bank.py`, `check_bank_spot.py`, `check_bank_ai.py`, which now count one more tab).

## 2026-12-20 (43): One box to check any school document
**Live since 20 Dec 2026** (no SQL; the owner approved merging).
- Step 3 of the portal plan. The certificate check page verify/ now has a second box, "Check another document": anyone types (or pastes the QR link of) the 12-sign code of a recommendation letter, an order, a maǵlıwmatnama or a portfolio, and the page finds which one it is and opens that document's own check page (verify/letter/, verify/order/, verify/spravka/, verify/portfolio/).
- It asks the four existing public check functions; nothing new leaves the database. Printed QR codes keep working as before. A certificate number typed there gets a note to use the form above. `verify/?doc=CODE` also works.
- Files: `_src/verifyhub.py` (new, `VH`, prefix `vh-`; a new kind = a row in `KINDS`), `_src/certverify.py` (adds `VH.block(i)` under the result box).
- **How to check:** open kegeyliqm.uz/en/verify/, type the code of any issued letter, order, maǵlıwmatnama or portfolio in the lower box: its own page opens with the result. A wrong code says "No document has this code".

## 2026-12-20 (42): Dashboard card "My sections"
**Live since 20 Dec 2026** (no SQL; the owner approved merging).
- Step 2 of the portal plan: under today's lessons and homework, every account now sees its menu groups as coloured tiles (Learning, Exams, Counselling & universities, …), each with its pages one tap away. Numbers of waiting work show on the pages and on the tile.
- Built only from the links already in the menu, so each role sees exactly what its menu has (orders and question bank appear for the teachers who have them).
- Files: `portal/dash-hubs.js` (new, `DHB`, prefix `dhb-`), `portal/dashboard.html` (`#hubCard`), `portal/dash-today.css` (styles), `portal/i18n.js` (`dhb_title`), `?v=` of i18n.js bumped on every portal page.
- **How to check:** open the dashboard as a teacher, a student and an admin: the "My sections" card shows the same groups as that person's menu.
  Test: `python3 portal/tests/ui/check_pages.py` (dashboard screenshots).

## 2026-12-20 (41): Question bank: "Needs checking" chip
**Live since 20 Dec 2026** (sql/157 run; 27 questions marked: 25 Law keys of medium confidence, 2 History).
- Some imported questions are live (or drafts) with a key that is very likely right but rests on one point a subject teacher should confirm (an article of a code, a date, an unconfirmed quote). Such a question now carries a short **"What to check"** line, apart from its source note.
- Question bank page: a new chip **"Needs checking N"** next to "No key"; each question in that list shows the reason and a **"Checked"** button. The line also goes away by itself when someone approves, rejects or sends the question to "fix", edits it, or changes its key.
- The line is written only by whoever loads questions (SQL Editor); pages can only read it and clear it, limited by `qb_can` like the rest of the bank.
- Files: `portal/sql/157-qb-needs-check.sql` (column `qb_questions.check_why`, trigger `qb_check_clear`, `qb_check_count()`, `qb_check_list()`, `qb_check_done()`; replaces nothing), `bank.js` (`CHECK`, chip `data-st="check"`, box `.qb-ckw`), `bank-i18n.js` (`qb_ck_*`), `bank.css`, versions in bank.html/dtm.html/student.html, test in `portal/tests/ui/check_bank.py`.
- **How to check:** Question bank → Law (Huquq) → "Needs checking": the questions with a reason are listed; press "Checked" on one: it leaves the list and the number goes down by one.
  Tests: `python3 portal/tests/ui/check_bank.py`.


## 2026-12-20 (40): Portal menu: Exams group and Counselling & universities group
**Live since 20 Dec 2026** (no SQL; the owner approved merging).
- **Exams** (new group): Tests, Question bank. They left Learning, which keeps Journal, Library, Lessons.
- **Counselling & universities** (was "University applications"): Universities, Recommendation letters, Certificate tracker, Certificate desk, Portfolio, Counselor, so all of the counsellor's pages are in one group. Students keeps Student records, My school record, Absence requests, Parents; Support keeps the Psychologist.
- Only the menu changes: pages, data and who can see what stay the same. The sidebar pair "Support" (psychologist + counselor) is gone because the two pages are now in different groups.
- Files: `portal/config.js` (`NAV_GROUPS`, `NAV_PAIRS`), `portal/i18n.js` (`nav_g_exam`, new words for `nav_g_uni`), `portal/style.css` (colour of `nav_g_exam`), `?v=` bumped on every portal page, `portal/tests/ui/check_pages.py` (12 groups).
- **How to check:** open the portal on a computer (sidebar) or a phone (Menu): the groups "Exams" and "Counselling & universities" are there with the pages above.
  Test: `python3 portal/tests/ui/check_pages.py`.

## 2026-12-20 (39): Control panel: 30-day history strip under every light
**Live since 20 Dec 2026** (sql/156 run).
- Overview: under each light a strip of 30 bars, one per day (green = fine, amber / red = the worst of that day, grey = no data). Pointing at or tapping a bar says, for example, "18 Dec: red for 3 h 20 min · amber for 40 min"; under the strip: "20 days · 99% without red". Phones show the last 14 days.
- Head of the page: "Red since 14:10 (1 h 5 min): Oracle server" while something is red (the oldest red light first), otherwise "No red light in the last N days".
- The journal light counts as fine on school-holiday days, as on the tile.
- History starts on the day sql/156 is run; earlier days stay grey.
- How: the alert check (every 10 minutes) already writes each light into `cp_alert_state`; a trigger counts it into `cp_light_days` (one row per light and Tashkent day; older than 90 days deleted). Nothing older is replaced.
- Files: `portal/sql/156-control-history.sql` (table `cp_light_days`, no grants; trigger `cp_light_log`; admin function `cp_history(days)`), `control.js` (`hist`, `hLine`, `wireHist`), `control-i18n.js` (`cp_h_*`), `control.css` (`.cpn-hist`, `.cpn-hb`, `.cpn-hline`).
- **To make it live:** run sql/156, merge. No server function changes.
- **How to check:** after 10 minutes the Control panel shows today's bar coloured under every light; point at it to read the day.
  Tests: `portal/tests/rls/156-control-history.sql` (in run.sh), `python3 portal/tests/ui/check_control.py`.


## 2026-12-20 (38): Control panel: "Remind them" for admins without a second step
**Live since 20 Dec 2026** (sql/155 run, notify v22 deployed).
- Security tab: under the list of admins with neither a code app nor Telegram there is a **"Remind them"** button. It asks first (and names the people), then sends each of them a portal notice in Karakalpak and Uzbek: who asked, what two-factor login is, and how to connect Telegram or set up the code app; the notice opens their profile page (Notifications).
- At most one reminder per admin in 20 hours; the person pressing the button is never reminded; an admin who has set up either way is never reminded.
- Team tab: a "Reminded …" pill on the card of an admin who was reminded and still has no second step.
- Files: `portal/sql/155-mfa-remind.sql` (table `cp_mfa_reminders`, no grants; `cp_mfa_remind()` needs the Team tool; replaces `cp_team_list()` of 154, adds `reminded`: re-run 155 after 153 or 154), `control.js`, `control-i18n.js` (`cp_sc_remind*`, `cp_tm_reminded`), `control.css`, `functions/notify` (heading for `reg_cp_mfa_remind`).
- **To make it live:** run sql/155, deploy `notify`, merge.
- **How to check:** Control panel → Security → "Remind them" → yes: a message says how many were reminded; pressing again says everyone was already reminded today; the Team tab shows "Reminded just now" on their cards.
  Tests: `portal/tests/rls/155-mfa-remind.sql` (in run.sh), `python3 portal/tests/ui/check_control.py`.

## 2026-12-20 (37): Two-factor login: the 6-digit code can also come by Telegram
**Live since 20 Dec 2026** (sql/154 run, notify v21 and storage-monitor v7 deployed).
- SMS codes need a paid Supabase plan (the school's organization is on the Free plan), so the free way is the portal's own Telegram bot.
- `mfa.html`: an admin who connected Telegram (profile page → Notifications) gets a **"Send the code to Telegram"** button. The portal bot sends a 6-digit code at once; it works 5 minutes, 5 tries, one new code a minute (at most 5 in 10 minutes). Admins with a phone app can switch between the two ways; admins with neither are shown how to connect Telegram.
- The code is checked in the database and marks only **this sign-in** as checked (until sign-out); only a hash of the code is kept, and the code notice is removed from the bell after use. Kind `mfa_code` can never be muted.
- Control panel: Security tab shows whether Telegram is connected, with **"Try the Telegram code"**; Team cards show "Code set up" / "Telegram" / "No second step"; the count of admins without a second step counts either way.
- Files: `portal/sql/154-mfa-telegram-code.sql` (replaces `cp_aal_ok`, `cp_mfa_needed`, `cp_me`, `cp_team_list`, `cp_mfa_set` of 153: re-run 154 after 153; new `cp_strong()`, `cp_tg_send()`, `cp_tg_verify()`, `cp_tg_state()`, `cp_tg_ok()`; tables `cp_tg_codes`, `cp_tg_sessions`), `mfa.js`, `mfa-i18n.js`, `control.js`, `control-i18n.js`, `control.css`, `functions/storage-monitor` (a Telegram-checked sign-in counts for backups), `functions/notify` (heading for `mfa_code`).
- **To make it live:** run sql/154, deploy `notify` and `storage-monitor`, merge.
- **How to check:** Control panel → Security → "Try the Telegram code" → "Send the code to Telegram": the bot sends a code within seconds; type it: you are back on the Security tab and it says "This sign-in was checked with a Telegram code".
  Tests: `portal/tests/rls/154-mfa-telegram-code.sql` (in run.sh), `python3 portal/tests/ui/check_mfa.py`, `python3 portal/tests/ui/check_control.py`, `node --experimental-strip-types portal/tests/functions/storage_monitor_test.mjs`.

## 2026-12-20 (36): Control panel, part 2: every tool inside, Storage moved in, two-factor login for admins, new design
**Not live yet: waiting for the owner's approval.** Nothing below works until the steps at the end are done.
- **Tabs** on `control.html` (icons, numbers of problems, arrow keys, the address remembers the tab, e.g. `control.html#jobs`): Overview · Storage · Jobs · Backups · Errors · Notices · Changes · Team · Security.
- **Storage moved in**: the storage dashboard is the Storage tab (`storage.js` draws inside `#cpStorage`, wrapped in its own block; `SM.mount/stop/load`). `storage.html` only sends people to `control.html#storage`; its menu line is gone.
- **Overview**: new look (coloured icon tiles, glowing status orb, counters, problem chips), waiting work, and **Telegram alerts** switches per light: when a light turns red, every admin with the "alerts" tool gets a Telegram message, and another one when it is no longer red (pg_cron `cp-alerts` every 10 min → `cp_alert_run()`, notice kinds `reg_cp_alert` / `reg_cp_ok`). Journal alert is off by default (holidays).
- **Jobs**: every pg_cron job with its last 5 runs, errors in 7 days, **Run now** (asks first; at most once a minute) and **Pause / Start again** (the alert job cannot be paused). The command text never leaves the database. History in `cp_job_runs`.
- **Backups**: the `.dump` files in R2 with **Download** (a link that works 5 minutes, made by `storage-monitor`; asks first, written into `cp_backup_log`), the last GitHub runs, **Make a backup now** (needs Supabase secret `GH_ACTIONS_TOKEN`), and how to restore (no restore button on purpose).
- **Errors**: one list from portal pages (config.js now reports page errors: signed-in people, own scripts only, 5 per page, never query strings), failed jobs, failed collectors, failed journal copies, Telegram refusals and failed "Run now". "Fixed" removes a page error.
- **Notices**: what Telegram did with each notice (sent / waiting / will retry / no Telegram / muted group / blocked the bot / refused + reason / expired), filters and search. The notify function now writes `notifications.tg_status` / `tg_note`.
- **Changes**: the recent changes list moved to its own tab.
- **Team**: which tools each admin may use (Storage, Jobs, Backups, Errors, Notices, Changes, Telegram alerts, Team and security); no line = every tool; your own line cannot be changed; **Reset code** for an admin who lost the phone. The database decides (`cp_can`); a restricted admin sees only his tabs.
- **Security / two-factor login**: a 6-digit code from a phone app (Google or Microsoft Authenticator) after the password. New page `mfa.html` (set up with a QR code, or type the code; `?setup=1` moves to a new phone). Switch **Required for every administrator** (`cp_settings.mfa_required`, OFF at first; only an admin signed in with the code can turn it on). While ON, `is_admin()` is true only for a sign-in with the code (aal2), so every admin rule follows; `config.js` `mfaGate()` sends admins to `mfa.html`. Emergency: `update public.cp_settings set mfa_required = false;` in the SQL Editor.
- Files: `portal/sql/153-control-panel-tools.sql` (replaces `is_admin()` of 01 and `cp_home()` of 150: re-run 153 after them), `control.html/js/css`, `control-i18n.js` (4 languages), `mfa.html`, `mfa.js`, `mfa-i18n.js`, `storage.js`, `storage.html`, `config.js` (version `20261220mf` on every page), `functions/storage-monitor` (actions `backups`, `backup_url`, `backup_now`; rights through `cp_can_uid`), `functions/notify` (tg_status, headings for the new notices).
- **To make it live (in this order):** 1) merge; 2) run `portal/sql/153-control-panel-tools.sql` in the Supabase SQL Editor; 3) deploy `storage-monitor` and `notify`; 4) optional: add secret `GH_ACTIONS_TOKEN` (GitHub fine-grained token, this repository, Actions: Read and write) for "Make a backup now"; 5) each admin: Control panel → Security → Set up the code; 6) then one admin turns on "Required for every administrator".
- **How to check:** Portal → Control panel: nine tabs. Jobs → "Run now" on "Checking the storage": a "Done" message. Backups → Download the newest copy. Errors and Notices show lists. Security → Set up the code, scan the QR code, type the code; sign out and in again: the code is asked. Team → untick a tool for another admin: that admin no longer sees the tab. Open `portal/storage.html`: the Storage tab opens.
  Tests: `python3 portal/tests/ui/check_control.py` (87 checks), `python3 portal/tests/ui/check_mfa.py`, `python3 portal/tests/ui/check_storage.py`, `node --experimental-strip-types portal/tests/functions/storage_monitor_test.mjs`, `node --experimental-strip-types portal/tests/functions/notify_test.mjs`, `portal/tests/rls/153-control-panel-tools.sql` (in `run.sh`; 40 checks). The 150 test now also sets the user id that the local stand-in reads.

## 2026-12-20 (35): Storage dashboard: "Clean-up tips" (logs that grow forever, with a "keep tidy" switch)
- New card at the bottom of `storage.html`: the timer log (`cron.job_run_details`, a line every time a pg_cron timer runs) and the change log (`audit_log`, read by the student page "History" and the certificates) with lines, size, oldest line and how many lines are older than the chosen number of days (and about how much space that frees).
- Each has a **Keep tidy** switch, OFF until an admin turns it on (the page asks first, because deleted lines cannot be brought back). When on, pg_cron `storage-cleanup` (Sundays 04:10 Tashkent) deletes only the old lines of that log. "Tidy now" does it at once (asks first). Keep choices: timer log 7 / 30 / 90 days, change log 180 / 365 / 730 days.
- `portal/sql/152-storage-cleanup.sql` (already run): table `sd_cleanup` (no grants), the FIXED list `sd_cleanup_tips()` (a page can never name a table), `sd_cleanup_info()` / `sd_cleanup_set()` / `sd_cleanup_now()` for admins, `sd_cleanup_run()` for the timer. Control panel label `cp_n_storage_cleanup`.
- **How to check:** Portal → Storage, scroll to "Clean-up tips": both logs show "Keep tidy: off". Today nothing is old enough to delete (the oldest lines are from 2 and 7 Dec). Test: `python3 portal/tests/ui/check_storage.py`.

## 2026-12-20 (34): Storage dashboard: "Where the space goes" (space per portal feature)
- New section under the four cards on `storage.html`: one row per part of the portal (Telegram archive, tests and question bank, PIIMA journal, students and photos, certificates, library, chess, …) with its database size (Supabase) and file size (Cloudflare R2), the share of each free limit, and how much it grew inside the chosen range (7 / 30 / 90 days, 1 year). Biggest first, "Other" last; "Details" lists the tables and folders that matched no part.
- One rule decides the part: `sd_feature(kind, name)` in `portal/sql/151-storage-features.sql` (tables by name prefix, R2 by top folder). A new feature = a line there + a label `sm_f_<feature>` in `storage-i18n.js`.
- `sd_db_stats()` now also saves `features` (all tables, ~25 numbers a snapshot) and `unmatched`; `sd_home()` returns `features.now` / `features.then` (first snapshot in the range). Postgres' own files (database size minus the tables) are shown under "System".
- `storage-monitor` keeps up to 40 R2 top folders (was 12) so every folder is counted.
- **How to check:** run sql/151 (after 145), deploy `storage-monitor`, open Portal → Storage → "Refresh now": the "Where the space goes" card appears; growth shows after the next hourly checks. Test: `python3 portal/tests/ui/check_storage.py`.
## 2026-12-20 (33): Portal design round 3: dark mode switch, welcome strip, new Timetable / School calendar / Help pages, guest way in
- **Dark mode switch**: moon/sun button in the top bar (screens wider than 900 px) and a line in the profile menu on phones and tablets. The choice is kept per device (localStorage `kq-theme`, `html[data-theme]`); "Colours: follow my device" in the profile menu brings back the automatic mode. A tiny script in the `<head>` of every portal page sets the theme before the page is drawn (no white flash). Dark styles that used `prefers-color-scheme` now also follow the switch.
- **Welcome strip** on the dashboard (`portal/dash-welcome.js`, `WST`, test `tests/unit/welcome_test.js`): term and week (or holiday), weather in Kegeyli (Open-Meteo, no key, kept 30 min in sessionStorage `kq-wx`) and the next bell / next school day. Brighter top of the dashboard.
- **Look**: one card style (heading icon tile), friendly empty states (`emptyState(icon, text, {hint, href, label})`), loading shimmer (`skel()`), a thin loading bar at the top while the database answers, and wide tables on phones turn into cards (`tableCards`; add class `no-cards` to keep a table as it is).
- **New pages** (no SQL, group "School" → "School day"): `timetable.html` (week grid per class or teacher, day chips on phones, change days, weeks ahead/back), `calendar.html` (school year ribbon, month grid with terms, holidays, days off and school events from `events_public()`, "Coming up" list), `help.html` (short answers per role with search; answers live in `QA` in help.js: keep them true when a page changes).
- **Guest way in**: login page line and registration choice "Guest: teacher of another school" open `dtm.html` (the DTM tests for other schools; `#signup` opens the sign-up form). Shown while `FEATURES.bank` is on (`[data-guests]`).
- Versions: config.js, i18n.js, style.css and the changed css at `?v=20261220ds`.
- **How to check:** open the portal on a computer, press the moon next to the bell: everything turns dark, open another page: it stays dark; press the sun to go back. On the dashboard the strip under your name shows term, weather and the next bell. Open School → Timetable, School calendar and Help from the menu. On a phone open the student list: rows become cards. Log out: under the login form there is "Teacher of another school?", and the registration page has "Guest" next to "Parent".
## 2026-12-20 (32): Control panel: one page that shows whether everything works

For administrators only (portal menu → Management → Control panel). Seven lights, each with a word and a plain sentence: website, backup, storage,
Oracle server, automatic jobs, Telegram notices, journal copy. Below them: waiting work (the menu numbers) and the 25 most recent changes
(who changed which list; the values are never shown). The page reads only; it changes nothing. Storage is now opened from its tile.

`portal/sql/150-control-panel.sql` (no tables) and the new Edge Function `storage-monitor` (Verify JWT stays off) were installed on 20 Dec 2026.

**How to check:** open the portal as an administrator → Control panel → "Check now". The time must become "just now". Open a tile's "Details".
Sign in as a teacher and open `portal/control.html`: you land on the dashboard.
Tests: `python3 portal/tests/ui/check_control.py`, `node portal/tests/functions/storage_monitor_test.mjs`, `portal/tests/rls/150-control-panel.sql`.

## 2026-12-20 (31): Website page for parents: account, absence, coming up, parents' questions

- parents/ (all 4 languages, `_src/parentsplus.py`, prefix `pgx-`): two cards at the top: "Your child's grades and homework" (3 steps + button to portal/parent.html) and "Is your child staying at home?" (button to absence/); "Coming up" = the next 3 dates of the school calendar plus live events (same list and script as the home page).
- Quick links got: Report an absence, School year calendar, Class teachers, School policies, Documents, School canteen, parents' section. The old 4 links stay.
- New "Questions from parents" (grades and homework, ill child, holidays, reaching a teacher). The old general questions are all kept under "Other questions" (opens on a tap). Nothing removed.
- How to check: open kegeyliqm.uz/en/parents/: the two cards and "Coming up" are under the psychologist banner; press "Open the parents' section" (portal parent page opens) and "Report an absence" (form opens); at the bottom open "Other questions" and see the five old questions.

## 2026-12-20 (30): Parents page: switching class works again
- On portal/parents.html a press on another class did nothing: class ids are numbers in the database, but the button keeps them as text, so the class was not found (JS error). Fixed in `parents.js` (`?v=20261220pf`); `check_pages.py` now presses a second class.
- **How to check:** open Students → Parents, press another class: it turns dark, the list below shows that class and the address ends with its name.

## 2026-12-20 (29): Portal menu round 2: clearer groups, favourites, Parents page, page use, parent Telegram and app, offline pages
- **Menu groups** (`NAV_GROUPS` in `portal/config.js`): "Management" is split into "Staff work" (tasks, reports, observations, seminars, ped keńes) and "Office papers" (orders, maǵlıwmatnama, admission); files, storage and the admin panel stay in "Management". New group "Phone apps" (phone journal, check-in, AI checker for admins: `APP_LINKS`). Blog + Articles share one line "Writing", Psychologist + Counsellor one line "Support" (`NAV_PAIRS`). Nothing was removed: every page is still in the menu.
- **Group icons and colours**: every group has its own icon tile and colour (`[data-g="nav_g_*"]` in style.css) in the sidebar, the "More" list and the phone "Menu" sheet; page icons inside a sidebar group sit on a small tinted tile.
- **Favourites**: a star next to each sidebar page (≥ 1100 px) keeps that page at the top of your menu (localStorage `kq-fav-<role>`, at most 12; everyday pages are already at the top and have no star).
- **Parents page** (`portal/parents.html`/`parents.js`, admins and class teachers, menu group "Students"): pick a class, see which pupils already have a parent on the portal, make a code for one pupil or print codes for the whole class (`PARCL` in parent-staff.js).
- **Page use** (Admin panel → "Page use", `portal/admin-use.js`, `portal/sql/148-page-use.sql`): how often each page is opened in 7/30/90 days, per role, and which menu pages nobody opened. Each browser counts a page once a day (`pageUse` in config.js, localStorage `kq-pu`); who opened it is NOT kept, only the role and the number.
- **Telegram for parents** (`portal/sql/149-parent-telegram.sql`, card on parent.html): a parent who connects the school bot gets one evening message (20:40 Tashkent, Mon–Sat, pg_cron `parent-day`) with the child's new grades and absences of the day. PRIVACY RULE 6 is written at the top of sql/149. Switch `parent_tg_set_on(true)`, starts OFF. The notify function now allows the role `parent` and has the heading `par_day` (redeploy needed).
- **Parent page as a phone app**: `portal/parent.webmanifest`, icons `portal/app/par-*.png` (`_src/tools/par_icon.py`), install card on parent.html (local save `par-app`).
- **My class card, "Today" line** (dashboard, class teachers): who is away today (absence requests of the class, "waiting" when not yet accepted) and how many pupils have a parent on the portal.
- **Offline / slow internet**: every portal page now registers `portal/sw.js` (before only the observation and absence apps did): saved copy of the page when the internet is gone or slow (4 s), never database answers.
- Versions `?v=20261220mn`: config.js, i18n.js, style.css on every portal page, parent files, admin.js, dash-class.js; `_src/certdesk.py`, `_src/absdesk.py`. Tests: `check_pages.py` (groups, favourites, Parents page, Page use), `portal/tests/rls/149-parent-telegram.sql` (148 + 149, 19 checks), `check_auth.py`.
- **Go-live steps:** run sql/148 and sql/149 in Supabase, redeploy the notify function, then (only after the owner confirms rule 6) `select parent_tg_set_on(true)`.
- **How to check:** on a wide screen the side menu shows coloured group tiles; "Staff work", "Office papers" and "Phone apps" are separate groups; hover a page and press the star: it moves to the top. Open Students → Parents: pick a class, the list shows who has a parent. Admin panel → "Page use" shows the numbers (empty on the first day). As a class teacher the "My class" card has a "Today" line. On parent.html (phone) the "Install" card and the Telegram card are shown.

## 2026-12-20 (28): Way in for parents from the login page; parent codes for a whole class
- **Login page** (`portal/index.html`): new line under "No account yet?": "Are you a parent? Parents sign in here" → parent.html.
- **Registration page** (`portal/register.html`): a third choice "Parent" under Student / Teacher (full row, `.seg-go`); it opens `parent.html#signup`, where the sign-up form is already open (`MODE` in parent.js). A short hint says parents sign up there with the class teacher's code. Both are shown only while `FEATURES.parents` is on (`[data-parents]`, end of config.js); labels `par_door_*` in i18n.js.
- **Codes for the whole class** (student page → Overview → "Parent account" → "Codes for the whole class", `classDlg` in `portal/parent-staff.js`, labels `par_cl_*`, styles `par-cl-` in parent.css): lists the classmates still studying; pupils who already have a parent linked are not ticked. "Make N codes and print" calls the same `parent_code_make` for each ticked pupil (no new SQL; the database still allows only the class teacher or an admin) and opens one printable sheet with two slips a row. A new code stops an earlier unused code of that pupil (said in the dialog).
- Versions `?v=20261220pl`: config.js, i18n.js, style.css on every portal page, parent.js / parent-i18n.js / parent-staff.js / parent.css; `_src/certdesk.py`, `_src/absdesk.py`. Tests: `check_auth.py` (parent link + choice in 4 languages), `check_pages.py` (class dialog and printed sheet).
- **How to check:** open kegeyliqm.uz/portal/ while signed out: under the login form is "Are you a parent?". Open "Create an account": the third choice "Parent" opens the parent page with the sign-up form. As a class teacher or admin open a pupil's page: the "Parent account" card has "Codes for the whole class"; pupils with a linked parent are unticked; the sheet that opens has one slip per ticked pupil.

## 2026-12-20 (27): Parent accounts switched on
- The owner confirmed the five privacy rules at the top of `portal/sql/147-parents.sql` (director's approval given). sql/147 was run in Supabase and `parent_settings.on` set to true; `FEATURES.parents` is now true in config.js (`?v=20261220po`).
- Parents use portal/parent.html: they create an account, type the one-time code from the class teacher (student page → "Parent account" → "Make a code" → print the slip) and then see only their own child's grades, NB and homework. Admins see every link at parent.html#links and remove one on the student page.
- To switch off again: `select parent_set_on(false)` as an admin (parents see nothing at once) and `FEATURES.parents: false`.
- **How to check:** open a pupil's page as the class teacher or an admin: the Overview tab has the "Parent account" card; make a code, open parent.html in a private window, create a parent account and type the code.

## 2026-12-20 (26): Dashboard "today first", "Waiting for you", sidebar search, new grades for students, parent accounts (preview, switched off)
- **Dashboard order:** the top of the dashboard is now what matters today: "Waiting for you" (staff), "New grades" (students), today's lessons and homework. The number tiles, quick buttons, Telegram card and the rest follow below; nothing was removed.
- **"Waiting for you"** (staff): the menu numbers (sql/95 `menu_counts`, no new SQL) as one list with links, biggest first, the long pile of test questions last; "Nothing is waiting for you right now" when all is done. Updates together with the menu numbers. Code `waitCard` in `portal/dashboard.js`, labels `dwt_h`/`dwt_none`, styles `dwt-` in style.css; config.js `menuCounts()` now sends the event `kq-menu-n`.
- **Welcome steps** (new accounts): each step that was opened gets a tick; when all three are done, the card folds away by itself (it can still be closed by hand). It now sits after the "today" cards.
- **Search box at the top of the sidebar** (≥ 1100 px): it opens the same search as Ctrl K (`gsOpen`); label `gs_side`, styles `.sd-search`.
- **New grades** (students, `portal/dash-grades.js`, `NGR`, unit test `portal/tests/unit/grades_new_test.js`): grades from the PIIMA journal copy that this browser has not shown before (localStorage `kq-ng-<user>`); the first visit shows the last 7 days instead. Grades found today stay until the end of the day. Own marks only (RLS of sql/86).
- **Parent accounts (PREVIEW, switched off):** page `portal/parent.html`/`parent.js` (labels `parent-i18n.js` prefix `par_`, styles `parent.css` prefix `par-`), student page card `portal/parent-staff.js`, database `portal/sql/147-parents.sql` (**not run yet**). Two switches: `FEATURES.parents` (false) and `parent_settings.on` (false). Privacy rules are written at the top of sql/147: a parent sees only their linked children (grades + NB of 60 days at most, homework of 14 days), joins only with a one-time code from the class teacher or an admin (14 days, sha256 only, 10 wrong tries an hour), cannot write anything; admins see and remove links. Security test `portal/tests/rls/147-parents.sql` (26 checks, in run.sh on its own copy).
- Versions: config.js, i18n.js, style.css `?v=20261220db` on every portal page; `_src/certdesk.py`, `_src/absdesk.py`. Tests: `check_pages.py` checks the waiting card, the sidebar search, the parent page (off / preview / staff account) and the student page card.
- **How to check:** log in as an admin on a wide screen: "Waiting for you" is the first card under your name and lists the same numbers as the menu; the sidebar has a "Search…" box. Log in as a student: "New grades" appears above today's lessons (after the journal copy has your grades). Parents: open portal/parent.html — it says the section is not open yet; portal/parent.html?preview=1 shows the page; nothing works until sql/147 is run and the switches are turned on.
## 2026-12-20 (25): "Support our website" link in the footer's useful links

- The footer row "Useful links" now also links to donate/ ("Saytımızdı qollap-quwatlaw" / "Support our website"), next to policies, what's new and "Support our students". Before, it was only in the top menu.
- How to check: open any page, scroll to the footer, find "Useful links": the last link before the staff links is "Support our website" and opens donate/ in the same language.

## 2026-12-20 (24): Home page grouped and shorter; admission in 3 steps; moving partner band back
- New under the big photo: "Admission 2027 in 3 steps" (apply 15 May – 4 June, entrance test late June, result within 20 days), all marked * expected until the Agency confirms (switch `STEPS_CONFIRMED` in `_src/homeplus.py`), with "Apply online" and "How admission works" buttons.
- New: "Who are you?" buttons (Parent → parents, Student → timetable, Future student → admission, Teacher → portal).
- Announcements, News and Coming up are one block "What's happening" with tabs (without JavaScript all three show as before).
- New certificates: the latest 6 instead of 12, with "See all".
- About and Subjects are one block; the video sits next to the photo gallery as "School life"; Contact is a short "Still have a question?" line with phone, Telegram, all contacts and a small map.
- Achievements show "Figures checked: December 2026" (`FIG_ASOF` in homeplus.py: change it when you update the numbers).
- Partner logos move again like before (the still row from the footer change is undone, owner's wish).
- Nothing was removed: every old section and link is still on the page (ids anhome, news, upcoming, subjects, testimonial, gallery, contact kept).
- Files: `_src/homeplus.py` (new, prefix `hp-`), `_src/build.py` (`home_body`, partners), `_src/certwall.py` (6 cards), `_src/style.css`.
- **How to check:** open the home page: 3 numbered admission steps and four "Who are you?" buttons under the photo; tabs in "What's happening"; partner logos slide. On a phone the steps stack one under another.

## 2026-12-20 (23): Fix: leftover merge marks on the student page and the guest test page
- `portal/student.html` and `portal/dtm.html` still had the marks of an unfinished merge (`- Now each script is loaded once (new `?v=20261220pd`). No database change.
- **How to check:** open a student page (portal/student.html?…) and the guest page portal/dtm.html, open the browser console (F12): no "QM has already been declared" error, and no "=======" text at the bottom of the page.

## 2026-12-20 (22): Tidier footer in the light and amber look, partner logos once
- Phone and e-mail are shown once (in the Contact column); the round phone and mail buttons next to Telegram are gone, Telegram is now a clear amber button.
- The visitor numbers at the bottom show only when a real number arrives (the line "Sayt boyınsha jámi: …" with dots no longer stays on the page; a slow counter gives up after 8 seconds).
- Partner logos: each logo once, in a calm row, instead of a moving band where every logo came back several times.
- The copyright years end with the current year by themselves (the site is rebuilt every night) and the sentence ends with a full stop. Director and site administrator stay, smaller and quieter.
- "Useful links" (School policies, What's new, Support our students, Issue certificates, Absence requests) have their own labelled row of buttons. Nothing was removed.
- Files: `_src/build.py` (footer, partners `pgrid`, counter script), `_src/style.css` (block "Footer + partners" at the end).
- **How to check:** open any page and scroll to the bottom: navy footer with an amber line on top, phone and e-mail once, "Useful links" row, "© 2022–2026 … ." On the home page the partner logos stand still and each appears once.

## 2026-12-20 (21): "Website" group in the admin menu
- Admins get a new menu group "Sayt / Website" with the pages that change what visitors of kegeyliqm.uz see or send: Blog, Articles, Forum, Admission requests, Files and Storage. It sits just before Management in the sidebar, the "More" panel and the phone "Menu" sheet.
- Teachers and students keep the old groups (they see no Website group). Nothing was removed.
- Files: `portal/config.js` (`NAV_SITE`, `navGroupList`), `portal/i18n.js` (`nav_g_site`), versions in every portal page, `_src/certdesk.py`, `_src/absdesk.py`, test `portal/tests/ui/check_pages.py`. No database change.
- **How to check:** log in as an admin: the sidebar shows WEBSITE with six pages. A teacher account does not.
## 2026-12-20 (20): Admission strip at the top of every page, only in the admission season
- A thin, calm (light amber) line above the header of every website page: "Admission 2027: applications 15 May – 4 June 2027" and a link to the admission page. It shows only in the admission season, from `ADM_STRIP_FROM` (15 April 2027) to the last day of applications; from the opening day it says "applications are open until 4 June". After the closing day it disappears by itself. Nothing was removed: the New Year and birthday banners stay as they are.
- When `ADM_CONFIRMED` is False it adds "(expected)". Visitors can close it with ×; it stays closed for that visit only.
- On phones it is one short line (dates + arrow).
- Files: `_src/upcoming.py` (`ADM_STRIP_FROM`, `ST`, `adm_strip`; season dates next to `ADM_OPEN`/`ADM_CLOSE`), `_src/build.py` (page template), `_src/style.css` (`ast-` styles at the end).
- **How to check:** before 15 April 2027 nothing shows. Add `?ast=1` to any page address (for example kegeyliqm.uz/en/?ast=1) to see the strip any day. Press × and open another page: it stays hidden until the tab is closed.

## 2026-12-20 (19): Portal in the new light and amber look
- The portal now uses the website's new palette. The ground is ivory, text and buttons are deep navy, amber is the one accent, and headings use Inter Tight instead of Unbounded (Inter Tight has every Karakalpak letter). The welcome band on the dashboard is calm ivory instead of the sky gradient, and the login picture has a navy tint.
- The top bar for smaller laptops, the "More" panel, the phone bottom bar and its "Menu" sheet match the sidebar: navy for the open page and amber icons.
- Dark mode still follows the device. Nothing was removed: same pages, menus and buttons. The old look is on branch archive/design-v1-before-redesign.
- Files: `portal/style.css` (the "Direction A" block at the end), "Unbounded" → "Inter Tight" in the portal CSS files, the font link, theme colour and `?v=` in every portal page, `_src/certdesk.py`, `_src/absdesk.py`. No database change.
- **How to check:** open the portal: ivory background, navy buttons, amber marker on the open page. On a phone, the bottom bar shows the open page in a navy pill.

## 2026-12-20 (18): Portal menu becomes a left sidebar on wide screens
- From 1100 px wide (most laptops and desktops) the portal menu is a column on the left instead of a row at the top with "More". The light look of redesign A: ivory column, navy for the open page, amber marker. Narrower screens keep the top bar with "More"; phones keep the bottom tab bar with its "Menu" sheet.
- Each role's everyday pages come first, without a heading: admins Dashboard, Tasks, Students, Journal, Admin panel (the admin panel used to be last, so always under "More"); teachers Dashboard, Tasks, Journal, Students, Reports; students Dashboard, My school record, Journal, Tests, Chat. The same order is used in the top bar and the phone tab bar.
- The rest is in groups that open with a click and stay as you left them (saved in the browser); the group of the open page is always open. A closed group with waiting work shows a red dot; the numbers stay next to the pages.
- Groups tidied: Absence requests moved to Students, Psychologist and Counselor have their own group "Support", Teachers and Technical staff are in "School" for everybody, Management keeps the office pages. The two certificate pages share one line "Certificates" (Tracker / Issue), Teachers and Technical staff share "Staff".
- Orders, Question bank, Storage and Admission requests got their own icons (they used to repeat other pages' icons).
- Files: `portal/config.js` (`NAV_PIN`, `pinFirst`, `NAV_GROUPS`, `NAV_PAIRS`, `renderSide`), `portal/style.css` (`sd-` styles at the end), `portal/i18n.js` (`nav_g_care`, `nav_certs`, `nav_ct_sub`, `nav_cd_sub`, `nav_people`), versions in every portal page, `_src/certdesk.py`, `_src/absdesk.py`, test `portal/tests/ui/check_pages.py`. No database change.
- **How to check:** open the portal on a computer: the menu is on the left, Admin panel is in the top five. Make the window narrower than 1100 px: the top bar with "More" comes back. On a phone nothing changed except the order and groups in the "Menu" sheet.
## 2026-12-20 (17): New look, step 2: six menus
- The top menu is now six menus: About, Admissions, Learning, Student life, News, Contact (4 languages). Every page of the old five menus is still in one of them, and the Photo gallery is in the menu now too (About).
- About and Learning have two small headings inside (School / Results, Study / Fun). Parents' pages (absence, documents, rules) are under Contact.
- Phones show all six menus in one row.
- Files: `_src/build.py` (`NAVG`, `NAVKEYS`, `NAVSEC`), `_src/style.css` (end of the file).
- **How to check:** open each of the six menus on a computer and on a phone; every page you used to find is still there.

## 2026-12-20 (16): New look, step 1: light and amber
- Light ivory background, deep navy text, one accent colour (amber). Headings use Inter Tight instead of Unbounded (it has every Karakalpak letter).
- The site opens in the light theme unless the visitor picked dark with the moon button.
- Home page: the school's name, photo, results and buttons come first; the New Year card and birthday cards now come right after them.
- Results band and footer are navy; main buttons are amber with dark text.
- The old look is kept on the branch `archive/design-v1-before-redesign`.
- Files: `_src/style.css` (new block at the end, font name), `_src/build.py` (home order, default theme, theme colour), font name in 10 other `_src` pages.
- **How to check:** open the home page on a computer and a phone: the first screen is light with the school name and photo; the moon button still switches to dark.
## 2026-12-20 (15): School booklet for parents (PDF, 4 languages)
- 8 pages, A5: about the school, hours a week, results, where graduates study, clubs, admission steps and documents, contacts with QR codes. Button "Download the school booklet" on the admission page.
- The numbers are counted from the website's own data on the day the booklet is made. Once a year, or when numbers or dates change: `python3 _src/make_booklet.py <folder>`, then copy the PDFs to `files/booklet/`.
- Files: `_src/make_booklet.py`, `files/booklet/`, `_src/admwhy.py`, `_src/style.css`.
- **How to check:** kegeyliqm.uz/admission/ → the booklet button; scan the codes on the last page. On paper: "Booklet" in the print window, two A4 sheets on both sides.

## 2026-12-20 (14): Admission requests in the portal, stronger admission page, smaller phone menu
- **Portal → Admission requests** (administrators only): everybody who fills in the form on the admission page is in one list. Search by name, phone or code, filters by status and grade, Excel, "add by hand" for parents who call. Each request has its own page: call button, status (new, contacted, under review, accepted, not accepted), notes and a history of who changed what. The menu shows how many are new; administrators get a notice with the grade only, never a name.
- The form gives the parent a short code to say when they call. The e-mail to the school is still sent. Requests sent before this change are only in the e-mail.
- The privacy note under the form and the privacy part of School policies now say that these details are kept in the portal.
- **Admission page**: "Why choose our school?" with numbers counted from our own lists (graduates at universities, universities, teachers of the highest category, free), the video with opinions, and an invitation to come and see the school.
- **Phones**: the top of the website shrinks to the menu row when you scroll down and comes back when you scroll up.
- Database: `portal/sql/146-admission-list.sql` (new tables `ik_*`; replaces `menu_counts()` of 95, so run 146 again after 95). **Run it before publishing**; without it the form still sends the e-mail.
- Files: `portal/admission.*`, `portal/admission-i18n.js`, `portal/config.js`, `portal/i18n.js`, `_src/admwhy.py`, `_src/extra.py`, `_src/upcoming.py`, `_src/policies.py`, `_src/privacy_note.py`, `_src/build.py`, `_src/style.css`. Test: `portal/tests/ui/check_admission.py`.
- **How to check:** send the form on kegeyliqm.uz/admission/ with an invented name, then open Portal → Admission requests, change the status, write a note, delete the test.

## 2026-12-20 (13): Admission page says that the school is free
- One line near the top in 4 languages, with the same words as on the policies page: "Admission and study are free; the school takes no payments." The chat can now answer questions about fees from it.
- Files: `_src/extra.py`.
- **How to check:** open kegeyliqm.uz/admission/; ask the chat "Is the school free?".

## 2026-12-20 (12): Winter holiday is 21 December – 17 January
- The minister's order No. 128 of 16 December 2026 moved the winter holiday from 28 December – 10 January to 21 December – 17 January (17 January included). Term II now ends on 20 December, Term III starts on 18 January. The calendar, home page, curriculum page, timetable and portal all read these dates, and so does the chat.
- Files: `_src/schoolcal.py`. No database change.
- **How to check:** kegeyliqm.uz/calendar/ shows the winter holiday 21.12.2026 – 17.01.2027. Phones that saved the calendar file (.ics) need to add it again.

## 2026-12-20 (11): Small translation gaps; statistics count the site language and the chat
- The two newest Telegram posts (winter holidays, Month of Patriotism contest) have titles and texts in 4 languages. The "Oliy toifa" label on the leadership and teacher profiles is translated. Labels read aloud to blind visitors ("close", "sort", "city", "years", the page path) are in the language of the page.
- GoatCounter gets two new counts: the site language people read (one visit in ten is counted, so compare the four numbers with each other) and use of the chat (opened / question asked, at most once per page, never the words).
- Files: `_src/data/tg/translations.txt`, `_src/lfeat.py`, `_src/build.py`, `_src/assistant.py`, `_src/tgnews.py`, `_src/dtm.py`, `_src/history.py`, `_src/hungary.py`, `_src/seminars.py`.
- **How to check:** kegeyliqm.uz/en/ → News: "Winter holidays start on 21 December". A few hours after publishing, alimbek26.goatcounter.com lists `chat-open` and `lang-ru`, `lang-kaa` … among the pages.

## 2026-12-20 (10): School assistant (chat) moves from Gemini to Claude Haiku
- The chat on the website answers with Claude Haiku 5.5 instead of Google's free Gemini. On 20 December the old one needed 45 seconds for one test question and gave no answer within 60 seconds to another.
- An answer now has a time limit: after 45 seconds at most the visitor sees "busy, try again in a minute" instead of waiting without end.
- It no longer reads the hidden messages of the admission page ("applications have closed") as if they were true today.
- It reads twice as much of a long page, so long lists are less likely to be cut. It still sees only the public website, and the daily limits (20 questions per visitor, 400 for everybody) stay.
- Files: `portal/functions/assistant/index.ts`, `portal/tests/functions/assistant_test.mjs`. No database change.
- Live since 20 December: the key is the secret `ANTHROPIC_API_KEY` in Supabase (Edge Functions → Secrets), the function `assistant` is deployed with "Verify JWT" OFF. Publishing the website does not deploy it.
- **How to check:** open the chat on kegeyliqm.uz and ask "Qońıraw kestesi qanday?": the full bell schedule comes with a link to the timetable.

## 2026-12-20 (9): "Page not found" screen, descriptions for news photos
- A wrong or old address showed GitHub's own English page. Now it shows our screen in 4 languages (the one of the address first) with links to the home page, timetable, news, admission and contact, and the phone, email and Telegram.
- The small photos in school news and in the Telegram archive now have a description (title of the post + number), for screen readers, Google and slow connections.
- Checked, already fine: link previews (title, text and picture for Telegram) and the school's details for Google.
- Files: `_src/notfound.py` (new), `_src/build.py` (writes `/404.html` at the very end), `_src/news.py`, `_src/tgnews.py`.
- **How to check:** open kegeyliqm.uz/en/abc123/ and kegeyliqm.uz/abc123/.

## 2026-12-20 (8): Smaller main photo for phones
- Phones downloaded the school photo of the home page (also on the About page) at computer size, 117 KB. They now get their own version, 900 pixels wide, about half the size. Computers and tablets get the same photo as before.
- All other photos were checked: they were already small and load only when you scroll to them.
- Files: `_src/slim.py` (makes `photos/school-phone.webp` from `photos/school.jpg` by itself when the photo is replaced).
- **How to check:** open the home page on a phone: the school photo looks the same and the page opens a little faster on mobile data.

## 2026-12-20 (7): Menu names on phones, donation link
- On phones the longest menu name ("Oqıwshılarǵa") was wider than its button. Each button is now as wide as its own name needs; the text size is the same.
- The link "Support our website" moved from the "Ata-analar" menu to "Mektep", because anybody can donate, not only parents.
- Files: `_src/style.css`, `_src/build.py` (`groups`).
- **How to check:** on a phone the five menu names stand apart in all 4 languages; the donation link is the last one under "Mektep".

## 2026-12-20 (6): Russian home page no longer slides sideways on small phones
- The long word "специализированная" in the big heading was wider than the screen on phones. The heading is now a little smaller on narrow screens, only in Russian.
- File: `_src/style.css`.
- **How to check:** open kegeyliqm.uz/ru/ on a small phone and try to move the page left and right: it stays still.

## 2026-12-20 (5): Shorter bottom of the page
- The bottom of every page had about 50 links, most of them the same as in the top menu. Now 15 stay: five about the school, five for students and parents, and one row with policies, what's new, support and the two staff pages. Address, phone and email are unchanged.
- No page was deleted. Every page that left the bottom is still in the top menu or linked from a related page (for example scholarships, SAT and IELTS from "Study abroad").
- Files: `_src/build.py` (`foot_school`, `foot_students`, `foot_more`), `_src/style.css`.
- **How to check:** scroll to the bottom of any page in all 4 languages, on a computer and on a phone.

## 2026-12-20 (4): Open menu in front of the snow
- Snow and fireworks used to fall over the open menu and made the links hard to read. While a menu (or the account box) is open they now pass behind it; when it closes they are in front of the page again as before.
- File: `_src/style.css` (above `.ngp3`).
- **How to check:** open the home page while it snows, press "Oqıwshılarǵa": no snow over the links. Close it: snow falls as before.

## 2026-12-20 (3): Menu on tablets
- On tablets held upright (601 to 900 pixels wide) the five menu names ran over each other and off the edge. The icon now stands above the name, as on phones. Phones and computers are unchanged.
- File: `_src/style.css` (next to `.ngp3`).
- **How to check:** open the site on a tablet held upright, or make the browser window narrow: the five names stand apart, and each menu opens.

## 2026-12-20 (2): Student menu in three groups
- The "Oqıwshılarǵa" menu had 18 links in one long list. They now stand under three small headings: Study, School life, Fun. No link was removed; events, clubs and others only changed places.
- Files: `_src/build.py` (`NAVSEC`: heading + page keys; another menu can get headings the same way), `_src/style.css` (`ngp3`, `ngs`, `ngh`).
- **How to check:** open "Oqıwshılarǵa" on a computer (three columns) and on a phone (three short blocks), in all 4 languages.

## 2026-12-20 (1): Home page: one news section instead of three
- The Telegram news, school news and blog sections are now one section, "Jańalıqlar", where the Telegram news was: the newest post of each, with a link to its full list above the card. The blog card is read live; if the blog is empty or cannot be read, the second newest Telegram post stays in its place.
- "On this day in earlier years" is now a short list of links under the cards. The button to the Telegram channel is gone from this section (the channel is still under Contact and in the footer).
- Files: `_src/build.py` (`home_news`), `_src/tgnews.py` (`home_cards`, `home_otd`), `_src/blog.py` (`home_widget`), `_src/style.css` (`hn-`). Test `portal/tests/ui/check_blog_site.py` changed to match.
- **How to check:** open the home page: under the school photo there is one "Jańalıqlar" section with three cards; the links above the cards open the Telegram archive, the news page and the blog. Look at it on a phone and in all 4 languages.

## 2026-12-19 (39): Storage dashboard (admins): how full GitHub, Supabase, Cloudflare R2 and the Oracle server are
- New portal page `storage.html` (menu "Saqlaw orınları" / Storage, group Management, admins only, switch `FEATURES.storage`). One card per service with a ring gauge (green < 70 %, amber, red ≥ 90 % of the free limit), bars for each limit, a history chart (7 / 30 / 90 days, 1 year), a "full in ~N days" forecast from the growth (straight line through the points) and details (latest GitHub Actions runs, biggest tables, biggest R2 folders and files, the server's services and busiest programs). A strip on top shows the fullest service.
- Free limits used (checked 19 Dec 2026 on the official pages, kept in `sd_settings.limits`, changed with `sd_limits_set()`): GitHub repository 1 GB recommended, Pages site 1 GB; Supabase Free database 500 MB, file storage 1 GB, 50,000 monthly users; R2 10 GB, 1 million Class A and 10 million Class B operations a month.
- Data: Edge Function `portal/functions/storage-monitor` (verify_jwt off, checks the caller itself) saves a snapshot of GitHub, Supabase and R2 every hour (pg_cron `storage-collect`, :17, header X-Storage-Cron = `cron_secrets.storage`) and when an admin presses "Refresh now". R2 sizes come from listing the buckets with the R2 keys the files function already has. Optional secrets: `GITHUB_TOKEN` (read-only; avoids GitHub's limit for shared server addresses), `CF_API_TOKEN` (Account Analytics: Read, for the operation counts), `GITHUB_REPOS`, `R2_BUCKETS`.
- Oracle server: `_src/tools/oracle-agent/kq_agent.py` (stdlib) sends disk, memory, CPU, load, uptime and the state of jurnal-api / caddy / other services every 5 minutes (systemd timer `kq-agent.timer`, installed by `install.sh`, which asks for the key without showing it). The key is made on the page ("Make a key", shown once); only its sha256 is in the database. After 3 days only one Oracle row per hour is kept; everything is kept 400 days.
- Database: `portal/sql/145-storage-dashboard.sql` (tables `sd_snapshots`, `sd_settings`, no grants; `sd_home`, `sd_limits_set`, `sd_oracle_new_key` for admins; `sd_oracle_push` for the agent; `sd_db_stats`, `sd_save` for the function).
- Files: `portal/storage.html`/`storage.js`/`storage-i18n.js` (labels `sm_*`, `sm_title` in i18n.js)/`storage.css` (prefix `smd-`); `config.js` (menu, `NAV_GROUPS`, `FEATURES`); i18n.js/config.js versions raised on all portal pages (`?v=20261219sm`).
- **How to check:** run sql/145, deploy `storage-monitor`, open Portal → More → Storage → "Refresh now": three cards fill in. For the server: Oracle card → "Make a key" → run the shown command on the server and paste the key; within 5 minutes the card says "Live". Test: `python3 portal/tests/ui/check_storage.py`.
## 2026-12-19 (38): AI check: update, free memory, working memory and removing results from the portal
- **Update button** on each computer card: the page reads the bridge file on GitHub, shows "New bridge 2.4 available (this computer has 2.3)", and the dialog shows old → new version, what is new and the file's fingerprint (SHA-256). "Update" sends the fixed command `update <sha256>`; the computer downloads the same address, installs the file ONLY if its fingerprint is exactly that one (a changed or broken file is never run), keeps the old one as `qb_bridge.py.bak` and restarts. Optional: update every computer on an older version at once.
- **Free memory**: the card lists the models Ollama holds (size, % on GPU, working memory) with a "Free" button (command `unload <model>`, like `ollama stop`). If the computer is solving with that model, the page asks and pauses it first.
- **Working memory** (num_ctx) in the computer's Settings: 8,192 … 32,768 or the bridge default (20,480), with an explanation.
- **Remove results…** on the results card: pick a computer + model (switched-off computers too), optionally check the same questions again with another model; a copy is kept first, results a teacher reviewed stay, and earlier removals are listed with **Undo** (also cancels re-checks that have not started). The iPhone removal of tonight is listed there as no. 1.
- Database: `portal/sql/144-ai-tools.sql` (commands `update`/`unload` in `qb_ai_command` + the check on `qb_ai_commands.cmd`, `num_ctx` in `qb_ai_clean_settings`, tables `qb_ai_removals` / `qb_ai_removed_checks` (no grants), `qb_ai_result_sources`, `qb_ai_results_remove`, `qb_ai_removals_list`, `qb_ai_results_restore`). Applied on 19 Dec 2026. The first backup tables `qb_ai_checks_web_backup` / `qb_ai_jobs_web_backup` are no longer needed (their rows are in removal no. 1) but were left in place.
- Bridge 2.4 (`_src/tools/ai-bridge/qb_bridge.py`): `UPDATE_URL`, `WHATS_NEW`, `self_update()`, `loaded_models()` (sent as `info.loaded`), command `unload` (refused while solving with that model unless paused), `num_ctx` from the portal's setting. Installing 2.4 needs the Terminal one last time; after that updates come from the portal.
- Files: `portal/bank-ai-tools.js` (new, `AIX`), `bank-ai.js`, `bank-i18n.js` (`qb_ax_*`, `qb_ai_c_update`, `qb_ai_c_unload`), `bank.css` (`qb-ax-`).
- **How to check:** AI check → a computer on 2.3 shows the yellow "New bridge" line; Update → within a minute its card says "Bridge 2.4: up to date". "Free" next to a model → `ollama ps` is empty. "Remove results…" lists computer + model pairs. Tests: `python3 _src/tools/ai-bridge/test_bridge.py` (also a wrong fingerprint changes nothing), `python3 portal/tests/ui/check_bank_ai.py`.

## 2026-12-19 (37): Question bank: the local AI proposes keys for questions without one
- In the bank's "No key" view, every question without a key now shows what the AI computers chose: "2 models both chose B" (green), "One model chose B: check it yourself", "The models disagree", "The AI is solving it…", or why it was not sent (a picture or reading text; AI solving switched off). Each model's reasoning opens under its line.
- A teacher of the subject presses "Use B as the key": the key is written and the question stays waiting for a check; it is approved as usual, so a key from the AI never reaches a test without a person.
- An admin chooses 1 or 2 computer models in the box at the top of the "No key" view (Settings). Saving also sends the questions without a key that are already in the bank; new ones are sent when they are saved, and again when their text or options change. Phone models cannot solve. Questions with a picture or a reading text are not sent (the computer only gets the question and its 4 options).
- These proposals never appear in the AI check "Open" list, the daily notice or the "No answer" filter.
- Database: `portal/sql/143-ai-solve-no-key.sql` (columns `qb_ai_settings.solve_models/solve_tokens`; functions `qb_ai_solve_set`, `qb_ai_solve_info`, `qb_ai_suggest`, `qb_key_from_ai`, `qb_ai_solve_queue`; trigger `qb_ai_solve_auto`; changes `qb_ai_jobs_need_key`/`qb_key_gone` of 139 and, in place, `qb_ai_open`/`qb_ai_list`). Re-run 143 after 135, 136 or 139. The bridge program on the computers is unchanged.
- Files: `portal/bank.js` (`suggest`, `solveBox`), `bank-i18n.js` (labels `qb_sg_*`, `qb_sv_*`, `qb_e_haskey`), `bank.css` (`qb-sg-`, `qb-sv-`); bank versions raised together (`?v=20261219sz`).
- **How to check:** Sorawlar banki → "Giltsiz" → Settings: write `qwen3.5:9b` → Save ("N jobs sent"). When the MacBook has answered, the card shows the model's letter and the "… gilt bolsın" button. Tests: `sh portal/tests/run.sh` (`tests/rls/143-ai-solve-no-key.sql`), `python3 portal/tests/ui/check_bank.py`.

## 2026-12-19 (36): AI check: iPhone retired, its results removed
- The owner stopped using the iPhone (the 1.5B phone model was too weak: it disagreed with the key on 34% of its questions). The computer `iphone16pro` was switched off (same as "Switch off" in the portal).
- On the owner's request its 82 results (model `web:qwen2.5-1.5b`, none reviewed by a teacher) and its 82 finished jobs were deleted, after a copy was kept in `qb_ai_checks_web_backup` / `qb_ai_jobs_web_backup` (no grants, RLS on, not shown anywhere; copy rows back to undo). "Needs a person" went from 50 to 10.
- The 78 questions that only the phone had looked at (2 were already checked or queued) were queued for qwen3.5:9b on the MacBook as batch `iphone-recheck`, so real key problems still come back to the list.
- No code change. **How to check:** AI check → the iPhone is gone from the computers, the open count is about 10, and the queue of qwen3.5:9b shows the extra waiting work.

## 2026-12-19 (35): AI check: the model no longer forgets the question while thinking
- Ollama gives a model a working memory (context) of only 4096 tokens unless told otherwise (`ollama ps` showed CONTEXT 4096). A typical MacBook answer was ~6,500 tokens, so Ollama dropped the start of the text, the question itself, and the model went on thinking without it. On 19 Dec, 9 of the MacBook's 62 checks gave no answer and all 9 ran to the full thinking limit.
- Bridge 2.3 asks every question with the same working memory of 20,480 tokens (`num_ctx`; always the same number, because a different one makes Ollama load the model again). If a thinking limit would not fit next to the question, it is cut to what fits (written in bridge.log). A computer short of memory can set a smaller `num_ctx` in its `bridge_config.json`. Costs roughly 2-3 GB more memory with qwen3.5:9b.
- Live view: the model line now also shows its working memory ("working memory 20,480 tokens"; red below 8,192 = an old bridge). Label `qb_ail_ctx`, `bank-ai-live.js`/`bank-i18n.js` versions `?v=20261219cx`.
- **How to check:** after updating the bridge, `ollama ps` shows CONTEXT 20480 while it solves, and in the AI check results fewer questions end with "no answer". Tests: `python3 _src/tools/ai-bridge/test_bridge.py`, `python3 portal/tests/ui/check_bank_ai.py`.
## 2026-12-19 (34): AI check: live view of each computer while it solves
- Under each computer in AI check (admins): while it solves, a panel shows the question number and subject, the model, whether it is still thinking or already writing the answer, the time so far, a bar of tokens used out of the thinking limit (red from 85%, with a warning that it may stop without an answer), speed, roughly when it would reach the limit, and the last lines the model wrote (follows the writing; scroll up to stop following).
- Below that, the computer's memory: RAM used / total (red from 90%), swap (red when it grew in the last 30 s = memory full), each model Ollama holds with how much of it is on the GPU (gold when part runs on the CPU), and the CPU load. A Mac does not give the GPU busy % without an administrator password, so it is not shown.
- Updates every second while an admin has the tab open (the page marks the computers as watched for 15 s), every 5 s otherwise, nothing while idle. Phones do not send a live view.
- Database: `portal/sql/142-ai-live.sql` (columns `qb_ai_workers.live`, `live_at`, `watch_until`; `qb_ai_live` for the bridge, `qb_ai_live_get` for admins). Live data never touches `last_seen`, so the statistics (`qb_ai_seen`) are not filled by it. Applied on 19 Dec 2026.
- Bridge 2.2 (`_src/tools/ai-bridge/qb_bridge.py`): `sys_now()` (macOS `vm_stat` = Activity Monitor "Memory Used", `vm.swapusage`; Linux `/proc/meminfo`; Windows RAM only; Ollama `/api/ps`), `live_loop()`; a pause read from the live answer stops at once. Update a computer: copy the new file, then Restart in the portal.
- Files: `portal/bank-ai-live.js` (new, `AIL`), `bank-ai.js` (box in each computer card), `bank-i18n.js` (`qb_ail_*`), `bank.css` (`qb-ail-`); versions `?v=20261219lv`.
- **How to check:** unpause a computer with work waiting and open AI check: within a few seconds a green dot and "Now solving" appear under it and the bar grows every second. Tests: `python3 _src/tools/ai-bridge/test_bridge.py`, `python3 portal/tests/ui/check_bank_ai.py`.
## 2026-12-19 (33): AI check computers work on 1 question at a time
- On the 16 GB MacBook, Ollama was set to keep 3 answers going at once (`OLLAMA_NUM_PARALLEL=3`). Together with the model this filled the memory (yellow/red pressure, swap): answers took 3-15 minutes and several ran out of their thinking limit with no answer.
- The installers now set Ollama to 1 at a time: `install-mac.sh` (`OLLAMA_NUM_PARALLEL=1`, also set at once with `launchctl setenv`) and `install-windows.bat` (`PAR=1`, was 2). The bridge's own default is now 1 job at a time too (the portal setting still wins); the MacBook's portal setting was changed to 1 the same evening.
- Do not run phi4-reasoning by hand while the AI check is working: the two models do not fit in 16 GB together. Pause first.
- **How to check:** on the Mac, run `sh install-mac.sh` again in the bridge folder, quit and reopen Ollama, unpause: `ollama ps` shows qwen3.5:9b at about 7-8 GB, 100% GPU, and Activity Monitor shows no swap growing. Test: `python3 _src/tools/ai-bridge/test_bridge.py`.

## 2026-12-19 (32): AI check: Pause and "Empty the queue" really stop a computer
- Before, a computer kept the jobs it had already taken (up to 30) and went on solving them while paused; emptying the queue removed only jobs nobody had taken, so the computer kept working for hours and its answers were then rejected.
- Now Pause stops the answer being worked out at once and gives the computer's taken jobs back to the queue (not counted as a try). "Empty the queue" removes taken jobs too, and the computer drops them at its next check-in (within ~20 s). The empty-queue button also shows when jobs are only taken.
- Database: `portal/sql/141-ai-stop.sql` (replaces `qb_ai_hello`, `qb_ai_worker_set`, `qb_ai_cancel` of 129; `qb_ai_hello` now also answers `held` = ids of the jobs still this computer's). Re-run 141 after 129. Applied on 19 Dec 2026.
- Bridge 2.1 (`_src/tools/ai-bridge/qb_bridge.py`): asks Ollama in streamed mode so it can stop between two words; rests while paused; throws away inbox jobs not in `held`. Older bridges keep working with 141 but do not stop at once: copy the new `qb_bridge.py` into the bridge folder on each computer, then press Restart in the portal.
- Files: `portal/bank-ai.js`, `bank-i18n.js` (`qb_ai_cancel_q` reworded), versions `?v=20261219st`.
- **How to check:** with a computer solving, press Pause: within ~20 s its log says "stopped: paused from the portal" and `ollama ps` shows nothing working; the queue shows its jobs as waiting again. Tests: `python3 _src/tools/ai-bridge/test_bridge.py`, `python3 portal/tests/ui/check_bank_ai.py`.
## 2026-12-19 (31): Broken-question finder skips questions without a key
- A question saved with "No answer key yet" no longer shows in AI check → "Text problems" with the reason "key". It already has its own "No key" list in the bank, and loading key-less booklets would otherwise bury the really broken questions. A key outside A–D is still a problem, and other problems of a key-less question (same options, strange signs…) are still found.
- Database: `portal/sql/140-text-check-no-key.sql` (changes one rule inside `qb_text_problems` of 137 in place, then works out the flags of key-less questions again). Re-run 140 after 137. No page change.
- **How to check:** save a question with "No answer key yet": the "Text problems" number in AI check does not grow. Tests: `sh portal/tests/run.sh` (`tests/rls/140-text-check-no-key.sql`).

## 2026-12-19 (30): Question bank: questions without an answer key
- A question can now be saved with its 4 options but no right answer: tick "No answer key yet" under the options. It is saved as a draft with a yellow "No answer key" badge and a note, and it has no Approve button, so it can never reach a test. Once someone marks the right option and saves, it goes through the normal check.
- New chip "No key" (with the number) next to the status chips lists these questions; after saving one, the page opens that list.
- The AI check leaves them alone for now (it only compares with a key). A later step will let the local AI propose the key for a teacher to confirm.
- Database: `portal/sql/139-dtm-no-key.sql` (`qb_questions.answer` may be null; check `qb_questions_ok_needs_key`; replaces `qb_set` of 110 and `qb_save`/`qb_list` of 127, new `qb_nokey_count`, triggers `qb_ai_jobs_need_key` on `qb_ai_jobs` and `qb_key_gone` on `qb_questions`). Re-run 139 after 110 or 127.
- Files: `portal/bank.js`, `bank-i18n.js` (labels `qb_nokey*`, `qb_f_nokey*`, `qb_e_nokey`), `bank.css` (`qb-nk`, `qb-nkn`, `qb-nkc`); bank versions raised together (`?v=20261219nk`).
- **How to check:** Sorawlar banki → Jańa soraw → fill the options, tick "Juwap gilti ele joq" → Save: the "Giltsiz" chip shows 1 and the card has no "Tastıyıqlaw" button. Tests: `sh portal/tests/run.sh` (`tests/rls/139-dtm-no-key.sql`), `python3 portal/tests/ui/check_bank.py`.

## 2026-12-19 (29): Question bank: the broken questions repaired
- On the owner's request the questions found by the broken-question finder were repaired straight in the database (no question text in git): 132 English questions lost their stray page numbers; 3 Maths questions got their lost fractions and powers back (keys worked out again by hand, all right); 1 Physics question got a fourth option instead of a second "35" (key 32 checked).
- 5 Maths questions whose formulas lost several signs could not be repaired safely: they are now "Needs fixing" with a note starting `Tekseriw:` for the Maths teacher, so they stay off the papers until fixed.
- Rule change in `portal/sql/137-qb-text-check.sql`: a lone "$" next to a number is money ("$55", "10$"), as in QM (bank-math.js), and is no longer flagged; only an odd "$" around formula signs (\, ^, _, {) is. 2 false alarms went away.
- Every repair is kept in the new table `qb_text_fixes` (text before and after, reason; no grants), so any one can be undone.
- **How to check:** "JI tekseriwi" → "Text problems" shows only the 5 Maths questions; in the Questions tab, search one of the repaired numbers. Tests: `sh portal/tests/run.sh` (24 checks for 137).

## 2026-12-19 (28): Question bank, AI check: the important questions first
- The computers now take questions in order of how soon they matter, inside the model they are working on (the second-opinion work still comes first, as before): 1) questions in a paper test that is still to be sat (this school's tests not archived and held today or later, and tests of other schools), 2) approved compulsory-part questions, 3) other approved questions, 4) draft compulsory-part questions, 5) everything else; the oldest first inside each.
- Questions of a coming test that no computer model has answered yet join the queue by themselves (batch "test"; with the automatic-check model, else the computer model used most recently; pictures and reading texts left out).
- When a test is made, its questions move to the front at once. Approvals and tests that were sat are taken into account every 15 minutes.
- New line at the bottom of the Queue card: "Coming tests (N): X of Y questions checked", and how many of them wait for a person; under it the waiting work per group. Green when every question of the coming tests is checked.
- No change to the bridge program or to which model a computer runs. Phones (web: models) keep their own order.
- Database: `portal/sql/138-ai-priority.sql` (column `qb_ai_jobs.prio`, trigger `qb_ai_prio_set`, statement triggers on `qx_booklets` / `gx_booklets`, pg_cron `qb-ai-prio`, functions `qb_ai_upcoming`, `qb_ai_prio_of`, `qb_ai_in_test`, `qb_ai_prio_refresh`, `qb_ai_upcoming_stats`; replaces `qb_ai_claim` of 135: re-run 138 after 135). Security test `portal/tests/rls/138-ai-priority.sql` (10 checks); `portal/tests/run.sh` now also runs 138.
- Page: `portal/bank-ai-prio.js` (`AIP`, labels `qb_aip_*`, styles `qb-aip-`). Versions of the bank scripts raised together (`?v=20261219x`).
- **How to check:** "JI tekseriwi" → Queue card: the coming-tests line and "Queue order". Make a test with questions not yet checked: within a minute the computer starts on them. Tests: `sh portal/tests/run.sh`, `python3 portal/tests/ui/check_bank_ai.py`.
## 2026-12-19 (27): Question bank: broken-question finder
- New filter "Text problems" in the AI check tab (bank.html → "JI tekseriwi"), for admins and subject teachers (their subjects only). Plain rules, no AI, find questions whose text is broken: a page number from the source stuck in the text, two equal options, an empty option, a key outside the options, a formula with an odd number of "$", a superscript where a fraction was lost ("1¹/x₁"), characters from a bad copy (�, Ã©, &amp;, <br>), almost no question text.
- Each card says what is wrong, and when a computer model found no answer to the same question it says that this is the likely reason. "Open in the bank" opens the question in the bank's own list (search by its number); "The text is fine" hides it until the text, options or key change again (a tick shows the hidden ones).
- On the first run: 142 questions (English 132 with page numbers, English 2 with an open "$", Maths 8 with a lost fraction, Physics 1 with two equal options).
- Every question is checked again when it is saved, so the list stays current.
- Database: `portal/sql/137-qb-text-check.sql` (table `qb_text_flags`, no grants; rules only in `qb_text_problems()`; trigger `qb_text_check` on `qb_questions`; functions `qb_text_counts`, `qb_text_list`, `qb_text_ok`). It adds nothing to `qb_questions` and replaces no earlier function. Security test `portal/tests/rls/137-qb-text-check.sql` (24 checks).
- Page: `portal/bank-ai-text.js` (`AIT`, loaded before bank-ai.js; labels `qb_at_*`, styles `qb-at-`); bank-ai.js only adds the chip and hands the list to it. Versions of the bank scripts raised (`?v=20261219w`).
- **How to check:** "JI tekseriwi" → chip "Text problems" (number = questions waiting) → cards with the reasons; "The text is fine" removes a card; "Open in the bank" shows the question in the Questions tab. Tests: `sh portal/tests/run.sh`, `python3 portal/tests/ui/check_bank_ai.py`.
## 2026-12-19 (26): AI check: the phone's "yes" no longer clears a question; phone answers read better
- The iPhone's small model (`web:qwen2.5-1.5b`) is right only about half the time, so when it agrees with a key that is not proof: on a 4-option question it can land on a wrong key by luck. Now only a computer model agreeing clears a question; every question the phone checks (agree or not) goes to the second-opinion model too. A check of 39 phone results on 19 Dec 2026 found its 10 "the key is wrong" flags were all wrong (the keys were right).
- The phone page now also understands replies that forget the "ANSWER: B" line and end with "the correct answer is B) 7". An "ANSWER:" line saying "none of the above" is still no answer. On the 67 saved phone replies this found 6 more answers and changed none of the others; those 6 saved results were corrected.
- Database: `portal/sql/136-ai-phone-not-verified.sql` (changes `qb_ai_open`, `qb_ai_list`, `qb_ai_mine`, `qb_ai_overview` and the judge trigger function; re-run 136 after 135). Second opinion switched on: `qwen3.5:9b`, 16,000 tokens.
- Files: `portal/ai-worker.js` (`pickAnswer`, `?v=20261219d`), test `portal/tests/unit/ai_pick_test.js`. The bridge program on the computers is unchanged.
- **How to check:** `node portal/tests/unit/ai_pick_test.js`. In "JI tekseriwi", a question the phone agreed on stays "waiting for a second opinion" until the MacBook answers.
## 2026-12-19 (25): Phone worker shows up in the portal as soon as its page is open
- The phone page now tells the portal about itself at once: right after joining, every time the page is opened and when a different model is chosen, not only after the model has loaded. So "Add work" offers the phone's model name and the computers card knows the phone even if the model load crashes.
- The phone's card shows what it is doing: page open / loading the model / waiting for work / solving a question / paused / outside working hours / stopped / model too big, the page closed. The last state stays visible after the phone goes quiet, and models that were too big are listed ("too big for the phone: …").
- A newly joined phone starts with the smallest model `web:qwen2.5-1.5b` (the 3.4 GB model closed Safari on an iPhone 16 Pro).
- Files: `portal/ai-worker.js` (`report()`, `info.state`, `info.toobig`; `?v=20261219c`), `portal/bank-ai.js`, labels `qb_ai_ws_*` / `qb_ai_toobig`, styles `qb-ai-ws` (bank scripts `?v=20261219v`). No database change.
- **How to check:** open kegeyliqm.uz/portal/ai-worker.html on the phone (no need to press Start): within a few seconds the phone's card in AI check says "page open, not working" and "Add work" offers its model. Tests `check_ai_worker.py`, `check_bank_ai.py`.
## 2026-12-19 (24): Question bank, AI check: second opinion
- In the "Automatic check" settings, a third part: "Second opinion". An admin names a second model (for example phi4-reasoning). When any other model disagrees with the key or finds no answer, the question goes to the second model by itself.
- If the second model agrees with the key, the question leaves the open list and the daily notice; it can still be seen under the new filter "Cleared by 2nd opinion". If it also disagrees, the card shows both answers (with both reasonings). While it is still working, the card says "Second opinion coming" and the daily notice waits for it.
- A question now shows ONCE in the open list, however many models looked at it, and one "Fine" / "Needs fixing" closes it for every model ("Undo" opens it for every model). Teachers' numbers count questions, not model answers, and have a "Cleared" column.
- Computers now only get work for models they have installed, and one model per batch, so a computer does not keep swapping two big models in and out of memory. The second model's work comes first when 10+ questions wait for it or the oldest has waited 2 hours; otherwise a computer keeps the model it used last.
- "Also send the questions open right now" (ticked the first time) sends today's open questions to the second model too.
- Database: `portal/sql/135-ai-second-opinion.sql` (columns `qb_ai_settings.judge_model/judge_tokens`, trigger `qb_ai_judge` on `qb_ai_checks`, functions `qb_ai_open`, `qb_ai_judge_set`; replaces `qb_ai_claim`, `qb_ai_list`, `qb_ai_mine`, `qb_ai_review`, `qb_ai_digest`, `qb_ai_overview`: re-run 135 after 129, 130, 131, 133 or 134; keeps the retry numbers of 134; the phone rules of 133: computers never take "web:" work, "web:" flags do not start the daily notice, the second model cannot be a "web:" model). Security test `portal/tests/rls/135-ai-second-opinion.sql` (24 checks). No change to the bridge program.
- Versions of the bank scripts raised together (`?v=20261219u`).
- **How to check:** "JI tekseriwi" → Automatic check → Settings → tick "Ask a second model", choose the model → the box shows "Second opinion: <model> · waiting N". Cards in "Open" show what the second model said. Tests: `sh portal/tests/run.sh`, `python3 portal/tests/ui/check_bank_ai.py`.

## 2026-12-19 (23): Question bank, AI check: automatic retry at the thinking limit
- When the model reaches its thinking limit without giving an answer, the question now goes back into the queue by itself ONCE, with a 1.5× higher limit (12,000 → 18,000; never more than 32,000). If it runs out again, it stays under "No answer" for a person, so nothing loops. A question that gave up far below its limit is not retried.
- Any other new start of a question (automatic check after an edit, "Again without answer", "Retry failed") clears the mark, so a changed question gets its own retry again.
- On by default; switch in "JI tekseriwi" → Queue → Automatic check → Settings ("Retry at the thinking limit"). The Automatic check box shows how many were sent back in the last 24 hours.
- Phones (the iPhone light worker) are retried the same way. The bridge does not change: the database does it when the bridge reports the job done.
- Database: `portal/sql/134-ai-retry.sql` (column `qb_ai_jobs.retried_at`, `qb_ai_settings.retry`, trigger `qb_ai_auto_retry` before update on `qb_ai_jobs`, `qb_ai_retry_set(on)`; replaces `qb_ai_overview` of 133: re-run 134 after 133). Security test `portal/tests/rls/134-ai-retry.sql` (15 checks).
- Versions of the bank scripts raised together (`?v=20261219t`).
- **How to check:** after a question stops at the limit, the queue's "waiting" goes up by one at once and the Automatic check box says "Retry: on, 1 in 24 h"; the question comes back with a bigger limit. Tests: `sh portal/tests/run.sh`, `python3 portal/tests/ui/check_bank_ai.py`.
## 2026-12-19 (22): Phone worker: a model too big for the phone is noticed
- On iPhone a model too big for Safari closes the page while loading (white screen), and no message can be shown then. The phone page now writes a mark before the model loads and removes it when the load ends or the page is left normally. If the mark is still there when the page opens again, the page says which model was too big, chooses the smallest model by itself and marks the big one "too big for this phone" in the list. If even the smallest model crashed, it says the phone cannot run the worker. A model that later loads fine loses its mark.
- Only `portal/ai-worker.js` / `ai-worker.css` (`?v=20261219b`); local saves `aw-loading`, `aw-toobig`. No database change.
- **How to check:** test `python3 portal/tests/ui/check_ai_worker.py` (step 6 makes a crash). On the iPhone: start the 3.4 GB model, let the page go white, open the page again: the red note and `web:qwen2.5-1.5b` are there.

## 2026-12-19 (21): AI check as a Home Screen app, notices to the phone, and an iPhone as a light worker
- **Home Screen app**: bank.html now has its own app manifest (`portal/ai.webmanifest`, name "JI tekseriwi", icon `portal/app/ai-*.png` drawn by `_src/tools/ai_icon.py`). A card at the top of the "JI tekseriwi" tab offers "Add to Home Screen" (one tap where the browser allows it; on iPhone the Share → Add to Home Screen steps). The installed app opens straight on the AI check and shows on its icon how many questions wait for review. The card can be closed (remembered on that phone).
- **Notices to the phone** (admins, through the portal's Telegram bot): in Automatic check → Settings, a new switch "Notice when a computer stops or work is finished". Every 10 minutes the database checks: a working computer silent for 15 minutes (told once per silence; phones never count) and a batch from "Add work" that is completely done (with the numbers: different / no answer / failed). No question text. Off by default; switching it on does not announce old things.
- **iPhone as a light worker**: new page `portal/ai-worker.html` (open it in Safari on the phone). Add the phone like a computer ("Add a computer", e.g. name `iphone`), type the one-time code on the phone, choose a model (`web:qwen2.5-3b` 2.5 GB by default, also `web:qwen3-4b`, `web:qwen2.5-1.5b`), press Start. The model runs inside Safari (WebLLM, needs WebGPU: iOS 26, or the WebGPU flag on iOS 18) and is downloaded once. Screen stays on while it works; best on Wi-Fi and the charger. Then in the portal "Add work" with that model name.
  - Light work only, kept in the database: a phone gets only compulsory-part questions (`qb_topics.level = 'm'`), at most 3,000 tokens of thinking, a 20-minute lease. Computers never take phone jobs and phones never take computer jobs. A phone model cannot be the automatic one. A phone's flags do not start the teachers' daily notice (admins still see them in the tab).
  - In the tab a phone shows "phone asleep" instead of "offline" and has no "models" button. Pause, working hours and Restart (reloads the page) work from the portal.
- Database: `portal/sql/133-ai-phone.sql` (column `qb_ai_settings.watch`, `qb_ai_workers.off_told_at`, table `qb_ai_batch_told`, functions `qb_ai_claim_web`, `qb_ai_watch`, `qb_ai_watch_set`, pg_cron `qb-ai-watch` every 10 minutes; replaces `qb_ai_claim`, `qb_ai_queue` of 129, `qb_ai_digest` and `qb_ai_overview` of 131: re-run 133 after 129, 130 or 131). Security test `portal/tests/rls/133-ai-phone.sql` (31 checks).
- Edge Function `notify`: headings for `qb_ai_offline` and `qb_ai_done` (redeploy from `portal/functions/notify/index.ts`).
- Versions of the bank scripts raised together (`?v=20261219s`, also on dtm.html and student.html).
- **How to check:** on the iPhone open kegeyliqm.uz/portal/bank.html#ai in Safari → the card → Share → Add to Home Screen. Portal → Add a computer `iphone` → on the phone kegeyliqm.uz/portal/ai-worker.html → code → Start (first time the model downloads) → portal: Add work, model `web:qwen2.5-3b`, Maths, 20 → the phone takes them one by one. Tests: `sh portal/tests/run.sh`, `python3 portal/tests/ui/check_bank_ai.py`, `python3 portal/tests/ui/check_ai_worker.py`, `node --experimental-strip-types portal/tests/functions/notify_test.mjs`.

## 2026-12-19 (20): Question bank, AI check: statistics
- New box "Statistika" at the bottom of the computers/queue/results cards on bank.html → "JI tekseriwi" (admins). Closed at first; it reads its numbers only when opened, keeps them 5 minutes and remembers whether it was open. A choice of 7, 14 or 30 days.
- **Daily progress**: checked today, bank questions checked out of all the AI can read, still to check, days left at the pace of the last 7 days, and a bar for each day (agrees / different / no answer).
- **Money saved compared with the API**: what the same checks would have cost on a paid model (Claude Sonnet 5.5, Haiku 5.5 or Opus 5.5, with or without the Batch API discount; the choice is kept in the browser). An estimate: input tokens from the length of each question, output = what the local model wrote. Prices from Anthropic's price page, checked 19 Dec 2026 (`AI_PRICES` in bank-ai-stats.js).
- **Thinking limit** per model: how many checks stopped at the limit without an answer, how many tokens the answers really used (half / 9 in 10 / most), and advice: raise the limit when 1 in 10 or more stop at it, lower it when 95 % of answers use under 60 % of it. Advice only, nothing changes by itself.
- **Speed of each computer**: checks, average seconds and tokens, tokens per second, questions per working hour, hours on / working, how often it agrees with the bank.
- **When each computer was on**: a line per day in 10-minute blocks (on and idle / solving questions), Tashkent time. Recorded from now on; the earlier days are filled from the times of saved checks.
- The bridge does not change and needs no reinstall: the history is written by the database whenever a computer calls in.
- Database: `portal/sql/132-ai-stats.sql` (table `qb_ai_seen`, trigger `qb_ai_seen_log` on `qb_ai_workers`, function `qb_ai_stats(days)`, admins only; safe to run twice, needs 128 + 129). Security test `portal/tests/rls/132-ai-stats.sql` (14 checks), run by `portal/tests/run.sh`.
- Page: `portal/bank-ai-stats.js` (`AIS`, labels `qb_ais_*` in bank-i18n.js, styles `qb-ais-` in bank.css). Versions of the bank scripts raised together (`?v=20261219r`). Already run on the live database on 19 Dec 2026 (as migration `131_ai_stats`, before the file got its number 132).
- **How to check:** bank.html → "JI tekseriwi" → open "Statistika" at the bottom: the MacBook shows in the speed table and today's line of the timeline fills in as it works. Tests: `python3 portal/tests/ui/check_bank_ai.py`, `sh portal/tests/run.sh`.
## 2026-12-19 (19): Question bank, AI check step 4: daily notice to subject teachers
- In the "Automatic check" settings (bank.html → "JI tekseriwi"), a second switch: "Send the daily notice". Monday to Saturday at 15:00 (Tashkent), every subject teacher with questions to look at gets ONE notice in the portal and on Telegram: "AI check: N new questions" with the number waiting per subject, and a button that opens the AI check tab. Admins get one for all subjects.
- Only new flags start a notice (found since the last notice); nobody is reminded every day of the same questions. Switching it on starts counting from that moment. No question text and no answers in the notice. Off by default.
- Database: `portal/sql/131-ai-digest.sql` (columns `qb_ai_settings.digest/digest_at`, functions `qb_ai_digest`, `qb_ai_digest_set`, `qb_ai_sname`, pg_cron job `qb-ai-digest` at 10:00 UTC Mon–Sat; replaces `qb_ai_overview` of 130: re-run 131 after 130). Security test `portal/tests/rls/131-ai-digest.sql` (11 checks).
- Edge Function `notify`: heading "🤖 JI tekseriwi: qaraw kerek" for the new notice kind `qb_ai_open` (redeploy from `portal/functions/notify/index.ts`).
- Versions of the bank scripts raised together (`?v=20261219q`).
- **How to check:** "JI tekseriwi" → Automatic check → Settings → tick "Send the daily notice" → the box shows "Notice to teachers: on, 15:00". Tests: `sh portal/tests/run.sh`, `python3 portal/tests/ui/check_bank_ai.py`, `node --experimental-strip-types portal/tests/functions/notify_test.mjs`.

## 2026-12-19 (18): Question bank, AI check step 3: automatic check of new and changed questions
- New box "Automatic check" in the Queue card of bank.html → "JI tekseriwi" (admins): switch it on with a model and a thinking limit. From then on every question added to the bank (imports, a teacher's new question) and every question whose text, options or key change goes into the AI queue by itself. Nobody has to press "Add work" after an import.
- The fix loop closes by itself: when a teacher corrects a question that was sent to "Needs fixing", it is checked again and its old decision is opened again; if the AI now agrees, it leaves the "Open" list without anybody touching it. A change of status alone (approve, reject) does not queue anything.
- Left out as before: questions with a picture or a reading text, and rejected questions. Off by default; switching it off stops new jobs (jobs already in the queue stay).
- Database: `portal/sql/130-ai-auto.sql` (table `qb_ai_settings`, trigger `qb_ai_auto` on `qb_questions`, functions `qb_ai_auto_queue`, `qb_ai_auto_set`; replaces `qb_ai_overview` of 129: re-run 130 after 129). Security test `portal/tests/rls/130-ai-auto.sql` (11 checks).
- Versions of the bank scripts raised together (`?v=20261219p`).
- **How to check:** "JI tekseriwi" → Automatic check → Settings → Switch on → save. Edit any question's text in the bank: within a minute it shows as waiting in the queue. Test: `python3 portal/tests/ui/check_bank_ai.py`.

## 2026-12-19 (17): Question bank, AI check step 2: everything controlled from the portal, review by subject teachers
- **Computers** (admins): "Add a computer" gives a one-time code (30 minutes); on the computer `python3 qb_bridge.py --setup CODE`. The computer makes its own password and sends only its sha256, so no password passes through the portal or a chat. Each computer shows its state (working / paused / offline / waiting for its code), memory, free disk, installed models, speed and its last commands, with buttons: pause / resume, settings (questions at once, working hours such as 18-07, jobs per fetch, give-back time), install or remove a model, restart, new code, switch off (asks first; its password stops working and its jobs go back to the queue). There is no command that runs anything else on a computer.
- **Queue** (admins): "Add work" (model, subjects with the number of usable questions, approved / waiting / both, language, how many, thinking limit, "again for already solved"); questions with a picture or a reading text are left out because the model cannot see them. Per model: "again without answer" with a bigger limit, "retry failed", "empty the queue" (asks first; results stay).
- **Review**: the list opens on "Open" (different answer + no answer, not reviewed yet). "Fine, the bank is right" or "Needs fixing" with an optional note: the question goes to status "Needs fixing" with a note starting "JI:" (like the answer check), so it cannot get into a new test. "Undo" on reviewed cards. **Subject teachers** now see the tab too, with only their subjects: their numbers and the review, no computers or queue.
- **Bridge program** in the repository: `_src/tools/ai-bridge/` (`qb_bridge.py` 2.0, `install-mac.sh`, `install-windows.bat`, `README.md`, `test_bridge.py`). No passwords or questions in it. It talks to the portal every 20 s (models, memory, disk, version), keeps working without internet (jobs wait in inbox/outbox), waits instead of failing when Ollama is closed, keeps a log `bridge.log`, and the installers start it at every login.
- Database: `portal/sql/129-ai-check-controls.sql` (new table `qb_ai_commands`; columns `qb_ai_workers.paused/settings/info/enrol_*`, `qb_ai_checks.review/reviewed_*`; functions `qb_ai_hello`, `qb_ai_cmd_done`, `qb_ai_enrol`, `qb_ai_queue`, `qb_ai_retry`, `qb_ai_cancel`, `qb_ai_worker_add/_set/_off`, `qb_ai_command`, `qb_ai_review`, `qb_ai_mine`; replaces `qb_ai_claim`, `qb_ai_overview`, `qb_ai_list` of 128: re-run 129 after 128). Security test `portal/tests/rls/129-ai-check.sql` (34 checks), run by `portal/tests/run.sh`.
- Versions of the bank scripts raised together (`?v=20261219o`). Tests `check_bank.py` / `check_bank_spot.py`: a teacher now has 3 tabs.
- **How to check:** bank.html → "JI tekseriwi" → Add work → Maths, 50 → the MacBook takes them within a minute. Pause it: "in hand" stops growing. Tests: `python3 portal/tests/ui/check_bank_ai.py`, `python3 _src/tools/ai-bridge/test_bridge.py`, `sh portal/tests/run.sh`.

## 2026-12-19 (16): Code map for Claude (graphify)
- CLAUDE.md has a new short section: every Claude account first builds or reads a map of the code (graphify, free, about 30 seconds) instead of searching through all files. This saves tokens. Notes only, nothing on the website or in the portal changes.
- The map (`graphify-out/`) stays on each computer and is never committed (it would be published by the build).
- **How to check:** on a computer with the repository run `pip install "graphifyy[sql]"` and `graphify update .`, then open `graphify-out/GRAPH_REPORT.md` (or `graph.html` in a browser).

## 2026-12-19 (15): Question bank: "AI check" tab (step 1, read-only)
- New tab "JI tekseriwi" (AI check) on bank.html, admins only. School computers running a local AI model (Ollama) solve bank questions on their own, through a small bridge program on each computer (not in this repository). The database compares each answer with the saved key; the bank itself is never changed.
- The tab shows: the computers (working / offline, last contact, questions in hand, done in 24 h, speed), the queue per model with a progress bar and the time left (from the questions solved in the last hour), results per subject, and the checked questions with filters "Different answer" (default), "No answer", "Agrees", "All" and a subject. Each card shows the question, the key in the bank (green), the AI's pick (dashed), a warning when the key was changed after the check, and the AI's reasoning behind a button. Numbers refresh every 30 seconds. Read-only: queueing, pausing and retrying come in later steps.
- Database: `portal/sql/128-ai-check.sql` (tables `qb_ai_workers`, `qb_ai_jobs`, `qb_ai_checks`, no grants; bridge functions `qb_ai_claim` / `qb_ai_finish` with a machine password, only its sha256 is stored, the key never leaves the database; page functions `qb_ai_overview`, `qb_ai_list`, admins only). The tables and bridge functions were already created on 19 Dec 2026; the file is safe to run again.
- Versions of the bank scripts raised together (`?v=20261219n`). Test `check_bank_spot.py` now expects 6 admin tabs.
- **How to check:** bank.html → "JI tekseriwi": the MacBook shows as working while its bridge runs; "Different answer" lists the questions to give to the subject teacher. Test: `python3 portal/tests/ui/check_bank_ai.py`.

## 2026-12-19 (14): Paper tests: four additions to the cover of a booklet
- A small QR code beside the booklet number (it holds the test number and the booklet number, `KQMB-…`; the sheet reader does not take it for an answer sheet).
- A short type code under the number when the booklet has block subjects, e.g. "Tur: FM" = Physics + Maths (M, F, K, B, E, T, G, O, U, R, H), so booklets can be sorted at a glance.
- Four boxes instead of two: surname, name, class, signature. On a booklet printed for a named student the surname and name are filled in.
- A line at the foot: copying the booklet and handing it to others is forbidden.
- Also for booklets of other schools. Page only, no database change; the answer sheet is not touched.
- **How to check:** bank.html → Tests → a test → open a booklet: the cover shows the QR code, the type code and the four boxes.

## 2026-12-19 (13): Question bank: pictures and reading texts
- **Picture:** a question can carry one picture (a drawing, a graph, a circuit). In the form of a question press "Súwret qosıw"; the browser makes it small first. It is shown under the question text in the bank, in the answer check, in the fix cards and in the printed booklet. Options that are pictures themselves (four drawings as A–D) are not covered yet. The student's list of mistakes does not show the picture yet.
- **Reading text:** button "Tekstler" over the list of questions: a text is saved once (name, language, text up to 3,000 signs) and a question is tied to it in its form. In a test the text is printed first, under a heading like "13–16-sorawlar ushın tekst", and its questions stay together under it; the other questions are still mixed by chance. When a text is changed, its approved questions go back to be checked.
- When a test is made, the picture and the text are frozen into the booklet like the question itself, so later changes in the bank do not touch a test already made. The same for tests of other schools.
- Database: `portal/sql/127-dtm-pictures-texts.sql` (new table `qb_passages`, columns `qb_questions.image` / `passage_id`; replaces `qb_list`, `qb_save`, `qb_spot_next`, `qx_make`, `gx_make`). Until it is run the page hides the new buttons and works as before.
- **How to check:** bank.html → "Tekstler" → new text; then New question → choose the text, add a picture → the card shows both. Tests: `python3 portal/tests/ui/check_bank_pics.py`.

## 2026-12-19 (12): Question bank: formulas in questions
- A formula can now be written in a question, an option or the solution between two `$` signs, in LaTeX: `$\frac{3}{4}$` is a fraction, `$\sqrt{x+9}$` a root, `$x^2$` a power, `$a_1$` an index, `$\begin{cases} x+y=7 \\ x-y=3 \end{cases}$` a system. It is drawn like in a textbook in the bank, in the answer check, in the fix cards, in the printed booklets (also of other schools) and in the student's list of mistakes.
- The form of a question shows a short hint and, as soon as a formula is typed, a preview. Money stays money: "$5 and $10" is not a formula. None of the questions already in the bank changes (checked on the live bank: no question has such a pair of `$`).
- New file `portal/bank-math.js` (`QM`): the only place where question text becomes HTML. The drawing library (KaTeX) is fetched from jsdelivr only when a formula turns up; without it the text is shown as typed. Page only, no database change.
- **How to check:** bank.html → New question → type `$\frac{1}{2}$` in the question: the preview under the form shows a fraction. Tests: `node portal/tests/unit/bank_math_test.js`.

## 2026-12-19 (11): Paper tests: new look of the question booklets
- Cover: four boxes under the title (booklet number in a thick frame, questions, time, maximum points), a total row in the subject table, the rules in a tinted panel with a heading, framed boxes for the name and class instead of underscores, a smaller logo.
- Question pages: each subject starts with a tinted band that also shows its question numbers and the points for one question; question numbers and the letters A) B) C) D) are navy; options stand in fixed columns (4 in a row up to 6 signs, 2 in a row up to 16, else one per line) and the second line of a long option is indented.
- The same for booklets of other schools and for the compact print. The answer sheet, the keys and the seating list are not changed. Page only, no database change. A 90-question sample came out with the same number of pages as before (7, compact 6).
- Test `check_bank.py`: a teacher now sees two tabs (Questions, Answer check) since entry (10); the test expected none.
- **How to check:** bank.html → Tests → a test → open a booklet: the preview shows the new cover and pages. Print one booklet on the school printer and look at the grey bands before printing a whole class.

## 2026-12-19 (10): Question bank: spot-check of the answer keys by subject teachers
- New tab "Juwaplardı tekseriw" (Answer check) on bank.html, for admins and for every teacher who was given a subject (teachers now see two tabs: Questions and Answer check). The teacher gets approved questions of the subject picked at random, **without** the saved answer, and marks the option they think is right. Same as the bank = the key is confirmed and the next question comes. Different = the saved answer is shown and the teacher chooses: "the bank is right, my slip", "the bank is wrong, mine is right" or "the question itself is faulty" (a note is needed). The last two send the question to "Needs fixing" with a note starting "Tekseriw:", so it cannot get into a new test. "Skip" saves nothing.
- The first page of the tab shows for each subject: approved questions, how many were checked out of 30, and the share of mistakes. 30 is only a target, a teacher may go on. Each question is checked once; a teacher is not given questions they wrote themselves. Tests that were already made are not touched.
- Database: `portal/sql/126-dtm-key-check.sql` (new table `qb_spot`, no grants; functions `qb_spot_next`, `qb_spot_answer`, `qb_spot_stats`). Tried on live data without saving: 30 Maths questions in 27 ms, a wrong key on one Chemistry question (status and note as expected, a second check refused), nothing left behind.
- **How to check:** bank.html → "Juwaplardı tekseriw" → Start at a subject → mark answers. Mark a wrong option on purpose and press "the bank is right, my slip": nothing changes in the bank. Test: `python3 portal/tests/ui/check_bank_spot.py`.

## 2026-12-19 (9): DTM tests for other schools: fixing a mistake in a question of a test already made
- On dtm.html → a test → "Tekshirish · natijalar" there is a new card "A mistake in a question", the same tool as for our own tests: enter the version (booklet number) and the question number, see the question as printed, then either mark another option as right or cancel the question (everybody gets the point), or put the original key back. The other versions of that test are fixed by themselves and the saved results are worked out again. The bank itself is never changed from there.
- Every such fix sends our admins a notice with the bank question number and the school ("DTM bank: № 123 · school"), so a wrong key found by another school gets checked in the bank too.
- Database: `portal/sql/125-dtm-guest-fixes.sql` (new table `gx_fixes`, functions `gx_find`, `gx_fix`; uses `qx_fix_item` and `qx_score` of 114). Tried on live data without saving: cancel + undo of one question of a guest test, 7 admin notices, nothing left behind.
- **How to check:** dtm.html as the teacher of another school → a test → scan page → the card at the bottom → version 1, question 11 → "Cancel the question" → the keys sheet shows "cancelled" at that number; "Back to the original key" puts it back. Test: `portal/tests/ui/check_dtm.py`.

## 2026-12-19 (8): Paper tests: the booklet preview warns when a question does not fit on the page
- A question taller than a whole column (a very long text with long options) was cut off at the bottom of the page without a word. The preview of a booklet (one booklet or all of them) now checks every column and shows a red line under the title: "Does not fit on the page and will be cut off (booklet: questions): 103: 47". Shorten or replace the question before printing. The same for booklets of other schools. Page only, no database change.
- **How to check:** open any booklet: no red line. Test: `portal/tests/ui/check_dtm.py` (it opens a booklet with a huge question and expects the line).

## 2026-12-19 (7): DTM tests for other schools: a subject is offered only with a complete topic plan
- The page for other schools offered a subject as soon as every topic that exists had an approved question, even when the plan had fewer (or more) topics than the part needs. Now the plan must be complete: 10 topics for a compulsory subject, 30 for a Block, the same rule as for our own tests. Nothing changes today (all nine plans are complete); it matters when a new subject such as Physics is being filled in.
- Database: `portal/sql/124-dtm-guest-plan.sql` (replaces `gx_ready` of 116: re-run 124 after 116). No page change.
- **How to check:** dtm.html shows the same parts and Block subjects as before.

## 2026-12-19 (6): Telegram headings for the paper-test notices
- The Telegram messages "results are ready" (students), "account approved" and "booklets added" (other schools) started with the spare heading "🔔 Portal". They now have their own headings in Karakalpak and Uzbek. Edge Function `notify` (redeploy from `portal/functions/notify/index.ts`).
- **How to check:** approve or top up a teacher of another school who connected Telegram: the message starts with "DTM testleri: …". Test: `node --experimental-strip-types portal/tests/functions/notify_test.mjs`.

## 2026-12-19 (5): Paper tests: the average on the student's page counts certificates too
- On the student's "Paper tests" tab the student's own points and place counted the certificate points for skipped parts, but the average of the test did not, so a student with a certificate looked further above the average than they were. The average now uses the same total.
- Database: `portal/sql/123-dtm-avg-total.sql` (replaces `qx_student_results` of 119: re-run 123 after 119). No page change.
- **How to check:** a published test where somebody skips a part with a certificate → that student's page → the average is higher than before and equals the average of the "Total" column of the results table.

## 2026-12-19 (4): Paper tests: the "results are ready" notice goes out only once
- Hiding the results of a test and publishing them again sent every student the notice a second time. Now the test remembers the first notice; publishing again asks "Publish again? No notice is sent this time" and stays silent. A sheet scanned after the first publish gets no notice (the student sees the result on the page).
- Database: `portal/sql/122-dtm-notice-once.sql` (`qx_exams.told_at`; replaces `qx_set` of 119: re-run 122 after 119).
- **How to check:** a test with results → Publish (toast with the number of notices) → Hide → Publish: the question says no notice, the toast says "Published again", and the student's bell has one notice, not two.

## 2026-12-19 (3): Paper tests: a cancelled question shows as right in the student's window and in Excel
- After a question was cancelled ("A mistake in a question" → cancel), the saved points were right, but the window of one student's sheet counted that question as wrong (fewer points on screen than saved), and the Excel file coloured it as a mistake and left it out of "solved". Now the window shows ✓ for it and the same points as the database; Excel colours it as right and counts it as solved. Page only, no database change. The same for tests of other schools.
- Other schools: the "how to pay" text now has a price list (30 booklets 60,000 so‘m, 100 for 180,000, 300 for 450,000; the first 30 free). Change it in Sorawlar banki → other schools.
- **How to check:** a test with results → cancel a question → Scan and results → open a student who answered it wrong: ✓ at that number and the points equal the table. Test: `portal/tests/ui/check_bank_scan.py`.

## 2026-12-19 (2): DTM tests for other schools: at least 10 copies for every version
- One copy costs one booklet, but a test with 1 copy and 3 versions still gave 270 questions with keys for 1 booklet, so the 30 free booklets were enough to copy a large part of the bank. Now a test needs at least 10 copies for every version (3 versions = at least 30 copies). dtm.html says so under the form and keeps the button off; the database refuses it too. A class test (30 copies, 3 versions) costs the same as before.
- Admin setting "Copies for each version (at least)" in Sorawlar banki → other schools (1–100, starts at 10).
- Database: `portal/sql/121-dtm-guest-min.sql` (`gx_settings.min_per_version`; replaces `gx_me`, `gx_make`, `gx_admin_settings` of 119: re-run 121 after 116, 117 or 119).
- **How to check:** dtm.html as a teacher of another school → 3 versions, 20 copies → the note "3 versions need at least 30 copies" and the button is off; 30 copies → it works. Test: `portal/tests/ui/check_dtm.py`.

## 2026-12-19 (1): Paper tests: a class gets its test even when the bank lacks one student's subject
- Before, one student with Physics or Law as a Block subject (no such questions in the bank yet) kept the "Make" button off for the whole class. Now the test is made for everybody else, and that student is in the list "Students who will be left out" with the reason "no questions in the bank for the subject". The box "The bank is missing questions" still says which subject is missing. A part the student skips with a certificate does not count.
- Database: `portal/sql/120-dtm-bank-out.sql` (replaces `qx_students` and `qx_check` of 118: re-run 120 after 118; `qx_make` is unchanged). Tried on live data without saving: class 11, whole test in Uzbek = 21 students sit, 16 left out (Physics, Law), 1 without a subject plan.
- Bank clean-up the same night (data only, no code): the old number at the start of 153 English questions removed, 21 exact duplicates rejected, 14 Chemistry questions with a broken reaction scheme set to "needs fixing".
- **How to check:** Sorawlar banki → Testler → Jańa test → 11-klasslar → all five parts → the button "Make" is on, and the left-out list names the students with Physics or Law. Test: `portal/tests/ui/check_bank.py`.

## 2026-12-18 (17): The notify function in git now matches the live one
- The copy of `portal/functions/notify/index.ts` in git was older than the deployed function: it still had the old "setup" (take the bot's webhook) and no road for link messages forwarded by the check-in bot. Deploying it would have stopped "Connect Telegram" from working. The file now has the live code: `/start <code>` messages come forwarded by the check-in bot with header `X-Portal-Forward-Key` (= `cron_secrets.tg_forward`), Telegram's own header still works, and `setup` is switched off (the check-in bot owns the webhook). Live version 13 (deployed with #208) is this file.
- **How to check:** portal → Profile → "Connect Telegram" → the bot answers "Telegram jalǵandı". Test: `node --experimental-strip-types portal/tests/functions/notify_test.mjs`.

## 2026-12-18 (16): Paper tests: results for students, a tidy list, compact booklets; other schools: protection, logo, Telegram
- **Results for our students.** Test page → new card "Students cannot see the results yet" → "Publish": every student sees on their own page (new tab "Paper tests") the ring with points out of the maximum, place in the test, the average, a bar for each part (certificates in gold), "Topics to revise" and every wrong or blank question with their answer and the right one; a line of their % over time. Class teachers see it too; admins see unpublished tests (marked). Students with a portal account get a notice when results are published. "Hide" takes them away again.
- **List of tests.** Search (name, class, number), class filter, month groups with a date tile, how many sheets are checked (bar), the average %, "Students see it" badge, and an archive (button "Move to the archive" on the test page).
- **Compact booklets.** In the print preview of booklets: "Compact (fewer pages)" (smaller type and gaps; the choice is kept on the device) and the number of pages.
- **Other schools.** At most 3 versions a test (admin setting "Versions in one test"), so fewer questions leave the bank; every booklet page and the keys carry "kegeyliqm.uz · G<number>" so copied pages can be traced. Their own school logo on booklets and answer sheets (uploaded on dtm.html, made small and kept in the database). "Connect Telegram" on dtm.html: a message when the account is approved and when booklets are added (also in the bell). A welcome card once after approval.
- Database: `portal/sql/119-dtm-more.sql` (`qx_exams.published_at`, `archived`; `qx_list` with results/average; `qx_set`; `qx_student_results`; `gx_settings.max_versions`; `gx_accounts.logo`; `gx_set_logo`, `gx_tg_code`, `gx_tg_off`; replaces `gx_me`, `gx_make`, `gx_get`, `gx_admin_set`, `gx_admin_topup`, `gx_admin_settings` of 116/117: re-run 119 after them). Edge Function `notify`: guests may ask for the bot's name and flush (redeployed).
- **How to check:** Sorawlar banki → Testler (list, archive) → a test → Járiyalaw → the student's page → "Qaǵaz testler". dtm.html → "Papers and notices". Tests: `check_bank.py`, `check_dtm.py`, `check_student_qx.py`.

## 2026-12-18 (15): Paper tests: Block subject chosen by name; Google sign-in on the DTM page
- New test → after clicking "I blok" or "II blok" a box appears: "Each student's own subject" (as before, from the certificates page) or one subject by name for everybody (for example Biology). Students without a subject plan (8th-graders) can now sit a Block. A Block certificate counts only when the chosen subject is the student's own; a student whose own Block II equals the chosen Block I is left out with the reason shown.
- dtm.html (other schools) now has "Continue with Google" (and Apple/Telegram when switched on); after the first sign-in it asks for the name and school once and comes back to dtm.html.
- Database: `portal/sql/118-dtm-block-choice.sql` (`qx_students`, `qx_check`, `qx_make` get `p_b1`, `p_b2`; re-run 118 after 115).
- **How to check:** Sorawlar banki → Testler → Jańa test → Tańlanǵan oqıwshılar → an 8th-grader → I blok → choose "Biologiya" → the test can be made. kegeyliqm.uz/portal/dtm.html shows the Google button. Tests: `check_bank.py`, `check_dtm.py`.

## 2026-12-18 (14): DTM tests for other schools, step 2: checking sheets and results
- On dtm.html every test now has "Tekshirish · natijalar": the teacher of the other school photographs the answer sheets with the phone (or picks many photos at once). The photos are read on the phone and never sent anywhere; only the letters go to the database, which works out the points from the frozen key. Unclear marks are shown for a person to decide; a sheet can also be typed in by hand.
- Results table (best first) and the same Excel file as ours (results, all answers, how many solved each question). Sheets have no names; the teacher can write a student's name on any sheet (it then also prints on the answer sheet).
- The school's own scanner (bank.html) is the same code (`bank-scan.js` now takes a set of database functions, `SC.api`); nothing changes for it.
- Database: `portal/sql/117-dtm-guest-results.sql` (table `gx_results`, column `gx_sheets.name`; `gx_save_result`, `gx_results_list`, `gx_result_delete`, `gx_sheet_name`; replaces `gx_list`/`gx_get` of 116: re-run 117 after 116). Only the owner of the test and our admins see the results.
- Fix: a teacher of another school who signs in on the main login page (for example with Google) got the school's "finish registration" form (code, student/teacher). That form now has a link "A teacher from another school? Go to the DTM tests page", and anyone who signed up on dtm.html is sent there by itself.
- **How to check:** dtm.html → a test → "Tekshirish · natijalar" → "Qo‘lda" on seat 1 → mark a few answers, write a name → Saqlash: the points and the name appear in the table. Test: `portal/tests/ui/check_dtm.py`.

## 2026-12-18 (13): DTM tests for teachers of other schools (step 1)
- New page `portal/dtm.html`: a teacher of another school opens an account (name, school, region, phone, e-mail, password), confirms the e-mail, and waits. After an admin approves, they get the free trial booklets, choose the compulsory parts and the Block I/II subjects, the language, the number of versions and copies, and print booklets, answer sheets and keys with THEIR school's name (no Kegeyli logo). One copy = one booklet credit; more booklets are added by hand after a payment. They never see the bank, our students or any school data.
- Bank → new tab "Basqa mektepler" (admins only): the link to give out, settings (free booklets, tests a day, copies per test, payment text), the list of teachers (approve, block, add booklets with the amount paid, history and the keys of their tests).
- School teachers and students who open dtm.html are sent to the bank; a guest who opens the portal is sent to dtm.html.
- Database: `portal/sql/116-dtm-guests.sql` (role `guest`; tables `gx_*` with no grants; `gx_me`, `gx_register`, `gx_options`, `gx_make`, `gx_list`, `gx_get`, admin `gx_admin*`). Guest tests do not count in `used_n`. Scanning their sheets comes later (step 2); paying online (Click/Payme) after that.
- **How to check:** open kegeyliqm.uz/portal/dtm.html in a private window → create an account with a second e-mail → confirm → portal → Sorawlar banki → Basqa mektepler → Tastıyıqlaw → back on dtm.html make a test with 5 copies → the balance goes down by 5 and the booklets show the other school's name. Test: `portal/tests/ui/check_dtm.py`.

## 2026-12-18 (12): Counsellor course — practice tests on the course page
- New section "Practice tests" on course/ (4 languages): one tab per lesson (1.1, 1.2, 1.4) + "Mixed: all lessons".
- Each lesson's bank = its 5-question check + 8–9 new questions (25 new in all, only facts the lesson pages teach). A lesson tab shows 8 random questions, the mixed tab 12 out of 40; "New questions" draws a new set. The explanation appears right after each answer.
- The best score shows on each tab (this browser only, keys `p1.1`, `p1.2`, `p1.4`, `pmix` in `kqm_course_v1`). Practice never counts for progress, the Module 1 test or the certificate.
- Code: questions `PRACTICE` in `_src/coursequiz_data.py`; `practice()` + mode `practice` (option `n` = random subset) in `_src/coursequiz.py`; styles `cq-p*` in style.css.
- **How to check:** kegeyliqm.uz/en/course/#practice → pick a tab, answer all → score + "New questions"; the tab shows "Best: x/y"; the progress bar above stays the same.

## 2026-12-18 (11): Counsellor course — Lesson 1.4 "SOP case study: UK G5 Computer Science"
- New page course/sop-case/ (4 languages) from the 1.4 seminar presentation by Ye Wenbing: student profile card, G5 offer rates, application plan, subjects, TMUA/ESAT plan, prep cadence, two-year timeline, project story, five signed cards, discussion and the homework task.
- Requirements were checked on the official pages (Cambridge, Oxford, Imperial, UCL, UAT-UK) for 2027 entry. The slide's plan listed both Oxford and Cambridge; UCAS allows only one a year, so the page puts them in one row with "or" and says why.
- New part "For our pupils": what changes for a pupil from Uzbekistan (11 years, A-Levels, Further Maths as a private candidate, test centres, money, a project with free resources).
- 5-question check at the end (`coursequiz_data.py` `LESSON["1.4"]`); the course page shows the lesson and counts it in the progress. Lesson 1.2 now leads to 1.4. The Module 1 test is unchanged (its text now says it covers 1.1 and 1.2).
- Comments: the 1.2 page used the key `course-admissions`, which the database refuses (it needs `YYYY-MM-DD-…`); now `2026-12-10-course-admissions`. Lesson 1.4 uses `2026-12-18-course-sop-case`.
- Code: `_src/coursesop.py` (page, texts, data), styles prefix `k4-` in style.css.
- **How to check:** kegeyliqm.uz/en/course/ after the build → lesson 1.4 card → open it, answer the 5 questions; the course page then shows "✓ Check". Try a comment on lesson 1.2.
## 2026-12-18 (10): Choosing students for a paper test finds everybody
- The student search now covers every class of the school year (grades 5–11, before only 9–11), matches names without the marks of the letters (a = á, i = ı, o = ó, g = ǵ) and word by word in any order, and shows up to 30 names.
- Typing a class ("9-A", "9a") lists the whole class.
- **How to check:** portal → Sorawlar banki → Testler → Jańa test → Tańlanǵan oqıwshılar → type "9-a" or a name without the special letters. Test: `portal/tests/ui/check_bank.py`.

## 2026-12-18 (9): Teacher categories after the December attestation
- Begdullaev Dastanbek (Russian) now shows Joqarı kategoriya (attestation certificate TIFV-PA-O 0015922, 15.12.2026, 86 points); the result is also on his profile.
- Updated from the 15.12.2026 attestation certificates: Atashov Aziz → Joqarı, Uzaqbaeva Aysanem → Joqarı, Zaripbaev Ajinyaz → Birinshi, Berdibaev Salamat → Ekinshi, Dilmuratov Damir → Ekinshi.
- Now 44 teachers: Joqarı 18, Birinshi 16, Ekinshi 6, Qánige 4. Data only in `_src/teachers.py` (and the achievement line in `_src/profiles.py`).
- **How to check:** kegeyliqm.uz/teachers/ after the build → the category buttons show 18 / 16 / 6 / 4; open teachers/begdullaev-dastanbek/.

## 2026-12-18 (8): A paper test for one student (or a few chosen students)
- New test → "Kimler ushın": Klasslar (as before) | Tańlanǵan oqıwshılar. Type a name, pick one or more students; the test is made only for them, with their own Block subjects and certificates (e.g. a student who missed the test day).
- Database: `portal/sql/115-dtm-students.sql` (column `qx_exams.student_ids`; `qx_students`, `qx_check`, `qx_make` get `p_students`; re-run 115 after 113).
- **How to check:** portal → Sorawlar banki → Testler → Jańa test → Tańlanǵan oqıwshılar → type a name. Test: `portal/tests/ui/check_bank.py`.

## 2026-12-18 (7): A mistake in a question of a paper test that was already made
- Test page → new card "Sorawda qáte": write the booklet number and the question number a student or teacher reports → the question as printed, its right answer, the bank number and topic, how many booklets and checked results have it, and earlier fixes.
- Buttons: "Bankta dúzetiw" (opens the question in the bank: corrected there, it goes back to draft and future tests get the new version); "Durıs juwaptı ózgertiw" (this test only: choose the right option as printed in that booklet, it is found in every other booklet whatever the order); "Sorawdı biykar etiw" (everybody gets the point); "Basındaǵı juwapqa qaytarıw" (back to the key of the day the test was made).
- After every fix the saved results with this question are worked out again; sheets scanned later count the same way. Answer keys print "biykar" for a cancelled question. Every fix is kept with who, when and a note.
- Database: `portal/sql/114-dtm-fixes.sql` (table `qx_fixes`, `qx_find`, `qx_fix`; replaces `qx_save_result` of 112: re-run 114 after 112).
- **How to check:** portal → Sorawlar banki → Testler → a test → "Sorawda qáte" → booklet + number → Tabıw. Test: `portal/tests/ui/check_bank.py`.

## 2026-12-18 (6): Time of every student in the seating list of the paper tests
- The seating list now shows how many questions each student has and how many minutes he writes (2 minutes a question; less with certificates), and at the top how many students have which time.
- **How to check:** portal → Sorawlar banki → Testler → a test → seating list. Test: `portal/tests/ui/check_bank.py`.

## 2026-12-18 (5): Certificates count in the DTM paper tests
- New test → "Students with certificates": they skip every subject they have a certificate in (default) | only when it gives full points (a part-points certificate sits the test) | everybody takes the whole test.
- Booklets and answer sheets hold only the subjects a student really sits; on the sheet the others say "sertifikat bar". Students with nothing to sit stay in the results.
- Results: points of the test, points of the certificates and the total, also in Excel. `*` = the certificate would have given more than the test did.
- Points: national certificate 65+ = full, 46–64.9 = score ÷ 65 × full (93 / 63); foreign language B2+ = full, B1 = 75 %; compulsory subjects: any certificate = 11. Checked on 18.12.2026 with the admission
  regulation (Cabinet of Ministers 578-son, clauses 12 and 45, lex.uz/docs/-7726569) and the agency's posts. The numbers are only in `portal/dtm-core.js`.
- New: "All booklets, one for each student" = one print job in seating order with the name on the cover; every booklet starts on a new sheet of paper.
- Questions are now chosen for a subject and version, so a test with many groups does not use up the bank.
- Database: `portal/sql/113-dtm-certs.sql` (new columns, the functions of 111 replaced: do not run 111 again after it).
- **How to check:** portal → Sorawlar banki → Testler → Jańa test → a grade 11 class. Tests: `portal/tests/rls/113-dtm-certs.sql`, `check_bank.py`, `check_bank_scan.py`.

## 2026-12-18 (4): Booklets of the paper tests: test number, dates, end of the test
- Every page of a booklet now shows the number of the test, its date, the day it was made, and "page / all pages". After the last question: "Test tamam boldı".
- Cover: students write their name, because the booklet is given back to them for analysis after checking.
- Answer keys show the bank number (№) of every question, so a mistake is quickly found with the search of the bank.
- The answer sheet did not change. No database change.
- **How to check:** portal → Sorawlar banki → Testler → a test → open a booklet and the answer keys. Test: `portal/tests/ui/check_bank.py`.

## 2026-12-18 (3): Scanning and results of the DTM paper tests (stage 3)
- Test page → "Tekseriw hám nátiyjeler": photograph the filled answer sheets with a phone (one by one or many photos at once). The sheet is found by its QR code and the result is saved to the right student.
- Unclear marks (two bubbles, a tick, a dot) are shown as small pictures and a person decides; only then the result is saved. A saved result is never replaced without asking.
- Results table with points for every part, correcting answers beside the photo, typing a sheet in by hand, deleting a result, Excel (results, all answers, how many students solved each question).
- Photos stay on the device. The points are worked out in the database from the frozen key.
- Repaired: if the title font of the answer sheet did not load, the title was printed over the QR code. Its width is now fixed.
- Database: `portal/sql/112-dtm-results.sql` (one new table).
- **How to check:** portal → Sorawlar banki → Testler → a test → Tekseriw hám nátiyjeler. Tests: `portal/tests/rls/112-dtm-results.sql`, `portal/tests/ui/check_bank_scan.py`.

## 2026-12-18 (2): Test builder for the DTM paper tests (stage 2)
- Question bank, new tab "Testler" (admins only): choose classes, parts, language and the number of versions. The page shows how many students are in, who is left out and why, and what is missing in the bank.
- "Make the test": booklets (questions and options mixed), an answer sheet for each student with name and QR code, a seating list and secret answer keys. All of them open for printing or PDF.
- Only approved questions get in. A made booklet and its key never change, even if a question is edited later.
- Every question shows its number (№), and the search finds it.
- Database: `portal/sql/111-dtm-tests.sql` (three new tables, one new column), and `110-dtm-bank.sql` again (search by number).
- **How to check:** portal → Sorawlar banki → Testler → Jańa test. Tests: `portal/tests/rls/111-dtm-tests.sql`, `portal/tests/ui/check_bank.py`.

## 2026-12-18: Question bank for the DTM paper tests (stage 1)
- New portal page "Sorawlar banki": the plan of a test (10 places in a compulsory subject, 30 in block I and II), the questions of every place, checking, "needs fixing" with a note, new questions, search.
- Admins see every subject. A teacher sees only the subjects an admin gave them (tab "Teachers"). Students see nothing, the menu item is not shown to them.
- Only approved questions will go into a paper test. A question that is changed must be approved again.
- **The questions are never kept in this repository, because it is public.** They are only in the database.
- Database: `portal/sql/110-dtm-bank.sql` (three new tables and functions, nothing old changes).
- **How to check:** portal → Menyu → Sorawlar banki. Tests: `portal/tests/rls/110-dtm-bank.sql`, `portal/tests/ui/check_bank.py`.

## 2026-12-17 (16): Maǵlıwmatnama: proof that a student studies here or a person works here
- New portal page "Maǵlıwmatnama" (admins only): choose a student or a staff member, check the name, choose Karakalpak or Uzbek, see the paper, give it a number. One page, PDF or Word,
  on the same letterhead as the orders, with a QR code. The director signs and stamps it on paper.
- Own numbers, apart from orders. The first one is typed by hand, so it continues the paper journal. A wrong paper is cancelled, never changed.
- Birth date, class and school year come from the database. No salary, passport or ID number.
- New public page kegeyliqm.uz/verify/spravka/: number, date, "studies" or "works", short name (Surname N.). Never the birth date, class or position.
- The texts are samples: a Karakalpak teacher and the HR specialist should read them.
- Database: `portal/sql/109-spravka.sql` (a new table and functions, nothing old changes). Already run.
- **How to check:** portal → Menyu → Maǵlıwmatnama → Jańa maǵlıwmatnama. Tests: `portal/tests/rls/109-spravka.sql`, `portal/tests/ui/check_spravka.py`.

## 2026-12-17 (15): Files: teachers can open files of their tasks, observations and class portfolios
- The files function had no right to read the tables that say who may open a file, so it always answered "no" to teachers. Admins and the person who uploaded the file did not notice it.
- Now open: files of one's own tasks, photos of one's own lesson observations, portfolio proofs (class teacher, counsellor, named teacher).
- Also works now: a file that is part of a handed-in task report cannot be deleted by a teacher.
- Database: `portal/sql/108-files-function-grants.sql` (already run). Only reading, only the needed columns. No page changed.
- **How to check:** give a teacher a task with a file; signed in as that teacher, open Tapsırmalar and press the file.

## 2026-12-17 (14): Orders: the director and the HR specialist without an admin account
- The director reads, writes, numbers and closes every order. The HR specialist reads every order, and writes, numbers and closes staff orders only. Admins: as before. Other teachers see nothing.
- Who they are is read from the Teachers page: level "director", or a position that begins with "Kadrlar". The account must be joined to that teacher. The menu item appears by itself.
- An order shows who wrote the draft. Orders that may only be read have no buttons for changing.
- Signed copies go into their own closed folder (`orders`): opened only by people who see that order, never deleted while an order uses them. The teachers' file list no longer shows names of student documents.
- Database: `portal/sql/107-orders-access.sql` (already run). Files function: deployed (version 18).
- **How to check:** sign in as the HR specialist → Buyrıqlar: "Jańa buyrıq" offers only staff orders. Tests: `portal/tests/rls/107-orders-access.sql`, `portal/tests/functions/files_test.mjs`, `portal/tests/ui/check_orders.py`.

## 2026-12-17 (13): Orders: copy an earlier order
- A numbered order has the button "Kóshirip, jańasın jasaw": its text, table and people open as a new draft. The old order does not change. A new order also offers the last one of its kind.
- The starting date becomes today, the school year moves on, every other date near the old order becomes "____" (no number is given until it is filled in). Dates from other years stay, they belong to laws.
- Names stay. The page lists the people who are not on today's staff list; class names, numbers and pupils must be checked by hand. Not for the class transfer.
- No database change. Nothing is saved before "Jobanı saqlaw".
- **How to check:** portal → Buyrıqlar → open a numbered order → "Qayta paydalanıw". Tests: `portal/tests/unit/orders_kinds_test.js`, `portal/tests/ui/check_orders.py`.

## 2026-12-17 (12): Orders: 20 more kinds, "KEGEYLI TUMANI" in the letterhead
- Students: home schooling, long leave, awards, disciplinary measure. School work: yearly plan, timetable, replacing lessons, admission commission, attestation,
  meals and canteen, inventory, seal and archive, civil protection. Staff: acting director, bonuses, financial help, combining jobs, maternity, unpaid leave, work on a day off. 47 kinds in all.
- The Uzbek school name in the letterhead is now "KEGEYLI TUMANI IXTISOSLASHTIRILGAN MAKTABI" (confirmed by the owner).
- The public check page does not say that an order is about home schooling or discipline, only "order on students".
- The texts are samples: the HR specialist and the director should read them. Never write a diagnosis in an order.
- Database: `portal/sql/106-orders-more-kinds.sql` (already run).
- **How to check:** portal → Buyrıqlar → Jańa buyrıq. Tests: `portal/tests/rls/106-orders-more-kinds.sql`, `portal/tests/unit/orders_kinds_test.js`, `portal/tests/ui/check_orders.py`.

## 2026-12-17 (11): Orders: 26 more kinds with ready texts, new letterhead with the state emblem
- "Jańa buyrıq" now opens a list of 27 kinds in three groups: students, school work, staff. Every kind except the class transfer opens a ready Karakalpak text:
  title, opening, points, table, basis, and who signs that they have read it. Everything can be changed. Class teachers, students and staff can be taken from the portal's lists.
- Places to fill in are marked "____". No number is given while one is left. The draft can be opened as PDF or Word (it says "JOBA" and has no QR code).
- New letterhead on all orders, the class transfer too: state emblem in the middle, the new ministry name, Uzbek left and Karakalpak right, contacts under the line.
  The school logo is not used beside the emblem. Times New Roman 12, margins 30/15/20/20 mm (15 mm at the top of a class transfer, so it fits one page).
- Staff orders are seen only by the admin who wrote them, the director and the HR specialist (if they are admins), and have their own numbers. The public check page only says "staff order".
- Only the class transfer changes student records. Admission, leaving, promotion and graduation orders are papers: the page reminds you to change the Students page yourself.
- The texts are samples, not official forms: a Karakalpak teacher, the HR specialist and the director should read them. Labour Code articles are left empty on purpose.
- Database: `portal/sql/105-orders-kinds.sql` (already run).
- **How to check:** portal → Buyrıqlar → Jańa buyrıq → "Klass basshıları". Tests: `portal/tests/rls/105-orders-kinds.sql`, `portal/tests/unit/orders_kinds_test.js`, `portal/tests/ui/check_orders.py`.

## 2026-12-17 (10): Orders: direction, date of the parent's application, application printed first
- The direction (exact or natural sciences) is chosen for each order; before, every order said exact sciences. It is remembered from the last order to that class.
- The parent's application is printed from the draft, before the order has a number. Its date is a field and goes into "Tiykar" by itself; an empty
  date leaves a space to write by hand. The page warns when the order is later than one working day after the application (Sundays do not count,
  public holidays are not known to the page), and refuses an application dated after the order.
- Database: `portal/sql/104-orders-application.sql` (replaces two functions, no table change; already run). Orders made before stay as they are.
- **How to check:** portal → Buyrıqlar → a draft: steps 1 to 3. Tests: `portal/tests/rls/104-orders-application.sql` (in run.sh), `portal/tests/ui/check_orders.py`.

## 2026-12-17 (9): News post about the seminar of 12 December
- In 4 languages, with a link to the seminar page. **How to check:** kegeyliqm.uz/news/ → the newest post.

## 2026-12-17 (8): Red error messages in the portal can be read again
- The red box at the bottom of the page showed red words on a red background on almost every portal page. The words are white now.
- Only the style changed (`.toast.err` in `portal/style.css`); no data and no database change.
- **How to check:** portal → Buyrıqlar → Jańa buyrıq → Jobanı saqlaw without choosing anything: "Klastı tańlań" in white.

## 2026-12-17 (7): Seminar of 12 December: topic, description and photos
- "Rus tilin oqıtıwdıń standart emes usılları" (Uzaqbaeva Aysanem): topic and description in 4 languages are in the portal, 5 photos on the website.
  One photo was left out (the text on the screen is distorted). Attendance is not entered yet: no signed sheet.
- **How to check:** kegeyliqm.uz/teachers/seminars/2026-12-12/

## 2026-12-17 (6): Orders in the portal (part 1: moving a student to a parallel class)
- New portal page "Buyrıqlar", admins only: choose the students and the parallel class, give the order its number and date, print the parent's application
  and the order (PDF or Word, Karakalpak, school letterhead), upload the signed copy. Only then the students move to the new class in the portal.
- Every order has a QR code and a 12-character code. The public page verify/order/ shows the number, date, subject, number of students and whether the
  signed copy is kept. It never shows a name or a class. Before the signed copy is uploaded it says "not confirmed yet".
- The portal checks: same grade, at most 24 students, a number is used once a year, no date in the future; it warns when the order date has passed.
- Parents' names are only printed, not saved. Cancelled orders stay in the register. ERP is not updated by the portal.
- Legal basis on the paper: Regulation No. 2684 items 7-10, decision No. 233 item 28 (looked up on 17.12.2026; look again on lex.uz from time to time).
- Database: `portal/sql/103-orders.sql` (already run).
- **How to check:** portal → Buyrıqlar → Jańa buyrıq. Tests: `portal/tests/rls/103-orders.sql` (in run.sh), `portal/tests/ui/check_orders.py`.

## 2026-12-17 (5): Seminar pages on the website follow the portal
- The schedule, trainers, time, topics and descriptions on kegeyliqm.uz/teachers/seminars/ now come from the portal page Seminarlar. A new topic or
  description shows on the open page at once (in the list and on the seminar's own page); Google titles, the calendar, teacher profiles, the weekly notice,
  and new, moved or cancelled seminars follow with the next build (every night at 00:05 or any site update).
- Photos, the signed attendance list and downloads still come from `_src/seminars.py`. Files and attendance from the portal are never shown publicly.
- The portal form says that the topic and description are public.
- Database: `portal/sql/102-seminars-public.sql` (one read-only function; already run).
- **How to check:** portal → Seminarlar → a seminar → write a topic → open the same date on the website. Tests: `portal/tests/ui/check_seminars_site.py`.

## 2026-12-17 (4): Timetable: the 12 chemistry lessons without a teacher name are filled in
- Tajimuratova Z: 7-A Monday lesson 7, 7-B Friday lesson 5. Atashov A (group 2): 9-C Tuesday 3, Thursday 1 and 2, Friday 2; 10-C Monday 2, Tuesday 2,
  Wednesday 3, Thursday 3 and 4, Friday 6. Names confirmed by the owner. Days, times, subjects and all other teachers are unchanged.
- Atashov now has his own timetable and is counted in "Bos muǵallimler". Date on the page: 17.12.2026.
- PDFs made again for 7-A, 7-B, 9-C, 10-C and Tajimuratova, new for Atashov (4 languages). The other PDFs did not change and keep the old date.
- If the timetable is imported again from the Excel file (`_src/import_timetable.py`), put these names in the Excel first: "Vakant (xim)" hides the name.
- **How to check:** Sabaq keste → Muǵallim → Atashov A: 10 lessons; 7-A → Monday, lesson 7: Tajimuratova.

## 2026-12-17 (3): Seminars in the portal (part 1)
- New portal page "Seminarlar" for staff: the schedule of the Professional Development Day (43 seminars of 2026/2027 copied from the website), the trainer
  writes the topic, a description and adds files, admins and the director mark who came, every teacher sees the own seminars, admins and the
  director see totals for everybody.
- Attendance of 28 November is copied from the signed sheet. One name on it (Ótebaeva Gulbahar) is not in the staff list and is kept as a guest.
- The public pages (teachers/seminars/) do not change: they still read `_src/seminars.py`. Not connected yet.
- Database: `portal/sql/101-seminars.sql` (already run).
- **How to check:** portal → Seminarlar → 28 noyabr: 20 people marked. Tests: `portal/tests/rls/101-seminars.sql` (in run.sh), `portal/tests/ui/check_seminars.py`.

## 2026-12-17 (2): University finder: 18 more universities, 16 of them in the United States
- New in the finder: MIT, Harvard, Princeton, Yale, Dartmouth, Brown, Stanford, Notre Dame, Amherst, Bowdoin, Williams, Swarthmore, Washington and Lee,
  Grinnell, Macalester, Minerva (United States); Yonsei UIC and SolBridge (South Korea). 94 universities in the list now.
- Why these American ones: all but Minerva say they cover the full need of every admitted foreign student. Most have a deadline from 1 to 15 January.
- The notes say which ones require SAT or ACT (MIT, Harvard, Stanford, Yale, Brown). Where the page was not read the note says "check on the site".
- Left out: Berea College (fully funded, but the deadline for foreign students was 30 November: good for next year) and Asian University for Women
  (asks for 12 years of school).
- New country name (AQSH). Database: `portal/sql/100-more-universities-3.sql` (rows only; already run).
- **How to check:** Universities → Universitet izlew → Mámleket → AQSH: 16 universities. Tests: `portal/tests/rls/100-more-universities-3.sql` (in run.sh).

## 2026-12-17 (1): University finder: 18 more universities
- New in the finder: Carnegie Mellon, Georgetown and Northwestern in Qatar; CUHK, CityUHK, PolyU, EdUHK (Hong Kong); Vilnius University, VILNIUS TECH,
  KTU, VMU (Lithuania); TalTech (Estonia); Nagoya (Japan); UCA (Kyrgyzstan); ADA (Azerbaijan); Özyeğin (Türkiye); WIUT and Central Asian University in
  Tashkent. Each was read on its own official site on this day. 76 universities in the list now.
- No deadline yet: ADA, Özyeğin, Central Asian University (not announced) and Georgetown Qatar (the date could not be read on the official site).
- Looked at but left out: Waseda and HBKU (no official word on money for bachelor students found), Riga Technical (autumn 2027 dates not out), Tartu
  (no fee waivers for non-EU), Politecnico di Torino (11 school years are not enough).
- Nagoya asks for 12 years of school; Özyeğin does not take IELTS. The notes say this.
- New country names in 4 languages. Database: `portal/sql/99-more-universities-2.sql` (rows only; already run).
- **How to check:** Universities → Universitet izlew → Mámleket → Litva: four universities. Tests: `portal/tests/rls/99-more-universities-2.sql` (in run.sh).

## 2026-12-16 (23): University finder: 20 more universities
- New in the finder: GIST, POSTECH (South Korea); KFUPM (Saudi Arabia); MBZUAI, Khalifa, NYU Abu Dhabi (UAE); HKUST, HKU, HKBU (Hong Kong); APU (Japan);
  Duke Kunshan, NYU Shanghai (China); Bilkent (Türkiye); Constructor (Germany); Padua (Italy); AUBG (Bulgaria); AUCA (Kyrgyzstan); New Uzbekistan, Turin
  and Inha in Tashkent. Each was read on its own official site on this day. Dates that are not announced yet stay empty and the note says so.
- Al-Farabi KazNU is checked now. Still "not yet checked": Koç, SDU, KazUTB, Karaganda Technical, Sharda.
- 11 years of school: Padua needs a preparation year first, APU asks for 12 years, for Hong Kong ask the university. The notes say this.
- Where a university has several rounds the deadline is the one that matters for a scholarship (AUBG, Constructor); later rounds are in the note.
- New country names in 4 languages; HKD, AED and SAR among the currencies. Database: `portal/sql/98-more-universities.sql` (rows only; already run).
- **How to check:** Universities → Universitet izlew → Mámleket → Gonkong: three universities. Tests: `portal/tests/rls/98-more-universities.sql` (in run.sh).

## 2026-12-16 (22): Certificates: red bar and squeezed layout fixed
- The red number badges added to the menu in the evening used the style name `.mn`, which is also the text area of the certificate. On the
  certificate desk every design got a red bar at the top and its text was pushed up. The badge style now applies only inside menu links (`a > .mn`).
  No certificate data was touched.
- **How to check:** portal → Sertifikat beriw: no red bar, the date, signatures and QR code are at the bottom. The red numbers in the menu are still
  there. Test: `python3 portal/tests/ui/check_cert_layout.py`.

## 2026-12-16 (21): University finder
- New tab **Universitet izlew** in Universities, for students and for staff who counsel: search by name, city or country; filter by country,
  subject, yearly tuition, scholarship, own IELTS and own SAT. The nearest open deadline is on top. A university whose cost or scores we do not
  know is shown in a separate part, never hidden as "no".
- "Dizimime qosıw" opens the usual form with the deadline, link and documents filled in. Staff choose the student first.
- 20 universities abroad (South Korea 2, Kazakhstan 5, Türkiye 3, China 2, Hungary 6, India 2). 14 were checked on official pages on this day and
  carry that date; 6 say "not yet checked". Notes are in Karakalpak. Uzbek universities got a city and subjects (from the official programme list).
- Admins edit the new fields in Universitetler → pencil. Dollar amounts are rough (`USD_RATE` in universities.js, look once a year).
- Database: `portal/sql/97-university-finder.sql` (new columns on `universities`, 20 new rows; nothing deleted; already run).
- **How to check:** Universities → Universitet izlew → Vengriya + Tolıq grant → "+" → the deadline 15 January 2027 is already in the form.
  Tests: `portal/tests/rls/97-university-finder.sql` (in run.sh), `python3 portal/tests/ui/check_uni_finder.py`.

## 2026-12-16 (20): Registration without a school join code
- When the admin has left the join code empty, registration (and "finish registration" after Google) no longer stops people with "wrong code":
  as soon as they choose a class or press the button without a code, the code box disappears and they go on.
- When a code IS set and the box is empty, the page now says "Enter the school join code" (before: "wrong code").
- The page asks the database less often: a missing code is asked about once, and the class list only after the code is accepted. Wrong questions
  count against the whole internet address (10 in 10 minutes), which a classroom shares. No database change.
- **How to check:** Admin panel → People → join code empty → open register.html in a private window, choose a class: the code box goes away and the names
  appear. Test: `python3 portal/tests/ui/check_auth.py`.

## 2026-12-16 (19): University tracker: who has not started, university details, Uzbek checklist
- New tab **Baslamaǵanlar** (Not started) in Universities: every 11th-grade student without a university on the list, who of them has no linked
  portal account, and a button that adds a university at once. Admins see all classes, a class teacher only the own class.
- New tab **Universitetler**: deadline, application link, documents, tests, fee, note and the day somebody checked them on the official site.
  Admins edit. A new application takes the deadline, link and documents from there (a passed deadline is never copied; nothing typed is
  overwritten). When a deadline changes, the page asks whether students who had the old one should get the new one.
- Universities in Uzbekistan start with a shorter documents list; two buttons in the window switch between the lists for Uzbekistan and abroad.
- Fixed: the Students tab always said "Nothing found" (its address was read as one student's address).
- Database: `portal/sql/96-university-info.sql` (new columns on `universities` only; already run).
- **How to check:** Universities → Baslamaǵanlar → "+ Universitet" next to a student; Universitetler → pencil → fill in → save → add that
  university to a student: the deadline is there. Tests: `portal/tests/rls/96-university-info.sql` (in run.sh), `python3 portal/tests/ui/check_pages.py`.

## 2026-12-16 (18): Who has joined the portal (admins)
- Admin panel → new tab **Kim qosıldı** (`admin.html#join`): how many class teachers, staff and students have a linked account; for every class a
  bar, the class teacher (can be changed there) with "has an account / no account", and the names still missing (copy or print); accounts that are
  not joined to a record.
- **Invitation sheets**: one A4 page per class (or for staff) in Karakalpak with a QR code to the registration page, the school join code and three
  steps. Without a join code the sheets are off and the page says why.
- No database change: the page reads with the admin's rights and saves a class teacher with the existing `assign_class_head()`.
- **How to check:** Admin panel → Kim qosıldı → open "Ele qosılmaǵanlar" in a class; with a join code set, "Shaqırıw beti" opens the print window.
  Test: `python3 portal/tests/ui/check_admin_join.py`.

## 2026-12-16 (17): Numbers of waiting work in the menu
- Staff see a number next to a menu item when work is waiting for them: Kelmew arzaları (unanswered requests), Portfolio (entries to confirm),
  Sertifikat beriw (confirmation asked), Testler (questions to check), Esabatlar (reports to review), Admin panel (new accounts). A red dot on
  "Taǵı" / "Menyu" means something inside is waiting (test questions alone do not light it: they are a long-term pile).
- The numbers go down when the work is done; they are read when a page opens, after such an action and every 2 minutes. Students have none.
- The menu item "Basqarıw" (the admin panel) is now called "Admin panel", because a menu group has the name Basqarıw.
- Database: `portal/sql/95-menu-counts.sql` (`menu_counts()`, only counts, no names; already run).
- **How to check:** send a test absence request → portal → "Taǵı" shows a dot and "Kelmew arzaları 1"; answer it → the number goes away.
  Tests: `portal/tests/rls/95-menu-counts.sql` (in run.sh), `python3 portal/tests/ui/check_pages.py`.

## 2026-12-16 (16): Portal menu in groups
- The long "Taǵı" (More) list is now a wide panel with five groups: Oqıw, Oqıwshı, Universitetke tapsırıw, Baylanıs, Basqarıw (for students the
  last one is called Mektep). It always stays inside the window. With six or fewer hidden pages it is still a plain list.
- Phones: "Menyu" shows the same groups; each opens with a tap, and the group of the open page is open already.
- Pages that shared an icon have their own (journal, absence requests, certificates, reports, articles, forum, counsellor). Addresses and access
  rights are unchanged. Groups: `NAV_GROUPS` in `portal/config.js`, names `nav_g_*` in `portal/i18n.js`.
- **How to check:** portal → "Taǵı" on a computer; "Menyu" at the bottom right on a phone. Test: `python3 portal/tests/ui/check_pages.py`.

## 2026-12-16 (15): Ped keńes (pedagogical council), part 1
- New portal page **Ped keńes** (`portal/pedkenes.html`) for staff: make a meeting, agenda, attendance with an automatic quorum (2/3, or 1/3
  for an extraordinary meeting), votes, decisions with a responsible person and a deadline, minutes numbered from 1 every August, print and
  Word (Karakalpak or Uzbek). Follows the Model Regulation No. 2799. Everything typed is saved by itself.
- Who: admins, the director and the secretary (the HR specialist, changeable under "Keńes aǵzaları") write. Other staff read the agenda, and the
  decisions after the meeting is finished; they never see attendance by name, speeches or an item marked private. Students see nothing.
- Database: `portal/sql/94-pedkenes.sql` (already run). Telegram heading `pk_notice` in the notify function (already deployed).
- Not yet: decisions as tasks, the term report from the journal, yearly work plan and archive.
- **How to check:** portal → Ped keńes → "Jańa májilis" → add an item → mark attendance until the bar turns green → "Bayanlama".
  Tests: `portal/tests/rls/94-pedkenes.sql` (in run.sh), `python3 portal/tests/ui/check_pedkenes.py`.

## 2026-12-16 (14): Photos in the student portfolio
- The portfolio page, the list for staff and the PDF show the student's photo (the same 3:4 portraits as the website, so new photos appear by
  themselves after the site is rebuilt). Without a photo: a frame "Photo to be added" on the page and an empty 3×4 frame in the PDF. The photo can be
  switched off for a PDF. The staff list has a button "No photo yet: N".
- `portal/data/students.json` has the portrait address in `pp`; `portfolio_issue()` in sql/93 keeps the choice `photo`.
- **How to check:** Portfolio → Students → open a 7-A student: the photo is there; Make a PDF shows it at the top right.

## 2026-12-16 (13): Student portfolio with PDF export
- New portal page **Portfolio** (`portal/portfolio.html`, database `portal/sql/93-portfolio.sql`). Students add olympiads, projects, clubs,
  volunteering, leadership, sport/arts/courses and books; exam certificates, school certificates and returned library books come in by
  themselves. The class teacher, the counsellor, an admin or a teacher named by the student confirms or returns each entry.
- **PDF**: the student chooses what to include (a saved choice per university), sees the real page at once and downloads it on the school
  letterhead in English, Uzbek, Russian or Karakalpak, with a QR code. The code opens the new page `verify/portfolio/`, which shows the entries
  the school had confirmed when the PDF was made (never the text about the student, the e-mail or unconfirmed entries).
- Proof files are private: files function purpose `portfolio` (needs a new deployment of `files`; `notify` has the new Telegram headings).
- Database: `portal/sql/93-portfolio.sql` (already run); functions `files` and `notify` already deployed.
- **How to check:** as a student: Portfolio → Add → save; as an admin: Portfolio → To check → Confirm; as the student: Make a PDF, scan its QR code.
  Tests: `node portal/tests/unit/portfolio_test.js`, `python3 portal/tests/ui/check_portfolio.py`, `portal/tests/rls/93-portfolio.sql` (run.sh).

## 2026-12-16 (12): Absence warning to all subject teachers (Telegram)
- When parents report an absence, every subject teacher of that class gets a private Telegram message from the account that
  sends the journal reminders: class, pupil, dates, type (never the reason) and "put NB, not a grade". The PIIMA journal bot
  checks every 5 minutes (07:00–20:00, not while paused). Database: `portal/sql/92-absence-subject-teachers.sql` (already run).
  Switch off: `portal.json` `"kelmew_xabar": false` in the bot repo.
- **How to check:** report an absence for a test pupil on the parents' form; within 5 minutes the class's teachers get the message.

## 2026-12-16 (11): Homework card, absences check, school overview, transcripts from the journal
- **Homework** (dashboard, students): `portal/dash-homework.js` (`HWK`, test `tests/unit/homework_test.js`). For the next school
  day (today before noon) it lists the timetable's subjects with the homework of each subject's latest lesson in the PIIMA copy;
  other homework of the last 7 days folds out below.
- **Journal → Absences** (`portal/sql/90-journal-absences.sql`, `pj_abs_view`): parents' reports for the classes a teacher
  teaches, with a warning when the pupil got a grade instead of NB on those days; class teachers and admins also see NB that no
  parent reported. A new report sends a portal notice `abs_subj` to the class's subject teachers (no name; names on the tab).
- **Journal → Overview** (admins, `portal/sql/91-journal-overview.sql`, `pj_overview`, page `portal/journal-overview.js`):
  average by class × subject, journal filling per teacher for 8 weeks, how each teacher's grades are spread.
- **Transcripts**: letters page → from Excel → "This year's grades from the journal" downloads the template with this year's
  column filled (year average, 10 → 5 points: 8.5+ → 5, 7+ → 4, 5+ → 3, else 2). Check it before uploading.
- **How to check:** a student's dashboard shows "Homework"; Journal → Absences / Overview; Letters → Excel → new button.
  Tests: `node portal/tests/unit/homework_test.js`, `python3 portal/tests/ui/check_journal_more.py`.

## 2026-12-16 (10): Lighter journal copy
- The journal copy to the portal now asks PIIMA about 460 times instead of about 1,275 (one request per journal).
  The "lesson not added (+ not pressed)" gaps need two extra requests per journal, so they are re-read only in a full
  copy once a week; between full copies the last known list stays on the Gaps tab.
- Database: `portal/sql/89-journal-light-sync.sql` (already run in Supabase).
- **How to check:** Journal → Sync: copies finish in about half the time; the Gaps tab still lists "+ not pressed" days.

## 2026-12-16 (9): Phone journal paused, journal copy automatic again
- The phone journal (kegeyliqm.uz/journal) is switched off for now: its server is stopped, and the page says
  "The phone journal is paused for now" with a link to PIIMA instead of a sign-in form. The bot owner switches it with
  `/tjurnal on` / `/tjurnal off` (and it is always off while the bot is paused with `/pauza`).
- The PIIMA journal is again copied to the portal automatically at 14:00 and 20:00 (plus the Refresh button); page texts back.
- **How to check:** open kegeyliqm.uz/journal: the paused message appears. After 14:00/20:00 a new row appears in Journal → Sync.

## 2026-12-16 (8): Journal copy only on request
- The PIIMA journal is no longer copied automatically at 14:00 / 20:00; it is copied only when staff press **Refresh** on
  the Journal page (bot repo: `portal.json` `portal_avto: false`). Page texts now say so (journal-i18n.js).
- The Telegram bot can be paused by its owner with `/pauza` and switched back on with `/davom`. While paused it does not
  sign in to PIIMA at all; only the Refresh button works.
- **How to check:** Journal page subtitle says "Press «Refresh» to update it"; nothing new appears in Journal → Sync after
  14:00 unless someone pressed Refresh.

## 2026-12-16 (agent): News archive: a hashtag broken over two lines no longer leaves a stray word
- The Telegram post of 15 December (№ 8924) has hashtags that continue on the next line (`#Qaraqalpaqstan_Respublikası_` and then
  `basqıshı`). The second half was taken for text, so the card on the home page and the search-result description began with a
  lonely "basqıshı", and the post itself with "xızmetkerleri". `tidy()` in `_src/tgnews.py` now joins such a word to its hashtag
  (only when the hashtag line ends with `_` and the next line is one plain word). The saved post is not changed; no other post is affected.
- How to check: home page → "Telegram kanalımızdan sońǵı jańalıqlar" → the card of 15 December starts with "Respublikamızdaǵı barlıq…";
  the same in the 4 languages and on `news/archive/8924/`.

## 2026-12-16 (9): Short address kegeyliqm.uz/journal, phone journal as an app
- The phone journal can be installed: own icon, full screen (`portal/ejournal.webmanifest`, card "Telefonǵa ornatıń" on the sign-in page and the
  class list; one tap in Chrome, steps on iPhone). Needs internet; grades and names are never saved for offline use.
- `kegeyliqm.uz/journal` opens the phone journal for teachers (small redirect page written by `_src/build.py`; in no menu, hidden from search engines).
- How to check: open kegeyliqm.uz/journal → the PIIMA sign-in page of the phone journal.

## 2026-12-16 (8): Phone journal: lesson topics, missed lessons, calendar plan, term grades
- `portal/ejournal.html`, as on the PIIMA site: correct a topic, classwork and homework (pencil, on open days); add the lesson running
  now, a missed lesson (while PIIMA's day limit allows) or an older one PIIMA lists as not added; lesson types with BSB (50 points a term
  in all) and ChSB (always 40); "Temalar" tab with the calendar plan and what is already taught; "Juwmaq" tab with FB / BSB / ChSB (view only).
- Server `jurnal_api.py` version 4 (`/now`, `/lesson`, `/edit`, `/final`). Rules copied from PIIMA's page code, checked on the server.
- Not included: attached (double) lessons, deleting lessons, access requests with a file, entering term grades. Use the PIIMA site for those.
- How to check: `portal/ejournal.html?demo=1` → a class → Temalar / Juwmaq. Nothing is sent anywhere.

## 2026-12-16 (7): Phone journal: teachers write grades from a phone (server live, page not in the menu yet)
- New page `portal/ejournal.html`: a teacher signs in with the PIIMA username and password, opens a journal, taps a pupil and
  a grade; the next pupil is selected by itself. Absent / excused, 40- and 50-point tests (half points too), table, topics, and adding the lesson
  that is running now from the calendar plan. 4 languages, dark mode, unsaved grades stay on the phone until saved.
- The page talks to a small server on the Oracle machine (`jurnal_api.py` in the private bot repo), which writes to PIIMA as that
  teacher. The password is not stored. Only own journals and days PIIMA still allows; every save is read back and confirmed.
- Not linked from any menu yet: add the link after the first real grade has been saved and checked on online.piima.uz.
- How to check now: open `portal/ejournal.html?demo=1` on a phone: an invented class, nothing is sent anywhere.

## 2026-12-16 (6): Journal "Refresh now" button with progress
- Journal page: a **Refresh** button (staff). Admins refresh the whole school from the class list, Gaps or Sync tab; on a class
  or journal page (and for teachers) it refreshes just that class. A bar shows the progress: waiting for the server → "3 of 17
  classes copied · 9-B" → done; the page then reloads the data by itself. Leaving the page and coming back keeps following it.
- Database: `portal/sql/88-journal-refresh.sql` (already run in Supabase). Bot server: `bot.py` checks for requests every 20 s,
  `portal_sync.py --request/--class` (private repo, pulled by the server automatically).
- One class takes about 40 seconds, the whole school about 6 minutes.
- **How to check:** open the portal → Journal → a class → press "Refresh 10-C". Within ~20 s the bar starts moving and after
  about half a minute it says "Refreshed". Students do not see the button.
## 2026-12-16 (5): Journal tab on the teacher page
- Teacher page (`teacher.html`, "My teacher profile") has a new tab **Jurnal / Journal** (`portal/teacher-journal.js`, `TJR`,
  loaded after teacher.js): the journals this teacher keeps in PIIMA, from the portal copy. It fills itself after every sync.
- Shows: term picker, totals (journals, lessons given, class average on a 10-point scale, absences, lessons with no topic,
  gaps), one card per journal (class · subject · group, average, lessons, absences, last lesson date, red badges for lessons
  without a topic and for gaps, green "In order" otherwise; a card opens that journal's table on journal.html), and two
  fold-out lists: lessons with no topic (newest first, up to 60) and gaps (same rules as the Gaps tab of the journal page).
- Who sees it: only the teacher on their own profile and admins (others would see averages of only part of the grades).
  The database rules (sql/86/87) still decide the rows. Grades are read in pieces of 150 lessons (one web address is limited).
- Labels `te_tab_journal` (i18n.js), `tjr_*` (journal-i18n.js, now also loaded by teacher.html); styles `tjr-` in records.css
  + journal.css. New test `portal/tests/ui/check_teacher_journal.py`.
- How to check: log in as a teacher → My teacher profile → Jurnal: your classes with averages and any missing topics.
  As admin: Teachers → any teacher → Jurnal.

## 2026-12-16 (4): Journal tab on the student page
- Student page (`student.html`, "My record" for students) has a new tab **Jurnal / Journal** (`portal/student-journal.js`, `SJR`,
  loaded after student-dtm.js): the student's grades, absences (excused in yellow) and lesson topics from the PIIMA journal copy.
  It fills itself after every sync (14:00, 20:00); nothing to do by hand.
- Shows: term picker (same choice as the journal page), overall average on a 10-point scale, number of absences, strongest and
  weakest subject, one card per subject (average, teacher, lessons, latest grades); a card opens the lessons with topic,
  homework and grade; link "Full journal" → journal.html.
- Who sees it: the database rules of sql/86/87 decide, as on the journal page: the student their own, the class teacher and
  admins the whole class, a subject teacher only the subjects they teach (others get a plain "not visible to you" note).
  A record not matched to a PIIMA name gets a note pointing to Journal → Sync. Shown only for students who are studying.
- Labels `sp_tab_journal`, `sjr_*` (students-i18n.js) + `jr_*` (journal-i18n.js, now also loaded by student.html); styles `sjr-`
  in records.css + journal.css. New test `portal/tests/ui/check_student_journal.py`.
- How to check: log in as a student → My record → Jurnal: your subjects with averages; tap a subject → its lessons.
  As a class teacher: Students → a pupil of your class → Jurnal.

## 2026-12-16 (3): Journal opens again (database rules made faster)
- Problem (16 Dec, 00:18–00:36): every journal timed out when loading its grades. The read rule on `pj_marks` checked the
  journal → class → teacher again for every one of the 65,000 grade rows.
- Fix (`portal/sql/87-journal-fast-rls.sql`, applied in Supabase as migration `pj_fast_read_policies`): new functions
  `pj_my_journal_ids()` / `pj_my_lesson_ids()` work out the allowed journals once per request; the rules on `pj_marks` and
  `pj_lessons` use them. Who sees what did not change (checked: same rows for an admin, a teacher and a student).
- How to check: open Jurnal → any class → any subject: the table appears within a second.

## 2026-12-16 (2): Journal page stays fast after a sync, and says clearly when it cannot load
- Problem (16 Dec, 00:22): right after the sync that ended at 00:20, opening a journal gave the raw database text
  "canceling statement due to statement timeout". Each sync deletes and re-inserts all grades (about 65,000 rows); until
  the database refreshed its statistics, it chose a very slow plan for the grades of one journal.
- Database (applied in Supabase as migration `pj_ingest_finish_analyze`): `pj_ingest_finish` now runs
  `analyze` on the `pj_*` tables as the last step of every sync, so there is no slow window afterwards. No change to the bot.
- Page (`journal.js`, `journal-i18n.js`, `journal.css`): errors show a card in the page language with a **Qayta urınıw /
  Try again** button. A timeout or a lost connection says "the connection is slow or the server is busy" (no raw text);
  any other error keeps the database message in small print for the counsellor. Retry starts the page again when the
  first load failed, otherwise it reloads the same view. Labels `jr_err_busy`, `jr_err_other`, `jr_retry`; styles `jr-err`.
- New test `portal/tests/ui/check_journal.py` (4 languages, 360/1280 px, a failing table → Retry → page back);
  `fake-supabase.js` can now make one table fail (`window.__TERR`). "What's new" entry added for the journal page.
- How to check: Supabase → SQL Editor → `select relname, last_analyze from pg_stat_user_tables where relname like 'pj_%'`
  right after 14:00 or 20:00: the time matches the sync. Page: with the internet switched off, open Jurnal → the plain
  message and the Retry button; switch it on and press Retry → the classes appear.

## 2026-12-16 (1): PIIMA journal in the portal
- New portal page **Jurnal** (`portal/journal.html`, menu item for every member): a copy of the PIIMA journal with
  grades, absences (NB, excused shown in yellow), lesson topics, homework and journal gaps. Term picker (1–4 or whole year).
- Who sees what (database rules, `portal/sql/86-journal.sql`): a **student** only their own grades and absences (plus the
  lessons and topics of their class); a **class teacher** their class (`teacher_classes` head or `teachers.head_classes`);
  a **subject teacher** the journals they teach (matched by name to the teachers list); **admins** everything.
- Staff see Classes → subject → a table of students × lesson dates (hover a date for type and topic), average and NB
  count per student, and a Gaps tab (same rules as the bot's daily check: lesson not added, no grades, BSB/ChSB missing).
  Admins also get a Sync tab: last copy, counts, and lists to link PIIMA names that did not match a portal student or teacher.
- How it is filled: the PIIMA journal bot on the Oracle server (private repo Alimbek26/piima-jurnal-bot, `portal_sync.py`)
  logs in to PIIMA at 14:00 and 20:00 and sends each class through `pj_ingest_class`. It uses only the public key and a
  secret; the database keeps only the secret's sha256 (`cron_secrets.pj_sync_sha256`, not in git). PIIMA's admin
  password never reaches the website.
- Director approved showing journal data in the portal (owner, 15 Dec 2026).
- How to check: log in as a student whose account is linked → Jurnal → subject cards with own grades only. As admin →
  Jurnal → Sync: the last copy should be green with the number of classes/journals/lessons/grades.

## 2026-12-15 (35): Parents can install the absence form like an app
- The page kegeyliqm.uz/absence/ (and its English, Uzbek and Russian versions) shows a card "Kelmew arzası" with an
  **"Ornatıw"** button. Installed, it is its own app with a red calendar icon that opens the form full screen, in the
  language it was installed from. It is separate from the school website app (timetable) and from the staff app.
- Android / Chrome: one tap. iPhone and Telegram's built-in browser: the card shows the steps. A closed card stays
  closed; the link "📲 Bul betti qosımsha sıpatında ornatıw" at the bottom of the page brings it back.
- As before, the phone remembers the parent's name, phone, child and earlier requests with the teacher's answer.
- It needs internet, and no notification comes when the teacher answers (the bot is for that).
- New: `files/absence-app/` (icons, pictures), one `absence/app.webmanifest` per language made at build time,
  test `portal/tests/ui/check_absence_site.py`. No database changes. "What's new" entry added.
- How to check: on a phone open kegeyliqm.uz/absence/ in Chrome → "Ornatıw" → the red icon appears on the home screen.

## 2026-12-15 (34): Absence requests desk can be installed like an app
- The page Kelmew arzaları (portal) has an **"Install app"** button at the top (on phones a ⬇ icon) and, the first time,
  a card under the title. Installed, it is its own app "Kelmew arzaları" with its own icon (a calendar with a cross),
  opens full screen straight on the requests, and is separate from the Lesson observation app.
- Android, Windows, Mac with Chrome/Edge: the sheet has one "Install" button. iPhone/iPad and browsers that do not let
  a page start the install (also Telegram's built-in browser): the sheet shows the steps and a "Copy the link" button.
- Where the device supports it, the app icon shows the number of requests waiting for an answer.
- It needs internet: requests are kept only in the school portal, never on the phone.
- New: `portal/absence.webmanifest`, icons and pictures `portal/app/abs-*`, `_src/tools/abs_icon.py`. No database changes.
- Not on the public website (staff page), so no "What's new" entry.
- How to check: on a phone open kegeyliqm.uz/portal/absence-desk.html in Chrome → "Ornatıw" → the icon appears on the
  home screen and opens the desk without the browser bar.

## 2026-12-15 (33): Absence bot: the class teacher marks a pupil who did not come
- In @kegeyliqm_qatnas_bot a class teacher writes **/kelmedi** (or presses "➕ Kelmegendi belgilew" under the morning list)
  → chooses the pupil of the own class → chooses the reason (❓ Sebepsiz, 🤒 Awırıw, 👪 Shańaraq sebebi, ⏰ Keshikti). The
  pupil is saved as away today, already accepted, marked "Klass basshısı belgiledi" on the portal desk, and counted in
  the morning list and the statistics. A bot admin can do it for any class (chooses the class first).
- The same pupil cannot be marked twice for one day; if a parent's request already covers today the bot says so.
- Database: `portal/sql/85-absence-mark.sql` (run). Bot: `Absence.gs`, deployment version 72.
- How to check: as a class teacher send /kelmedi to the bot, choose a pupil and "❓ Sebepsiz"; the bot answers
  "✅ Búgin kelmedi dep belgilendi" with a number, and the pupil appears on kegeyliqm.uz/portal/absence-desk.html
  under "Qabıl etilgen" and "Kún boyınsha".

## 2026-12-15 (32): Site watchdog: schedule repaired
- The watchdog had never run by its 10-minute schedule (GitHub skipped it); it ran only when started by hand.
  It is now set to run twice an hour, and also after every build of the site.
- The fixer agent now runs once a day instead of every hour, to use less of the owner's Claude plan.
- How to check: GitHub → Actions → "Site watch": a new run appears after each "Build site" run, and runs marked
  "Scheduled" should appear during the day.

## 2026-12-15 (32): Dashboard welcome card greets by the given name
- The welcome card of new accounts took the LAST word of the name, so everybody written as "Given Surname" was greeted
  by the surname ("Welcome to the portal, Tolibaev!"), and some by the father's name.
- Now the surname and the father's name are recognised by their endings (-ov, -ova, -ev, -eva, -vich, -vna, also in
  Cyrillic; "uli" / "qızı" with the word before it) and left out. One word left = the given name. When the page cannot
  tell (a surname without such an ending), it shows the full name.
- On today's 44 accounts: 37 get the given name, 4 the full name, 3 have a one-word name. Nobody gets a bare surname
  that has one of those endings.
- Changed: `portal/dashboard.js` (`greetName`), `portal/dashboard.html` (script version), new test
  `portal/tests/unit/greet_test.js`. No database change. Not on the public website, so no "What's new" entry.
- How to check: `node portal/tests/unit/greet_test.js` → ALL PASSED. In the portal: a new account (first 30 days) sees
  "Welcome to the portal, <given name>!" on the dashboard.
## 2026-12-15 (31): News archive: all school news translated into 4 languages (1171 posts)
- After the first 86 posts, 1085 more were translated (Karakalpak title, English, Uzbek, Russian), back to September 2022.
  Every block was checked by script (all languages present, no numbers that are not in the post); about 35 were also read
  next to the original. They are AI translations: a mistake in a name is possible, the original is on every page.
- Left in their original language on purpose: agency and ministry reposts (mostly in Uzbek), poems, quotes, fun facts and
  posts with almost no text. New Telegram posts are not translated by themselves.
- To correct one: find its number (the end of the page address) in `_src/data/tg/translations.txt`.
- How to check: open https://kegeyliqm.uz/en/news/archive/2023-10/ → titles and texts in English.

## 2026-12-15 (32): Absence bot: morning list at 08:00
- Every school day (Monday–Saturday) at about 08:00 @kegeyliqm_qatnas_bot sends each class teacher the pupils of the own
  class who are away, late or leaving early today (⏳ = the request still waits for an answer), and sends the bot admins
  one list for the whole school. A class with nobody away gets no message; on a day with no absences nobody gets one.
- Database: `portal/sql/84-absence-day.sql` (run). Bot: `Absence.gs` saved (no new deployment needed: the timer runs the saved code).
- How to check: the first list comes on 16 Dec between 08:00 and 08:15, if at least one request covers that day.

## 2026-12-15 (31): Absence requests work in @kegeyliqm_qatnas_bot
- **Parents** who are registered in the bot as a parent see two new buttons under their registration card:
  "📝 Kelmew arzası" (child → what happened → day → time or reason → send) and "📋 Meniń arzalarım". In the bot a request is
  for today, tomorrow or both; for longer absences the bot gives the website form (3+ sick days need a doctor's note).
- **Class teachers** get every new request of their class in the bot, with ✅ Qabıl etiw / ❌ Qabıl etpew (not accepting asks
  for a reason). Requests sent from the website arrive within about 15 minutes (06:00 – about 21:00). A class whose class
  teacher is not in the bot goes to the bot admins. The same requests stay on the portal desk; an answer given there is
  sent to the parent by the bot too.
- Bot: new file `Absence.gs` + four hook lines, deployment version 71. Database: `portal/sql/83-absence-bot.sql` (run).
  The bot's key was made by the bot itself; it is not in the repository or in any chat.
- Not yet: the old bot's 8:00 class lists, weekly report and 5+ days alert.
- How to check: as a parent open the bot → /start → "📝 Kelmew arzası" and send a request for today; the class teacher of
  that class gets it with two buttons; after pressing one, the parent gets the answer and the desk
  (kegeyliqm.uz/portal/absence-desk.html) shows the same answer.

## 2026-12-15 (30): News archive: same design as the News page, 4 languages, first 86 posts translated
- **Same look as other news.** Every Telegram archive post (about 1,900) now opens as an article: category, school press
  office line, large photo, clean paragraphs, gallery, share buttons, related posts. Lists (archive, months, topics, home
  page, teacher pages) use the News cards. Emoji bullets and "stay with us" lines are left out when the page is shown;
  the saved posts are not changed.
- **4 languages.** Each post has a page in all 4 languages and the flags stay on the same post (before: Karakalpak only).
  86 posts are fully translated, mostly from this school year, plus some December posts of earlier years that the home page
  shows under "On this day". The original post stays under "Original Telegram post". Posts without a translation keep
  their original text with a short note; on the other languages their title says what the post is about ("Open lesson · 7-B").
- **Fixed:** titles broken in the middle of a word ("Mektep te azanǵı…"), names written in small letters in titles made
  from CAPITALS, and archive pages that ignored the dark mode button.
- Search engines get the 4 language versions only for translated posts (hreflang + sitemap).
- Also: four form fields on the Timetable and Study timer pages now have a name for screen readers.
- **To correct or add a translation:** `_src/data/tg/translations.txt` (plain text, the rules are at the top of the file).
- How to check: open https://kegeyliqm.uz/en/news/archive/8664/ → press each flag: the same post in that language → open
  "Original Telegram post". Open https://kegeyliqm.uz/news/archive/2026-11/ → cards like on the News page.

## 2026-12-15 (29): Telegram notices: nothing is lost for people who connect later
- Before, every 10 minutes the notify function marked ALL waiting notices as handled, also those of people who had not
  connected Telegram. Somebody who connected an hour later never got that morning's notices on the phone.
- Now a notice is marked as handled only when it was really sent, when the person blocked the bot, or when Telegram
  refuses that message for good. Notices of people without Telegram stay waiting (for two days, as before): when they
  connect, the waiting ones arrive. If Telegram is down or busy, the notice is given back and the next run sends it.
- The server role's rights on `notifications`, `telegram_links`, `telegram_link_codes` are now in
  `portal/sql/20-staff-tasks.sql` (they were missing on the live database until 15 Dec and were added there by hand).
- Changed: `portal/functions/notify/index.ts` (`flush`), `portal/tests/functions/notify_test.mjs`. The function must be
  deployed again for this to take effect. No new SQL to run on the live database.
- Good to know: the first time a person connects, up to two days of notices can arrive one after another.
- How to check: `node --experimental-strip-types portal/tests/functions/notify_test.mjs` → ALL PASSED. Live: give a task
  to a teacher who has no Telegram, let them press "Connect Telegram" → Start; within 10 minutes the task notice arrives.
## 2026-12-15 (28): Absence requests moved into the portal (desk, database, parents' form)
- The staff page **Kelmew arzaları** is now a portal page: `kegeyliqm.uz/portal/absence-desk.html`, opened with the portal
  account (no separate username/password), portal look, menu item "Absence requests", night mode. The old address
  `kegeyliqm.uz/absence-desk/` sends people to the new page.
- Same tabs as before: Requests (accept / do not accept with a reply to the parent, doctor's note), By day, Statistics
  (with the Excel download), Settings. A class teacher sees the classes where the portal says he or she is the class
  teacher; the admin and the director see every class. A new request makes a portal notice for the class teacher (and
  Telegram for those who connected it on the profile page); the notice shows the class only, never a name or a reason.
- Database: new file `portal/sql/82-absence.sql` (tables `abs_requests`, `abs_notes`, `abs_log`, `abs_tries`; functions
  `abs_report`, `abs_status`, `abs_desk`). Doctor's notes are kept in the database with no direct access; each opening is logged.
- 15 Dec: `82-absence.sql` was run in Supabase and the 19 old requests were copied from the Google Sheet (none had a
  doctor's note). The parents' form `absence/` now sends to the portal database (`abs_report`, `abs_status`); the link to
  the old bot @kegeyliqm_absence_bot (deleted by the owner) is removed from the form.
- **Still to do**: absence work in @kegeyliqm_qatnas_bot (parents report in Telegram, class teachers answer with buttons,
  morning lists). Until then: website form + portal desk + portal notices.
- Tests: `portal/tests/rls/82-absence.sql` (28 security checks), `python3 portal/tests/ui/check_absdesk.py`.
- Published 15 Dec. The watchdog also checks `abs_status`.
- How to check: open the portal → menu → "Kelmew arzaları"; send a test request from
  kegeyliqm.uz/absence/ for your own class and it appears under "Jańa" within a minute.

## 2026-12-15 (27): Maths sprint: a score is no longer lost on slow internet; two missing database files run
- **Maths sprint** (games/sprint/): about a third of finished games showed "Couldn't save to the leaderboard" (19 of 62 in
  one day, all refused by the database as "bad_time"). The database counts the 60 seconds from the moment the "start"
  request reaches it; on a slow connection that is a few seconds after the game began on the phone, so the save came
  too early. Now, when the first save is refused, the page waits 6 seconds and tries once more before giving up. The
  anti-cheat rule in the database (`add_sprint_score`, at least 58 seconds) is unchanged. Slow internet is the likely
  cause, not a proven one: if the message still appears often, look again. Changed: `_src/sprint.py` (`finish`).
- **Found by the portal audit, run on the live database (no file changed):** `portal/sql/34-notify-cron.sql` (Telegram
  timer `notify-flush`, pg_net) and `portal/sql/39-blog-instant.sql` (blog "publish at once" switch; blog.js was calling
  `blog_instant()`, which did not exist) had never been run. Both are now in place.
- **Telegram notices switched on (15 Dec):** the owner added the secrets `TELEGRAM_BOT_TOKEN` and `TG_WEBHOOK_SECRET` to
  the notify function and the admin "Set up bot webhook" button in Tasks answered "Webhook OK". Each person still has to
  press "Connect Telegram" once.
- **Small hardening:** `cert_subject_name` now has a fixed search path, on the live database and in
  `portal/sql/33-cert-suite.sql` (so re-running 33 keeps it).
- **Tidy-up:** the tables `students_backup_20261205` and `enrollments_backup_20261205` (copies made before the Eduerp
  sync) were deleted from the live database with the owner's agreement; nothing used them.
- How to check: play a Maths sprint on a phone with weak internet; after "Saving to the leaderboard…" the place appears
  (it can take up to ~8 seconds). In Supabase → Logs, `add_sprint_score` answers 400 much less often.
## 2026-12-15 (26): Lesson observation can be installed like an app
- The Lesson observation page has an **"Install app"** button (top right; on phones a small download icon) and, the first
  time, a card under the title. Installed, it is its own app "Sabaq baqlawı" with its own icon (an eye with a tick), opens
  full screen straight on Lesson observation, and is separate from the website app that opens the timetable.
- **Android, Windows, Mac with Chrome/Edge**: the sheet has one "Install" button. **iPhone/iPad** and browsers that do not
  let a page start the install (also Telegram's built-in browser): the sheet shows the steps and a "Copy the link" button.
- **Works without internet**: after one online visit the app opens with no connection. The teacher list and your own
  open plan are kept on the device; you record a new observation and it is sent by itself when the internet is back
  (the page says "Offline mode"). Earlier observations and scores are NOT kept on the device: they show when online.
- Press and hold the app icon: shortcuts "Jańa baqlaw" and "Baqlaw rejesi". Where the device supports it, the icon shows
  the number of today's planned visits plus observations waiting to be sent.
- New: `portal/observe.webmanifest`, `portal/observe-app.js`, `portal/sw.js`, pictures in `portal/app/`. No database changes.
- Good to know: once someone has opened Lesson observation, the portal's own offline helper (`portal/sw.js`) also serves the
  other portal pages for them (newest version first, the saved copy only when offline or the connection is very slow).
- Not on the public website (observations are private), so no "What's new" entry.
- How to check: on a phone open kegeyliqm.uz/portal/observe.html in Chrome → "Install" → the icon appears on the home
  screen. Open the app, then switch on flight mode and open it again: the page opens with "Offline mode", choose a
  teacher, rate one line, Save → "1 observation waiting to send"; switch flight mode off → it is sent.
## 2026-12-15 (25): Lesson observations: the plan chooses a real lesson
- Before, a planned visit said only "this teacher, this date": the observer had to look up the lesson, and the
  automatic plan could put a visit on a day the teacher does not teach, or in the holidays.
- Now every planned visit is put on a lesson the teacher really has in the timetable: lesson number, time, class and
  subject. School holidays, days off and weekends are skipped, and one observer never gets two visits at the same time.
  A subject lesson is chosen before the class hour ("Kelajak soati").
- **Automatic month plan**: the preview shows the lesson for each teacher before you save.
- **Plan a visit**: after you choose the teacher and the date, the teacher's lessons of that day appear as buttons;
  one click fills the lesson and the class. If the teacher has no lesson that day, the days they teach are shown.
- **Old plans**: when visits have no lesson, were missed or fall on a day without school, a yellow notice appears in
  the plan with the button "Match the plan to the timetable". It shows every change (old day → new day, lesson) and
  saves only after you press "Save the changes". A visit whose day still works keeps its day.
- "Start" on a planned visit now also fills the subject.
- The 07:30 reminder lists today's visits ("3) 10:40 · 9-A · teacher") instead of a number only
  (`portal/sql/81-observe-remind.sql`, replaces one function, no table changes).
- Rules: `portal/observe-pick.js`; tests: `node portal/tests/unit/observe_pick_test.js`, `check_observe.py`.
- Not on the public website (observations are private), so no "What's new" entry.
- How to check: portal → Lesson observation → Plan. Press "Plan a visit", choose a teacher and a school day: lesson
  buttons appear. Choose a Saturday: "This is not a school day". If the yellow notice is there, press its button and
  read the list before saving.
## 2026-12-15 (agent): Footer: the visitor counter picture has a name
- The small LiveInternet counter picture at the bottom of every page is a link, but it had no name: a screen reader
  said only "link", and accessibility checks (Lighthouse) marked every page for it. The picture now has a short name
  in the page's language ("LiveInternet: búgin saytqa kirgenler sanı", "LiveInternet: number of visitors today", …);
  the same words show when the mouse rests on it (before: English on every language). The counter itself did not change.
- The link also got `rel="noopener"`, like the other links that open a new tab. Texts: `LVI_TXT` in `_src/build.py`.
- Also saved the small card copy of the Hungary news photo (`photos/news/cards/news-2026-12-10-vengriya-hero.jpg`),
  which the build makes by itself; it was the only card copy not yet kept in the repository. Nothing visible changed.
- How to check: open https://kegeyliqm.uz/ru/ → scroll to the very bottom → rest the mouse on the small counter
  picture: "LiveInternet: число посетителей за сегодня". With a screen reader the link is read with that name.
## 2026-12-15 (agent): Partners: names in the page's language
- On the Partners page and in the partner strip above the footer, three names were the same in every language
  ("Nukus Prezident maktabi" in Uzbek, "Ájiniyaz atındaǵı NMPI" in Karakalpak, "Embassy of Hungary in Tashkent" in
  English). They now follow the page language, e.g. English "Presidential School in Nukus" and "Nukus State
  Pedagogical Institute (NSPI)", Russian "Посольство Венгрии в Ташкенте". The same name is read by screen readers
  and shown when the mouse rests on a logo. Brand names (British Council, PIIMA, New Uzbekistan University) stay.
- The names are in the new list `SHOWN` in `_src/partners.py`; a partner that is not listed there shows its one name
  everywhere, as before. Links, logos and descriptions did not change.
- How to check: open https://kegeyliqm.uz/en/partners/ and https://kegeyliqm.uz/ru/partners/ → the card headings are
  in English / Russian. On any page, rest the mouse on a logo in the strip above the footer: the name is in that language.
## 2026-12-15 (agent): News archive: search-result descriptions start with the text, not hashtags
- Each Telegram post page (`news/archive/<id>/`) has a short description that Google and link previews show.
  It used to begin with the post's hashtags and emoji ("🧤 #Xosh_xabar 🧤 #Jeńimpazlar …"), so little of the real
  text fitted. It is now made from the same tidied text the page shows: hashtag rows, "Telegram · Instagram" rows
  and leading emoji are left out. Nothing on the page itself changed (`_desc_text` in `_src/tgnews.py`).
- Posts that have only hashtags or links keep the general archive description (they are already hidden from search).
- How to check: open https://kegeyliqm.uz/news/archive/4864/ → right click → "View page source" → the line
  `<meta name="description"` starts with "MEKTEBIMIZ JÁMÁÁTINIŃ JEŃISI Kegeyli rayonı…", with no # before it.
## 2026-12-14 (24): Site watchdog (every 10 minutes) and the hourly fixer agent
- **Watchdog** (`_src/watch.py`, workflow "Site watch"): every 10 minutes it opens the live site and checks the main
  pages in 4 languages, a rotating part of all pages (the whole site every few hours), the links, scripts and pictures
  on them, the live data the website reads from the database, the https certificate and whether the last build
  worked. No AI, so it is free. A problem counts only when it fails twice in a row.
- What it finds is kept in ONE GitHub issue with the label `site-watch` (GitHub e-mails you when it opens). The issue
  updates itself and closes when everything works again.
- **Fixer agent**: a Claude scheduled task ("Kegeyli site fixer", every hour) reads that issue, fixes what can be fixed
  in the repository and puts it online itself; when nothing is broken it makes at most 3 small improvements a day.
  Its rules are in `_src/agents/site-fixer.md` (it never touches the database, logins, workflows or people's data, and
  never removes anything; bigger ideas go to an issue labelled `needs-owner`). Its entries here are headed "(agent)".
- How to check: GitHub → Actions → "Site watch" shows a green run every ~10 minutes; press "Run workflow" to try it
  now. GitHub → Issues → label `site-watch` shows current problems (no open issue = all good).
- To stop the watchdog: Actions → Site watch → "…" → Disable workflow. To stop the agent: switch off the scheduled
  task in Claude.
## 2026-12-14 (23): Articles: one version of a translated article per page language

- The daily article task publishes each article in four languages. The Articles page now lists only the version in the
  page's language (English if there is none). Articles written in one language only are shown as before.
- **How to check:** after the first four-language article, open /articles/, /en/articles/, /uz/articles/ and
  /ru/articles/: the article appears once on each, in that language.

## 2026-12-14 (22): Tests: practice for term exams (stage 1: English, term 2, grades 5–11)

- **Run first (in this order):** `portal/sql/79-tests.sql`, then `portal/sql/80-tests-english-term2.sql`, in the Supabase SQL
  Editor (both safe to run twice; 79 needs sql/01, 03, 06). Until 79 is run, the new page says the section is not switched on yet.
- **New portal page "Tests"** (menu → Tests, and a button on the student dashboard). A student picks a grade (their own is
  chosen), a term and a topic, or "Mixed practice", and gets up to 10 questions, one at a time. After each answer the page
  shows right or wrong, the right option and a short explanation. At the end: the score, a list of the mistakes with
  explanations, "Again" and "Back to topics". Keyboard: 1–4 (or A–D) to answer, Enter for the next question.
- **My results:** rounds played, share of right answers, the topics that need more practice (weakest first, with a
  "Practise" button), and every past round, which can be opened again.
- **Nothing reaches students unchecked.** Every question starts as a draft. A **reviewer** sees it with its right answer
  and explanation and presses Approve, Correct or Retire; only approved questions are offered. Admins are always reviewers;
  an admin names English teachers under **Tests → Reviewers**. Reviewers can also write new questions.
- **"Something is wrong with this question":** after answering, a student can report a question (once each). Reports appear
  under Tests → Review → "Reported by students", next to the question, so the teacher can correct or retire it.
- **First batch: 210 questions written by AI** (7 grades × 3 grammar topics × 10), all drafts. The topics are a sensible
  guess for each level (e.g. grade 5: present simple, there is/are, can; grade 11: third conditional, modals of deduction,
  wishes), **not yet the school's real term 2 programme**: the English teachers should approve what fits, correct or retire
  the rest, and tell us the real topics for the next batch.
- **Answers are kept in the database.** The page never receives a right answer before the student has answered that
  question: a round is handed out by `tp_start()` without answers, and `tp_answer()` checks one pick and explains.
  (The batch file itself is in this public repository, like the chess puzzles: fine for practice, not for real exams.)
- The next round of a topic starts with the questions the student has not yet answered right.
- Options are shown in a mixed order each time, so "it was B last time" does not help.
- Not in this stage (planned next): timed mock exams, teacher assignments and class reports, leaderboards and Telegram
  notices, the weekly batch of new questions, a public practice page on the website.
- Technical: page `portal/tests.html` + `tests.js` (labels `tests-i18n.js`, prefix `tp_`; styles `tests.css`, prefix `tp-`),
  switch `FEATURES.tests`; batch made by `python3 _src/tests_seed.py` from `_src/data/tests/english-term2.txt`.
  Tests: `portal/tests/rls/79-tests.sql` (50 security checks) and `python3 portal/tests/ui/check_tests.py`.
- **How to check:** after running the two SQL files, log in as admin → Tests → Review: 210 questions wait under "Waiting
  for a check". Approve one topic (button "Approve the 10 questions shown"), then open Tests → Practice: that grade and
  topic appear; play a round. Log in as a student: only approved topics show, the student's own grade is chosen, and there
  is no Review tab. Under Tests → Reviewers add an English teacher and check that this teacher now sees the Review tab.

## 2026-12-14 (21): New Year, part 2: wish tree, Santa's sleigh, settling snow, fireworks, three songs, snow on every page

- **Run first:** `portal/sql/78-newyear-wishes.sql` in the Supabase SQL Editor (safe to run twice; needs sql/38). Without it
  everything else works and the wish-tree button simply does not appear.
- **Wish tree** (home card → "🎄 Wish tree"): a visitor writes a name and a wish (up to 140 letters); it hangs on a big tree
  as a coloured ornament (the newest 30 on the tree, all of them in the list under it). Tap an ornament to read its wish.
  No login, shown at once, like birthday wishes. Safety: the same text filter (rude words, phone numbers, links), 3 wishes
  per device per hour, 200 per hour for the site, only 1 December – 10 January. **An admin logged in to the portal sees ✕
  on an opened wish and can hide it.** Text is always shown as plain text.
- **Santa's sleigh:** every minute or so (first after 7 seconds on the home page, 22 on others) a sleigh with two reindeer
  flies across the top, leaves a golden trail and drops three presents that burst into sparkles.
- **Snow you can play with:** flakes move away from the mouse or finger; snow slowly settles on top of the New Year and
  birthday cards and melts when the page is scrolled. (Not on the menu bar: it sits at the very top of the screen, so a
  pile there could not be seen.)
- **Star:** tap the star of either tree for a burst of sparkles (with a little chime when the music is on).
- **Fireworks:** when the countdown reaches zero the page fills with fireworks (the birthday fireworks engine) and the
  card says "Happy New Year 2027!"; on 1 January they also play once per visit, and a "Fireworks" button stays until 10 January.
- **Music:** three public-domain melodies now, one after another: "Jingle Bells", "We Wish You a Merry Christmas",
  "Deck the Halls". A ⏭ button skips to the next; the song's name shows under the buttons.
- **Northern lights** move slowly across the sky of the card; the countdown numbers flip when they change.
- **Snow on every page:** a lighter snowfall (and Santa) on all website pages, with a small round ❄️ switch at the bottom
  left. It is the same switch as "Snow" on the home card (`kq-ny-snow`): off in one place is off everywhere.
  With "reduce motion" on in the device, everything starts off. Not in the portal.
- `_src/newyear.py` is now two parts: `NYR.site(i)` (snow engine `KQSNOW`, in the page template for every page) and
  `NYR.band` (the home card). Nothing shows outside 1 December – 10 January.
- **How to check:** open kegeyliqm.uz and wait a few seconds for the sleigh; move the mouse through the snow; tap the star;
  open "Wish tree", write a wish and watch it drop onto the tree; press "Music" and then ⏭. Open any other page: light snow
  and the ❄️ button. Fireworks can be seen early with `KQNY.fireworks()` in the browser console.
  Test: `python3 portal/tests/ui/check_newyear_site.py` (needs a build).

## 2026-12-14 (20): New Year on the home page: snow, lights, countdown and "Jingle Bells"

- **What:** a night-sky card at the top of the home page (4 languages): countdown to 1 January (Tashkent time), a garland
  of twinkling lights, a decorated tree with a glowing star, two swinging bells, and **snow falling over the whole page**.
  On 1 January the countdown turns into "Happy New Year 2027!".
- **Music:** the "Music" button plays "Jingle Bells" (1857, public domain). The browser makes the sound itself (bells, bass
  and sleigh bells with Web Audio): there is no music file, nothing to download, no copyright question. **Browsers do not
  allow a page to start sound by itself**, so the first time the visitor presses "Music"; that choice is remembered and on
  later visits the song starts at the first tap anywhere on the page. The bells swing faster while it plays.
- **Switches:** "Snow" and "Music" are remembered on the device (`kq-ny-snow`, `kq-ny-music`). With "reduce motion" on in
  the phone/computer settings, snow and swinging start switched off.
- **Dates:** shown from 1 December to 10 January, by itself, every year (`FROM`, `TO` in `_src/newyear.py`); on other
  days the browser removes it. `kegeyliqm.uz/?ny=1` shows it on any day.
- New file `_src/newyear.py` (`NYR.band`, prefix `ny-`), one line in `home_body` (build.py). No database, no portal change.
- **How to check:** open kegeyliqm.uz: card, lights, falling snow, the seconds ticking. Press "Music": the song plays and the
  bells swing faster; press again: it stops. Press "Snow": the snow stops and stays off after a reload.
  Test: `python3 portal/tests/ui/check_newyear_site.py` (needs a build).

## 2026-12-14 (19): Letter desk: the writer no longer loses text

- **Why:** in "Write here" the text was saved only by "Save draft" or "Make PDF". Esc, the ✕, a closed tab or a phone
  reloading the page threw away everything written since.
- **What** (letters, transcripts and school reports):
  - **Saves by itself** 2.5 seconds after the last change; "Saved 14:32" shows between the two buttons. An untouched
    writer saves nothing.
  - **Closing saves first:** Esc and ✕ save the draft, then close. Only if the save fails (no internet) does the writer ask
    "Close anyway?", and says the text stays on the device. Closing the tab with unsaved text gets the browser's warning.
  - **Spare copy on the device:** unsaved text is kept in the browser (`lt-draft-<letter>-<user>`) and removed as soon as
    the database has the draft. If a copy is left (failed save, crashed browser), the next visit shows a yellow bar
    "There is an unsaved copy on this device" with "Bring it back" / "Not needed". It is never applied by itself, and a
    copy older than the saved draft is dropped.
- **No database change, no SQL to run** (uses `uni_letter_drafts` from sql/51). Drafts stay private to the writer and the
  counsellor. The spare copy is plain browser storage on that device: on a shared computer it is not shown in the portal
  without the teacher's login.
- **How to check:** open a letter → "Write here" → type a sentence → wait 3 seconds: "Saved HH:MM". Type more → press Esc →
  open the writer again: the text is there. Switch the internet off, type, close ("Close anyway"), switch it on, open the
  writer: the yellow bar offers the text back.
  Tests: `python3 portal/tests/ui/check_letters.py`.

## 2026-12-14 (18): Opportunities: add 1 (USACO programming olympiad)
- **USACO 2026–2027** (`usaco`): free online programming olympiad open to everyone; rounds 8–11 Jan, 29 Jan – 1 Feb,
  19–22 Feb 2027 (confirmed on usaco.org). Deadline shown = 22 February (end of the last round open to us).
- **How to check:** kegeyliqm.uz/opportunities/#usaco

## 2026-12-14 (17): Letter desk: the mistake check also reads uploaded PDFs

- **Why:** entry (16) only checked letters written in the portal. A letter written in Word and uploaded as a PDF got the
  QR code with no check at all.
- **What:** when a teacher or the counsellor drops a PDF for a teacher / counsellor letter, the page reads its text in the
  browser (pdf.js, the same version the certificate import uses; the file is not sent anywhere) and runs the same check
  **before a letter number is given**. The list shows the page of each place. "Choose another file" goes back with no number
  used; "Add QR anyway" goes on as before. It never blocks.
- **Differences from a written letter:** no length warning (the page also holds the letterhead and signature), long `____`
  signature lines and dotted lines are not "unfinished places", no "Show" button (the page number instead).
- **A scan** (a PDF with no text) or pdf.js not loading: a yellow note above the preview asks to check by hand; nothing stops.
- A PDF just made by the portal's writer is not checked twice. Transcripts and school reports are not checked.
- **No database change, no SQL to run.**
- **How to check:** portal → Recommendation letters → open a letter → drop a PDF that names a student from another of your
  letters: the list opens with the page number, and the letter has no number yet. Drop a photo-scan PDF: the preview opens
  with the yellow note.
  Tests: `node portal/tests/unit/letters_check_test.js` (32 checks), `python3 portal/tests/ui/check_letters.py`
  (now also needs `npm i --prefix /tmp/pdflib pdfjs-dist@4.10.38`).

## 2026-12-14 (16): Letter desk: mistake check before the PDF

- **Why:** "Start from an earlier letter" copies the old text as it is, so another student's name or university could
  stay in a letter that then gets the school's QR code.
- **What:** in the writer (teacher and counsellor letters), "Make PDF and add QR" first reads the text. If something looks
  wrong, a list opens before anything is made:
  - 🔴 the name of a student from **another letter of the same writer** (accents don't matter: Ulgiev = Úlgiev);
  - 🔴 a university from another letter of the writer that is not on this student's list;
  - 🟡 the name of another student of the school; a university not on this student's list ("… University / College / Institute");
  - 🟡 unfinished places (`[notes]`, `__`, `XXX`, `....`), the student's own name missing, "he" and "she" both used
    (English letters only), under 150 or over 650 words.
  "Show" puts the cursor on the words in the letter. "Make PDF anyway" is always there: the check never blocks.
  The "To" and "Re" lines are checked too. Uploaded PDFs, transcripts and school reports are not checked.
- **No database change, no SQL to run.** New file `portal/letters-check.js` (`LMC`), labels `lt_mc_*`, styles `lt-mc-`.
  The text is checked in the browser only; nothing is sent anywhere.
- **How to check:** portal → Recommendation letters → open a letter → "Write here" → type the first name of a student
  from another of your letters and leave a `[note]` → "Make PDF and add QR": the list shows both; "Show" selects the name.
  Fix the text → the PDF is made as before.
  Tests: `node portal/tests/unit/letters_check_test.js` (28 checks), `python3 portal/tests/ui/check_letters.py`.

## 2026-12-14 (15): Certificate count follows the portal

- The certificate figure (home page hero tile, results band, About, Achievements highlights and growth box, director profile)
  is no longer typed by hand (it said "95 national certificate exams, 2025/2026"). It now shows **all student certificates in
  the portal** (`student_exam_certificates`, national + international, every year): 337 today. Label: "student certificates".
- **Database**: `portal/sql/77-cert-count.sql` → public `cert_count()` (counts only, no names; already run).
- **Website**: `_src/certcount.py` reads `cert_count()` once per build (every push and nightly at 00:05). If the portal can't be
  reached, the last number in `_src/data/cert_count.json` is used. Used by `build.py` (`CCT`), `achieve.py` and `director.py`.
- The history lines on About (timeline 2025) and History (AKHU STEM entry) also show the live total now, instead of
  "95 national certificate exams taken in 2025/2026 (32 a year earlier)" (`about.py` `{c}`, `history.py`).
- **How to check:** add or delete a certificate in the portal; after the next nightly build (or any push) the home page tile changes.

## 2026-12-14 (14): Opportunities: add 1 (KAIST international admission)
- **KAIST, Korea: bachelor's admission, autumn 2027, Regular track** (grade 11 finishing school in 2027; non-Korean citizens with
  non-Korean parents; needs one standardized result (SAT/ACT/A-Level/national exam) + IELTS 6.5 or TOEFL; fee $80, no waiver for
  Uzbekistan; KAIST scholarship: 8 semesters tuition-free, 350,000 won a month, health insurance): deadline 14 January 2027,
  18:00 KST = 14:00 Tashkent, *confirmed* on admission.kaist.ac.kr (letters by 21 January, results 25 March).
- **How to check:** kegeyliqm.uz/opportunities/#kaist (all 4 languages).

## 2026-12-14 (13): Certificates: standard designs first, teacher can ask the admin to confirm

- **Standard designs first**: the design picker shows the school's standard set (Classic, Gold, University, Military, Stars; list `STD`
  in desk.js) and hides the other seven behind "More designs (7)". A design chosen by a ready template stays visible. The choice
  open/closed is remembered in the browser (`desk_designs_all`).
- **"Stamped: ask to confirm"**: on their own draft a teacher gets a green button; it sends the admins a notice (bell + Telegram, kind
  `cert_stamp_request`, number only, no name) whose link opens the confirm dialog. The admin sees the badge "Stamped · please confirm"
  on that row. Asking again within 6 hours sends nothing; editing the draft clears the request.
- **Database**: `portal/sql/76-cert-stamp-request.sql` (new column `issued_certs.stamp_req_at`, action `request` in the `cert_desk`
  wrapper; it replaces the wrapper from 74, so after re-running 74 run 76 again).
- **Files**: `_src/certs/desk.js` (`STD`, `designsOrdered`, `designsMore`, `ACT.ask`), `_src/certs/desk.css`, `_src/certs/i18n.js`.
- **How to check**: New → Design shows five designs and "More designs (7)". As a teacher: Register → own draft → "Stamped: ask to
  confirm" → an admin gets the notice and sees the badge on the row.

## 2026-12-14 (12): Certificate desk: top menu no longer squeezed (language switch under the avatar)

- **What**: on the certificate desk the right side of the portal header was crushed: search, chat and the language switch sat under
  the round account button. Cause: desk.css had its own `.bar` (bars on the Statistics tab) and the portal header is also `.bar`.
  The desk's style is now `.st-bar`.
- **Files**: `_src/certs/desk.css`, `_src/certs/desk.js` (statistics rows).
- **How to check**: open the certificate desk on a computer: search box, chat, QQ/EN/UZ/RU and the account button stand in one row,
  as on the dashboard. Statistics tab: the bars still draw.

## 2026-12-14 (11): Certificates: password asked again before revoking or deleting

- **What**: revoking a confirmed (valid) certificate and deleting cancelled ones now ask for the admin's own portal password, next to
  the reason and the typed number. The password is checked by the login service through a throw-away client (`pwCheck` in desk.js), so
  the page's session is not touched and nothing is stored; after a password change the new one works at once.
  This protects against someone at an open admin computer. It is a check in the page, not in the database (owner chose the simple way).
  Accounts without a password (Google / Telegram only) are told to set one with "Forgot password?".
- **Files**: `_src/certs/desk.js` (`pwField`, `pwWire`, `pwCheck`, `ACT.revoke`, `askDelete`), `_src/certs/i18n.js` (`pw_*`),
  `portal/tests/ui/fake-supabase.js` (`signInWithPassword` for tests). No database change.
- **How to check**: Register → a valid certificate → "Revoke": a wrong password says "Wrong password" and nothing changes; the right
  one revokes. Do not save the admin password in the browser of a shared computer, or the check protects nothing there.

## 2026-12-14 (10): Certificates: cancelled and revoked certificates cannot be printed as normal ones

- **What**: a cancelled or revoked certificate could still be printed or saved as PDF from the selection bar and looked valid on paper.
  Now "Print" and "One PDF" in the selection bar take only drafts and valid certificates, and a note says how many were left out.
  In "Details" of a cancelled / revoked certificate there is a new button "Archive copy (marked)": it prints the certificate with a
  large red mark across it (BIYKAR ETILGEN / BIYKARLANǴAN, in the certificate's own language).
- **Files**: `_src/certs/desk.js` (`dead()`, `certData` sets `void`, `selBar`, `ACT.details`), `_src/certs/cert.js` (`TX.voidC`/`voidR`,
  `.wm-void`), `_src/certs/cert.css`, `_src/certs/desk.css`, `_src/certs/i18n.js` (`a_archive`, `a_archive_h`, `sel_dead`). No database change.
- **How to check**: Certificate desk → Register → "All". Tick a valid and a cancelled certificate: the Print button counts only the valid
  one. Open "Details" of the cancelled one → "Archive copy (marked)" → the print preview shows the red mark.

## 2026-12-14 (9): Opportunities: add 1 (NSS Space Settlement Contest)
- **NSS Space Settlement Contest** (National Space Society; students up to grade 12 worldwide, ages 11–18; alone or in teams;
  design a settlement in orbit: design, research, essay, model or art, one PDF up to 50 pages; entry $15, waived in hardship;
  $5,000 Herman Rubin scholarship + $500 prizes, certificate for everyone): deadline 15 February 2027 (02:00 PST = 15:00 Tashkent),
  *expected*: nss.org says "opens each December, deadline February 15" without naming the year. Help link goes to our space/ corner.
- **How to check:** kegeyliqm.uz/opportunities/#nssspace (all 4 languages).

## 2026-12-14 (8): Certificates: register book, certificate shown on the check page, cleaner Watan súyenishi badge
- **Register book** (admins): Reestr → "📖 Reestr kitabı" → choose the year → the print window opens with every certificate of
  that year except drafts (number, name, class, type, reason, date, status, stamped by), totals and a line for the
  director's signature. A4 landscape, the heading row repeats on each page; choose "Save as PDF" for a PDF (`bookDialog`,
  `printBook` in `desk.js`, styles `#print .book` in `desk.css`).
- **Check page draws the certificate** (verify/): for a valid certificate with the right code, the page shows the
  certificate itself as recorded in the register (same code as the desk, `CERT.fromRegister` in `cert.js`), inside a shadow
  root so the website's styles cannot move it. Needs `portal/sql/75-cert-verify-preview.sql` (cert_verify also returns
  class, design, signer and the desk's fixed texts). **75 is NOT run on the live database yet**: until it is, the page
  works exactly as before, without the picture.
- **Watan súyenishi badge**: the white background is cut away (`photos/brand/watan-suyenishi.png`), so the Military design is
  back on cream paper and the fine background lines run behind the badge. The old `vatan suyenshi emblema.jpg` is no longer
  used and can be deleted.
- **School logo in PDFs**: on cream and gold paper the PDF showed a white square behind the logo (html2canvas cannot do the
  CSS blend that hides it on screen). The white is now made see-through before the picture is taken (`clearWhite`).
- **How to check:** Reestr → 📖 Reestr kitabı → print preview shows the list. Make a PDF of a Gold or Military certificate:
  no white square around the logo or badge. After running 75: open a valid certificate's QR link, the certificate picture
  appears under the details.

## 2026-12-14 (7): Certificates: PDF with real text, delete cancelled certificates, clearer "clear selection" button
- **PDF with real text** (`_src/certs/pdftext.js`, `CERTPDF.make`): the frame, logos and QR stay a picture (250 dpi), every line
  of text is written on top as text in the certificate's own fonts (Noto Serif, Inter, Noto Sans Mono; static TTF from the
  Fontsource CDN), measured line by line in the page. Sharp at any zoom, searchable, copyable; a 12-page class file is about
  half the size it was. Used by the PDF button, the one-PDF-for-many button and "send". The corner sash word, the stamp guide
  and the SAMPLE mark stay in the picture. If the fonts cannot be loaded or a letter is in no font, the desk quietly makes
  the old picture PDF (300 dpi) instead. Fonts are embedded whole: fontkit's subsetting drops letters built from parts (ǵ, ń).
- **Delete cancelled certificates** (admins): "Óshiriw" on a cancelled row, or tick several and "n óshiriw". The name, class,
  reason and notes are erased and the row leaves the register for good. The number stays taken and the public check page
  keeps answering "cancelled" for it. Database: `portal/sql/74-cert-delete.sql` (column `issued_certs.deleted_at`; the function
  from 29 is renamed `cert_desk_core`, `cert_desk` is now a wrapper that adds `delete` and hides deleted rows). **Already run
  on the live database** on 14 Dec 2026. After re-running 29, run 74 again.
- **"Tazalaw" → "Tańlawdı alıp taslaw"**: the button only un-ticks the selection; the old name looked like "delete".
- **How to check:** Reestr → open a valid certificate → PDF: zoom in to 400 %, the letters stay sharp and can be selected.
  Reestr → "Biykar etilgen" → Óshiriw on one row: it disappears; kegeyliqm.uz/verify still says cancelled for that number.

## 2026-12-14 (6): Certificates: security line clear of the logos, audit fixes, Military design, night mode, one PDF for a class
- **The bug:** since the certificate desk moved into the portal, the portal stylesheet's own `.mt` rule (margin-top 18px) also
  hit the certificate's small security line (`.cert .mt`) and pushed the top line 5 mm down, into the school crest, the gold
  rosette, the medal, the laurel wreath and the corner ornaments. Fixed in `_src/certs/cert.css` (`margin:0`); the line is back
  just under the gold frame line on every design.
- **Ribbon design:** the top line now starts after the corner sash, so it is no longer cut in the middle of a word.
- **Modern design, Russian:** «СПЕЦИАЛИЗИРОВАННАЯ» was wider than the navy side panel; the school name there is a little smaller.
- **Signature row:** with two long signatures the QR block could slide 9 mm to the right on verify/ but not on the desk; both
  now lay the row out the same way (`min-width:0`).
- **Text:** Karakalpak "Maqtaw qaǵazı" template said «a’lo bahalarǵa» (Uzbek word) → «ayrıqsha bahalarǵa».
- **New design "Military" (Áskeriy)** (`military`): olive frame, eight-pointed star corners (the star of
  Uzbekistan's emblem and of local ornament, not the five-pointed army star), and the badge of the "Watan súyenishi"
  movement in the top right corner (picture given by the school: `photos/brand/vatan suyenshi emblema.jpg`, cut to the badge with CSS). New ready-made
  template 🎖️ "Áskeriy jarıs jeńimpazı" (military-patriotic competition winner) in 4 languages, which uses it.
- Second template 🪖 "Áskeriy jarıs qatnasıwshısı" (participant); the first one is now named "…jeńimpazı" (winner).
- **Gold design:** the medal now hangs under the small top line instead of across it.
- **Stamp guide** (dashed "M.O." circle): 18 mm and only 1 mm under the signature line, so it no longer crosses the director's name.
- **Language switch** on the desk: each button fits its text ("Qaraqalpaqsha" was cut to "Qaraqalpaqsh").
- **Night mode:** the desk page now follows the device's light/dark setting like the rest of the portal (`desk.css`, dark rules
  at the end). The certificate itself stays on white paper on screen, in print and in the PDF.
- **One PDF for many certificates:** after saving a list, "Barlıǵın bir PDF etip júklew"; in the register, tick several and
  press "Bir PDF (n)". One page per certificate (`downloadAllPDF` in `desk.js`).
- **Duplicate warning:** saving a certificate with the same name and reason as one already in the register (not cancelled or
  revoked), or the same student twice in a list, asks first (`findDups`). Page-side only, no database change.
- **Guard test:** `python3 portal/tests/ui/check_cert_layout.py` (144 layouts): fails if a portal style changes the certificate
  layout, if the security line touches a logo/sash/medal, or if the stamp guide crosses a name.
- Audit: 12 designs × 4 languages × 1/2/3 signatures × short/long texts + the 12 ready-made templates (336 layouts) checked
  for overlaps, text outside the frame and cut text.
- **How to check:** portal → Sertifikat beriw: pick "Is-ilajǵa qatnasıw" (Ribbon) — the small top line is clear of the crest,
  the rosette and the sash. Pick 🎖️ "Áskeriy jarıs jeńimpazı" to see the new design. Switch the computer or phone to dark
  mode: the desk turns dark, the certificate stays white. Paste 2–3 names in "Oqıwshılar dizimi", save, press the one-PDF
  button. Save the same name and reason again: a warning appears. No database change.

## 2026-12-14 (5): Opportunities: add 1 (Blue Planet Awareness Contest)
- **Blue Planet Awareness Contest 2027** (Bow Seat, formerly Ocean Awareness Contest; ages 11–18 worldwide, free; art, writing,
  poetry, film, music…; theme "Nature of Truth"; prizes $50–$1,000; entries in English or with an English translation):
  deadline 7 June 2027, *confirmed* on bowseat.org (rules & eligibility page).
- **How to check:** kegeyliqm.uz/opportunities/#bowseat (all 4 languages).

## 2026-12-14 (4): Opportunities: add 1 (Stanford SUMaC)
- **Stanford SUMaC 2027** (grades 10–11, proof-based maths camp, online 3 weeks $3,865 or at Stanford 4 weeks $9,220, need-based
  aid also for international students): deadline 7 January 2027, *confirmed* on sumac.spcs.stanford.edu (aid form by 14 January).
- **How to check:** kegeyliqm.uz/opportunities/#sumac (all 4 languages).

## 2026-12-14 (3): Opportunities: add 1 (Purple Comet! Math Meet)
- **Purple Comet! Math Meet 2027** (grades 8–11, free, online team maths contest): 6–15 April 2027, team registration opens
  1 February; *confirmed* on purplecomet.org. A teacher (21+) supervises the team at school; problems also come in translation.
- **How to check:** kegeyliqm.uz/opportunities/#purplecomet (all 4 languages).

## 2026-12-14 (2): Opportunities: add 2 (Russian Government quota, Ross maths programme)
- **Russian Government quota** (free bachelor's study, grade 11): deadline shown as *expected* 15 January (last year's date);
  the 2027/2028 rules come out by 20 January, so check the date then.
- **Ross Mathematics Program 2027** (grades 9–11): opens ~15 January, deadline *expected* 8 March, $7,500 with need-based aid.
- **How to check:** kegeyliqm.uz/opportunities/#rusquota and #ross (all 4 languages).

## 2026-12-13 (2): Search engine (SEO) check and fixes
An audit of the built site (885 pages × 4 languages) and the live site: all 3,581 sitemap addresses answer 200 with no
redirects, no broken links between pages, every page has a title, description, canonical address, hreflang links and the
School structured data. What was still missing or wrong, now fixed:
- **Site name in Google**: the home page (4 languages) now also has `WebSite` structured data (name + other names such as
  "Kegeyli QM"), which Google uses for the site name shown above the link in results.
- **School structured data**: `inLanguage` (not a property of a school) → `knowsLanguage` (kaa, uz, ru, en); added `@id` and
  the school photo (`image`).
- **Descriptions with line breaks**: 16 news pages had a line break inside the meta description; spaces are now tidied.
- **Thin Telegram archive pages**: 21 posts with only photos and no text (title "Jańalıq · date", same stock description) are
  now `noindex, follow` and left out of sitemap.xml and news-sitemap.xml (`tgnews.indexable`). Visitors still see them.
- **Faster first paint**: the Google Fonts stylesheet no longer blocks the page from drawing (loads with `media="print"`
  → `all`, `<noscript>` fallback). Text shows at once in the system font and switches when the font arrives.
- Not changed, for the record: the "404" lines in the browser console on news pages come from the GoatCounter view counter
  (it answers 404 for a page with no views yet); harmless. The service worker error is already caught by the page.
- **How to check:** after the rebuild open view-source:kegeyliqm.uz/ and find `"@type": "WebSite"`; paste kegeyliqm.uz into
  search.google.com/test/rich-results; open kegeyliqm.uz/news/archive/8910/ and look for `noindex` in the source.

## 2026-12-13: Corrected figures found in a site audit (385 students, 44 teachers)
- **School profile** (school-profile/ and its PDF): students 383 → **385** (students on roll, 13 Dec 2026, from the portal;
  6th grade 47, 11th grade 38). 383 was the number who sat the Term I CHSB test. The "≈" is gone and the footnote now says
  what the number is. The PDF was made again with `make_profile_pdf.py`.
- **School profile timetable**: the Grades 10–11 table listed subjects adding up to 32 while "Total per week" said 33. The
  missing row was "Kelajak soati" (1 period); it is now listed as "Career guidance (Kelajak soati)".
- **What's new**: the classes entry said "383 students" → 385 (4 languages).
- **Test results pages**: "383 oqıwshı" now reads "383 oqıwshı qatnastı" (students who took part), so it is not read as the
  school's size.
- **About page**: the teachers tile said 43 teachers, 34.9% highest category; the home page already said 44 and 34.1%. The
  About tile now follows the teacher list like the home page (`about.teacher_tile`), and the typed text in texts.py is 44 / 34.1%.
- **IELTS tile** (home + about): "10 students took IELTS" → "10 graduates", so it no longer seems to contradict
  "16 students hold an IELTS certificate" (16 counts current students too).
- **News 10 Dec** (Ajiniyaz Aynazarov's birthday): "graduated in 2018, teaching for 7 years" did not add up; now "graduated
  in 2018 and has been teaching ever since" (4 languages).
- **Emblem heading** (kaa): "emblemasi" → "embleması".
- **How to check:** after the rebuild open kegeyliqm.uz/school-profile/ (385 Students, Total per week 33 with the Kelajak soati
  row), the PDF button, kegeyliqm.uz/about/ (44 muǵallim, 34,1%), kegeyliqm.uz/whatsnew/ and kegeyliqm.uz/results/term-1/.

## 2026-12-11 (3): Photos for 2 more students (9-B)
- Maxsetbaeva Aziza (new photo) and Muratbaev Zuxratdin (replaces his old photo), same sizes and quality as entry (2).
- **How to check:** kegeyliqm.uz/classes/9-b/ shows both photos after the "Student photos to R2" job and the rebuild.

## 2026-12-11 (2): Photos for 52 students (classes 6-A, 7-B, 7-C, 8-A, 9-A, 10-A)
- 52 new photos, each made into the two usual WebP files in `_src/photo-inbox/`: a 720×960 portrait (the whole photo, like
  the existing ones) and a 320×320 square cropped to the face (round avatar). Quality WebP 86 (SSIM vs. the resized original
  at least 0.975, no visible difference); about 78 KB per student, a little over the inbox's 45 KB guide, chosen on purpose
  to keep quality.
- The "Student photos to R2" workflow copies them to Cloudflare R2 (`kegeyli-public/students/`), writes the addresses into
  `_src/student_photos.json`, empties the inbox and rebuilds the site. The original photos are not in git.
- Names were matched from the file names; two were close but not exact and were checked by the owner:
  "Muxammedinova Uzlada" → Maxamatdinova Ulzada (7-B), "Qadirbergenov Bekzat" → Kadirbergenov Begzod (8-A).
- **How to check:** Actions tab → "Student photos to R2" is green; then open a class page, e.g. kegeyliqm.uz/classes/6-a/,
  and the students show photos instead of initials; open a student to see the portrait.

## 2026-12-11 (1): Teachers can check in through the website when Telegram does not work
Two teachers' ideas from the first day of the group lists. The bot (outside this repository) is now at version 51.
- **New page `kegeyliqm.uz/portal/checkin.html`**: a teacher opens it (by scanning a QR poster at school), allows location and
  presses "Keldim" or "Kettim". The check-in goes into the same log the bot uses, so the group lists, the admin panel and
  the attendance page see it like any other. It is accepted only inside the school radius, the same rule as in the bot.
- **Connecting a phone, once:** in the bot the teacher presses the new button "🌐 Sayt arqalı" and gets a 6-digit code
  (valid 10 minutes, used once), then types it on the page. The phone is remembered. The page works on one phone per
  teacher: a new code entered on another phone switches the old one off. No portal account is needed.
- **So nobody can check in for someone else unnoticed:** the teacher gets a Telegram message about every website check-in
  and when a phone is connected; website check-ins are marked "WEB" in the bot's log.
- **Poster:** `kegeyliqm.uz/portal/checkin.html?poster=1` is a printable page with the QR code.
- **Also new in the bot:** button "🏫 Mekteptemen, umıtıppan" for a teacher who came on time but forgot to press (or whose
  Telegram was down): the bot checks them in now and asks an admin, who can mark them as on time.
- **How to check:** 1) `python3 portal/tests/ui/check_checkin.py` (the page with a pretend bot: all lines "ok").
  2) For real: in the bot press "🌐 Sayt arqalı", open the page on your phone, type the code; your name appears. At school
  press "Keldim": the bot writes to you in Telegram and the Log sheet gets a row with "WEB" in the last column.
- **Limits to know:** a browser's location is rougher than Telegram's, especially indoors: "too far" can appear inside the
  building (go near a window and press again). A check-in from the website cannot be more trusted than one from the bot:
  both can be fooled by a phone that fakes its location. First tested with real teachers on 11 Dec 2026.

## 2026-12-10 (13): Teacher check-in bot: announcements can be sent later
Nothing on the website changed; the bot (outside this repository) is now at version 49.
- In the announcement preview there is a new button "⏰ Keyinirek jiberiw" (Send later). The admin chooses where it goes
  (group, teachers privately, or both) and writes a time such as `08:30` or `erteń 08:30`. Only 06:00–20:45, because the bot
  does not run at night; a time already passed today means tomorrow.
- The message goes out once, up to 15 minutes after the chosen time, and the bot confirms privately to the admin. If the bot
  was not running and the message is more than 90 minutes late, it is not sent and the admin is told.
- `/group` lists the waiting messages, each with a cancel button. The admin guide (`/guide`) describes the button.
- **How to check:** in the bot, Announcements → write a short text → "⏰ Keyinirek jiberiw" → group → a time a few minutes
  ahead. The bot answers "✅ Saqlandı" with the date and time; `/group` shows it waiting; within 15 minutes after that time
  it arrives. To try without touching the real group, switch `/grouptest on` first.
- **Limits to know:** only the time-reading part was tested before publishing; the full flow had not run in Telegram.

## 2026-12-10 (14): Photos of 7-A again, in better quality
The first 7-A photos were cropped too tightly, so the site stretched them and they looked soft. New versions: portraits 600×800
at the photo's own pixels (never enlarged), round pictures cropped a little wider, WebP quality 92 (was 84–86), with a light clean-up (JPEG blocks and noise removed, gentle sharpening; faces and colours not changed, no AI redrawing). About 75 KB
per student. They replace the old addresses in `_src/student_photos.json` (new R2 files; the old ones stay unused in R2).
- **How to check:** Actions → "Student photos to R2" is green; open kegeyliqm.uz/classes/7-a/ and a 7-A student's page,
  click the portrait: it should be sharp. Better still: send the original phone photos (not through Telegram) for the next class.

## 2026-12-10 (13): Photos of 20 students of class 7-A
20 class photos of 7-A were cropped to the face and compressed to WebP (a 320×320 round-avatar picture and a head-and-shoulders
portrait for each student; about 40 KB per student, 2.3 MB of JPEGs → 0.8 MB). They go through `_src/photo-inbox/`, so the
"Student photos to R2" workflow copies them to Cloudflare R2 (`kegeyli-public/students/`), writes the addresses into
`_src/student_photos.json`, empties the inbox and rebuilds the site. Portraits were not enlarged (kept at the camera's own pixels).
- **How to check:** 1) Actions tab → "Student photos to R2" is green. 2) `_src/student_photos.json` has entries such as
  `kaypova-aysedora` pointing to `pub-…r2.dev/students/`. 3) After the rebuild, open kegeyliqm.uz/classes/7-a/: the 20 students
  have their photos; click one for the larger portrait.

## 2026-12-10 (12): Teacher check-in bot (@kegeyliqm_qatnas_bot): lists in the teachers' group, and notes about the bot
Nothing on the website changed. The bot itself is a Google Apps Script outside this repository; it went from version 23 to
version 47 in one evening, and this entry is the record of what it now does. `CLAUDE.md` got a technical note about it.
- **In the teachers' group (automatic):** "Kelmegenler" in the morning (09:30, Saturday 10:30; each absent teacher gets a private
  warning about 15 minutes before), a midday update at 14:45 (only teachers absent since the morning list), an evening post at
  19:00 (who did not come, who forgot to press Leave), and a weekly summary on Saturday evening.
- **To teachers privately:** an evening note to each absent teacher with two buttons ("I was at work" → an admin confirms or
  rejects; "Send a reason" → the usual absence request), and from January a monthly summary of their own attendance.
- **To admins privately:** the "I was at work" requests, a weekly alert about repeated absence / lateness / missing Leave with
  three levels, and a daily health message for the admin who switched it on.
- **New admin buttons:** "send to group" under every list in the panel and "Send all" (full report); announcements can go to the
  group; a Laws menu fed by the new "Laws" tab of the check-in spreadsheet; a guide in Karakalpak; a settings page with a button
  that deletes the bot's last group post.
- **Under the hood:** taps that arrive while the bot is busy are queued, not lost; a check-in is recorded at the time Telegram
  received it; the 15-minute checks pause at night.
- **How to check:** 1) write `/group` to the bot: it shows whether the group is set, the times, and what was sent today.
  2) `/grouptest on`, then `/grouptest morning`, `midday`, `evening`, `week`, `month`, `pattern`: each sample comes only to you.
  3) `/guide` for the admin guide. 4) In the teachers' group an admin writes `/setgroup` once; without it nothing is posted there.
- **Limits to know:** none of this had run in real use when it was written down; the two texts in the Laws tab (Labour Code
  articles 200 and 22, my own Karakalpak translation) wait for the director's approval and a language check; the bot's code has
  no copy outside Google and no test copy.

## 2026-12-10 (11): Chess, phase 2: daily puzzle, tournaments, game review, lessons, Telegram notice
Five new parts on kegeyliqm.uz/games/chess/, and a tidier page (a coloured strip at the top, five tabs, four board colours).
- **Daily puzzle** (tab "Másele / Puzzle"): one checkmate puzzle a day (Mon–Wed mate in 1, Thu–Sat mate in 2, Sun mate in 3),
  213 puzzles made by our own chess computer, each with exactly one right move at every step. Everyone can solve; members get
  points (3 / 2 / 1) and a streak (days in a row) and a "Puzzles" leaderboard. Older days can be replayed for practice. The
  answers stay in the database: the page sends one move at a time, so the solution cannot be read from the page.
- **Tournaments** (Online tab, "arena"): admins and teachers create one (name, start, length, time per game). Students join,
  press Play and are paired automatically with somebody who is waiting. Win 1, draw ½. Standings, class table (a class's three
  best scores), live games to watch, and a public "Tournament" tab in the leaderboard. Not making the first move in 45 seconds,
  or leaving at once, loses that game.
- **Game review**: after any finished game press "Game review": accuracy for both sides, a chart of who was winning, and every
  mistake with the better move as a green arrow. It runs on the device; it is never offered during an online game.
- **Lessons** (tab "Sabaqlar / Learn"): 12 lessons for beginners with 31 tasks on the board (pieces, values, check, checkmate,
  castling, en passant, stalemate), in 4 languages. Progress is kept on the device.
- **Telegram notice**: a personal challenge makes a portal notification; members who connected Telegram get it at once. It can be
  muted on the profile page (Notifications → "Chess").
- **Set up (10 Dec 2026):** `portal/sql/73-chess-plus.sql` was run through the Supabase connector (213 puzzles loaded and
  compared with the list by checksum); nothing more to do in Supabase. The `notify` function was not redeployed and does not
  need it: the notice text is in the notice itself. When you next deploy `notify` for another reason, chess notices also get
  their own heading (already in `portal/functions/notify/index.ts`).
- **How to check:** 1) kegeyliqm.uz/games/chess/?puzzle → solve today's puzzle; try a wrong move first. 2) Tab "Learn" → lesson 1.
  3) Play a short game against level 1 to the end → "Game review". 4) Signed in as admin or teacher: Online → "Create a
  tournament" starting now; two students join and press Play. 5) Challenge a schoolmate by name; they get a bell notice and,
  with Telegram connected, a message.
- **Please read** the new Karakalpak words: "Másele" (puzzle), "Sabaqlar", "Turnir", "Oyındı tallaw", "anıqlıq", "Jolda urıp alıw"
  (en passant), "Pat", and the 12 lesson texts in `_src/chess_lessons.py`.
- Tests: `node portal/tests/unit/chess_test.js` (also proves every puzzle and lesson task), `sh portal/tests/run.sh` (36 checks
  in `tests/rls/73-chess-plus.sql`), `python3 portal/tests/ui/check_chess.py` (needs a build).
- Limits to know: puzzle answers are also in this public repository (in the SQL file); tournament pairing needs the two players
  to have the page open; lesson progress and a visitor's puzzle streak live on one device only.

## 2026-12-10 (10): New menu "AI for students" with the first lesson: how AI learns from its mistakes
- New section **AI for students** (kegeyliqm.uz/ai/) in the Students menu, next to STEM lab, in 4 languages. It is a hub of
  lessons; three more are shown as "Coming soon" (`LESSONS` in `_src/aihub.py`).
- First lesson **How AI learns from its mistakes** (ai/backpropagation/): explains the YouTube short by @insightforge_9.
  A real small neural network learns in the browser: Train / One step, slowly / Start again / New network, learning-rate
  slider, loss chart, tap any line to see its weight, slope and new weight. Then: the idea in 4 steps (the card lights up
  while that step plays), "one weight on a hill" with the video's numbers (0.40 → 0.58), the video (YouTube loads only
  after pressing play; credit and link shown), 5 words to know, 3 check questions.
- The contrast guard skips the lesson's dark panels (`\.bpn` in `_src/contrast.py`).
- Test: `node portal/tests/unit/backprop_test.js` (15 checks of the maths).
- **How to check:** Students menu → AI for students → open the lesson → press Train: the prediction climbs from 0.22 to
  about 0.92 in ~50 epochs and "Converged" appears. In the hill part set η to 0.75 and press "Take a step": the ball
  jumps away from the valley.
## 2026-12-10 (9): Chess (games/chess/), phase 1
A chess page in Games, in 4 languages, for phones and computers.
- **Against the computer**: 6 levels (1–2 make beginner mistakes on purpose, 5–6 are strong), choose your colour,
  take back, hint, the game is kept on the device. Works for every visitor, also offline after the first visit.
- **Two players on one phone**: the board turns round after each move.
- **Online between portal members**: lobby, open challenges, challenge a schoolmate by name, invite link, clocks
  (3+2, 5+0, 10+0, 15+10), resign, draw offer, four ready-made phrases (no free chat), rematch, watching other games,
  my finished games with move-by-move replay.
- **Rating and leaderboards** (public, at the bottom of the page): rating (everyone starts at 1200), this week, this
  month, class against class. Only the first 3 rated games a day between the same two players change the rating.
- **Fair play**: the page cannot write results; the database keeps turns and clocks; the Edge Function
  `chess-referee` replays every finished game with the same rules file (`portal/chess-core.js`) and an impossible move
  loses. Admins (Chess → Online → Admin) can cancel a game (points go back) and block a player.
- A member's chess rating shows on their portal profile (other people's view) after the first rated game.
- **How to switch on online play** (computer and two-player modes work at once, without any of this):
  1) Supabase → SQL Editor → run `portal/sql/72-chess.sql`.
  2) Supabase → Edge Functions → Deploy a new function named `chess-referee`, paste
     `portal/functions/chess-referee/index.ts`, keep **"Verify JWT" ON**, deploy. (Until this is done games still
     finish: both players' browsers must report the same ending.)
- **How to check:** kegeyliqm.uz/games/chess/ → play a few moves against level 1 → "Take back", "Hint". Then sign in
  to the portal in two browsers as two different members → Online → one creates a game, the other presses Play →
  finish the game → both see the rating change and the leaderboard below updates.
- The Karakalpak chess words (Ferz, Ladya, Pil, At, shax, mat, "Teń oyın") are in `T` in `_src/chess.py`: please read
  them once and tell me what to change.
- Tests: `node portal/tests/unit/chess_test.js` (rules, computer), `sh portal/tests/run.sh` (42 database checks in
  `tests/rls/72-chess.sql`), `node --experimental-strip-types portal/tests/functions/chess_referee_test.mjs`,
  `python3 portal/tests/ui/check_chess.py` (needs a build; two browser windows play an online game).
- Not yet (phase 2): daily puzzle, tournaments, game review that shows mistakes, lessons for beginners, Telegram
  notice when somebody challenges you.

## 2026-12-10 (8): Embassy logo in dark mode and bigger; meeting photo
- Embassy of Hungary logo redrawn more compact (emblem + 3 lines of text) so it fills the logo box like the other
  partners. Dark mode shows a copy with light text (`logo_dark` in partners.py, classes `pl-l`/`pl-d` in style.css),
  keeping the emblem's colours. Any partner can get a `logo_dark` the same way.
- The 10 Dec news post now uses the real meeting photo (photos/news/2026-12-10-vengriya/hero.jpg).
- **How to check:** bottom of the home page in light and dark mode; kegeyliqm.uz/news/ shows the new photo.

## 2026-12-10 (7): Hungary guide after the meeting
- `MEET_DONE = True` in `_src/hungary.py`: the guide no longer asks students to sign up. Removed the "Register / send
  questions" buttons, the meeting countdown card, the sign-up section and the question-voting box. The top now reads as
  a guide ("Study in Hungary for free: a Stipendium Hungaricum guide"); the meeting section shows the Ambassador card and
  a link to the news post. The question builder stays (for universities / the counsellor).
- 4 Dec announcement post: its "Sign up" button now leads to the 10 Dec news post.
- **How to check:** open kegeyliqm.uz/abroad/hungary/ — no sign-up buttons; the deadline countdown still works.

## 2026-12-10 (6): Meeting with the Ambassador of Hungary: news post, guide link, partner logo
- New News post (4 languages) with everything from the 10 December meeting notes with Ambassador József Rózsa:
  what Stipendium Hungaricum covers, housing (not guaranteed), ~300 programmes incl. sports, the 3 application steps,
  the 200 quota (= nominees, not places; 170 before), 91 countries, ~80,000 applicants, 60–100 accepted a year, 400+
  Uzbek students, no GPA rule, ~2,000 applicants, April–May withdrawals, language, visa (VIP fast track), self-funded
  option, advice and regions outside Tashkent, logo permission. Photo: the 4 Dec announcement photo for now.
- Hungary guide (abroad/hungary/): white box under the top text linking to the news post (`RECAP` in hungary.py, style
  `.hu-recap` in style.css). Fixed the "200 scholarship places" figure: 200 is the most nominees Uzbekistan can send;
  added "60–100 accepted each year".
- Partners: "Embassy of Hungary in Tashkent" added (photos/partners/hungary-embassy.png, emblem + name), so it shows on
  partners/ and in the moving logo strip above the footer.
- **How to check:** kegeyliqm.uz/news/ (post at the top), kegeyliqm.uz/abroad/hungary/ (white box → opens the post),
  bottom of the home page (embassy logo moves with the others), kegeyliqm.uz/partners/.

## 2026-12-10 (5): Birthday wishes ("Qutlıqlaw tilekleri")
- Under every birthday card (home page, Teachers page, Classes page, class pages, teacher and student profiles) there is
  now a wishes box: visitors write their name and a wish, and it appears at once for everyone (owner's choice: no login,
  no approval). Each card shows how many wishes there are; sending a wish sets off a short burst of fireworks.
- Safety: the forum's text check (rude words, phone numbers, more than 2 links are refused), at most 5 wishes per
  device per hour and 300 per hour for the whole site; students can get wishes only on the birthday and up to 3 days after.
  The admin, when logged in to the portal in the same browser, sees "✕" next to each wish to hide it.
- Database: `portal/sql/71-birthday-wishes.sql` (table `bday_wishes`, functions `bday_wishes_list`, `bday_wish_add`,
  `bday_wish_hide`, `bday_wish_can_hide`). Wishes belong to one year; next year's birthday starts with an empty box.
- **How to check:** on a birthday, open the home page, write a wish under the card and press "Jiberiw"; it appears in
  the list at once. Logged in to the portal as admin, a ✕ hides it.

## 2026-12-10 (4): Birthday on each student's profile page (parents agreed)
- **Student pages** (classes/<class>/<name>/): a birthday chip under the name ("10-dekabr · 14 kúnnen keyin") and a
  "Tuwılǵan kúni" row in the Profile card, like the teachers' profiles. On the birthday itself: the greeting strip
  "Búgin … tuwılǵan kúni! Qutlıqlaymız!" with a "Salyut" button and fireworks + sound.
- **Privacy**: day and month only (no year, no age). The page asks the database function
  `student_birthday_public(class, name)` (portal/sql/70; current students only); nothing is stored in the website code.
- **How to check:** open any student's page, e.g. from kegeyliqm.uz/classes/: the chip with the cake shows the date.

## 2026-12-10 (3): Students' birthdays (parents agreed)
- **Classes page** (classes/): a new "Oqıwshılardıń jaqın tuwılǵan kúnleri" list shows every student whose birthday is
  in the next 30 days (photo, name, class, day + month, "búgin / erteń / N kúnnen keyin"); each card opens the student's page.
- **Each class page** (classes/7-a/ etc.): the same list for that class only, above the student list (hidden if none).
- **Today's birthdays**: a greeting card ("Búgin oqıwshılarımızdıń tuwılǵan kúni") with fireworks + sound on the home page
  (all students), classes/ (all) and the class page (that class). Hidden on days without a birthday.
- **Privacy**: only name, class, day and month are shown, never the year of birth or age. The dates are NOT in the
  website code: the pages ask the new database function `student_birthdays_public()` (portal/sql/69, next 30 days,
  studying students only, data from the portal's student records). Student pages and photos are matched with
  /bd-students.json, built from the public class lists (`_src/studentbday.py`, prefix `sbd-`).
- **Needs once**: run `portal/sql/69-student-birthdays.sql` in the Supabase SQL Editor (done by Claude on 10 Dec 2026).
- **How to check:** open kegeyliqm.uz/classes/: the list of the next 30 days is under the title. On a day when a student
  has a birthday, the home page shows the students' card and fireworks.

## 2026-12-10 (2): Birthday card and fireworks also on the Teachers page and the teacher's profile
- The birthday card from the home page now also appears at the top of the **Teachers page** (teachers/), with the same
  buttons; it opens the teacher's profile and, if there is one, the birthday news post. Hidden on other days.
- The **fireworks with sound** now also start on the Teachers page and on the birthday teacher's own profile (once per
  visit on each page). The profile's birthday strip got a "Salyut" button.
- The home card got a button to the birthday news post: it appears by itself when a News post dated on the birthday
  links to the teacher's profile (`link="teachers/<slug>/"`), only in the same year.
- Code: the fireworks + sound engine is now shared (`birthdays.FX`, `window.KQFX`), used by `homebday.py` and `birthdays.JS`.
- **How to check:** on 10 December open kegeyliqm.uz/teachers/ and kegeyliqm.uz/teachers/aynazarov-ajiniyaz/: card
  and fireworks; press "Salyut". On 11 December neither page shows them.

## 2026-12-10: Teachers' birthdays on the home page, with fireworks and sound
- **Home page** (all 4 languages): on a teacher's birthday a colourful greeting card appears at the very top, with the
  teacher's photo, subject, age ("Búgin 31 jasqa toldı!"), a link to the profile and a wish from the school. If two teachers
  share the day, both are shown. On every other day nothing is shown. Dates come from `_src/birthdays.py` (`BDAY`), the
  day is decided in the visitor's browser by Tashkent time, so it changes at midnight without a rebuild (`_src/homebday.py`,
  styles `hbd-` in style.css).
- **Fireworks with sound**: when someone opens the home page that day, fireworks fly over the page for about 9 seconds
  (once per visit; clicks pass through). The bangs and whistles are made by the browser itself (no sound file).
  Browsers do not let a website play sound before the visitor touches the page, so the sound starts with the first
  tap/click. Buttons: "Salyut" plays the fireworks again (with sound), "Dawıs" turns the sound off/on (remembered).
  People who chose "reduce motion" on their device get the card without automatic fireworks.
- **How to check:** after the build (2–3 min), on 10 December open kegeyliqm.uz: the card for Aynazarov Ajiniyaz is at
  the top and the fireworks start; tap anywhere and press "Salyut" to hear the sound. On 11 December the card is gone.

## 2026-12-09: Weekly site check: 4 broken links/pictures fixed, 2 titles fixed
- **Contact page** (all 4 languages): the "Privacy policy →" link under the message form led to a missing page
  (`contact/policies/`). It now opens the School policies page at "Website privacy" (`_src/build.py`, `contact_core`).
- **What's new page** (all 4 languages): 4 news cards with photos from the Telegram channel showed a broken picture
  (the photo address was glued to `photos/`). Full web addresses are now kept as they are (`_src/whatsnew.py`).
- **What's new page** (English, Uzbek, Russian): the "New: Issue certificates" item led to a missing page (`en/cert-desk/`
  exists only in Karakalpak). It now opens the portal page `/portal/cert-desk.html` directly in every language.
  Links starting with "/" in `UPDATES` now mean "from the site root" (also in the feed and the weekly digest).
- **Seminar of 24 April 2027** ("Zamanagóy muǵallimniń 7 sırı"): the topic was only in Karakalpak, so English, Uzbek and
  Russian pages (15 pages: seminar list, the seminar page, the teacher's profile) showed it untranslated. Now in 4 languages
  (`_src/seminars.py`).
- **Russian title**: "Международные программы" was the title of two different pages (curricula/ and achievements/programmes/),
  which confuses Google. The curricula guide is now "Международные учебные программы" (`_src/curricula.py`).
- **How to check:** after the build (2–3 min): kegeyliqm.uz/contact/ → under the form press "Qupıyalıq qaǵıydası →": the
  School policies page opens. kegeyliqm.uz/en/whatsnew/ → the news cards from 2, 8 Dec show their photos; "New: Issue
  certificates" opens the portal. kegeyliqm.uz/en/teachers/seminars/2027-04-24/ → title "7 secrets of a modern teacher".
  kegeyliqm.uz/ru/curricula/ → browser tab says "Международные учебные программы".

## 2026-12-09: Support page: 385 students
- Support page ("Oqıwshılarımızǵa qollaw") now says 385 students instead of "about 380", in all 4 languages (`_src/support.py`).
- **How to check:** open kegeyliqm.uz support page after the build finishes (2–3 min); the first paragraph says 385.

## 2026-12-09: AI assistant on the website (chat bubble, 4 languages)
- **New chat bubble "Mektep járdemshisi / School assistant"** in the bottom-right corner of every website page (Karakalpak,
  English, Uzbek, Russian). Visitors type a question ("How do I get admitted?", "Bell times?") and get a short answer with
  links to the pages it came from. Three example questions are shown at the start. On phones it opens full screen.
- **How it works:** the Edge Function `portal/functions/assistant` (Google Gemini) is a small agent: it searches the site's own
  search index and reads public pages of kegeyliqm.uz, then answers. It cannot see the portal, the database or anything private.
  It is told never to invent dates, numbers or names and to send people to the school's contacts when the site has no answer.
  The conversation stays in the visitor's browser tab; no question text is stored anywhere.
- **Limits (stay in the free Gemini plan):** `portal/sql/68-assistant.sql`: 20 questions per visitor per day, 400 for the
  whole site per day, an on/off switch. Visitors are counted by a hash of their internet address (the address is not kept).
- **Set up and switched on (9 Dec 2026):** sql/68 run, function `assistant` deployed (Verify JWT off), `GEMINI_API_KEY` added,
  `ON = True` in `_src/assistant.py`. When Google's main model is overloaded the function tries again, then uses the lighter
  model (`GEMINI_MODEL_FALLBACK`, default `gemini-flash-lite-latest`); if both are busy the visitor sees "Busy, try in a minute".
- **How to switch on:** 1) Get a free key: aistudio.google.com → "Get API key" → "Create API key". 2) Supabase → Edge Functions →
  Secrets: add `GEMINI_API_KEY` = the key (optional `ASSISTANT_SALT` = any long random text). 3) Supabase → SQL Editor → run
  `portal/sql/68-assistant.sql`. 4) Edge Functions → Deploy a new function named `assistant`, paste
  `portal/functions/assistant/index.ts`, turn **"Verify JWT" OFF**, deploy. 5) Open kegeyliqm.uz/?ai=1 and ask a question.
  6) When happy, set `ON = True` in `_src/assistant.py` (or ask Claude) so everyone sees it.
- **Switch off quickly:** SQL Editor → `update public.assistant_settings set enabled = false where id = 1;`
- **Tests:** `node --experimental-strip-types portal/tests/functions/assistant_test.mjs` (needs a build; fake Gemini, 17 checks),
  `portal/tests/rls/68-assistant.sql` (14 checks, in `run.sh`).
- **How to check:** after step 5, ask "Qońıraw kestesi qanday?" on kegeyliqm.uz/?ai=1: the answer gives the bell times and a
  link to the timetable page. Ask 21 questions in a day: the 21st says the daily limit is reached.
## 2026-12-09: Director's profile: Educational Intensive 2026 + news post in 4 languages
- **Director's profile** (leadership/feruza-nizamatdinova/): new "Qualifications & certificates" block (chips also show on the
  Leadership page card) with her two documents: the Russian Federation certificate of professional development (32 academic hours,
  "School of Leadership") and the certificate of participation. Both photos were straightened, cropped and sharpened.
- New section **"Educational Intensive for school leaders of Uzbekistan"** (`DIR.intensive`, styles `lpin-`): short story, 4 figures,
  timeline (16–29 Nov online, 2–4 Dec Tashkent, 4 Dec certificates), document cards and a photo mosaic; all pictures open larger.
  New menu chip "Development". Content in `_src/director.py` (`INT`), credentials in `_src/lfeat.py` (`CREDS`, new options
  `agent=False` and `priv`).
- **News post** (news/2026-12-09-our-director-completes-the-educational-intensive/) in all 4 languages, 7 photos + both documents.
- Photos: photos/news/2026-12-09-intensiv/, photos/certs/nizamatdinova-intensiv-*.jpg (about 2 MB in total).
- How to check: open the director's profile, click "Development" and tap a certificate; open the News page — the post is on top.

## 2026-12-09: Counsellor course in course style (lesson checks, progress, Module 1 test, results for the certificate)
- **Each lesson ends with a 5-question check** (1.1 on curricula/, 1.2 on course/admissions/): pick an answer, see at once if it is
  right, with an explanation; then "Next lesson". 4 of 5 correct = lesson done.
- **Course page course/**: progress bar and a status under each lesson ("✓ Check: 5/5", "Best: 2/5 — try again"), plus a
  "Module 1 test" card. Progress is kept in the reader's browser only (no sign-in).
- **New page course/test/**: Module 1 test, 15 questions (order shuffled every time), 12 correct (80%) passes, unlimited retries,
  explanations after checking. After passing, the reader **saves the result** (name, school, role, city, contact, certificate
  language).
- **Certificate only after the whole course** (owner's decision): module results are only recorded. When the last module is added,
  the admin runs `select public.course_set(array['m1', …], true);` — then the page shows "Request the course certificate", which
  works only if the person saved a pass for every module. The request reaches the admins (bell + Telegram, no name in the notice)
  and the **certificate desk** shows a box "Course certificate requests" with each person's module scores: "Make certificate"
  fills the form with the "Course" template; saving marks the request issued. The box also lists all saved module results.
- **Database:** new file `portal/sql/67-course-certs.sql` (tables `course_settings`, `course_results`; functions `course_status`,
  `course_result_save`, `course_cert_request`, `course_cert_requests_list`, `course_cert_request_set`, `course_set`).
  Test: `portal/tests/rls/67-course-certs.sql` (24 checks), stand-ins in `portal/tests/stubs-29.sql`.
- **How to check:** run 67 in the Supabase SQL Editor. Open kegeyliqm.uz/en/course/admissions/, answer the 5 questions at the end;
  open kegeyliqm.uz/en/course/: the lesson shows its score. Open course/test/, pass the test, save the result with an invented
  name; then the portal certificate desk shows "Saved module results: 1" in the course box.
## 2026-12-09: Lesson 1.2 page — flags and campus photos
- `course/admissions/`: country flags (flagcdn.com, like the flags game) on the country cards, tabs, comparison table,
  dates and Uzbekistan notes; a photo collage in the top box; one campus photo per country next to each tab
  (Harvard, Oxford, NUS, University of Malaya, Tsinghua). Photos are free-licence files from Wikimedia Commons, loaded
  from there (not stored on our site, so no storage used); author + licence under each photo. If a photo ever
  disappears, its box hides itself. The course page shows the flags on the Lesson 1.2 card.
- **How to check:** open kegeyliqm.uz/course/admissions/, click each country button and see its photo with the credit.

## 2026-12-09: Counsellor course page + Lesson 1.2 (admissions logic & office SOP), 4 languages
- **New course page** `course/` (menu Qabıllaw → "Másláhátshiler ushın kurs"): keeps the course lessons together —
  Lesson 1.1 = the existing `curricula/` page, Lesson 1.2 = the new `course/admissions/` page. Add later lessons in
  `LESSONS` in `_src/course.py`.
- **Lesson 1.2** (`course/admissions/`): how US/Canada, UK, Singapore, Malaysia and China read an application (tabs with
  step diagrams), comparison table, notes for Uzbek students (11-year certificate, Foundation), 2026–27 dates, four tips,
  the office SOP (roles, one page per student, process cards, G9→G12 calendar, quality control, crisis), 90-day plan,
  two case questions with answers, glossary, official links, comments. Based on the Ye Wenbing seminar notes.
- The curricula page now shows a "Lesson 1.1" bar with links to the course and to Lesson 1.2.
- **How to check:** open kegeyliqm.uz/course/ and /en/, /uz/, /ru/ versions; click both lessons; on Lesson 1.2 click the
  five country buttons; open curricula/ and see the "1.1" bar at the top.
## 2026-12-09: Curricula page made honest for Kegeyli students
- **New section "What this means for a student in Kegeyli"** (after the video): three cards. (1) National
  certificate + IELTS/SAT, the realistic route for most students (IELTS registration through our school; the UK
  usually wants a foundation year). (2) Adding A-Level/AP: the British Council does not register private candidates
  in Uzbekistan, and College Board lists no AP test centre here, so a centre has to be found; AP is about $129 per exam
  outside the USA. (3) IB: not available at our school. Data in `ROUTES` (`_src/curricula.py`), checked Dec 2026:
  **recheck centres and fees each year**.
- **Clear about IB everywhere:** note under the system cards, quiz result for IB, counsellor intro, IB rules section.
- **Road map** rewritten for our routes (no IB steps; AP registration moved to "Grade 10, autumn"; UCAS "end of
  January"; foundation year). **Myth 1** no longer claims "A*A*A beats all 6s in IB". **Parents' questions:** two
  IB-only questions replaced with "Does our school offer IB?" and "Can my child apply abroad with only our certificate?".
- **How to check:** open kegeyliqm.uz/en/curricula/ (and /curricula/ in Karakalpak): after the video there are three
  cards (green, blue, teal); the road map has 7 steps and no "IB EE"; the last two parents' questions are the new ones.

## 2026-12-09: Video on the Curricula page
- **curricula/** (Students & parents view): new section "Video: IB vs A-Levels vs AP — which should you choose?"
  (StudyIB, YouTube, privacy-friendly youtube-nocookie player) right after the three system cards, before the
  comparison table. Title and note in all 4 languages; video id `VIDEO_ID` in `_src/curricula.py`.
- **How to check:** open kegeyliqm.uz/en/curricula/, scroll past the IB / A-Level / AP cards: the video plays there.

## 2026-12-09: Photos for 7-C and 9-B students (Cloudflare R2)
- **31 students** (19 of 7-C, 11 of 9-B, and a new photo for Kurbanbaeva Shaxinur, 8-B) get a round face photo on the class
  page and in the portal, and a head-and-shoulders portrait on their profile page (opens larger).
- Each photo is cropped around the face automatically, then compressed to WebP: about 45 KB per student for both sizes
  (1.4 MB for all, down from 3.8 MB of originals). Kept in R2 `kegeyli-public/students/`, not in the repository.
- **New way to add student photos:** put the two WebP files into `_src/photo-inbox/` and push; workflow
  `student-photos.yml` uploads them to R2, writes `_src/student_photos.json`, empties the inbox and rebuilds the site
  (`_src/photo_inbox.py`, rules in `_src/photo-inbox/README.md`). Face-cropped squares are marked `"f": 1` and are
  not zoomed (class `cfx`); the older 8-B photos keep the zoom (`cf`).
- **How to check:** Actions → "Student photos to R2" is green and `_src/photo-inbox/` holds only README.md; then open
  kegeyliqm.uz/classes/7-c/: students have round photos; open one student: a large portrait at the top.

## 2026-12-09: Articles — a professional learning library (website + portal)
- **Website `articles/`** (menu Students → Articles, footer too): a library of guides apart from the informal blog.
  Home: big search, **10 topic tiles** (Study skills, Exam preparation, University admission, Study abroad, Careers,
  Science & technology, Language learning, Wellbeing, Digital skills, For parents) with counts ("Coming soon" when empty),
  editor's pick, newest articles and "Most read". A topic opens its own page in the topic's colour with audience filter
  (grades 5–8, 9–11, parents, teachers) and sort. An article page has a contents list from its headings, reading
  progress bar, author with position, sources, "Was this useful?" (once per browser), Telegram/copy/print and related
  articles. Read live from Supabase, no rebuild needed. Code `_src/articles.py` (styles `ax-`), topics in `portal/articles-core.js`.
- **Portal `articles.html`** (menu "Articles" for everyone; teachers and admin write): editor like the blog's
  (toolbar, preview, cover picture, autosave) plus topic, audience, author's position and sources. A teacher's article
  goes to the admin for review (Telegram notice); the admin publishes, returns with a note, features or hides. Editing a
  published article sends it back for review. Admin tab "Writers" lets chosen students (or graduates) write too.
- **Database:** new file `portal/sql/66-articles.sql` (tables `articles`, `article_writers`, `article_votes`; functions
  `art_review`, `art_public_list`, `art_public_get`, `art_vote`). Notice kinds `blog_art_*` (filed under "community").
  **Run it once in the Supabase SQL Editor** — until then the website shows the topics with "Coming soon" and the portal page
  says it is not set up. Also redeploy the `notify` function for the new Telegram texts (optional).
- Tests: `portal/tests/rls/66-articles.sql` (in run.sh), `check_articles.py`, `check_articles_site.py` (needs a build).
- **How to check:** after running 66 in Supabase, open the portal → Articles → Write an article, fill it in and press
  Publish (admin publishes at once). Open kegeyliqm.uz/articles/: the article is in its topic, the tile shows "1 article".
## 2026-12-09: New "Opportunities" page (opportunities/)
- New `_src/opportunities.py` (prefix `opp-`, styles at the end of style.css): a feed of scholarships, summer programmes,
  competitions, exams and free online courses for our students, in 4 languages. Menu: Students → Opportunities; also in the footer.
- Filters: category, grade (8–11, remembered on the phone), "Free only", "Show closed". Each card shows status (open / opens soon /
  closing soon / closed — worked out in the browser from the dates, so items close by themselves), cost, grades, who can apply,
  days left, official link, "Add to calendar" (.ics with reminders 7 days and 1 day before) and Share (link opportunities/#<id>).
  "Closing next" strip at the top; "New" badge for 14 days after `added`.
- First 8: Yale Young Global Scholars (6 Jan 2027), Summer Science Program (opens 4 Jan), Stipendium Hungaricum (expected 15 Jan),
  Türkiye Bursları (expected 10 Jan – 20 Feb), Technovation Girls (register by 11 Mar), John Locke essay prize (expected),
  IELTS at our school, Harvard CS50x. Dates checked on official pages on 9 Dec 2026; "expected" = based on last year.
- **To add one:** copy a dict at the top of `ITEMS` in `_src/opportunities.py` (instructions at the top of the file).
- **How to check:** kegeyliqm.uz/opportunities/ — pick "11-klass": only grade-11 items stay; tap "Kalendarǵa" to download a reminder.
## 2026-12-09: Karakalpak spelling: "inglis", "anıq"
- In the Karakalpak (first) text of every 4-language label in `_src/*.py` and in `T["kaa"]` of `_src/texts.py`, the Uzbek
  spellings ingliz/Ingliz/aniq/Aniq became inglis/Inglis/anıq/Anıq (69 places, 26 files). Uzbek texts keep "ingliz"/"aniq".
- Not changed: the Telegram news archive (`_src/data/tg/`, posts stay as written), `certs_data.py` (database subject names
  like 'Ingliz tili' are keys; their Karakalpak label was already "Inglis tili").
- **How to check:** kegeyliqm.uz home → subjects: "Inglis tili"; /uz/ still says "Ingliz tili".

## 2026-12-09: Library covers, blog pictures and certificate photos: working address
- files.kegeyliqm.uz was never created (the domain's DNS is at ahost.uz), so every picture saved with that address
  (library covers, blog pictures, certificate stamp photos) was broken. They now use the R2 bucket's public address
  `https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/`.
- **Run once in Supabase SQL Editor:** `portal/sql/65-files-address.sql` (rewrites saved addresses in library_books,
  blog_posts and issued_certs; published blog posts stay published; safe to run twice; prints how many rows changed).
- **Set once in Supabase → Edge Functions → Secrets:** `R2_PUBLIC_URL` = `https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev`
  (new uploads get the working address). The files function's built-in default is now the same address.
- **Later:** after moving the DNS to Cloudflare and connecting files.kegeyliqm.uz to kegeyli-public, run 65 with the
  addresses swapped and change the secret back.
- **How to check:** kegeyliqm.uz/library/ shows covers; a blog post with a picture shows it.

## 2026-12-09: 5 newest Telegram posts promoted to the News page in 4 languages
- New `_src/tgfeatured.py`: Telegram posts rewritten as full News posts (title, short card title, text in kaa/en/uz/ru),
  added to `news.NEWS`, with the comments, share buttons and gallery of any news post. Photos come from the archive in R2
  (`photo`/`photo_t`/`gallery` with `gext` — news.py now accepts http photo addresses via `_p()`), plus "Original on Telegram".
  First 5: Constitution Day celebration (8 Dec), 5th-grade book event (5 Dec), "Yangi O‘zbekiston" article (2 Dec),
  anti-drug prevention event (1 Dec), Language Day teacher workshop (1 Dec).
- Posts in `tgfeatured.POSTS` or `ALSO_IN_NEWS` (Telegram posts that already have a hand-written news entry: 8878, 8879,
  8880, 8859) are left out of the archive lists so nothing shows twice. Their saved data and photos are unchanged.
- **How to check:** kegeyliqm.uz/news/ starts with the Constitution Day post; switch language to see the translations;
  kegeyliqm.uz/news/archive/ no longer lists those posts.

## 2026-12-09: Meta descriptions end with a whole sentence
- Descriptions longer than 165 signs were cut at 160 with "…". `_src/build.py` now cuts after the last whole sentence that fits
  (if it is at least 70 signs); only otherwise the old "…" cut. Home page: kaa/en/uz end at "…mektep." etc.; the Russian
  home `desc` in `_src/texts.py` was shortened so it fits too. Pages whose first sentence is very long still get "…".
- **How to check:** view-source of kegeyliqm.uz → `<meta name="description">` ends with a full stop, no "…" (also /en/, /uz/, /ru/).
  Google updates its snippet after the next crawl (days to weeks).

## 2026-12-09: Clearer source line under the home-page achievement numbers
- `results_note` in `_src/texts.py` (4 languages) now reads "Maǵlıwmatlar derekleri: mektep esabatları, 2022/2023–2025/2026 oqıw jılları."
  ("Data sources: school records, …") instead of the shorter "Derek: …" line.
- **How to check:** kegeyliqm.uz → achievements numbers → small line under them.

## 2026-12-09: Partner strip: each partner once for screen readers and Tab
- The home-page partner strip repeats the logos so the scroll loops (two tracks; `_rep` copies each). The repeated copies in the
  first track are now `aria-hidden` and `tabindex=-1` too, so screen readers and keyboard users meet each partner once.
  Removed `role="list"` (it had no list items). Looks the same. File: `_src/build.py` (`partners_html`).
- Checked "Ingliz tili Joybar jumısları" from the audit: not garbled — it is the card title "Ingliz tili" followed by its
  text "Joybar jumısları hám IELTS, SAT…" (Project work and IELTS/SAT preparation). No change.
- **How to check:** home page → partners strip still scrolls smoothly; pressing Tab goes through 5 partners, not 10.

## 2026-12-09: Duplicate Telegram posts merged
- 20 posts were the same caption posted again within 3 days (usually with more photos), e.g. "Ashıq esikler kúninen
  fotokórinisler" on 3 May 2026. The archive now shows one post with all photos combined (`_merge_dupes` in
  `_src/tgnews.py`); the extra copy's old address forwards to it (`REDIRECTS`, noindex + canonical). Display only:
  the saved posts in `_src/data/tg/` are unchanged. Posts with under 30 letters of real text are never merged.
- **How to check:** kegeyliqm.uz/news/archive/8171/ shows 10 photos; kegeyliqm.uz/news/archive/8176/ opens 8171.

## 2026-12-09: View counter never shows an empty "…"
- Footer counter (GoatCounter): if "Bul bet" or "Sayt boyınsha jámi" can't be loaded, that part is now hidden
  (`gcpw`/`gctw` in `_src/build.py`) instead of staying "…" / "—". The whole counter stays hidden if both fail.
- Checked "Qabıllaw 20275-klass" from the audit: not a typo. It is the badge "Qabıllaw 2027" next to "5-klass — …";
  only a text-only reader glues them together. No change.
- **How to check:** bottom of kegeyliqm.uz shows real numbers, or no counter line, never "…".

## 2026-12-09: News archive extras: topics, teacher news, home strip, numbers, feeds
- **Topic pages** `news/archive/topic/<slug>/` (Olimpiadalar, Sertifikatlar, Sport, Qabıllaw, Muǵallimler, Bayramlar,
  Ata-analar, Biziń maqtanıshımız, Ádebiyat hám mádeniyat, Ekologiya), found from the posts' own hashtags, AI tags, title
  and first lines (`TOPICS` in `_src/tgnews.py`: add words there to improve a topic). Topic buttons on the archive page.
- **Teacher pages** show "Jańalıqlarda": up to 6 posts that mention the teacher ("Surname Name", "Name Surname" or
  "N.Surname"), with a search link for the rest; 32 of 44 teachers have posts. `teacher_section()` ← `_src/tprofile.py`.
- **Home page**: "Telegram kanalımızdan sońǵı jańalıqlar" (3 newest school posts) and "Usı kúni bıltır hám aldın"
  (posts from the same day in earlier years, ±3 days if none; Tashkent date at build time, the site rebuilds nightly).
- **Jańalıqlar sanlarda** `news/archive/stats/`: totals, busiest month, a year × month table (click a number to open the
  month) and posts per topic. Handy for yearly reports.
- **Feeds for Google and readers:** Atom feed `news/archive/feed.xml` (newest 50) linked from archive pages, and
  `news-sitemap.xml` (posts of the last 2 days, Google News format), listed in robots.txt.
- Titles skip lines that only name the school.
- **How to check:** home page shows the two new blocks; kegeyliqm.uz/news/archive/stats/; kegeyliqm.uz/news/archive/topic/olimpiada/;
  a teacher page such as Joldasbaev Bazarbay has "Jańalıqlarda".

## 2026-12-09: Lessons vs office hours shown separately
- Visitors could read "Monday–Saturday, 08:30–17:00" as lesson days. Now the home-page contact block, the footer and
  the contact page say "Administraciya: dúyshembi–shembi, 08:30–17:00 · Sabaqlar: dúyshembi–juma" (all 4 languages);
  the home facts label is "Administraciya jumıs waqtı"; the FAQ answer names both. Files: `_src/texts.py`, `_src/whatsnew.py`.
- **How to check:** kegeyliqm.uz → contact block at the bottom of the home page, and kegeyliqm.uz/whatsnew/.

## 2026-12-09: Tidier news archive + dark-mode colours
- **Cards in lists:** month pages and the archive home show each post as a short card: first photo with "+N", a title,
  3 lines of text, tags and "Tolıq oqıw →" to the post's own page (which still shows the whole text and all photos).
- **Display clean-up** (`tidy()` in `_src/tgnews.py`, the saved posts are never changed): hashtag-only lines become small
  tags, "Telegram · Instagram · Facebook · You Tube" rows, "follow us" lines, bare channel links and ____ lines are hidden,
  ALL-CAPS titles are shown in sentence case (`_soft_caps`, Í→ı, a few proper names kept). The archive search uses the
  cleaned text too.
- **Dark mode:** the "Telegram kanalımızdıń barlıq jańalıqları" box on the News page and grey texts in the archive were
  almost invisible (styles used a colour variable the site doesn't have); they now use the site's `--card`/`--line`/`--soft`.
- **How to check:** kegeyliqm.uz/news/archive/2025-11/ shows cards; switch the site to dark mode: the box on /news/ is readable.

## 2026-12-09: Archive search always loads the newest post list
- Phones kept an older copy of `news/archive/posts.json` for a few minutes, so the "Improved only" filter found nothing.
  The search page now asks for the file with a version code (`?v=` + its hash), so a new list is fetched at once.
- **How to check:** kegeyliqm.uz/news/archive/search/?ai=1 lists 20 posts.

## 2026-12-09: Archive search: "Improved only" filter
- Tick "✨ Tek jaqsılanǵanlar" on news/archive/search/ to list only posts with an AI-improved version (link: `?ai=1`).
  Meant for checking the AI work; can be removed later (`s_ai` in `_src/tgnews.py`).
- **How to check:** kegeyliqm.uz/news/archive/search/?ai=1 lists 20 posts.

## 2026-12-09: AI-improved news posts (first 20)
- Archive posts can now have an improved version in `_src/data/tg/ai.json`: title, short summary (for Google), clean
  text (same facts, no hashtag/link rows), tags and a kind (school | greeting | agency | general | unclear). The page shows
  the improved version first and the Telegram original folded under "Telegramdaǵı originalı"; agency reposts get the label
  "Agentlik xabarı", general posts "Qızıqlı", greetings "Qutlıqlaw". The archive search also finds the improved words.
- Only entries with `"checked": true` are shown. The first 20 (the sample the owner reviewed) are on.
- Files: `_src/tgnews.py` (`AI`, `KINDS`, `post`, `title`, `desc`, `index_json`), `_src/data/tg/ai.json`, `_src/style.css`.
- **How to check:** kegeyliqm.uz/news/archive/7999/ shows "Futbol: mektebimiz komandası rayon jarısında 2-orındı iyeledi";
  kegeyliqm.uz/news/archive/6582/ has the "Agentlik xabarı" label.

## 2026-12-09: Search the whole news archive
- **New page** `news/archive/search/` (button "🔍 Arxivten izlew" on the archive page): type a word, a name or a hashtag
  and see every matching Telegram post with date, photo and the matching words highlighted; filter by year; "Show more"
  after 30. Special letters are optional ("ashiq" finds "Ashıq"). The link keeps the search (`?q=IELTS&y=2024`), so it can be shared.
  Works from a file of all posts the build writes, `news/archive/posts.json` (about 400 KB on the phone).
- **Fixes:** post titles now skip hashtag/emoji lines (e.g. "MEKTEP OQÍWSHÍLARÍ AZANǴÍ SAPLANÍWǴA TOPLANDÍ" instead of
  "#Azanǵı_saplanıw"); links to single posts from the en/uz/ru archive pages went to pages that do not exist.
- Files: `_src/tgnews.py` (`search_page`, `index_json`, `title`), `_src/build.py`, `_src/style.css`.
- **How to check:** kegeyliqm.uz/news/archive/search/?q=olimpiada shows about 120 posts; tap one: its own page opens.

## 2026-12-09: News archive photos: use the bucket's r2.dev address
- Photos showed as broken: files.kegeyliqm.uz was never created (the domain's DNS is at ahost.uz; R2 custom domains need
  the domain on Cloudflare). Archive photos now load from the bucket's public address
  `https://pub-9aa19e01d0fe440eb38a5a0065748028.r2.dev/` (`FILES` in `_src/tgnews.py`; Cloudflare rate-limits it).
  Later: move the domain's DNS to Cloudflare and switch back to files.kegeyliqm.uz.
- **How to check:** open kegeyliqm.uz/news/archive/ (refresh): post photos show.

## 2026-12-09: News archive import in batches of 500
- The import now works in batches: copy 500 posts → upload their photos → save → rebuild the website, then the next
  500. During the long first import the archive grows on the site step by step, and a problem loses at most one batch.
  Files: `_src/tgimport.py` (`--max-new`), `.github/workflows/tg-news.yml` (one loop step).
- **How to check:** Actions → "Telegram news archive" → the running job shows "Batch 1, Batch 2…"; after each batch a
  "Build site" run starts and kegeyliqm.uz/news/archive/ shows more months.

## 2026-12-09: News archive import: skip broken pictures, never lose a night's work
- The first import copied 578 posts, then stopped on one picture Telegram could not send (HTTP 500), and nothing was
  saved. Now such a picture is skipped (the post is kept without it) and any other stop still saves, uploads and
  commits what was copied; the next run continues from there. File: `_src/tgimport.py`.
- **How to check:** Actions → "Telegram news archive": the run is green; kegeyliqm.uz/news/archive/ shows posts.

## 2026-12-09: Telegram news archive (every post of the school channel on the website)
- **New pages:** `news/archive/` (years and months, newest posts), `news/archive/YYYY-MM/` (all posts of a month, with
  search) and one small page per post `news/archive/<post number>/` (Karakalpak only, title from the first line,
  exact date and time in Tashkent time, photos, link to the original on Telegram). The News page shows a box linking to it.
- **Copied every night** at 23:20 by `.github/workflows/tg-news.yml` running `_src/tgimport.py`: new posts, edits of
  the newest ~60, and older posts back to the first one ("backfill", continues where it stopped). Forwarded posts and
  service lines are skipped. Texts in `_src/data/tg/<year>.json`.
- **Photos** shrunk to 1080 px WebP + 320 px thumbnail (about 100 KB per photo) in R2 `kegeyli-public/tg/`
  (`https://files.kegeyliqm.uz/tg/...`). Videos are not stored: the page links to them on Telegram.
- **Removing a post:** add its number to `_src/data/tg/hidden.txt`; at the next night it leaves the site and its photos are deleted from R2.
- **Search engines:** only the Karakalpak copy of archive pages is indexed (en/uz/ru copies are `noindex`, not in the
  sitemap); post pages are in the sitemap with their dates and carry NewsArticle data. Archive pages are kept out of the site search.
- **Keys:** uses the existing R2 secrets (`R2_ACCESS_KEY_ID`/`R2_SECRET_ACCESS_KEY`, token already allowed on
  `kegeyli-public`); optional own token `R2_NEWS_ACCESS_KEY_ID`/`R2_NEWS_SECRET_ACCESS_KEY` is used first if set.
- Files: new `_src/tgnews.py`, `_src/tgimport.py`, `.github/workflows/tg-news.yml`, `_src/data/tg/hidden.txt`;
  `_src/build.py`, `_src/search.py`, `_src/slim.py`, `_src/style.css` (prefix `tga-`).
- **How to check:** Actions → "Telegram news archive" → Run workflow (backfill ticked). When it is green, wait for
  "Build site" to finish, then open kegeyliqm.uz/news/archive/ and a month: dates must match the posts on Telegram.

## 2026-12-09: Portal from the teacher's side: own menu, "My class" card, Telegram reminder
- **Menu for teachers:** dashboard, Tasks, Students and Reports come first (they stay in the bar), the rest goes
  under "More". The **Admin panel is gone from teachers' menu** and from their search (it was read-only for them).
  On phones the bottom bar no longer pins the students' chat for teachers, so Reports gets that place. Admins keep their menu.
- **"My class" card** on the dashboard for class heads: class size (girls/boys), how many records are complete
  (phone, parent's phone, birthday, gender), with certificates, with a portal account, and birthdays this week.
  Each number opens the class list already filtered (`students.html?class=<id>&miss=any`).
- **Telegram:** the welcome step "Connect Telegram" now opens My profile → Notifications (`profile.html#notify`),
  where the connect button lives since the profile update (it used to open Tasks). Staff who have not connected see
  a reminder on the dashboard that opens the same place ("Later" hides it for 7 days).
- **Dashboard clean-up:** the study timer card is shown to students only; the "portal accounts" meter and the
  "Open events" link to the Admin panel are admin-only now.
- **Fix:** the welcome card for new accounts was covered by the number tiles; it now sits above them.
- **Tasks:** an empty "To do" tab no longer says "You have no tasks yet" when you do have tasks in other tabs.
- No database changes. Files: `config.js` (`teacherNav`, `navLinks`, tab bar), `dashboard.html/js`, new
  `dash-class.js` (labels `dc_`/styles `dc-`), `dash-study.js`, `students.js` (`urlFilters`),
  `tasks.js`, `tasks-i18n.js` (`tk_empty_mine_tab`), `style.css`; test `check_pages.py`
  (teacher dashboard, profile Notifications tab, link filters).
- **How to check:** sign in as a teacher (or ask one): the menu has no Admin panel; a class head sees "My class"
  with their class; the dashboard's Telegram reminder → Connect opens My profile → Notifications; on a phone the bottom bar shows
  Dashboard · Tasks · Students · Reports · Menu.

## 2026-12-09: For students — today's lessons, "My DTM points", meetings with the counselor
- **Today's lessons** (dashboard card): a student sees their class's lessons for today with times, teachers (links to
  their pages), the lesson happening now with the minutes left, and the next one. Substitutes, cancelled, extra and
  moved lessons from `_src/changes.py` show up on their day. After the last lesson, at weekends, on days off and in
  holidays it shows the next school day (holiday name included). Teachers and admins joined to a teacher page see
  their own lessons. Data: `portal/data/timetable.json`, written by the site build (`_src/portal_data.py`
  `build_timetable`) from the same timetable and school calendar as the website.
- **My DTM points** (student page, new tab "DTM points", grades 9–11): how many of the 189 points the student's
  certificates already guarantee on admission day, place by place (1st/2nd subject, compulsory), certificates that
  expire before admission, the steps that add the most points, a target score with the fewest correct answers needed,
  a forecast from mock tests, and "What if I get a new certificate?". Same rules as the certificate tracker
  (`dtm-core.js`). If the class teacher has not saved the student's field yet, the student can try one: it stays on
  their phone only, nothing is written. The dashboard "My school" card links to it.
- **Counselor** (new page `counsel.html`, menu item for students and admins): the counselor opens free times (one day
  or every week); students book one with a topic (university, career, certificates/IELTS/SAT, documents, abroad,
  other), at most 2 ahead, and can cancel. The counselor marks meetings done / did not come and writes **next steps**
  that the student reads under "My meetings". Notices (portal bell + Telegram) carry only the time. Admins see every
  meeting; an admin names the counselor (Counselors tab, "I am the counselor"). The student welcome steps now point
  here instead of the (still empty) library.
- Files: `portal/sql/64-counsel.sql` (tables `cns_staff`, `cns_slots` + functions), `counsel.html/js/css`,
  `counsel-i18n.js`, `dash-today.js/css`, `student-dtm.js`, `student.js/html`, `dashboard.js/html`, `records.css`,
  `config.js` (menu, `FEATURES.counsel`), `i18n.js`, `students-i18n.js`, `functions/notify` (headings `cs_*`),
  `_src/portal_data.py`, `_src/build.py`. Tests: `portal/tests/rls/64-counsel.sql` (in run.sh),
  `portal/tests/unit/today_test.js`, `portal/tests/ui/check_student_tools.py`.
- **How to switch on:** 1) SQL Editor → run `portal/sql/64-counsel.sql`. 2) Portal → Counselor → Counselors →
  "I am the counselor", then "Open free times". 3) Optional: redeploy the `notify` function for nicer Telegram headings.
- **How to check:** log in as a student → the dashboard shows today's lessons; "My school record" → "DTM points";
  menu "Counselor" → book a free time → the counselor's bell shows the booking.

## 2026-12-09: Profile page part 2 — more about me, my school record, notifications, sign-in & safety, better public profile
- **My profile:** a "Profile 60 % complete · Add: photo, languages" bar, and "More about me": interests, languages,
  my goal, one link (portfolio, GitHub …). Other members see these; phone and email stay hidden. Phone box tidied to
  `+998 90 123 45 67`. Telegram accounts don't see an empty email box.
- **My record** (students only, read-only): student code, class, year at school, valid official certificates,
  university list with stages and deadlines, recommendation letters ready, and the goals/interests the class
  teacher filled in. Not joined to a school record yet → a message to tell the class teacher.
- **Notifications** (new tab): connect / disconnect Telegram here (not only on the tasks page) and switch off groups
  of notices for Telegram (tasks, university, library, blog/forum/chat, psychologist, observations, certificates,
  admin). Students see only their groups. Switched-off notices still appear under the bell.
- **Sign-in & safety** (was "Password"): how you sign in (email, Google, Apple, Telegram) and last sign-in; accounts
  with no email (Telegram) get a yellow "Backup way in" box to add an email, after which they can set a password;
  password strength meter and weak-password check; "Log out on all devices".
- **Someone else's profile:** about-me facts, link, teachers' subject and class + link to their page on the website,
  blog posts, forum topics and replies.
- `portal/sql/63-profile-plus.sql`: **adds 5 columns to `profiles`** (interests, languages, goal, link_url, tg_muted;
  nothing removed), functions `update_my_about`, `set_my_tg_muted`, `member_profile`, `notify_group` and a trigger on
  `notifications` that marks a switched-off notice as already handled for Telegram. Before it is run the page still
  works: the new boxes just say the part is not switched on yet.
- Files: `profile.html`, `profile.js`, `profile-i18n.js` (new, prefix `pf_`), `community.css` (prefix `pf-`).
  Tests: `portal/tests/rls/63-profile-plus.sql` (in run.sh), `portal/tests/ui/check_profile.py` (new).
- **How to switch on:** Supabase → SQL Editor → run `portal/sql/63-profile-plus.sql`.
- **How to check:** Profile → fill "Interests" and save → the bar goes up; open your profile from another account
  (forum → your name) → the interests show. Notifications → switch off "Library" → library notices stop coming to
  Telegram but stay under the bell. A student: Profile → "My record" shows the code, class and universities.

## 2026-12-09: Weekly database backup to R2 (old backups deleted after a month)
- `.github/workflows/db-backup.yml`: every Sunday 03:17 Tashkent, GitHub copies the portal database (schemas `public`
  and `auth`: all portal data and the accounts) into R2 bucket `kegeyli-private`, folder `db-backups/`, as
  `kegeyli-portal-YYYY-MM-DD_HHMM.dump`. Backups older than 31 days are deleted automatically, but the newest 4 are
  always kept (if backups stop working, the last good ones are not lost). A suspiciously small backup is not uploaded.
  Portal users cannot reach this folder (the files function only serves files registered in the `files` table).
- Needs 4 repository secrets (Settings → Secrets and variables → Actions): `SUPABASE_DB_URL` (Supabase → Connect →
  Session pooler string with the database password), `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`
  (Cloudflare → R2 → Manage API tokens → Object Read & Write, bucket kegeyli-private). Never put them in files.
- If a run fails, GitHub e-mails the repository owner.
- **How to check:** GitHub → Actions → "Database backup" → "Run workflow". After ~2 minutes it is green; Cloudflare →
  R2 → kegeyli-private → db-backups/ shows the new file.
- **Restore** (only if data was lost): download the .dump, then
  `pg_restore --no-owner --no-privileges --data-only -d "<connection string>" file.dump` (ask for help first).

## 2026-12-09: Graduates can register; limit on guessing the join code; join code card in Admin
- **Graduates:** the class list on the registration page (and in "finish registration" after Google) now ends with
  "Graduated in 2026 / 2025 / 2024 / 2023". A graduate picks the year, then their name, and the account is joined to
  their graduate record (so they can download their certificates). Their profile shows class `G2026` etc.
- **Guessing limit:** after 10 wrong join codes from the same internet address in 10 minutes, the page says
  "too many tries" for 10 minutes. Only a hash of the address is kept, for one day.
- **Admin → People:** a new "Registration join code" card shows the current code and lets the admin change it
  (empty = no code asked). No SQL needed any more.
- Leaked-password protection was NOT switched on: Supabase offers it only on the paid Pro plan. Instead the Supabase
  minimum password length was raised from 6 to 8 (Authentication → Sign In / Providers → Email), so the server now
  has the same 8-character rule as the pages. Existing passwords keep working; the rule applies to new and changed ones.
- Files: `portal/sql/61-registration-graduates.sql` (already applied), `auth-tools.js` (`prAddGradYears`, too-many
  message), `register.js`, `dashboard.js`, `admin.html/js` (`loadJoinCode`), `i18n.js` (`pr_grads`, `pr_grad_y`,
  `pr_code_admin_*`), tests `check_auth.py`, `fake-supabase.js`.
- **How to check:** registration page → type the code → Class list → "Graduated in 2025" → the names of 2025
  graduates appear. Admin → People → the code card shows the current code. Type 10 wrong codes → "too many tries".

## 2026-12-09: Registration join code; teachers on the school e-mail list approved automatically
- **Join code:** the registration page (and the "finish registration" step after Google sign-in) now asks for the
  school join code. Without the right code nobody becomes a student or asks to be a teacher, and the class name lists
  stay hidden. Capital letters don't matter. The code is kept only in the database (`reg_settings`), never in this
  public repository. Change it in the SQL Editor: `update public.reg_settings set join_code = 'NewCode' where id = 1;`
  (or, signed in as admin, `select public.reg_set_code('NewCode');`).
- **Class check:** a student's class must be one of the real classes; otherwise the dashboard asks again.
- **Teachers:** a teacher whose confirmed e-mail (link opened, or Google) is in `_src/emails.py` becomes a teacher at
  once and is joined to their teacher page; the admins still get a notice. Other teacher sign-ups wait as before.
  When `emails.py` changes, re-run `portal/sql/60-teacher-email-approve.sql`.
- Files: `portal/sql/59-registration-code.sql`, `portal/sql/60-teacher-email-approve.sql` (both already applied),
  `register.html/js`, `dashboard.js`, `auth-tools.js` (`prMountCode`), `i18n.js` (`pr_code*`), test `check_auth.py`.
- **How to check:** open portal/register.html, type a wrong code → "Wrong code"; type the right code, choose a class →
  the name list appears. Sign up as a teacher with an e-mail from the staff list → after confirming, the account is a
  teacher straight away.
## 2026-12-09: "Continue with Telegram" on the login and registration pages
- A blue **Telegram arqalı kiriw / Continue with Telegram** button on top of the Google one. Like Apple, it appears
  **only when Telegram is switched on in Supabase** (custom provider `custom:telegram`), so nothing changes until then.
  If the button does not appear after the setup, set `PR_TELEGRAM_ON = true` in `portal/auth-tools.js`.
- Telegram gives a name (and photo) but **no email**. The dashboard asks role, class and name once, as for Google.
  These accounts have no password, so "Forgot password" is not for them: they just press the Telegram button again.
- `portal/sql/62-registration-telegram.sql`: accounts made with a sign-in service (Google, Apple, Telegram) count as
  confirmed (`reg_verified`). Without it a Telegram account had a red "not confirmed" badge, was not joined to its
  school record by name, and after 14 days could even show up in the clean-up list. Functions only, no tables.
  Test `portal/tests/rls/62-registration-telegram.sql` (in run.sh); `check_auth.py` clicks the Telegram button.
- Admin → People → Edit shows "Telegram account".
- **How to switch on:**
  1. Supabase → SQL Editor → run `portal/sql/62-registration-telegram.sql`.
  2. Telegram → @BotFather → open the mini app → choose the bot (the portal bot or a new one from `/newbot`) →
     **Login Widget** → "Switch to OpenID Connect Login" if asked → **Add a Redirect URI**:
     `https://giktgjvhfsijthmogjna.supabase.co/auth/v1/callback`. Copy the **Client ID** and **Client Secret**.
  3. Supabase → Authentication → Sign In / Providers → **New Provider** → Auto-discovery (OIDC):
     identifier `custom:telegram`, name `Telegram`, the Client ID and Secret, Issuer URL `https://oauth.telegram.org`,
     scopes `openid profile`, and allow sign-in **without email** ("email optional"). Create and enable.
- **How to check:** open kegeyliqm.uz/portal/ in a new tab → the blue Telegram button is there → press it, confirm in
  Telegram → the dashboard asks role/class/name → Admin → People shows the account with no red badge.

## 2026-12-09: "Continue with Apple" on the login and registration pages
- A black **Apple arqalı kiriw / Continue with Apple** button under the Google one (white in dark mode). It appears
  **only when Apple is switched on in Supabase**: the page asks Supabase's public settings, so until the setup below is
  done nobody sees it and nothing breaks. Switch `PR_APPLE_ON` in `portal/auth-tools.js` to hide it for good.
- Apple accounts work like Google ones: email already confirmed, no role asked yet → the dashboard asks role, class
  and name once (`finishReg`, sql/56). Apple often hides the real email (`…@privaterelay.appleid.com`) and may not
  send a name; the name box then starts empty. Admin → People → Edit shows "Apple account".
- No SQL. Files: `auth-tools.js`, `i18n.js` (`pr_apple`, `pr_acc_apple`), `admin.js`, `style.css` (`.pr-apple`); test
  `check_auth.py` clicks the Apple button.
- **How to switch on** (needs a paid Apple Developer account, 99 USD a year):
  1. developer.apple.com → Certificates, IDs & Profiles → Identifiers: an App ID with "Sign in with Apple" ticked, then a
     **Services ID** (e.g. `uz.kegeyliqm.portal`) → Sign in with Apple → Configure: domain
     `giktgjvhfsijthmogjna.supabase.co`, return URL `https://giktgjvhfsijthmogjna.supabase.co/auth/v1/callback`.
  2. Keys → new key with "Sign in with Apple" → download the `.p8` file once; note the Key ID and your Team ID.
  3. Supabase → Authentication → Sign In / Providers → Apple: turn on, Client IDs = the Services ID, Secret Key = the
     code made from the `.p8` file (Supabase's Apple guide has a generator). **This secret ends after 6 months**: put a
     reminder to make a new one, or Apple sign-in stops.
  4. Optional, for emails to hidden Apple addresses: Apple Developer → Services → Sign in with Apple for Email
     Communication → add `kegeyliqm.uz` / `portal@kegeyliqm.uz`.
- **How to check:** open kegeyliqm.uz/portal/ in a new tab: the Apple button is there. Press it, sign in with an
  Apple ID, the dashboard asks role/class/name. Admin → People → Edit on that account says "Apple account".

## 2026-12-09: Registration part 3 — admin account status, notices, cleanup, welcome, phone, "name taken" help
- **Admin → People:** a red "Email not confirmed" badge on accounts that never opened their confirmation email. In
  "Edit": the account's email, Google or email sign-in, last login, and "Send the confirmation email again".
- **Clean-up card** (Admin → People, only when there are any): accounts that never confirmed for 14+ days and hold
  nothing. The admin presses "Delete them" and confirms; nothing is deleted automatically.
- **Notices to the admins** (portal bell + Telegram): a new teacher waits for approval (`reg_teacher`), a student's name
  is already joined to another account (`reg_conflict`, "my name is taken"), a student could not be joined to any
  school record (`reg_unlinked`). The last two open students.html#link.
- **Registration page:** "My name is not in the list" now explains that the admin will check and fix it; the phone box
  is tidied to `+998 90 123 45 67` and an incomplete number is refused.
- **Dashboard:** new accounts (first 30 days) see a "Welcome" card with three steps (students: profile, school record,
  library; staff: profile, Telegram, class). "Got it" hides it for good on that device.
- Files: `portal/sql/58-registration-admin.sql` (functions + replaced `reg_on_confirm`/`reg_complete`, no tables),
  `functions/admin-users` (action `cleanup`), `functions/notify` (headings for `reg_*`), admin/dashboard/register pages.
  Tests: `portal/tests/rls/58-registration-admin.sql` (in run.sh), `admin_users_test.mjs`, `check_auth.py`.
- **How to switch on:** 1) SQL Editor → run `portal/sql/58-registration-admin.sql`. 2) Redeploy the `admin-users`
  function (cleanup) and the `notify` function (Telegram headings; without it notices still arrive with a plain heading).
- **How to check:** Admin → People → an unconfirmed account shows the red badge; Edit → "Send the confirmation email
  again". Register a test teacher and confirm the email: the bell (and Telegram) says a teacher is waiting.

## 2026-12-09: Email confirmation on; a school record is joined only after confirming
- Supabase "Confirm email" is now ON (Authentication → Sign In / Providers). New email sign-ups must open the
  confirmation letter before they can log in; the registration and login pages already explain this and offer
  "Send again". Google sign-ins are not affected. All 10 existing accounts were already confirmed.
- `portal/sql/57-registration-confirm.sql`: a sign-up that never confirms its email no longer takes a student's name
  from the class list. The picked record (or the name match from 13) is joined when the email is confirmed
  (trigger `reg_on_confirm` on auth.users); if two people pick the same name, the first to confirm gets it.
  Functions + one trigger only. Test: `portal/tests/rls/57-registration-confirm.sql` (in run.sh).
- **How to switch on:** Supabase → SQL Editor → run `portal/sql/57-registration-confirm.sql`.
- **How to check:** register a test student with a picked name but don't open the email: the name is still in the
  class list. Open the email: the name disappears from the list and the account shows the student's school record.

## 2026-12-09: Piston engine part 2: driving mode, missions, engine comparison, worksheet, faster loading; jet bar on phones
- **Driving mode** (lab/engine/, button ⛶ or key F): full screen with the engine picture, speedometer and controls on
  one screen; on phones it asks to turn sideways. ✕ or Esc leaves it.
- **Missions**: 9 tasks (idle 10 s, rev to 5 000, pull away, 0–100 km/h with best time, top gear, steady 3 000 rpm,
  dyno run, compare engines, start an aircraft engine). Progress is kept on the device (localStorage `es_missions_v1`);
  no leaderboard yet (that would need a new SQL file — ask first).
- **Compare engines**: dyno runs are now kept on the device (`es_dyno_v1`); the "Compare" button draws the power
  curves of every measured engine on one chart with a legend.
- **Worksheet** lab/engine/worksheet/ (`_src/enginesheet.py`, prefix `ew-`): 7 tasks + reflection, A4 2 pages,
  teacher's answer notes (printed only if opened). Linked from the simulator page.
- **Faster loading**: the worker keeps the 1.4 MB of simulator files in the browser's Cache Storage, named by a version
  made from the files (`VER` in enginesim.py), so the second visit loads nothing; a progress bar shows the first download.
  The site's offline worker (sw.js) now skips files/enginesim/ (no double copy).
- **"Engine froze" fix** (the rare Merlin / restart problem): the cause was the page's safety restart, not the engine.
  When the page itself was busy for a few seconds, it read the engine's silence as a crash and replaced a healthy engine
  again and again. Now the page first asks the engine "are you alive?" (ping) and restarts it only if there is no answer;
  a stray pause is simply resumed. Also: old sound is dropped when a new engine starts, a long sound backlog is trimmed
  instead of making the engine wait, and an engine-loop error is reported instead of silently stopping (worker.js, worklet.js).
  Test `check_enginesim.py` now freezes the worker for real (`hang`, tests only).
- **Jet engine on phones**: the throttle bar now sits under the gauges and stays pinned to the bottom of the screen,
  with Start / Shut down and live spool % and thrust.
- Check: kegeyliqm.uz/lab/engine/ → press ⛶ Driving mode (on a phone, turn it sideways); let the engine idle 10 s and
  see the first mission tick; run the dyno on two engines and press "Compare"; open the worksheet link and press Print;
  reload the page — it should start loading almost at once. Jet: kegeyliqm.uz/lab/jet-engine/ on a phone, scroll the gauges.
## 2026-12-09: Registration part 2 — Google sign-in, name from the class list, admin password reset
- **Continue with Google** on the login and registration pages. A new Google account lands on the dashboard and is
  asked once: student or teacher, class, name (from the list). Students get in at once; teachers wait for approval.
- **Pick your name from the class list.** After choosing a class, students choose their own name from the students of
  that class who have no account yet. The account takes the record's exact spelling and is joined to the school
  record at once (no more linking by hand). "My name is not in the list" still lets them type it.
- **Admin: Reset password.** Admin → People → Edit → "Reset password" makes a temporary password like `Kq-mexa-4827`
  (shown once, with a Copy button) and logs that person out everywhere. When they log in with it, the portal asks them
  to choose their own password first.
- Files: `portal/sql/56-registration-plus.sql` (functions only: `reg_class_students`, `reg_complete`, `handle_new_user`
  reads `student_id`, `admin_end_sessions`), Edge Function `portal/functions/admin-users` (no secrets needed),
  `auth-tools.js` (`prMountGoogle`, `prNamePicker`), register/login/dashboard/reset/admin pages, labels `pr_*`.
  Tests: `portal/tests/rls/56-registration-plus.sql` (in run.sh), `node --experimental-strip-types
  portal/tests/functions/admin_users_test.mjs`, `python3 portal/tests/ui/check_auth.py`.
- **How to switch on:** 1) Supabase → SQL Editor → run `portal/sql/56-registration-plus.sql`. 2) Edge Functions →
  deploy `admin-users` (code from `portal/functions/admin-users/index.ts`, "Verify JWT" on). 3) Google: Google Cloud
  Console → OAuth client (Web), redirect URI `https://giktgjvhfsijthmogjna.supabase.co/auth/v1/callback`; Supabase →
  Authentication → Sign In / Providers → Google → paste Client ID and Client Secret → Save.
- **How to check:** registration page → Student → class → your name appears in "Find your name in the list".
  Admin → People → Edit someone → Reset password → a temporary password appears. Login page → Continue with Google.
## 2026-12-09: Psychologist part 3: watch list, group sessions, term comparison, parents' requests
- **Watch list** (new tab): the psychologist marks a pupil to keep an eye on: level (Keep an eye / Needs support /
  High priority), short reason, "check again on" date (buttons for 1 week, 2 weeks, 1 month). Each card shows the last
  contact, the next talk and how many referrals, notes and talks the pupil has; buttons Checked (sets the next date),
  Invite to a talk, Add note, Edit, Close (with a short outcome), Notes. Tiles on top, filters, search. A badge and a
  daily 08:20 notice (no names) say how many checks are due. "Add to watch list" also on every referral card.
- **Group sessions** (new tab): plan a session (title, what it is about, day, time, length, place, seats, grades) or
  start from the "exam stress" template; tell the pupils of those grades (once); add pupils yourself; mark who came
  when it starts; cancel (members are told). Pupils see open sessions for their grade under "Book a talk", with free
  seats, and sign up or leave; they never see who else signed up.
- **Compare terms** (Surveys → "Compare terms"): pick surveys with the same questions (e.g. "Mood and studies" each
  term): average for each question, change with ▲/▼, and a chart by grade. In anonymous surveys a grade with fewer than
  3 answers is hidden (🔒).
- **Parents** (website: kegeyliqm.uz/parents/psychologist/, in 4 languages, with a banner on "For parents"): a parent
  asks for a talk about their child without an account: child, class, what worries them, how soon, a few words, their
  name, phone, how to contact them, consent. Emergency numbers on top. It lands in the psychologist's Referrals with a
  purple "Parent" mark, the phone to tap and call; "Find the student" links it to the school record (then Invite /
  Note / Watch work). Limits: 3 a day per device and per phone, 40 an hour for the school; a hidden spam trap.
- Totals: parents' requests, pupils on the watch list, group sessions, pupils who came.
- Also fixed: the Telegram notice function (`portal/functions/notify/index.ts`) had been emptied by the lesson
  observations change; it is restored, with the observation headings added.
- Database: `portal/sql/55-psych-more.sql` (needs 43, 49, 52). Tests: `portal/tests/rls/55-psych-more.sql`,
  `check_psych.py`, `check_psych_parents_site.py` (needs a build).
- **How to switch on:** Supabase → SQL Editor → run `portal/sql/55-psych-more.sql`; redeploy the notify function.
- **How to check:** as the psychologist open Psychologist → Watch list → "Add to watch list". Open kegeyliqm.uz/en/parents/
  → "Talk to the school psychologist", send a test request: it shows up in Referrals marked "Parent".

## 2026-12-09: Spelling fix "isleydi"
- Karakalpak "islaydı" corrected to "isleydi" (owner's correction): password-recovery messages (`pr_sent_p`,
  `pr_link_bad_p`), the reset-password email template, and "Qalay isleydi" on the events page.
- Check: portal → Forgot password? → send → the message ends "Silteme 1 saat isleydi."

## 2026-12-09: Letter desk, part 3: one PDF per student, class transcripts from Excel, Uzbek/Russian, reuse, calendar
- No database change (works with sql/45 + sql/51).
- **All documents in one PDF** (counsellor): in a letter's window, "All documents" joins the student's issued
  transcript, school report, counsellor and teacher letters into one PDF, with a contents page (numbers, check codes,
  pages) in English, Uzbek or Russian. Each document keeps its own QR code. If a file cannot be loaded, it is offered alone.
- **Transcripts from Excel** (counsellor, board → "Transcripts from Excel"): choose a class → download the template
  (student names + "Subject 9/10/11" columns) → fill in grades → drop the file → preview with GPA and "not found"
  names → one click makes a transcript for every student (request + saved grades), and if ticked also the PDF with QR
  and your signature. CSV files are read as UTF-8 (Karakalpak letters kept).
- **Uzbek and Russian documents:** language switch in the writer (letters, transcripts, school reports): letterhead,
  address, date, headings, grading scale, subject names and ratings in the chosen language.
- **Reuse a letter:** "Start from an earlier letter…" in the writer copies the text of one of your earlier letters.
- **Deadlines to the calendar** (teacher, "Sent to me" → "Deadlines to calendar"): .ics file with every open letter's
  due date and reminders 3 days and the evening before.
- **Student page:** "Recommendation letters & documents" card on the Goals tab (kind, teacher, number, status, link).
- How to check: board → Transcripts from Excel → template → fill 2 students → upload → make; open one of them →
  "All documents" → one PDF with a contents page. Writer → Русский → the PDF is in Russian.
  Tests: `python3 portal/tests/ui/check_letters.py` (needs pdf-lib, fontkit, xlsx in /tmp/pdflib), `check_pages.py`.

## 2026-12-09: Constellation of the month (space/constellations/)
- New Space corner page: one constellation for each month (Jan Orion, Feb Canis Major, Mar Gemini, Apr Leo, May Ursa
  Major, Jun Boötes, Jul Scorpius, Aug Lyra, Sep Cygnus, Oct Pegasus, Nov Cassiopeia, Dec Taurus). Opens on this month.
- A star chart with the figure drawn in, star names and things to see; lines/names switches.
- "How to find it": 3 star-hopping steps. Tap a step and the chart rings the stars and draws the arrow;
  "Play the steps" shows them one after another.
- "Where to look tonight": the whole sky above Kegeyli with the Moon and planets, a time slider (17:00–04:00), the
  direction and height in "fists", and the best time of the evening.
- Facts (brightest star, the year its light set off), the story behind the name, local names (Jeti qaraqshı,
  Temir qazıq, Úrker, Qus jolı, old Uzbek month names), Ulugh Beg and al-Biruni, and a 10-question
  "Name that constellation" quiz (best score kept in this browser only).
- Star positions: `_src/data/sky-stars.json` (Hipparcos via d3-celestial, BSD licence; remade by
  `_src/data/make_sky_stars.py`). Texts: `CONS` in `_src/spaceconst.py`. Test: `portal/tests/ui/check_constellations.py`.
- **How to check:** kegeyliqm.uz/space/constellations/ → tap step 2 → the chart marks Aldebaran; move the time slider.
## 2026-12-09: Password recovery by email + better login and registration
- **Forgot password?** link on the login page → `portal/forgot.html`: type the email, get a reset link. The page gives
  the same answer whether the account exists or not (nobody can test which emails are registered); "Send again" waits
  60 s. The link opens `portal/reset.html`: new password twice (with a strength bar), then every other device is
  logged out. An expired or used link shows "Get a new link". The token is removed from the address bar.
- **Login:** an account whose email was never confirmed now says so (instead of "wrong password") and offers
  "Send the confirmation email again". Too many tries → a clear "wait a few minutes" message.
- **Registration:** "Did you mean …@gmail.com?" for typos (gmial.com, mail.rux …), a password strength bar, very
  common passwords (12345678, qwerty123 …) refused, a note to use an email you can open, and "Send again" after signing up.
- Files: `portal/forgot.html`/`forgot.js`, `portal/reset.html`/`reset.js`, shared helpers `portal/auth-tools.js`,
  labels `pr_*` in `portal/i18n.js`, styles `pr-` in `style.css`, email texts in `portal/email-templates/`.
  Test: `python3 portal/tests/ui/check_auth.py`. No database change.
- **How to switch on (Supabase dashboard, once):**
  1. Authentication → URL Configuration: Site URL `https://kegeyliqm.uz`; under Redirect URLs add
     `https://kegeyliqm.uz/portal/**`. Without this the email link opens the home page instead of the reset page.
  2. Authentication → Emails → SMTP Settings: switch on custom SMTP. Supabase's own sender only reaches the
     project's team members and a few emails per hour, so pupils would not get the letter. A free option: Resend
     (resend.com, 3,000 emails a month, add the DNS records it shows at ahost.uz, sender e.g. `portal@kegeyliqm.uz`)
     or Brevo (300 a day). Then Authentication → Rate Limits: raise "emails per hour" (e.g. 30–60).
  3. Authentication → Emails → Templates: paste `portal/email-templates/reset-password.html` into "Reset password"
     and `confirm-signup.html` into "Confirm signup" (subjects are in the first lines of each file).
- **How to check:** portal login → "Forgot password?" → your own email → open the letter → set a new password →
  "Go to the portal". Open the same letter's link again: it says the link no longer works.
## 2026-12-09: Study timer — 60 badges, levels and the study card (study/)
- **60 badges** in 4 tiers (bronze, silver, gold, diamond) and 7 groups: time, streaks & goals, focus, subjects &
  exams (SAT, IELTS, DTM, olympiad, reading, coding), together (rooms, hosting, leaderboard, sharing), explorer
  (exam countdown, account, app, focus mode) and 6 **secret** badges shown as ❓ until earned. Locked badges show a
  progress bar ("12 / 14"); filters All · Earned · Almost there · each group. Old badges keep their ids.
- **Levels and ranks**: XP = minutes studied + badge points (20 / 50 / 120 / 300 by tier); level L needs
  40·L·(L−1) XP; ranks every 5 levels: 🌱 Seed → 🌿 Sprout → 🪴 Sapling → 🌳 Tree → 🎓 Scholar → 🧠 Master → 👑 Legend.
  A level card sits above the daily goal; the goal card shows the next badge to aim for.
- **Level-up celebration** (confetti, big rank emoji; skipped motion for "reduce motion" phones); several new badges
  at once come as one pop-up.
- **🖼 My study card**: a 1080×1350 picture (name, class, rank, level, hours, pomodoros, best streak, best badges)
  to share on Telegram or download.
- Badges and levels are worked out from the data on the phone / synced account (`metrics()` in `_src/study.py`).
- Check: study/ → the level card at the top right; 📊 Progress → Badges → "Almost there"; tap "My study card".

## 2026-12-09: Study timer — exam subjects (study/)
- The subject list now has three groups: 🎯 Exams & certificates (SAT Math, SAT Reading & Writing, IELTS, TOEFL,
  CEFR Multilevel, National certificate, DTM test, Olympiad preparation, Essays & university applications),
  📚 School subjects (from the timetable, as before) and ✨ Other (Homework, Reading books, Coding).
- The new subjects have fixed keys (`EXTRA_SUBJ` in `_src/study.py`, `x-…`), so adding a timetable subject later
  never moves saved minutes to another subject. Old stats stay as they were. They also appear in the weekly plan.
- Check: kegeyliqm.uz/study/ → Subject → choose IELTS, finish a pomodoro → "By subject" shows IELTS.
## 2026-12-09: Lesson observations, part 2 (plan, report, timetable, next steps, self-rating, photos, offline, calibration)
- **Monthly report** (Report tab): the official report on the letterhead, for a month or any dates, one observer or all:
  summary, results by teacher (A–D), domain averages, strongest/weakest indicators, teachers not observed, and a draft
  of conclusions and recommendations written from the numbers (editable). Download as **Word** or **PDF**, or print.
  Signer and position are remembered. Word writer: `portal/docx-write.js`; PDF: pdf-lib + Liberation Serif (as letters).
- **From the timetable**: the new-observation form shows the lessons going on now (website timetable.json); one tap fills
  teacher, class, subject and lesson number. Teacher names are matched by surname + initial.
- **Plan** tab: who has not been observed in 30/60/90 days, a monthly plan (add, start, delete; missed visits in red),
  "Fill the month automatically", follow-up visits. Daily reminder at 07:30 (pg_cron `obs-remind`) for planned visits and
  follow-ups due today. Teachers never see the plan.
- **Next steps tracked**: each next step is open / done / partly / not yet. Marked at the next visit (the form lists the
  teacher's earlier open steps) or on the observation page. "Growth path" on teacher pages, % achieved on the overview.
- **Teacher self-rating**: the teacher rates the lesson on the same 13 indicators (plus a reflection) before seeing the
  scores (can skip); observer and teacher scores are shown side by side with the differences.
- **Evidence**: a short note per indicator and up to 6 photos (camera) per observation. Photos are private (only
  observers, admins and the observed teacher open them).
- **Offline**: with no internet the observation (with photos) is kept on the phone and sends itself when the internet
  returns; a banner shows how many are waiting. A repeated send is ignored by the database (client_key).
- **By subject group** (overview, teachers) and **observer agreement**: a second observer can co-observe a lesson; the page
  shows exact / ±1 agreement and where observers differ most.
- Database: `portal/sql/54-observe-plus.sql` (needs 53). Files function: new private purpose `observe`.
  Tests: `portal/tests/rls/54-observe-plus.sql`, `check_observe.py` (all parts, 4 languages, Word + PDF opened).
- **How to switch on:** 1) Supabase → SQL Editor → run `portal/sql/54-observe-plus.sql`. 2) Redeploy the Edge Functions
  `files` (photos) and `notify` (Telegram titles; this also brings back notify after the #114 merge accident).
- **How to check:** Lesson observation → New observation → tap a lesson under "From the timetable"; Report → Word.

## 2026-12-09: Lesson observations (portal → "Lesson observation")
- New portal section for visiting lessons, in 4 languages. 13 indicators in 4 domains (planning, classroom culture,
  instruction, assessment), each rated 1–4 or "not observed"; the structure follows Cognia eleot, World Bank Teach and
  the Danielson Framework, with our own wording (Rubric tab). Time on task: up to 3 snapshots (% of students on task).
  Feedback: strengths, area to grow, one next step, follow-up date, "discussed with the teacher".
- Observers (owner's decision): the admin + people the admin adds in the "Observers" tab (e.g. both deputy directors,
  methodists). They see every observation: overview (school average, weakest domain, teacher × indicator heatmap,
  lowest indicators, pending talks and follow-ups), teacher pages (score over time), log with filters and Excel.
- The observed teacher (owner's decision) sees each observation of their lessons at once in "My lessons", gets a
  portal + Telegram notice (no scores in the notice) and can write a reply; the observer gets a notice. Teachers never
  see other teachers' observations. Nothing goes on the public website.
- Files: `portal/observe.html`, `observe.js`, `observe-i18n.js` (prefix `ob_`), `observe.css` (prefix `ob-`).
  Database: `portal/sql/53-observe.sql` (needs 14, 15, 20). Telegram labels in `portal/functions/notify`.
  Tests: `portal/tests/rls/53-observe.sql` (in run.sh), `python3 portal/tests/ui/check_observe.py`.
- **How to switch on:** 1) Supabase → SQL Editor → run `portal/sql/53-observe.sql`. 2) Redeploy the `notify` function
  (`supabase functions deploy notify`) so Telegram shows the new notice titles (without it they still arrive, with a
  plain title). 3) Portal → Lesson observation → "Observers" → type a name → add.
- **How to check:** as admin open Lesson observation → New observation → pick a teacher, tap a few scores → Save.
  Sign in as that teacher: the bell shows "Your lesson was observed" and "My lessons" lists it with a "New" badge.

## 2026-12-09: Teacher referrals to the psychologist ("I'm worried about this student")
- Teachers get a new "Refer a student" tab on the Psychologist page (and a "Refer to the psychologist" button on every
  pupil's profile). Four short steps: which pupil (their own class is listed, or search by name), what they noticed
  (low mood, behaviour, conflicts, bullying, grades, absences, family, health, other), how urgent (can wait / this week /
  urgent today: a red note says to go to an adult now if the pupil may be in danger, 103 / 102), details (with hints:
  what you saw, since when, what you tried) and "the student knows". One open referral per teacher per pupil.
- Teachers see "My referrals" with progress (Sent → Seen → In progress → Done) and the psychologist's short reply;
  a referral not opened yet can be withdrawn.
- The psychologist gets a "Referrals" inbox (red badge for a new urgent one): urgent first, the pupil's earlier
  referrals / notes / talks, buttons Mark seen, Take it on, Invite to a talk (makes a booked time and tells the pupil,
  without the reason), Add note, Close with a reply to the teacher (ready short replies). Filters and search.
- Admins see the inbox read-only and can refer too. Students never see referrals. Telegram notices carry no names or text.
- Totals: teacher referrals and open referrals.
- Database: `portal/sql/52-psych-referrals.sql` (needs 43 and 49). Tests: `portal/tests/rls/52-psych-referrals.sql`,
  `check_psych.py`.
- **How to switch on:** Supabase → SQL Editor → run `portal/sql/52-psych-referrals.sql`; redeploy the notify function
  for the new Telegram headings.
- **How to check:** as a class teacher open Psychologist → "Refer a student" → pick a pupil, tick "Low mood", Send.
  As the psychologist: Referrals shows it; press "Invite to a talk" → the pupil sees the talk under "My talks".

## 2026-12-09: Letter desk, part 2: write on the letterhead, transcripts, school reports, yearly report
- **Run first:** `portal/sql/51-letters-plus.sql` in the Supabase SQL Editor (safe to run twice; needs 45-letters.sql).
- **Write here (on letterhead):** in a letter's window, "Write here" opens an editor with the student's notes already
  turned into an outline. The portal makes the PDF on the school letterhead (logo, name in English and Karakalpak,
  address, contacts; Times-style font with ǵ ń ı ú), adds the signature, then the usual QR stamp and preview.
  Drafts are saved and only the writer and the counsellor can read them (never the student).
- **Signature:** draw it with a finger/mouse or upload a picture once; it is kept for that person only.
- **Kinds of documents:** a student (or the counsellor for a student) can ask for a *teacher letter*, *counsellor
  letter*, *transcript* or *school report*. Transcript: choose yearly grades 9–11 per subject → 5-point average and
  GPA 4.0 are worked out (same rule as abroad/gpa/), PDF with counsellor and director signature lines and a place for
  the seal. School report: class size, GPA, rank, course rigor, ratings, comments. All get a number and QR code; the
  website check now says which kind it is ("Official transcript", "School report"…).
- **Report tab** (counsellor): per school year — totals, average days from request to ready, % ready on time, QR
  checks, letters by month, by kind, by teacher, by university; Excel with 5 sheets.
- **Student helpers:** "My universities and letters" checklist (ready / linked for each university, deadline,
  how many letters countries usually ask for); teachers' number of open requests shown when choosing (warning at 5+);
  a "thank your teacher" note when a letter is sent.
- Font: Liberation Serif (SIL OFL 1.1) in `files/fonts/liberation-serif/` with its licence.
- How to check: open a letter in the portal → "Write here" → write → "Make PDF and add QR" → preview → save; open the
  QR. As counsellor: "Add a request for a student" → Transcript → open it → "Write here" → choose grades. Report tab → Excel.
  Tests: `sh portal/tests/run.sh` (rls/51), `python3 portal/tests/ui/check_letters.py`, `check_letter_verify_site.py`.
## 2026-12-09: Study timer v5 — tabs, tour, class of the week, school numbers (study/, home, dashboard)
- **Tabs** under the timer: 📊 Progress (calendar, report, badges) · 🗓 Plan (weekly plan, exam) · 🏆 Leaderboard
  (class of the week + leaderboard) · 👤 Me (account, reminder, backup) · 👩‍🏫 Teacher (staff only) · ❓ How it works.
  The page remembers the last tab; the calendar is drawn only when its tab is open.
- **Quick tour** (5 steps with a spotlight) on the first visit; "Show the quick tour again" in ❓.
- **🏆 Class of the week**: live standings with a countdown to Friday 18:00, past winners. pg_cron `study-challenge`
  saves the winner every Friday 18:00 (Tashkent) from leaderboard minutes since Monday. Staff get "Share to the
  channel" with a ready post.
- **Home page strip** (after the blog): this week's hours, students, minutes today, leading class, last winner.
  **Portal dashboard card**: my study today (tomatoes vs goal, streak) + school numbers (`portal/dash-study.js`).
- **Teacher tab**: 👏 praise button per student (6 emojis, ready phrases or own text) → shows on the student's
  study page and goes to their Telegram; **📑 Report for the director** (any period, this/last month): totals,
  minutes per day chart, classes, top 20, classes of the week → print/PDF or Excel (CSV); **🖨 Classroom poster**
  (A4, QR code to the timer or straight into a room with `#room=CODE`).
- **Rooms**: staff can set ⏰ auto-start (time + days) for permanent rooms (pg_cron `study-room-auto`, every 5 min).
- Text check: all page texts in a Sheet for teachers to correct.
- **To switch it on:** run `portal/sql/53-study-school.sql` in the Supabase SQL Editor (safe to run twice).
- Check: open study/ in a private window → the tour starts; 🏆 tab shows the class race; the home page shows the strip
  once someone is on the leaderboard; as a teacher open 👩‍🏫 → 👏 a student, make this month's report, print a poster.

## 2026-12-09: Moon calendar (space/moon/)
- New Space corner page: a month grid with the Moon drawn as it looks over Kegeyli at 21:00 each evening, % lit,
  exact times of new / first quarter / full / last quarter, dark nights for stargazing (blue dot) and meteor showers.
  Month arrows (or swipe), Today button. Tap a day: big Moon, phase, % lit, age, moonrise, moonset, distance from
  Earth (near/far) and what to look for that night. "This month's main dates" list, a calendar file (.ics) of all
  full and new Moons for the next 12 months, and a print layout of the month.
- Uses the Space corner sky maths (no server). Check: kegeyliqm.uz/space/moon/ → tap 24 December (full Moon).
## 2026-12-09: Psychologist: admins see everything; an admin can be the psychologist
- Owner's decision: nothing in the psychologist section is hidden from admins any more.
- An admin account can now be named psychologist (before: teacher accounts only).
- Every admin sees all tabs of the Psychologist page: bookings with names, the question box, private notes (with who
  wrote them), surveys and results, totals. Admins who are not the psychologist only look: they cannot add times,
  answer, write or change notes, or make surveys (the database refuses it too).
- Anonymous questions stay anonymous for everyone, admins included (students are promised this on the page).
- Students' texts now say "only the psychologist and the school administration see this".
- Database: `portal/sql/49-psych-admins.sql` (needs 43). Tests: `portal/tests/rls/49-psych-admins.sql`, `check_psych.py`.
- **How to switch on:** Supabase → SQL Editor → run `portal/sql/49-psych-admins.sql`. Then Portal → Psychologist →
  "Psychologist" tab → type the name → add (admin accounts are now in the list).
- **How to check:** as an admin who is not the psychologist, open Psychologist → "Private notes": notes are listed,
  a note opens greyed out with no Save button.

## 2026-12-09: Study timer v4 (study/)
- **Account sync**: a student signed in to the portal (same browser) has stats, tasks, badges, plan and exam saved to
  the account (`study_sync`), so a new phone gets everything back. Same-day minutes from two phones are merged by
  taking the larger number. Teachers see only minutes (point 6).
- **Telegram reminder**: pick a time (07:00–21:30) and days; connect Telegram right on the page. The bot writes
  "Time to study!" (pg_cron `study-remind` 5 minutes before, sent by notify-flush); no message if the day's goal is met.
- **⛶ Focus mode**: full screen, big clock, task and tomato dots; works in solo and in rooms.
- **📅 Study calendar**: 12-month heat map (darker = more minutes), total and longest streak.
- **🗓 Weekly plan**: pomodoros per subject for the week, filled automatically, with "≈ N a day" to finish.
- **👩‍🏫 Teacher view** (teachers/admin only, when signed in): this week's leaderboard numbers vs last week, students
  syncing, reminders, rooms; classes; each signed-in student's minutes today / 7 days / active days; CSV for Excel.
- **Rooms**: reactions (👍🔥💪👏🍅 float over the clock), "Room top" (minutes in this room), 👑 hand the host role to
  someone in the room, staff can make a room permanent (code never changes; removed after 30 days unused), recent rooms.
- **📲 Install as an app** banner (Android/desktop button, iPhone tip); app shortcut to the timer in the manifest.
- **💾 Backup**: export to a .json file, import on another phone.
- **To switch it on:** run `portal/sql/49-study-plus.sql` in the Supabase SQL Editor (safe to run twice).
- Check: sign in to the portal, open study/ → "☁️ Your account" shows "Saved to …"; set a reminder; as a teacher
  scroll down to "Teacher view". Rooms: open on two phones, tap 🔥, tap 👑 next to the other person.

## 2026-12-09: Piston engine: throttle and gears next to the engine and speedometer (lab/engine/)
- Computer: engine picture and speedometer side by side; throttle, gear − / N / + (with the gear shown) and the clutch
  sit right under the picture. Dyno, hold and volume moved below.
- Phone: the same controls are a bar pinned to the bottom of the screen while you scroll over the picture and the
  speedometer, with a small "rpm · km/h" readout next to the throttle.
- Fixed: the speedometer could look stretched after the layout changed size.
- Check: kegeyliqm.uz/lab/engine/ on a computer and a phone → start the engine, shift gears and use the throttle
  while watching the picture.
## 2026-12-08: "Your weight and age on other worlds" (space/weight/)
- New Space corner page: enter your weight (and, if you like, your birthday) to see your weight on the Sun, the 8
  planets, the Moon and Pluto, sorted from the Sun or by weight. Tap a world for a big panel: weight, gravity
  (× Earth), the force in newtons, how high you could jump (animated), your age there and days to your next birthday,
  a fun fact, and a "Share on Telegram" button. Short lessons: mass vs weight, what sets gravity, why years differ.
- Weight and birthday are kept only on the device. Data: NASA planetary fact sheets (`WORLDS` in _src/spaceweight.py).
- Check: kegeyliqm.uz/space/weight/ → change the weight, add a birthday, tap Mars and Jupiter.
## 2026-12-09: Recommendation letter desk with QR-verified letters (portal letters.html, verify/letter/)
- **Run first:** `portal/sql/45-letters.sql` in the Supabase SQL Editor (safe to run twice). It builds on the letter
  requests from sql/27 (same table, nothing is lost) and adds a daily reminder job `letter-reminders` (09:20 Tashkent).
- New portal page **Usınıs xatları / Recommendation letters** (menu next to Universities; the old Universities →
  Letters tab now opens it):
  - **Student:** "Ask for a letter" in 4 steps: teacher → which universities (ticked from their own list, with a
    suggested date 2 weeks before the earliest deadline) → "about you" (how the teacher knows them, achievements,
    strengths, a story, goals) → check and send. Each letter shows a progress line (Asked → Accepted → Written → Sent).
    The student never opens the letter itself (they agree to this; universities trust such letters more).
  - **Teacher:** requests sent to them; one window with everything the student wrote, their universities and
    deadlines, an English letter outline to copy, Accept / Decline (a reason is required), upload the PDF.
  - **QR code:** when a PDF is uploaded, the page adds the letter number and check code to every page and a
    "Verified recommendation" box with a QR code to the last page (bottom right, bottom left or top right), shows a
    preview, then saves exactly that file and its SHA-256 fingerprint. "Mark as sent", "Withdraw" (QR then says
    withdrawn), new version.
  - **Counsellor (admin / class teacher):** all letters as a board (Requested / Being written / Ready / Sent) or a table,
    tiles (waiting, overdue, ready, QR checks), filters by class and teacher, teachers' load, "Remind teacher",
    add a request for a student, Excel.
- New website page **kegeyliqm.uz/verify/letter/** (4 languages, in the Results menu): scan the QR or type the code →
  genuine / withdrawn / not found, with student, teacher, date, letter number. A university can drop the PDF there:
  the browser compares its fingerprint with the original (the file is not sent anywhere). The letter's text is never
  shown.
- Telegram: new notice "letter due soon" (teacher, 7/3/1/0 days before; admins when a day late). To get its heading in
  Telegram, redeploy the `notify` Edge Function (otherwise it shows as "🔔 Portal").
- How to check: as a student, ask a teacher for a letter; as that teacher, accept and upload any PDF; open the saved
  letter and press "Verification page" (or scan the QR in the PDF with a phone) — it says "Genuine recommendation
  letter"; drop the same PDF there — "exactly the original".
  Tests: `sh portal/tests/run.sh` (rls/45, 34 checks), `python3 portal/tests/ui/check_letters.py`,
  `python3 portal/tests/ui/check_letter_verify_site.py` (needs a build).
## 2026-12-08: Study timer, big update (study/)
- **Task for each pomodoro**: "What will you do in this pomodoro?" shows inside the clock; when the focus ends the page
  asks "Did you finish?" (Done / Partly / Not yet). New list "Today’s pomodoros" with time, task, subject and mark.
- **Daily goal** (2–10 pomodoros): tomato row + progress bar; goal days are marked green in the 7-day chart.
- **💭 Distraction** button during focus: write the thought down without stopping; the notes appear in the break.
- **Settings** (⚙): keep screen on, 🔔 alert when time is up (phone notification when the page is in the background;
  on a locked phone it may come a little late), background sound during focus (rain, ocean waves, white noise, made
  in the browser, no files), volume, bell sound (bell, chime, digital) with a test button.
- **Custom times** (⚙ Custom preset): focus 5–90, short break 1–30, long break 5–60 minutes.
- **Exam countdown**: exam name + date → days left, a dot per day and "≈ N pomodoros before the exam" from the goal.
- **Weekly report**: ready text (total time, days studied, goal days, streak, subjects, tasks done) with Share
  (Telegram) and Copy — for parents or the class teacher.
- **15 badges** (first step, full cycle, 3/7/30-day streak, 10/50/100 hours, early bird, all-rounder, task master,
  laser focus, team player…), with a pop-up when a new one is earned.
- **Study rooms** (👥 tab): a teacher or student creates a room (name + preset) and gets a 6-letter code; others join
  with the code and everyone sees the same timer and who is studying now. Only the creator's phone can start, pause,
  skip, reset or close it. Finished room pomodoros count in the student's stats and the leaderboard.
  Rooms are deleted 12 hours after their last change.
- Everything except rooms and the leaderboard stays on the phone (localStorage), as before.
- **To switch rooms on:** run `portal/sql/47-study-rooms.sql` in the Supabase SQL Editor (safe to run twice).
- Check: kegeyliqm.uz/study/ → type a task, choose ⚙ Custom 5/1/5, press Start and wait 5 minutes → "Did you finish?",
  a new badge and the report update. Rooms: open the 👥 tab on two phones, create on one, join with the code on the other.

## 2026-12-08: Space quiz game (games/space/)
- New game on the Games page (also linked from the Space corner): 60 seconds, 4 answers, 3 modes — The planets (drawn
  planets, order from the Sun, which is closest/biggest, clues), Stars & the Moon (drawn Moon phases + 21 facts) and
  Space exploration (25 facts, incl. Ulugh Beg, Uzbekcosmos, Samarkand IAC 2028, Vladimir Dzhanibekov).
  Same engine as the other quiz games: streaks, sound, mistake review, Telegram challenge, class leaderboard.
- Below the game: "Planet explorer" — tap a planet for its distance, size (vs Earth), day length and facts.
- Leaderboard: run `portal/sql/46-game-space.sql` once in the Supabase SQL Editor (safe to run twice). Until then the
  game works and keeps scores on the player's device.
- Check: kegeyliqm.uz/games/space/ → play each mode; tap planets in the explorer.
## 2026-12-08: Study timer follows the full Pomodoro Technique (study/)
- After every 4 focus sessions the timer starts a **long break** by itself (25/5 → 15 min, 45/10 → 20, 50/10 → 30,
  15/3 → 10). Four tomato dots under the clock show "Pomodoro 2 of 4"; the count starts again after the long break
  or when you change the preset.
- New card under the leaderboard, 4 languages: what the Pomodoro Technique is (Francesco Cirillo, late 1980s),
  6 steps for using it, 5 benefits and 4 tips.
- Check: kegeyliqm.uz/study/ → press Start: the dots show "Pomodoro 1 of 4"; scroll down for the guide.

## 2026-12-08: Study timer leaderboard (study/)
- New "Leaderboard" card under the study timer, 4 languages. A student ticks "Show me on the leaderboard", types a
  name and picks a class (or Guest); from then on every **fully finished** focus session adds its minutes.
  Tabs: Students / Classes, and Today / Week / All time. Your own row is outlined; after a session the page says
  "+25 min added · you are #3 this week".
- Off by default: without the tick nothing leaves the phone (as before).
- Cheating is made hard: the server hands out a ticket when the session starts and only accepts it after the real
  minutes have passed; one ticket = one session; one player's sessions can't overlap; at most 600 min a day.
- Bad names: portal → Admin → "Maths sprint scores" list now also shows study entries (tag "study") with Delete.
- **To switch it on:** run `portal/sql/45-study-board.sql` in the Supabase SQL Editor (safe to run twice).
- Check: kegeyliqm.uz/study/ → tick the box, enter a name and class, choose the 15/3 preset, let it finish →
  your name appears under Students → Today.
## 2026-12-09: STEM lab audit and fixes
- Audit of lab/, lab/equipment/, lab/jet-engine/, lab/engine/, lab/circuit/ in 4 languages at phone and computer
  width: no script errors, no sideways scrolling, no broken links or pictures, no untranslated text. The jet engine
  leaderboard rules (portal/sql/41-lab.sql) were reviewed: one-time tickets, time floors, real-time check, staff-only
  reading, fixed search_path — no changes needed.
- Licences: the engine simulator also contains three more MIT libraries by the same author (piranha, the 2D physics
  solver, csv-io) and flex's FlexLexer.h (BSD). Their notices were missing; now all are in
  files/enginesim/THIRD-PARTY-NOTICES.txt and on the page under "Licences (all parts)".
- Engine simulator reliability:
  - Start counts cranking time in simulated seconds, so on slow devices the starter no longer gives up too early
    (the Merlin could stay dead on a slow computer).
  - The engine no longer waits for a sound channel that has stopped playing (it then runs on the clock), so it
    cannot freeze when the browser pauses audio.
  - Watchdog: if the engine stops answering for 4 seconds, the page restarts it by itself with the same engine.
  - A crash inside the engine program now shows a message instead of a frozen page.
  - The speedometer and charts no longer try to draw before the page is laid out (an error seen on phones).
- Accessibility: the six measurement charts have names for screen readers; jet engine warning lamps are a little larger
  on phones.
- Tests: check_enginesim.py now also tests the watchdog and judges the Merlin start by simulated time.
- Check: kegeyliqm.uz/lab/engine/ → "Licences (all parts)" lists 5 projects; start the Merlin: it catches after a few
  seconds even on a slow computer.

## 2026-12-08: "Careers in space" page (space/careers/)
- New page in the Space corner (big card on space/), 4 languages: Uzbekistan's space sector in 4 facts (Uzbekcosmos),
  a 6-question "which space career fits you?" quiz (top 3 matches, kept on the device), 7 career cards with a school
  subject filter (what they do, skills, where to study in Uzbekistan, majors abroad, a page on our site to try it).
- Programme finder: the real programmes for these careers (aviation, space and aerospace technologies, astronomy,
  physics, geodesy & geoinformatics, meteorology, AI, telecoms, mechatronics) with grant/contract pass scores and
  places, exam subjects and a "Karakalpakstan only" switch. Read at build time from portal/data/uni-<year>.json, so it
  updates with the Universities tab each August.
- "Path to space" from grade 9 with links to olympiads, STEM lab, certificates, DTM and GPA calculators, scholarships,
  counsellor; "Start learning now" links (NASA Space Apps, Uzbekcosmos, ESA, NASA).
- Check: kegeyliqm.uz/space/careers/ → take the quiz, tap a programme in a career card.

## 2026-12-08: Library: new import wizard and covers tool
- **Import** (portal → Kitapxana → Import) is now 3 steps: 1) drop an Excel / CSV file or paste a table (column names
  in Karakalpak, Uzbek, Russian or English); 2) check every row before saving: **New**, **Update** (a book already
  there by ISBN or title + author: shows exactly what changes, e.g. copies 2 → 40), **Similar** (choose "add as new" or
  "update that book"), **Problem** (no title, wrong number, twice in the list, fewer copies than given out) and
  **No change**. Cells can be edited in the table; rows can be left out. "Fill in from ISBN" takes missing title,
  author, publisher, year and cover from Open Library (filled cells are marked); 3) save, with a summary.
- **Undo import**: every import can be undone (on the last screen or in "Recent imports"): new books that were never
  lent are deleted, updated books go back to how they were.
- **Covers** (new button): a meter shows how many books have a cover in our storage, an Open Library link, or none.
  "Upload photos": drop many photos at once; each is matched to its book by file name (ISBN, inventory number or
  title), unmatched ones can be picked by hand; option to replace existing covers. "By ISBN": copies Open Library
  covers into our own storage (Cloudflare R2). The import can do this by itself after saving (switch on by default).
- **To switch it on:** run `portal/sql/44-library-import.sql` in the Supabase SQL Editor (safe to run twice).
- Check: portal → Kitapxana → Import / Muqabalar. Tests: `sh portal/tests/run.sh` (rls/44), `python3 portal/tests/ui/check_library.py`.
## 2026-12-09: School psychologist in the portal (psych.html)
- New "Psixolog / Psychologist" item in the portal menu (heart icon), for every student and teacher.
- Students: see who the psychologist is (name, room, a short hello) and a red "if it is urgent" line (go to an adult
  now; ambulance 103, police 102). **Book a talk**: pick a free time, optionally write the topic; at most 2 upcoming
  talks; cancel your own. **Ask a question**: anonymous by default (the psychologist does not see who wrote it) or
  with your name; the answer appears on the same page and as a notice. **Surveys**: answer open surveys for your grade
  once; any question can be skipped.
- Psychologist (a teacher account the admin names): **Talks**: add free times (several times a day, repeated for up to
  12 weeks), see who booked and why, cancel with a reason, mark past talks "took place" / "did not come".
  **Question box**: answer or hide. **Private notes** per pupil (topic, text, "see again on" date, earlier notes);
  only the writer can read them: not the admin, not the director, not another psychologist. **Surveys**: build them
  (scale 1–5, choice, free text), or start from the ready "Mood and studies" template; choose grades, anonymous or
  named, a closing date; open (pupils of those grades get a notice); results with averages, bars, by class, free-text
  answers, Excel. In anonymous surveys a class with fewer than 3 answers is never shown separately.
  **Totals**: talks held, different students, by month, by grade, questions, survey answers (handy for reports).
- Admin: names the psychologist (teacher accounts only, so the admin can never read notes) and sees the totals: never
  names, questions or notes.
- Telegram notices never contain a pupil's name or what they wrote, only "new booking" + time, "new question",
  "the psychologist answered".
- Database: `portal/sql/43-psych.sql` (new tables psy_*; rules in the database). Security tests:
  `portal/tests/rls/43-psych.sql`. Page test: `python3 portal/tests/ui/check_psych.py`.
- Note: anyone who logs in to the Supabase dashboard itself can read every table, these rules protect against
  portal users. Keep the Supabase password to the admin only.
- **How to switch it on:** (1) Supabase → SQL Editor → paste `portal/sql/43-psych.sql` → Run. (2) Redeploy the notify
  function (`portal/functions/notify`) so Telegram shows the new headings (without it they still arrive as "🔔 Portal").
  (3) Portal → Psychologist → "Psychologist" tab → type the psychologist's name → add.
- **How to check:** log in as the psychologist → "Add free times" for tomorrow 14:00, 14:40. Log in as a student →
  Psychologist → the times are there → book one; ask an anonymous question. Back as the psychologist: the booking
  shows the student's name; the question shows "Anonymous". Log in as the admin: the Psychologist page shows only
  totals and the staff tab, no names.

## 2026-12-08: "The Aral Sea from space" page (space/aral/)
- New page in the Space corner (also a big card on space/): NASA satellite pictures of the Aral Sea for 1989 and every
  August 2000–2026, all on the same map frame (photos/space/aral/, 28 JPEGs, 2.4 MB, loaded only when shown).
- Compare two years with a drag line (mouse, finger or arrow keys), swap button, the 1960 shoreline (yellow dashes)
  and names (Kegeyli "we are here", Nukus, Muynak, North Aral, Aralkum, Amu Darya delta) that can be switched off.
- Time-lapse with Play/Pause, speed and a year slider; water counted in each picture with a bar chart (tap a bar to
  jump to that year); key figures, a 1960–2020 story, why it matters, what is being done; "Which year?" game.
- 1989 is NASA's Landsat mosaic (sea area only, the rest greyed); the water counts are a computer estimate and are
  explained as such on the page. Data/notes at the top of `_src/spacearal.py`.
- Check: kegeyliqm.uz/space/aral/ → drag the line, press Play, play the game.
## 2026-12-08: Engine simulator polish: 20 engines, aircraft engines start, phone tuning (lab/engine/)
- Start now keeps the starter turning until the engine catches (max 12 s), like a real starter. The big aircraft
  engines need several seconds: Radial-9 and Rolls-Royce Merlin V12 (27 L) are now in the list.
- Two engines from the older script format added: BMW M52B28 (I6) and Chevrolet 454 big-block (V8), loaded with a
  default car. Fixed a crash when switching to one of them after another engine (the script compiler kept the old
  car and gearbox; found with a memory checker).
- Phones: weak devices start at 75 % physics quality and the quality reached is remembered for the next visit; the
  engine and sound pause when the tab is hidden or the phone is locked (no battery used); the quality never drops
  below what the engine needs to keep running.
- Check: kegeyliqm.uz/lab/engine/ → pick "Rolls-Royce Merlin" → Start: it cranks for a few seconds, then runs; pick
  "BMW M52B28" after another engine: it starts. Test: `python3 portal/tests/ui/check_enginesim.py`.

## 2026-12-08: Library catalogue on the public website (library/)
- New page kegeyliqm.uz/library/ (4 languages), in the Students menu after Chat, and in the footer.
- Anyone can search the books (title, author, ISBN; works without typing ı, ǵ, ú…), filter by category, language and
  grade, show only free books, sort, and open a book (cover, details, free copies). Totals on top: books, copies, free now.
- It reads the portal library live (`lib_public_list()` from sql/42): when the librarian adds or gives out a book, the
  website shows it at once. It never shows who has a book.
- "Ask in the portal" opens the same book in the portal, where students press "Keep it for me". A book can be shared
  with a link (library/?b=<id>).
- No new SQL to run.
- Check: kegeyliqm.uz/library/. Test: `python3 _src/build.py` then `python3 portal/tests/ui/check_library_site.py`.
## 2026-12-08: Engine simulator: measurement panels like an engine lab (lab/engine/)
- New "Engine measurements" section under the simulator, 4 languages, dark oscilloscope style:
  P–V diagram (pressure–volume loop of cylinder 1; its area is the work per cycle), cylinder pressure over the
  720° cycle with the four strokes marked and the intake/exhaust valve lift, gas flow in and out of the cylinder,
  dyno power and torque curves with the peak values (full throttle + "Dyno"; "Clear" button), firing order (found
  from the simulation, cylinders light up as they fire), gas temperature in every cylinder, and air:fuel ratio,
  exhaust O₂, ignition advance, fuel flow now (L/h) and fuel used (with reset).
- bridge.cpp: samples cylinder 1 every 2nd physics step like the desktop app's oscilloscopes (es_scope), logs every
  ignition (es_fires), plus es_afr / es_o2 / es_fuel_l / es_timing_deg. WebAssembly rebuilt.
- Check: kegeyliqm.uz/lab/engine/ → Start → scroll to "Engine measurements": the P–V loop and pressure curve move;
  hold R and press "Dyno" to draw the power curve. Test: `python3 portal/tests/ui/check_enginesim.py`.

## 2026-12-08: GPA calculator (abroad/gpa/)
- New "GPA" tab in the Study abroad section (also in the footer): kegeyliqm.uz/abroad/gpa/, in all 4 languages.
- Students tap the yearly grade (5, 4, 3, 2) for each subject in grades 9, 10 and 11 and see an estimated US GPA out of
  4.0: a big dial, letter grade, 5-point average, GPA for each year and overall. Scale: 5 = A (4.0), 4 = B (3.0),
  3 = C (2.0), 2 = F (0.0).
- Switches: weight by weekly hours, academic subjects only (PE and pre-conscription training are off by default).
  Subjects can be renamed, added and removed; hours are typical values students can change.
- "Copy summary" gives an English text for applications; Print; quick "average → GPA" converter; the grading scale
  table for admissions offices; notes that it is only an estimate.
- Everything stays in the student's own browser (localStorage `kqm_gpa_v1`); no database changes.
- **How to check:** open kegeyliqm.uz/abroad/gpa/, press "Fill with sample": the dial should show 3.74 (A−), grade 11
  should show 3.85. Switch the language and the labels change.
## 2026-12-08: Engine simulator: moving engine picture, smoother sound (lab/engine/)
- Sound: now played on the browser's own audio thread (files/enginesim/worklet.js), fed straight from the engine
  worker, and the engine makes exactly as much sound as is being played (about 0.15 s ahead). This removes the
  buzzing/crackling ("phone vibration" sound) that came from gaps in the old sound path. If the buffer ever runs
  dry it fades out softly instead of clicking. Old browsers without AudioWorklet still use the old path.
- New moving cross-section above the gauges, drawn from the simulation's own parts like the desktop app: cylinder
  banks (inline, V, flat/boxer, radial), pistons with rings, connecting rods, crankshaft with counterweights, intake
  (blue) and exhaust (orange) valves opening by the real cam lift, spark plug flash, gas colour by temperature and an
  orange flash when a cylinder burns. Cylinders behind the front one are drawn faded.
- bridge.cpp: new es_geom() (all positions in one array); WebAssembly rebuilt.
- Check: kegeyliqm.uz/lab/engine/ → Start: the pistons move with the engine; try the V8, the Subaru (flat) and the
  Radial-5. The sound should be steady, with no buzz. Test: `python3 portal/tests/ui/check_enginesim.py`.

## 2026-12-08: School library in the portal (library.html)
- New "Kitapxana / Library" item in the portal menu, for every student and teacher.
- Everyone: search the catalogue (title, author, ISBN, shelf; filters by category and language, "free only"), see how
  many copies are free, press "Keep it for me" / "Join the waiting list", and see "My books" (what I have, return date,
  late warning, my requests).
- Librarian (and the admin): add and edit books (type an ISBN and press "Fill in" to get title, author and cover from
  Open Library; phones with Chrome can scan the barcode), upload a cover picture, import a whole list (Excel / CSV file or
  a table pasted from Excel / Google Sheets; books already in the catalogue are skipped), give books out to pupils (from
  the school records), teachers or anyone else, take back, extend, mark lost (one copy fewer), undo within 7 days,
  answer requests, statistics (by month, most borrowed, by class, by category), download everything as Excel.
  Books that were ever lent cannot be deleted: "Write off" hides them and keeps their history.
- Notices (bell + Telegram): book given out, book ready, request declined, new request (to the librarian), and a reminder
  for late books every 3 days at 09:10.
- The admin names the librarian(s) on the "Librarians" tab (teacher accounts only). Until then requests go to the admin.
- **To switch it on:** run `portal/sql/42-library.sql` in the Supabase SQL Editor (safe to run twice). For the Telegram
  headings of the new notices, deploy the `notify` function again (without it they arrive as "🔔 Portal").
- Website visitors can't see the library yet; `lib_public_list()` (titles and free copies, no names) is ready for a
  website page later.
- Check: portal → Kitapxana. Tests: `sh portal/tests/run.sh` (security tests rls/42), `python3 portal/tests/ui/check_library.py`.
## 2026-12-08: Piston engine simulator with real engine sound (lab/engine/)
- New STEM lab page, 4 languages: AngeTheGreat's open-source engine-sim (MIT licence) running in the browser. Its C++
  physics and sound were compiled to WebAssembly (files/enginesim/, how: _src/enginesim/README.md); the page adds the
  controls. 16 engines: Subaru flat-4, Honda VTEC, Hayabusa, Audi I5, Toyota 2JZ, three V6s, GM LS V8, Ferrari V8,
  Lexus LFA V10, Ferrari F1 V12, Harley V-twin, Kohler, Honda ATV single, Radial-5.
- Start, ignition, throttle (slider and Q W E R keys like the original), gears, clutch pedal (on/off button or Shift),
  dyno (sweeps to the redline and shows torque and power), hold rpm, volume. Tachometer, speed, gear, manifold
  pressure, torque, power, clutch, physics quality. A clear message when the engine stalls (gear in without clutch).
- The engine runs in a background worker; on slow devices it lowers the physics rate by itself ("physics quality")
  so the sound keeps going. About 1.5 MB to download, only on this page.
- Short lesson "How does a four-stroke engine work?" and 4 things to try. Credit and the MIT licence text on the page.
- STEM lab hub: new "Piston engine" card.
- Check: kegeyliqm.uz/lab/engine/ → wait for "Ready" → Start → move the throttle (sound needs a tap/click first).
  Test: `python3 portal/tests/ui/check_enginesim.py` (needs a build).
## 2026-12-08: Space corner split into pages; new "See the space station" page with pass times
- space/ is now a hub: "at a glance" tiles (Moon, this evening, next ISS pass over Kegeyli, next sky event), cards to
  the pages, students' observations and links. Pages: space/iss/, space/tonight/, space/picture/ (with previous/next
  day), space/star-map/ (opens straight away), space/events/ (now 12 months, plus Cosmonautics Day, first Moon step,
  World Space Week). Every page has a row of links to the others; the menu item stays lit on all of them.
- space/iss/: the next time the International Space Station can be seen from Kegeyli with a live countdown, the
  3 moments (appears / highest / disappears, time, direction, height), how long and how bright, its path drawn on a
  sky dome, "Add to calendar" (.ics with a 10-minute reminder) and "Share on Telegram". Below: every pass for 10 days
  (tap one to see it; daylight/shadow passes behind a tick box), how to watch, why not every night, and the live map.
  Orbit maths: SGP4 (satellite.js, files/vendor/satellite.min.js) on CelesTrak orbit data, checked against skyfield
  to within 1 second.
- Check: kegeyliqm.uz/space/ → "See the space station". Test: `node portal/tests/unit/space_test.js`.

## 2026-12-08: New "Space corner" page (space/), in the Students menu next to Games
- Tonight over Kegeyli: the Moon (drawn as it looks, % lit, moonrise/moonset, next full and new moon), sunrise and
  sunset, when the sky is fully dark, and which planets are up in the evening or before dawn (direction and height).
  Today / Tomorrow buttons and a date box. All worked out in the browser for Kegeyli, Tashkent time.
- NASA's space picture of the day (kept on the phone for the day). Uses the free key `APOD_KEY` in `_src/space.py`;
  "DEMO_KEY" works, a personal key from api.nasa.gov (free, name + e-mail) gives a bigger limit.
- Where the International Space Station is now: live map (every 5 s) with day/night, its path, height, speed and
  distance from Kegeyli; says when it is above our horizon.
- Star map (VirtualSky, loads only when the button is pressed), coming sky events for 4 months (new/full moons,
  seasons, meteor showers with a note on moonlight), students' observations (add them to `OBS` in `_src/space.py`,
  photos in photos/space/) and "Learn more" links.
- Check: kegeyliqm.uz/space/ and Students menu → Kosmos. Test: `node portal/tests/unit/space_test.js`.

## 2026-12-08: Jet engine throttle right under the engine
- The throttle slider moved from the control panel to just below the engine picture, so you can see the engine
  react while you move it. Everything else stays where it was.
- Check: kegeyliqm.uz/lab/jet-engine/: the throttle is the first thing under the picture.

## 2026-12-08: Jet engine simulator looks like a real engine; it lives only in the STEM lab
- New picture, drawn like a museum cutaway: the bottom half is the metal skin (bolted flanges, gearbox, fuel pipe,
  nozzle petals), the top half is cut open: inlet lip and spinner, 8 compressor stages (turning blades and fixed
  vanes on their disks), the combustion chamber with fuel nozzle, igniter spark, air holes and flame, 2 glowing
  turbine stages, exhaust cone, afterburner spray ring and flame holders, and a nozzle that opens with the
  afterburner. Cold air is blue, hot gas orange; the skin glows when hot; shock diamonds in the afterburner flame.
  Labels point into the engine. Works in light and dark mode and on phones (warning lamps move under the picture).
- The simulator card is removed from the Games page; it is in the STEM lab (lab/). The old games/jet-engine/ address
  still forwards to lab/jet-engine/.
- Check: kegeyliqm.uz/lab/jet-engine/ → Start, throttle up, Afterburner. kegeyliqm.uz/games/ has no jet engine card.
  Tests: `node portal/tests/unit/jet_test.js`, `python3 portal/tests/ui/check_jet.py` (needs a build).

## 2026-12-08: STEM lab: Electric circuits (lab/circuit/)
- New simulator in the STEM lab (the "Elektr shınjırı" card is now live): place batteries, bulbs, switches, resistors and
  wires on a board; the circuit is solved live. Bulbs glow by power, moving dots show the current, every part shows
  V, I, R, P and the Ohm's law working; sliders change voltage (1.5–12 V) and resistance. Bulbs burn out above 4 W,
  a wire across a battery shows a short-circuit warning. Ready-made simple / series / parallel circuits. All 4 languages.
- 7 missions that check themselves (light a bulb, switch, series, parallel, 0.15 A target, burn-out, short circuit),
  progress kept on the device (no leaderboard yet: that needs a database change to portal/sql/41-lab.sql).
- "Predict, then test": currents are hidden, the student types the total current, then sees how close it was.
- Check: open kegeyliqm.uz/lab/circuit/ on a phone, try the three ready-made circuits, tap a switch, finish mission 1.
  Physics test: `node portal/tests/unit/circuit_test.js`. Ask a physics teacher to check the Karakalpak terms (`T` in `_src/circuit.py`).

## 2026-12-08: Lab equipment page (lab/equipment/)
- New page inside the STEM lab, 4 languages: a catalogue of the lab's real equipment. Each device has a photo,
  a category, a short description and "Details" with what's inside, what you learn, how to use it and safety.
  Category buttons and a search box filter the list; a link like lab/equipment/#slug opens that device.
  Side boxes: general lab rules, who to ask for a device, links to the simulators. The lab hub (lab/) has a new
  "Lab equipment" card.
- First device: the Keyestudio wooden Arduino kit (photo in photos/stemlab/).
- To add a device: copy a block in `ITEMS` in `_src/stemlab.py`, put its photo in `photos/stemlab/`.
- Check: kegeyliqm.uz/lab/ → "See the equipment" → press "Details" on the kit; type "zzz" in search: "Nothing found".

## 2026-12-08: STEM lab section + jet engine missions with a leaderboard
- New page "STEM laboratoriya" (lab/, Oqıwshılarǵa menu and footer): the jet engine simulator plus cards for
  simulators still to come (rocket, circuits, pendulum, acids & bases). The simulator moved to lab/jet-engine/;
  the old address games/jet-engine/ forwards there, and the Games page card points to it.
- 3 missions in the simulator, timed, with a weekly / all-time leaderboard (name + class, no login, like the
  Maths sprint): Smooth full power (mechanical, no surge), Thrust targets (computer), Thrust targets: hard.
  During a mission the fuel-control choice is locked. Fake times are refused by the database (portal/sql/41-lab.sql:
  a one-time ticket per mission, the time must fit the real time passed and be above the fastest possible).
- Check: run portal/sql/41-lab.sql in the Supabase SQL Editor, then `notify pgrst, 'reload schema';`. Open
  kegeyliqm.uz/lab/ → Reaktiv dvigatel → Missiyalar → pick one → Baslaw. Tests: `sh portal/tests/run.sh` (rls/41),
  `python3 portal/tests/ui/check_jet.py` (needs a build).

## 2026-12-08: New game: Biology: cells & body (games/bio/)
- Website → Games: a new biology game. A part's name appears (or, from the 4th question, sometimes its job) and the
  player taps that part on a drawn diagram within 60 seconds. Three diagrams: animal cell (11 parts), plant cell
  (10 parts), human body (13 organs). A wrong tap makes the right part glow green.
- "Explore & learn" under the game: tap any part (or its name in the list) to see its name and job, show numbers on the
  picture, and "Play this diagram". All 4 languages.
- Shared quiz engine (`_src/quizkit.py`): a question can now draw its own answers (finds them by `data-i`), show the
  right answer after a mistake (`reveal`), wait longer (`wait`) and switch off the 1–4 keys (`nokeys`). The other
  quiz games work as before.
- Leaderboard: run `portal/sql/41-game-bio.sql` once in the Supabase SQL Editor (safe to run twice). Until then the
  game works and keeps the best score on the player's device only.
- Ask a biology teacher to check the Karakalpak names (`P` in `_src/gamebio.py`).
- Check: open kegeyliqm.uz/games/bio/ on a phone, play each diagram; in Explore, tap parts and switch tabs.
## 2026-12-08: Jet engine simulator (games/jet-engine/)
- New page in Games (Oyınlar), 4 languages: an animated turbojet cut in half (compressor, combustor, turbine,
  nozzle, exhaust), 6 gauges (speed, gas temperature, thrust, fuel flow, tank, specific fuel use), warning lamps,
  a 30-second chart, optional engine sound.
- Controls: Start, Shut down, Reset, throttle (keyboard ↑ ↓, S, X), afterburner, computer (FADEC) or mechanical
  fuel control, starter cut-out speed.
- 5 experiments with a "Set up" button (normal start, hung start, surge, afterburner and fuel, efficiency) and a
  short lesson "How does a jet engine work?" with words to know.
- Our own simplified teaching model (rounded numbers), runs fully in the browser; no database.
- Check: kegeyliqm.uz/games/jet-engine/ → Start, wait for idle, move the throttle. Experiment 3 with mechanical
  control should bang (surge). Tests: `node portal/tests/unit/jet_test.js`, `python3 portal/tests/ui/check_jet.py`.

## 2026-12-08: Blog category buttons no longer overlap on phones
- Website blog page: the category buttons (Hámmesi, Mektep turmısı, Shet elde oqıw, …) were squeezed into each other
  on narrow screens. Now each keeps its full width and the row scrolls sideways with a finger.
- Check: open kegeyliqm.uz/blog/ on a phone: the buttons are readable and swipe left/right.

## 2026-12-08: Chat icon always visible
- Portal top bar: a 💬 chat icon next to the bell on every page, with a red number of unread messages (checked when
  the page opens, every minute and when you come back to the tab). On phones the chat sits in the bottom bar instead
  (4th place, with the same number), because the top bar has no room.
- Chat: class rooms listed in number order (5-A … 11-B).
- Check: open any portal page: the chat icon is left of the bell; on a phone, "Chat" is in the bottom bar.
  Tests: `python3 portal/tests/ui/check_chat.py`, `check_pages.py`.

## 2026-12-08: Student chat (portal/chat.html)
- New "Chat" page in the portal (and "Oqıwshılar chatı" in the website's Oqıwshılarǵa menu, which opens it).
  Rooms: one per class (its students + class teacher), 5 school-wide topic rooms (Free talk, Lessons, Olympiads,
  IELTS/SAT, Universities), and private chats between two students.
- Safety: private chats only student ↔ student (teachers/staff cannot start one with a student); the admin can open
  private chats for safety but not write in them (students are told on the page); block a student; Report button
  (3 reports hide a message, the admin is told at once); phone numbers / rude words / more than 2 links refused;
  8 messages per 30 seconds at most.
- Moderators: the admin everywhere, class teachers in their class room, any teacher in topic rooms: delete, hide,
  mute a student (hours), "Reports" list. Messages are kept until deleted (`chat_cleanup(days)` exists, not scheduled).
- New messages appear live (Supabase Realtime) and are also checked every 8 seconds; unread counts per room.
- Check: run portal/sql/40-chat.sql in the Supabase SQL Editor, then `notify pgrst, 'reload schema';`. Open
  portal → Chat: your class room and the topic rooms are listed. Tests: `sh portal/tests/run.sh` (rls/40, 29 checks),
  `python3 portal/tests/ui/check_chat.py`.

## 2026-12-08: Blog page is calmer: "What is a blog and why write?" has its own page
- The long explainer (what a blog is, why write, how it works, tips, rules) no longer opens on kegeyliqm.uz/blog/.
  The blog page now shows only one small link "📖 Blog degen ne hám nege jazıw kerek? →", and the posts come right after.
- The text moved to its own page kegeyliqm.uz/blog/about/ (4 languages), with "Write for the blog" and
  "Back to the school blog" buttons and a breadcrumb back to the blog.
- How to check: open kegeyliqm.uz/blog/ — just the link, then the posts; click it — the full explainer opens.

## 2026-12-08: Forum on the public website (kegeyliqm.uz/forum/)
- New page forum/ in 4 languages, in the menu under Students (the menu and footer used to open the portal forum).
  It shows the same topics and answers as the portal forum, live: categories, search, sort (active / new / most
  answers), topic pages with the teacher's best answer right under the question, likes and a Report button.
- Anyone can start a topic or answer there without signing in: they type a name and (optionally) a class. These
  posts show "website guest" in both places. Teachers answer and mark the best answer in the portal as before.
- Safety (portal/sql/38-forum-public.sql): per-device limits (3 topics and 10 answers an hour, 120 for the whole
  site), at most 2 links, no phone numbers, a rude-word filter; 3 reports hide a post and admins get a Telegram/
  portal notice ("forum_hidden"). News-type categories stay teachers-only.
- Admin switch on the portal forum home: "Shown at once" / "Checked first" (hidden until a teacher presses Unhide) /
  "Read only".
- Check: run sql/38 in the Supabase SQL Editor, then `notify pgrst, 'reload schema';`. Open kegeyliqm.uz/forum/,
  write an answer with an invented name, see it in portal/forum.html with the "website guest" label.
  Tests: `sh portal/tests/run.sh` (rls/38), `python3 portal/tests/ui/check_forum_site.py` (needs a build).

## 2026-12-08: "Mektep blogı" only in the "Oqıwshılarǵa" menu
- The blog link was in two menus (Mektep and Oqıwshılarǵa); now only in Oqıwshılarǵa. Footer unchanged.
- Check: open kegeyliqm.uz, open the Mektep menu (no blog), then Oqıwshılarǵa (blog is there).

## 2026-12-08: Blog posts appear on the website at once
- portal/sql/39-blog-instant.sql: when an author presses "Publish", the post goes on the website straight away
  with their name and class (no teacher check first). Drafts stay drafts. A post a teacher hid does not come back
  by itself after editing; it waits for a teacher.
- The admins and the author's class teacher get a notice "New blog post published" (portal + Telegram), so they can
  hide a post if needed.
- Admin switch in the portal: Blog → Review → "When do posts appear on the website?" At once / After a teacher checks.
- Check: run sql/39 in the Supabase SQL Editor, then `notify pgrst, 'reload schema';`. Write a post as a student:
  the button says "Publish" and the post is on kegeyliqm.uz/blog/ right away.
  Tests: `sh portal/tests/run.sh` (rls/39), `python3 portal/tests/ui/check_blog.py`.

## 2026-12-08: Blog editor: "title needed" although a title was written
- Cause: the hint in the text box said (in Karakalpak) "put ## for the title", so people wrote `## My title` in the
  text and left the title box empty; and the empty title box's big grey hint looked like a real title.
- Now: the hint says "## for a section heading"; the title box has a "Title" label and a pale hint; if the title box
  is empty and the text starts with `## something`, that line becomes the title (with a message to check it);
  otherwise the title box turns red and gets the cursor.
- Check: portal → Blog → Write, leave the title empty, type `## Test` as the first line, press Save draft.
  Test: `python3 portal/tests/ui/check_blog.py`.

## 2026-12-08: Blog page explains itself and invites people to write
- kegeyliqm.uz/blog/ now starts with "What is a blog and why write one?" in 4 languages: what a blog is, six reasons
  (writing skills, university essays and portfolio, language practice, sharing knowledge, showing achievements,
  for teachers), how it works in 3 steps, tips for a good post, the rules, and a "Write for the blog" button.
  Readers can fold it; it stays folded on their device. Not shown on a single post.
- Check: open kegeyliqm.uz/blog/, fold the section, reload: it stays folded. Test: `python3 portal/tests/ui/check_blog_site.py`.

## 2026-12-08: School blog (portal + website)
- **Portal → Blog** (`portal/blog.html`): everyone in the portal (students, teachers, staff) can write posts.
  Editor with a formatting toolbar (headings, bold, lists, quotes, links, pictures, YouTube), **live preview**,
  word count and reading time, **autosave on the device** (with "bring it back"), cover picture, category, tags,
  language. Pictures are made smaller and stored publicly in Cloudflare (folder `blog`, pictures only, 8 MB).
- **Approval**: a student's post goes public only after the admin or the student's **class teacher** approves it;
  staff posts are approved by the admin (the admin may publish their own). "Return for changes" needs a note the
  author sees. Editing a published post sends it back for review. Telegram/portal notifications for new posts,
  approvals, returns and new comments.
- **Website → Mektep blogı** (`kegeyliqm.uz/blog/`, 4 languages, in the "Students" and "School" menus): approved posts
  appear at once (read live, no rebuild). Featured post, categories with counts, search, tags, sort (newest / most liked /
  most read), "show more". Post page: reading progress bar, author with class, likes (once per browser), share
  (Telegram, Facebook, copy link), **comments that staff approve** before they show, related posts.
  The home page shows the 3 latest posts.
- Safety: posts are Markdown shown by `blog-core.js`, which escapes everything (no HTML or scripts from a post);
  pictures only from the school's own storage; YouTube through the privacy-friendly player.
- **To do on the live site**: merge, run `portal/sql/37-blog.sql` in the Supabase SQL Editor (safe to run twice),
  redeploy the `files` and `notify` Edge Functions.
- Check: Portal → Blog → Write a post → Send for review; as admin → To review → Approve; then kegeyliqm.uz/blog/.
  Tests: `sh portal/tests/run.sh` (sql/37: 26 checks), `node portal/tests/unit/blog_test.js`,
  `python3 portal/tests/ui/check_blog.py`, `python3 portal/tests/ui/check_blog_site.py` (after `python3 _src/build.py`).

## 2026-12-08: Portal check-up (every page opened with real data) and fixes
- **Universities**: the Overview, student lists, "to check" and the dashboard card count only **current pupils**.
  The 52 graduates' results imported from Notion stay in the **Report** (history) and on the graduate's own page.
  The Report now counts **Grant / Contract / Quota** (tiles, per university, Excel column) and shows graduates' last class.
- **Student page of a graduate**: a "Graduated · year" card with university, programme, Grant/Contract/Quota, DTM,
  last class, class teacher and what they do now; the raw import text is no longer shown.
- **Portal search (Ctrl+K)**: graduates show "11-A · Graduated 2026"; current pupils come first.
- **No sideways scrolling**: Certificate tracker at 1100–1440 px, Files (hidden radio buttons), Certificate desk
  (its chart styles used the class name `.bar`, which squeezed the portal's top bar).
- **Students page on phones**: filters fold behind a "Filters" button with a count. "Information incomplete" no longer
  counts a missing portal account.
- Tests: `check_tasks.py` intercepted `supabase-js@2` but pages load `@2.120.0`, so it ran without its sample data — fixed.
- Checked and fine: no JavaScript errors on any page, all pages have their data within 1–3 s, buttons/fields/images have
  names for screen readers.
- Check: Universities → Overview shows 0 to check (no current applications yet); Report 2026 shows Grant 21 · Contract 21 · Quota 8.

## 2026-12-08: Students page: graduates view, summary tiles, missing information, birthdays, documents
- **Status tabs** (Studying · Graduated · Transferred · All) with counts, instead of a status drop-down.
- **Summary tiles** above the list that follow the filters: students (girls/boys bar), with certificates, with a portal
  account, information incomplete. For graduates: went to university, Grant, Contract, Quota, studying now.
  **Click a tile to show only those students**; click again (or "Clear filters") to undo.
- **Graduates view**: last class (11-A…), graduation year filter, result badge (Grant / Contract / Quota / Not admitted),
  university and DTM score, what they do now. Newest graduates first.
- **Missing information filter** (no phone, no parent phone, no birth date, no certificate, no account, gender not set);
  the row says what is missing. Private details are judged only where you may see them (admin: all; class teacher: own class).
- **Gender filter**, coloured initials (girls/boys), **Birthdays** window (next 30 days, dot = this week).
- **Filters are remembered** in this browser (status, year, class, gender, missing, sort).
- **CSV** now also has gender, graduation year, result, university, programme, DTM, now, class teacher, missing information.
- **Student page → Personal → Documents**: spravka, mandat, kvota, application, shahodatnama, certificate. The admin adds
  (PDFs and photos are made smaller first), opens and deletes; the class teacher sees the list. Files stay in Cloudflare R2.
- Data: the 141 graduates now all have a graduation year, last class and class teacher, gender, and (100 of them)
  what they do now, from the Notion graduates database.
- Check: Students → "Graduated" tab → click "Grant". Tests: `python3 portal/tests/ui/check_students.py`.

## 2026-12-08: Import graduates of past years (Notion "Pitkeriwshiler")
- **New database function `import_graduates()`** (portal/sql/36): an admin can add former pupils as
  "graduated" without putting them into a class of this school year (the normal "admit" only does that).
  Each one carries an import key, so running the same import twice adds nobody again.
- Already imported from Notion for the 47 graduates who were in the portal: phones, parent phone, birth date
  (private details), 26 certificates, 18 universities and 44 admission results (Universities → applications).
  Certificates from Notion have no date; their note says so.
- Check: `sh portal/tests/run.sh` (sql/36: 6 checks). In the portal: Students → status "Graduated".

## 2026-12-08: Student documents (for the graduates import)
- **New table `student_documents`** (portal/sql/35): papers about a student kept in Cloudflare R2 — spravka,
  mandat, kvota, application, shahodatnama, certificate. Admins and the student's head teacher can see them;
  only admins can delete. Passport/ID numbers, STIR and ID scans are deliberately **not** kept here.
- **Files function**: new folder `student-docs` that only admins can upload to, and only the uploader or an
  admin can open (not other teachers, not the student).
- To do on the live site: run `portal/sql/35-student-documents.sql` in the Supabase SQL Editor (safe to run
  twice) and redeploy the `files` Edge Function.
- Check: `sh portal/tests/run.sh` (sql/35 checks) and `node --experimental-strip-types
  portal/tests/functions/files_test.mjs` (8 checks).

## 2026-12-08: Certificate tracker report: "All time" and "Custom period"
- The Report tab (esabat) had only Month and School year. Now also:
  - **All time**: every certificate ever recorded, with a **by school year** table (certificates, students,
    national / international, levels, change from the year before). No "compared with the period before" here.
  - **Custom period**: any From–To dates, compared with the same length of time just before it; periods longer
    than about 7 months also get the by-school-year table.
- Excel and Print work for all four; the all-time Excel has an extra "By school year" sheet.
- Check: Certificate tracker → Report → All time: the first number is every certificate in the portal.

## 2026-12-08: Certificate tracker: Universities tab (where can a student study?)
- **New tab "Universities".** For a student, every direction of the 2026 admission (5,747 directions,
  106 universities) is scored with **its own two subjects** and the student's real certificates, then compared with
  last year's grant and contract pass scores: "enough already" (green, with the points to spare), "+N on the test"
  (yellow: still possible with the test) or "out of reach". Best options first.
- Filters: their field / all fields (other fields may score better with the same certificates), form of study,
  language (incl. Karakalpak groups), region, search; compare with certificates + test, or with their target.
  **Any score** mode: type a score (and subjects) to see every direction it would have reached, for any pupil.
  Excel of the list. From a student in the DTM tab, "Universities →" opens their list.
- **Official data only**, from the testing agency (Bilim va malakalarni baholash agentligi): the 2026 pass scores
  (data.egov.uz, open dataset 4-007-0006) and the 2026/2027 "Fanlar majmuasi" (subjects of each direction).
  Not from oliygoh.uz: its terms forbid copying its data with scripts. 25 directions not in the official
  subjects list are left out. Creative-exam directions are not shown (their points can't be counted).
- Check: Certificate tracker → Universities → a student with maths A+ and IELTS 6.5 shows Maths + English
  directions with "enough" for a grant where the 2026 grant score was 167 or less.

## 2026-12-08: DTM points: fix: compulsory subjects get the full 11 for any certificate
- **Mistake fixed:** for the compulsory subjects (mother tongue, maths, history) any valid certificate, even C,
  gives the full 11 points. Before, a score below 65 was counted in proportion (e.g. 58 gave 9.82). The
  proportional rule now applies only to the 1st and 2nd subjects. Mock-test forecasts follow the same rule.
- Check: DTM points → a student with history C 49.5 as 1st subject shows 70.8/93 there and 11/11 for
  compulsory history. "How points are counted" explains the rule.

## 2026-12-08: DTM points: printed report for the director
- **Print report** button: an A4 landscape sheet in Times New Roman with the school name, date, admission date
  and target; the summary numbers; the by-class table; every student shown (with the 5 places, total, target
  and next step); the rules in one line; lines to sign for the school counsellor and the director.
  It prints what is on screen (grade, search, sort).
- Phone: the tab's controls stack neatly; checked to fit with everything open.
- Every DTM label checked in all 4 languages (a test fails if one is missing); English says "1 student".
- Check: DTM points → Print report → "Save as PDF" in the print window.

## 2026-12-08: DTM points: forecast from mock tests, copy for parents, closest to target
- **Forecast from mock tests:** where a student has no (or a low) certificate but writes mock tests in a
  preparation group, the average of the last two mocks is read like a certificate score (65%+ = full points).
  The row shows "~115 with mocks", the bar shows the extra part striped, the details list it per subject.
  A weaker mock never lowers an existing certificate. A rough guide only. Also in Excel.
- **Copy for parents:** in a student's details, one tap copies a short plain-text summary (points per place,
  target, next step, forecast) to paste into Telegram.
- **Sort "Closest to target":** students who need the fewest points first; those who reached it last.
- Check: a student in a group with mocks of 66% and 74% in a subject without a certificate shows the forecast.
  "Copy for parents" then paste into any chat.

## 2026-12-08: DTM points: targets by field, next-step status, filters, by class
- **Targets by field** (e.g. Maths + Physics 165, Biology + Chemistry 170): each student is measured against their
  own field's target; empty = the general target. Saved on this device.
- **Next step shows what is already happening:** "Registered · exam 28.12.2026", "In group: Fizika A" or
  "Preparing". If nothing is, a **Register** button marks the student registered in that subject (with Undo).
- **Quick filters:** All · Below target · Reached · Expire before admission, with counts.
- **By class:** students with a field, average guaranteed points, reached / below target, expiring certificates.
- Check: DTM points → Targets by field → set Maths + Physics to 100: those students show "Target reached (100)",
  others keep 150. Clear the box to go back.

## 2026-12-08: DTM points: target, "what if", where to focus, parent sheet
- **Target** (150 to start; e.g. last year's grant score; remembered): every bar has a target line, each student
  shows "target reached" or how many more points are needed and what share of the remaining test that is, and
  the **fewest correct answers** that would do it (e.g. "Physics 22/30"). Red when it can't be reached on the
  test alone.
- **What if…** (in each student's details): try another field and/or an imagined certificate ("62", "B+", "B2",
  or "6.5" for IELTS) and see the new total and the difference at once. Nothing is saved.
- **Where certificates add the most points:** for the students shown, which subject's certificates would add
  the most points (new and to raise), to plan preparation groups.
- The **parent sheet** (Print in the student panel) now has the DTM points, the target and the next step.
  Excel has the target columns too.
- Rule written down: a place with certificate points keeps them; the test counts only where there is none.
- Check: DTM points → a student with 104 and target 150 shows "46 more needed · about 55% of the test left" and
  "Physics 22/30". Open them, choose Physics and type 66 in "What if…": 167, +63.

## 2026-12-08: Certificate tracker: DTM points tab (what the certificates already guarantee)
- **New tab "DTM points"** (grades 9–11). For each student with a field: how many of the 189 points the
  certificates guarantee, a bar with the 5 places of the test (1st subject 93, 2nd 63, mother tongue, maths,
  history 11 each), what is left for the test, and the **next step** that adds the most (a missing certificate,
  raising a score to 65, B1 → B2, renewing one that expires before admission).
- **Rules (2026 admission):** national certificate 65+ = full points, 46–64.9 = score ÷ 65 × full points; foreign
  language B2+ (IELTS 5.5+) = full points, B1 (IELTS 4.0–5.0) = 75 %. SAT does not count. All numbers are in one
  place, `portal/dtm-core.js` (`RULES`), to update when the rules change.
- **Admission date** (1 July by default, changeable, remembered): only certificates still valid then are counted;
  ones that expire before it are marked in red.
- Open a student: every place with the certificate used, notes (estimate when a certificate has no score),
  and **other fields** with the same certificates. Search, sort, grade filter, Excel. The student panel shows
  a short DTM summary with a link to the tab. No database change: it uses the fields already saved.
- **Tests:** `node portal/tests/unit/dtm_test.js` (21 checks of the rules) and 17 new checks in `check_certs.py`.
- Check: Certificate tracker → DTM points. A student with maths A+ and field Maths + Physics shows 104
  (93 + 11 for compulsory maths). Change the admission date to after a certificate's expiry: the points drop.

## 2026-12-08: Telegram messages go out on their own (no need to open the portal)
- **Before:** reminders (tasks, exam dates, expiring certificates, group changes) reached Telegram only when
  somebody opened the portal, so on weekends they could wait for days.
- **Now:** every 10 minutes from 07:00 to 21:59 (Tashkent) the database asks the `notify` function to send what is
  waiting. Nothing is sent at night. The call is proved with a random key the database makes for itself
  (table `cron_secrets`, readable by nobody but the server): there is no secret to copy by hand.
- **No double messages:** the function now marks each message as taken *before* sending, so when the timer and a
  browser send at the same moment, each message still goes out once.
- **Setup (once):** run `portal/sql/34-notify-cron.sql` in the Supabase SQL Editor, then redeploy the `notify` function.
- **Tests:** `node --experimental-strip-types portal/tests/functions/notify_test.mjs` (8 checks; the old function fails 6),
  and the database checks in `portal/tests/rls/34-notify-cron.sql` (7 checks).
- **Test runner repaired:** `sh portal/tests/run.sh` stopped at file 09 because two columns of `events` and one
  function were made by hand in Supabase; `portal/tests/live-columns.sql` now adds stand-ins (test only).
- Check: on a Saturday, give someone a task, don't open the portal, and see the Telegram message arrive within
  10 minutes. In Supabase → Integrations → Cron you can see the job `notify-flush` and its run history.

## 2026-12-08: Certificate tracker: Opportunities tab (who is ready, who should retake)
- **Ready to register.** Grades 9–11, students in a preparation group whose last two mock tests average at least
  the pass mark (70% to start; change it on the page, remembered on this device). **Almost ready**: the last mock is
  within 10% of it. One tap marks a student "registered" with the exam date (Undo works).
- **Retake opportunities.** Valid certificates below the top level, with the points still needed for the very next
  level, closest first; ★ marks subjects the student's field needs.
- **Level boundaries are learned from the school's own certificates** (lowest score seen at each level) and shown
  under the table, so they can be checked against the official rules. If the school has no certificate at a level
  yet, the points show "?" instead of a guess.
- Needs sql/33 for mock tests; without it the retake list still works.
- *Check:* tracker → Opportunities. Enter two mock scores for a group student, come back, see them in a list.
- Internal: the class loading moved into `loadScope()` (certs.js) so this tab reuses it.

## 2026-12-08: Certificate tracker: header and totals stay in view, crosshair, smarter search, Excel of a selection
- **Header and totals stay in view** on computer screens: subject names stick under the top bar and the
  totals row sticks to the bottom while you scroll a long list. *Check:* "Whole school", scroll down.
- **Crosshair.** The subject under the mouse (or keyboard focus) is highlighted in the header.
- **Search finds fields and classes too**: "fizika" / "physics" finds students whose field includes Physics;
  "10-a" finds that class in the whole-school view.
- **Excel of the selection.** With students ticked, Excel exports only them; otherwise everyone shown.

## 2026-12-08: Certificate tracker: gaps, parent sheet, screen readers, fresh data
- **"Needed, nobody on it" filter.** Students whose field needs a subject that nobody is preparing them for
  (no group, not preparing, not registered). The first filter chip. *Check:* turn it on in any 10–11 class.
- **Print for parents.** In a student's panel: a one-page A4 summary in Times New Roman (field, required
  subjects with status, certificates with numbers and dates, upcoming exams, groups, signature lines), in the
  portal's language. *Check:* open a student → "Print for parents".
- **Screen readers.** Every cell has a spoken label (student, subject, status, expiry, note).
- **Fresh data.** Coming back to the tab after 5 minutes or more reloads the class (others may have changed it),
  keeping your place. *Check:* leave the tracker open, change something on another device, return.

## 2026-12-08: Certificate tracker: shareable links, saved views, exam dates and notes in cells
- **The address keeps the view.** Class, filters, subject, status and sort are in the page address, so a copied
  link opens exactly the same view (a link wins over what the device remembers). *Check:* turn on a filter,
  press "Copy link", open it in another browser.
- **Saved views.** "Save this view" gives the current view a name; it appears as a gold chip for one-tap access
  (up to 12, on this device; × removes it). *Check:* choose 11-A + "No certificate", save, reload.
- **Exam date in the cell.** Registered cells show the date (✓ 20.12) instead of only ✓.
- **Teacher notes are visible.** A cell with a note has a small corner mark; hovering shows the note.

## 2026-12-08: Certificate tracker: totals, keyboard, remembered filters
- **Totals row** under the table: per subject, how many have a valid certificate, how many of those who need it
  have it, and how many are preparing (+N). Counts everyone shown, not only the first 150. Click a total to sort
  by that subject. *Check:* scroll to the bottom of any class.
- **Arrow keys** move between cells, Enter opens one. *Check:* click a cell, close it, then use the arrows.
- **Previous / next in the student panel**: ‹ › buttons and the ← → keys go through the list without closing it,
  with the position (e.g. 3/18). *Check:* open a student's panel and press →.
- **Filters are remembered** on this device (like the sort). *Check:* turn on "No certificate", reload the page.

## 2026-12-08: Certificate tracker: student panel, undo, phone cards
- **Student panel.** Click a student's name in Sertifikat baqlawı: a side panel shows the field and required
  certificates, all 12 subjects, every certificate (number, dates, file, edit, delete), groups, the next exam,
  and buttons to add a certificate or change the field. It has its own link to send to a colleague.
  *Check:* open the tracker, click any name, press Esc to close.
- **Undo.** After a quick status change (right-click a cell) or a bulk change (set field, status or teacher for
  selected students), an Undo bar appears for 12 seconds. *Check:* right-click a red cell → Preparing → Undo.
- **Phones.** Under 700 px each student is a card with subject tiles; "not needed" tiles are hidden and the page
  no longer scrolls sideways. *Check:* open the tracker on a phone.
- **Import.** Choosing "Search by name…" for a student now shows a search box with every student's name and
  class, instead of the browser's pop-up. *Check:* Import tab → a row's student list → "Search by name…".
- Test: `python3 portal/tests/ui/check_certs.py` (13 checks, invented data).

## 2026-12-08: Certificate suite (PR #51)
Import of PDFs and Excel, Data check, Report, group attendance and mock tests, dashboard cards, daily
reminders and Telegram messages (`portal/sql/33-cert-suite.sql`), home page "New certificates" wall.
