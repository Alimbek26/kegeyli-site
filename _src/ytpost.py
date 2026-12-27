# News post: the school's YouTube channel (27 Dec 2026). Used by news.py.
URL = "https://www.youtube.com/@kegeyliqm_uz"
BTN = ("Kanalǵa ótiw hám jazılıw", "Open the channel and subscribe", "Kanalga o‘tish va obuna bo‘lish", "Перейти на канал и подписаться")


def _btn(i, href):
    return f'<p class="btns"><a class="btn p" href="{URL}?sub_confirmation=1" rel="noopener" target="_blank">▶ {BTN[i]} ↗</a></p>'


POST = dict(date="2026-12-27", tag="announce", photo="news/2026-12-27-youtube/hero.jpg", html=_btn,
 title=("Mektebimizdiń YouTube kanalı ashıldı!", "Our school now has a YouTube channel!",
        "Maktabimizning YouTube kanali ochildi!", "У нашей школы появился YouTube-канал!"),
 text=("Mektebimiz YouTube platformasında óz kanalın ashtı: <b>@kegeyliqm_uz</b>. Endi mektep haqqındaǵı videolardı bir jerden tabasız.\n\n"
       "Kanalda mektep turmısı, oqıwshılarımızdıń jetiskenlikleri hám oqıwǵa paydalı videolar járiyalanıp baradı. Dáslepki videolar jaqın arada júklenedi.\n\n"
       "Oqıwshılar, ata-analar hám pitkeriwshiler, kanalǵa jazılıń hám onı dos-yaranlarıńız benen bólisiń!",
       "Our school has opened its own channel on YouTube: <b>@kegeyliqm_uz</b>. Videos about the school will now be in one place.\n\n"
       "We will post videos about school life, our students’ achievements and useful videos for learning. The first ones will be uploaded soon.\n\n"
       "Students, parents and graduates: subscribe to the channel and share it with your friends!",
       "Maktabimiz YouTube platformasida o‘z kanalini ochdi: <b>@kegeyliqm_uz</b>. Endi maktab haqidagi videolarni bir joydan topasiz.\n\n"
       "Kanalda maktab hayoti, o‘quvchilarimizning yutuqlari va o‘qish uchun foydali videolar joylab boriladi. Dastlabki videolar yaqin orada yuklanadi.\n\n"
       "O‘quvchilar, ota-onalar va bitiruvchilar, kanalga obuna bo‘ling va uni do‘stlaringizga ulashing!",
       "Наша школа открыла собственный канал на YouTube: <b>@kegeyliqm_uz</b>. Теперь видео о школе будут собраны в одном месте.\n\n"
       "На канале будут выходить видео о школьной жизни, достижениях наших учеников и полезные материалы для учёбы. Первые видео появятся совсем скоро.\n\n"
       "Ученики, родители и выпускники, подписывайтесь на канал и делитесь им с друзьями!"))
