# "In their own words": short answers from teachers, shown on their profile and in the "Meet our teacher" spotlight.
# Add a teacher by the Cyrillic name used in teachers.py. Each answer is (Karakalpak, English, Uzbek, Russian).
# Leave a question out if the teacher did not answer it. The first answer given is used as the spotlight quote.
#
# Example:
# ANSWERS = {
#  "Айназаров Ажинияз": {
#   "why": ("…", "I became a teacher because…", "…", "…"),
#   "advice": ("…", "Solve one problem every day…", "…", "…"),
#  },
# }

QUESTIONS = {
 "why": ("Nege muǵallim boldıńız?", "Why did you become a teacher?", "Nega o‘qituvchi bo‘ldingiz?", "Почему вы стали учителем?"),
 "love": ("Pánińizdiń qaysı tárepin eń jaqsı kóresiz?", "What do you love most about your subject?", "Faningizning qaysi jihatini eng yaxshi ko‘rasiz?", "Что вы больше всего любите в своём предмете?"),
 "advice": ("Oqıwshılarǵa bir másláhát", "One piece of advice for students", "O‘quvchilarga bitta maslahat", "Один совет ученикам"),
 "proud": ("Eń maqtanıshlı waqıyańız", "Your proudest moment as a teacher", "Eng faxrli lahzangiz", "Момент, которым вы гордитесь"),
 "book": ("Usınatuǵın kitap", "A book you recommend", "Tavsiya qiladigan kitob", "Книга, которую вы советуете"),
}

ANSWERS = {
}

H = ("Óz sózleri menen", "In their own words", "O‘z so‘zlari bilan", "Своими словами")


def has(cy):
    return bool(ANSWERS.get(cy))


def quote(cy, i):
    a = ANSWERS.get(cy) or {}
    for k in ("advice", "why", "love", "proud"):
        if k in a:
            return a[k][i]
    return ""


def section(cy, i, esc, svg, icon):
    a = ANSWERS.get(cy)
    if not a:
        return ""
    items = "".join(f'<div><dt>{QUESTIONS[k][i]}</dt><dd>{esc(a[k][i])}</dd></div>' for k in QUESTIONS if k in a)
    return f'<section class="tpsec" id="tp-qa"><h2>{svg(icon, 22)} {H[i]}</h2><dl class="tpqa">{items}</dl></section>'
