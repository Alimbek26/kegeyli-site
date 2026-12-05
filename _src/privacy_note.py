# Short privacy note shown under the contact form (home page) and the admission request form.
# It says exactly what happens to what people type, and links to "Website privacy" on the School policies page.
L = lambda a, b, c, d: {"kaa": a, "en": b, "uz": c, "ru": d}
T = {
 "h": L("Maǵlıwmatlarıńız qorǵalǵan", "Your details are safe", "Ma’lumotlaringiz himoyalangan", "Ваши данные защищены"),
 "p": L("Atıńız, telefonıńız hám xabarıńız tek mekteptiń e-pochtasına (Web3Forms xızmeti arqalı) juwap beriw ushın jiberiledi. Olar bul saytta saqlanbaydı hám basqalarǵa berilmeydi.",
        "Your name, phone and message are sent only to the school’s e-mail (through the Web3Forms service) so that we can reply. They are not stored on this website or shared with anyone.",
        "Ismingiz, telefoningiz va xabaringiz faqat javob berish uchun maktab e-pochtasiga (Web3Forms xizmati orqali) yuboriladi. Ular bu saytda saqlanmaydi va boshqalarga berilmaydi.",
        "Ваше имя, телефон и сообщение отправляются только на почту школы (через сервис Web3Forms), чтобы мы могли ответить. Они не хранятся на сайте и никому не передаются."),
 "more": L("Qupıyalıq qaǵıydası", "Privacy policy", "Maxfiylik qoidasi", "Политика конфиденциальности"),
}
ICON = ('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M12 3l8 3v6c0 4.500-3.500 8-8 9-4.500-1-8-4.500-8-9V6z"/><path d="M9 12l2 2 4-4"/></svg>')


def note(lang, link):
    return (f'<div class="pvnote">{ICON}<div><b>{T["h"][lang]}</b><p>{T["p"][lang]} '
            f'<a href="{link}">{T["more"][lang]} →</a></p></div></div>')
