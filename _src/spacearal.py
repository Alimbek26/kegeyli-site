# The Aral Sea from space (space/aral/), part of the Space corner, prefix ar-, styles in style.css.
# Pictures: photos/space/aral/<year>.jpg, all on one map frame (57.8°–62.2° E, 42.3°–46.9° N, 660×970, plain lon/lat):
#   2000–2026: NASA MODIS Terra true colour (GIBS / Worldview), one clear August day each (DATES).
#   1989: NASA Earth Observatory Landsat mosaic (image 3730), placed on the same frame; outside its box the 2000 picture,
#   greyed. 1960 shoreline: Natural Earth "historic lakes" (public domain), OUTLINE below.
# AREA: water counted by computer in each picture inside the 1960 shoreline (km²); shallow salty water is missed, so it
# is lower than scientists' figures (FACTS). To add a year: save the picture (same frame), add DATES and AREA.
import json
import heroplay as HPV

SUB = "space/aral/"
L = lambda a, b, c, d: (a, b, c, d)
DATES = {1989: "1989-07/09", 2000: "2000-08-25", 2001: "2001-08-15", 2002: "2002-08-20", 2003: "2003-08-12", 2004: "2004-08-16",
         2005: "2005-08-12", 2006: "2006-08-15", 2007: "2007-08-16", 2008: "2008-08-18", 2009: "2009-08-16", 2010: "2010-08-26",
         2011: "2011-08-15", 2012: "2012-08-19", 2013: "2013-08-25", 2014: "2014-08-19", 2015: "2015-08-19", 2016: "2016-08-21",
         2017: "2017-08-20", 2018: "2018-08-21", 2019: "2019-08-23", 2020: "2020-08-26", 2021: "2021-08-20", 2022: "2022-08-20",
         2023: "2023-08-11", 2024: "2024-08-17", 2025: "2025-08-20", 2026: "2026-08-20"}
AREA = {2000: 24182, 2001: 21405, 2002: 17037, 2003: 18883, 2004: 17282, 2005: 12436, 2006: 12726, 2007: 9995, 2008: 7891, 2009: 7303, 2010: 11542, 2011: 8680, 2012: 9170, 2013: 7290, 2014: 6919, 2015: 7457, 2016: 7240, 2017: 9861, 2018: 8661, 2019: 6284, 2020: 6228, 2021: 5547, 2022: 4835, 2023: 5019, 2024: 4688, 2025: 4782, 2026: 4521}
OUTLINE = "M471.2 686.8 464.1 681.5 459.6 680.1 457.8 682.6 457.9 686.8 459.9 692.7 459.1 696.5 455.7 698.0 451.8 698.3 447.6 697.1 446.2 693.8 447.7 688.4 447.6 684.9 445.9 683.3 443.6 686.9 440.5 695.6 438.3 698.0 436.7 694.0 433.3 693.6 428.0 697.0 424.3 697.9 422.1 696.2 418.3 697.8 412.6 702.9 409.5 702.5 409.0 696.8 407.5 692.9 405.1 690.7 403.6 691.6 403.2 695.5 401.5 696.4 398.6 694.0 396.9 695.2 396.3 699.9 395.2 700.8 393.7 697.9 391.7 697.0 389.5 697.8 388.6 695.9 389.1 691.3 388.2 689.0 386.0 689.0 383.7 691.6 381.2 696.7 379.5 698.2 378.6 696.0 373.9 697.1 365.6 701.7 359.2 702.5 354.9 699.6 352.7 703.4 352.7 714.0 351.6 720.3 349.3 722.4 346.0 723.0 341.8 722.2 339.6 720.0 339.4 716.4 335.2 715.5 327.0 717.5 322.0 720.0 320.3 723.2 317.3 724.2 313.1 723.0 309.3 724.4 305.9 728.4 303.0 729.9 300.8 729.1 298.8 731.1 297.0 736.1 294.3 738.9 290.7 739.6 289.2 737.5 289.9 732.6 288.3 729.0 284.4 726.5 281.1 718.5 278.4 704.9 277.6 696.1 278.7 692.2 283.0 689.8 290.6 688.9 293.3 687.2 291.2 684.8 266.5 677.7 255.9 670.3 250.4 659.4 244.3 656.9 237.4 663.0 230.6 663.1 223.7 657.3 215.2 654.2 205.1 653.8 200.7 656.6 201.9 662.6 200.6 668.2 196.8 673.7 193.0 675.1 189.1 670.7 173.7 644.7 163.1 632.9 141.9 623.9 136.9 624.6 138.2 625.3 147.8 628.8 154.2 632.5 157.1 635.9 151.6 637.4 149.9 645.3 155.3 650.3 167.1 652.5 173.8 657.9 177.0 664.1 176.5 669.9 173.3 674.5 170.7 676.5 168.5 676.0 168.0 672.9 169.1 667.2 164.6 664.9 154.4 665.8 145.9 668.8 134.2 676.7 131.4 676.7 131.5 675.6 134.5 673.3 134.7 671.6 132.1 670.5 119.7 672.6 114.7 675.3 112.2 679.0 95.2 687.0 90.2 687.7 90.6 685.0 86.8 678.5 78.6 668.0 77.1 641.5 82.3 599.1 79.2 572.1 61.4 552.1 59.9 546.6 55.9 512.1 58.8 496.7 66.4 487.1 67.9 478.8 61.9 471.8 57.1 459.2 53.8 440.9 56.1 420.3 69.8 384.1 73.2 380.3 76.5 370.5 79.6 354.7 86.5 338.5 97.1 321.9 103.8 306.5 106.7 292.2 109.9 282.5 113.5 277.5 116.5 266.2 119.0 248.5 123.7 232.4 130.7 217.6 143.8 204.8 177.1 188.2 186.0 186.8 189.8 188.5 188.5 191.8 191.1 194.3 197.5 195.2 203.5 193.1 208.9 188.9 216.8 185.8 227.2 183.0 234.8 184.0 239.7 188.8 241.4 193.6 240.0 198.6 237.7 201.3 234.4 201.7 229.3 206.6 222.4 215.9 218.7 225.4 218.3 235.1 220.3 237.5 224.9 232.5 232.2 230.0 242.2 230.0 249.3 220.4 255.0 188.9 254.2 183.9 252.4 182.2 249.6 183.8 249.8 179.2 253.0 168.3 255.8 163.3 258.2 164.0 259.7 162.9 260.5 160.0 259.2 152.7 255.7 141.0 250.2 132.4 242.9 126.8 243.8 121.5 253.2 116.3 264.8 114.1 283.1 115.6 293.8 118.8 300.2 124.6 302.8 132.4 303.0 140.8 304.3 148.1 307.8 152.7 306.2 159.5 305.7 167.0 308.8 168.5 315.1 163.8 319.6 157.7 322.1 150.1 328.1 145.1 337.4 142.6 342.1 139.0 342.1 134.2 338.7 126.4 331.7 115.7 323.0 107.1 307.0 96.0 306.6 93.3 308.3 90.6 312.2 87.9 313.8 85.0 313.0 81.9 308.0 79.8 298.9 78.7 297.0 76.5 302.5 73.3 306.5 72.8 309.2 74.9 311.4 73.4 313.2 68.3 320.6 63.7 333.5 59.7 363.7 39.3 373.7 37.3 378.8 40.2 382.0 41.1 385.0 39.8 387.8 45.4 390.6 57.9 393.8 61.4 397.6 55.7 402.3 55.8 408.1 62.5 413.2 66.2 417.8 66.2 423.3 63.9 429.9 55.9 428.4 48.3 418.9 40.9 408.6 36.1 397.4 33.8 393.4 29.7 396.6 23.8 399.0 22.8 400.7 26.8 404.2 27.0 409.4 23.2 417.2 19.8 431.7 21.3 448.5 26.2 460.8 32.8 461.7 38.4 460.0 43.0 455.7 46.5 452.0 53.4 451.2 61.8 454.4 71.4 461.3 79.8 472.0 84.3 497.6 85.3 502.9 83.1 504.9 78.4 503.5 71.3 504.2 64.9 507.1 59.0 506.0 55.9 501.2 55.6 498.5 54.0 498.1 51.0 503.4 49.1 514.2 48.1 520.1 43.6 521.1 35.5 529.0 28.9 543.7 23.6 551.1 18.7 551.0 14.2 553.0 10.4 557.0 7.2 560.2 8.1 562.6 13.2 562.4 18.2 559.5 23.2 562.0 25.4 569.7 24.8 576.2 28.4 581.5 36.1 581.3 40.8 575.6 42.3 568.8 52.4 554.9 83.3 550.2 89.3 546.1 92.9 542.8 93.9 539.6 92.6 536.4 88.9 533.9 96.2 532.0 114.6 529.9 124.8 527.5 126.7 525.4 125.8 523.7 122.8 521.4 123.5 518.2 128.8 517.4 132.8 518.5 134.8 517.5 137.2 514.4 138.8 513.0 142.6 513.9 146.0 513.7 150.2 511.6 154.6 507.0 159.6 499.8 165.0 492.3 166.1 484.5 163.0 475.4 162.9 464.9 165.8 463.2 169.0 470.3 172.5 474.8 177.0 476.9 182.6 479.8 185.3 483.4 184.9 484.2 187.6 482.0 193.4 482.7 198.1 486.4 201.8 486.3 205.1 482.3 208.0 484.1 209.4 491.9 209.4 494.1 212.0 490.6 217.5 485.4 219.7 478.3 218.8 476.6 222.0 480.1 229.4 479.4 236.2 474.4 242.4 470.2 245.3 466.9 244.9 464.4 247.5 462.8 253.1 464.1 259.5 468.5 266.8 472.8 265.9 477.0 256.7 480.8 251.8 484.3 251.2 485.7 249.5 485.3 246.7 487.4 246.1 492.1 247.8 495.3 246.6 497.1 242.3 499.0 243.8 500.8 250.9 505.3 255.7 512.5 258.1 517.3 261.9 519.8 267.0 520.2 270.9 518.4 273.4 518.1 276.3 519.3 279.8 517.4 282.5 512.7 284.5 510.7 288.4 511.4 294.1 513.8 297.5 517.8 298.6 522.8 304.3 528.6 314.4 536.7 323.9 547.1 332.8 552.0 343.4 551.5 355.7 552.0 363.7 553.6 367.3 557.9 367.5 564.8 364.3 569.1 365.0 570.8 369.6 573.6 370.2 577.5 366.8 580.2 362.3 581.8 356.7 583.1 357.4 584.0 364.4 586.0 366.3 589.0 363.2 593.4 363.0 599.0 365.9 600.6 368.2 598.1 370.1 595.4 369.9 592.4 367.7 590.0 369.9 588.3 376.5 586.0 380.1 583.1 380.7 581.7 383.2 582.0 387.7 583.3 390.9 585.8 392.9 586.4 396.5 585.4 401.6 588.5 397.3 595.6 383.8 599.4 381.5 599.9 390.4 605.1 394.0 615.1 392.2 620.3 392.5 620.9 394.8 619.9 396.4 617.3 397.2 616.4 400.4 617.0 406.1 615.9 407.3 613.3 404.1 609.6 402.5 605.0 402.4 603.2 404.2 604.2 407.8 603.0 409.6 599.6 409.6 595.4 412.5 590.4 418.2 588.3 422.6 589.2 425.8 587.4 428.6 582.9 431.1 579.3 430.3 576.7 426.3 574.4 428.4 572.4 436.8 568.8 439.9 563.6 437.6 558.1 441.4 552.3 451.2 548.6 454.8 546.9 452.4 543.9 454.7 539.7 461.8 533.3 466.6 525.0 469.1 519.9 472.9 518.1 477.8 515.8 477.4 513.1 471.7 507.1 470.3 497.6 473.4 496.7 476.2 504.3 478.6 506.2 480.6 502.4 482.2 500.2 485.2 499.7 489.7 498.0 490.1 495.3 486.6 492.0 487.2 488.2 492.0 489.6 498.0 496.1 505.4 498.3 513.3 496.1 521.5 498.9 523.9 506.6 520.6 510.3 521.8 510.1 527.6 507.7 530.1 503.3 529.3 501.8 534.2 503.3 544.9 502.7 547.6 500.3 542.3 498.1 540.1 496.1 541.0 495.3 549.7 495.6 566.1 492.9 565.9 484.4 538.5 484.9 534.3 483.9 533.2 481.2 535.1 487.3 576.4 486.9 580.5 484.0 577.3 480.1 576.5 478.6 572.9 479.4 566.3 478.5 558.2 476.0 548.4 473.4 543.1 470.6 542.2 470.1 547.6 472.1 559.3 472.3 567.2 471.0 571.2 467.8 571.6 462.8 568.4 460.0 574.7 459.4 590.6 458.0 598.3 455.9 597.9 454.2 600.4 453.0 605.8 451.5 607.8 449.6 606.4 447.6 607.4 445.4 610.9 442.2 610.5 437.8 606.2 435.0 606.1 433.8 610.3 434.4 615.3 436.9 620.9 437.8 626.7 437.3 632.8 439.5 636.6 444.4 638.0 448.2 635.3 451.0 628.3 452.7 627.4 453.5 632.5 455.6 634.9 459.0 634.5 459.5 636.5 456.9 640.8 456.7 645.2 458.9 649.7 461.5 649.8 464.6 645.5 466.7 644.8 467.7 647.8 470.2 648.4 474.0 646.6 475.9 648.1 475.8 653.0 477.3 654.7 480.3 653.2 480.1 656.1 476.5 663.5 474.7 671.2 474.6 679.2 475.8 684.0 478.2 685.5 478.3 687.1 476.0 688.7 471.2 686.8Z"
# places on the map: (x, y on the 660×970 frame, label, kind)
PLACES = [
 (271.5, 868.8, L("Kegeyli — biz usı jerdemiz", "Kegeyli — we are here", "Kegeyli — biz shu yerdamiz", "Кегейли — мы здесь"), "home"),
 (270, 936, L("Nókis", "Nukus", "Nukus", "Нукус"), "town"),
 (184.5, 660, L("Moynaq", "Muynak", "Mo‘ynoq", "Муйнак"), "town"),
 (425, 22, L("Arqa (Kishi) Aral", "North (Small) Aral", "Shimoliy (Kichik) Orol", "Северный (Малый) Арал"), "sea"),
 (40, 300, L("Batıs bólegi", "Western lobe", "G‘arbiy qism", "Западная часть"), "sea"),
 (330, 420, L("Aralqum shólı", "Aralkum desert", "Orolqum cho‘li", "пустыня Аралкум"), "land"),
 (255, 790, L("Ámiwdárya deltası", "Amu Darya delta", "Amudaryo deltasi", "дельта Амударьи"), "land"),
]
T = {
 "kick": L("Kosmostan qaraǵanda", "Seen from space", "Kosmosdan qaraganda", "Вид из космоса"),
 "h": L("Aral teńizi: 1989-jıldan búginge shekem", "The Aral Sea: 1989 to today", "Orol dengizi: 1989-yildan bugungacha", "Аральское море: с 1989 года до сегодня"),
 "p": L("NASA joldaslarınıń súwretleri Aral qalay qurıp atırǵanın kórsetedi. Sızıqtı jıljıt, jıllardı salıstır, waqıttı «oynat».",
        "NASA satellite pictures show how the Aral Sea has been drying up. Drag the line, compare years, play the time-lapse.",
        "NASA yo‘ldoshlari suratlari Orol qanday qurib borayotganini ko‘rsatadi. Chiziqni sur, yillarni solishtir, vaqtni «o‘ynat».",
        "Снимки спутников NASA показывают, как высыхает Аральское море. Двигай линию, сравнивай годы, запускай таймлапс."),
 "cmp_h": L("Eki jıldı salıstır", "Compare two years", "Ikki yilni solishtir", "Сравни два года"),
 "cmp_p": L("Ortadaǵı sızıqtı barmaǵıń menen oń-solǵa jıljıt.", "Drag the line in the middle left and right.", "O‘rtadagi chiziqni barmog‘ing bilan o‘ngga-chapga sur.", "Двигай линию посередине влево и вправо."),
 "before": L("Aldın", "Before", "Oldin", "Было"), "after": L("Keyin", "After", "Keyin", "Стало"),
 "swap": L("Almastır", "Swap", "Almashtir", "Поменять"),
 "line60": L("1960-jılǵı jaǵa", "1960 shoreline", "1960-yilgi qirg‘oq", "Берег 1960 года"),
 "labels": L("Atları", "Names", "Nomlari", "Названия"),
 "handle": L("Salıstırıw sızıǵı", "Comparison line", "Solishtirish chizig‘i", "Линия сравнения"),
 "tl_h": L("Waqıt-lapse: hár jılı bir súwret", "Time-lapse: one picture a year", "Taymlaps: har yili bitta surat", "Таймлапс: один снимок в год"),
 "tl_p": L("«Oynat»tı bas yamasa jıllardı jıljıt. Tómendegi grafiktegi baǵananı bassań da sol jılǵa ótedi.",
           "Press Play or slide through the years. Tapping a bar in the chart below jumps to that year too.",
           "«O‘ynat»ni bos yoki yillarni sur. Pastdagi grafikdagi ustunni bossang ham o‘sha yilga o‘tadi.",
           "Нажми «Пуск» или листай годы. Нажатие на столбик графика тоже переключает год."),
 "play": L("Oynat", "Play", "O‘ynat", "Пуск"), "pause": L("Toqtat", "Pause", "To‘xtat", "Пауза"),
 "speed": L("Tezlik", "Speed", "Tezlik", "Скорость"),
 "year": L("Jıl", "Year", "Yil", "Год"),
 "water": L("Súwrettegi suw", "Water in the picture", "Suratdagi suv", "Вода на снимке"),
 "of60": L("1960-jılǵınıń", "of the 1960 sea", "1960-yilgisining", "от моря 1960 г."),
 "chart_h": L("Hár jılı qansha suw qaldı?", "How much water was left each year?", "Har yili qancha suv qoldi?", "Сколько воды оставалось каждый год?"),
 "chart_p": L("Kompyuter hár súwrettegi suwdı sanadı (km²). Saz hám tuzlı jalpaq suwdı kóre almaydı, sonlıqtan ilimpazlardıń sanlarınan azıraq shıǵadı. 2010 hám 2017 — jawınlı jıllar: Ámiwdárya kóbirek suw ákeldi.",
              "A computer counted the water in each picture (km²). It misses very shallow, salty water, so the numbers are a little lower than scientists' figures. 2010 and 2017 were wet years: the Amu Darya brought more water.",
              "Kompyuter har bir suratdagi suvni sanadi (km²). U juda sayoz, sho‘r suvni ko‘rmaydi, shuning uchun raqamlar olimlarnikidan biroz kam. 2010 va 2017 — serobgarchilik yillari: Amudaryo ko‘proq suv olib keldi.",
              "Компьютер посчитал воду на каждом снимке (км²). Очень мелкую солёную воду он не видит, поэтому числа немного ниже научных. 2010 и 2017 — многоводные годы: Амударья принесла больше воды."),
 "st1": L("1960-jılı maydanı", "Size in 1960", "1960-yildagi maydoni", "Площадь в 1960 г."),
 "st1s": L("Dúnyadaǵı 4-úlken kól edi", "The world's 4th largest lake", "Dunyodagi 4-katta ko‘l edi", "Было 4-м по величине озером мира"),
 "st2": L("2020-jılı", "In 2020", "2020-yilda", "В 2020 г."),
 "st2s": L("Shama menen 1960-jıldıń 14 %-ı", "About 14% of 1960", "Taxminan 1960-yilgining 14 %i", "Около 14% от 1960 г."),
 "st3": L("Shıǵıs bólegi tolıq qurıdı", "Eastern basin dried up", "Sharqiy qism to‘liq qurib qoldi", "Восточная часть высохла"),
 "st3s": L("Shama menen 600 jılda birinshi ret", "For the first time in about 600 years", "Taxminan 600 yilda birinchi marta", "Впервые примерно за 600 лет"),
 "st4": L("Kókaral bógeti", "Kok-Aral dam", "Ko‘korol to‘g‘oni", "Кокаральская плотина"),
 "st4s": L("Arqa Aral qayta tolıp baslaydı", "The North Aral starts to refill", "Shimoliy Orol qayta to‘la boshlaydi", "Северный Арал снова наполняется"),
 "story_h": L("Ne boldı?", "What happened?", "Nima bo‘ldi?", "Что произошло?"),
 "src_n": L("Sanlar: P. Micklin (1960, 1990), GlobeLand30 izertlewi (2000, 2020), NASA Earth Observatory (2014).",
            "Figures: P. Micklin (1960, 1990), GlobeLand30 study (2000, 2020), NASA Earth Observatory (2014).",
            "Raqamlar: P. Micklin (1960, 1990), GlobeLand30 tadqiqoti (2000, 2020), NASA Earth Observatory (2014).",
            "Данные: Ф. Миклин (1960, 1990), исследование GlobeLand30 (2000, 2020), NASA Earth Observatory (2014)."),
 "why_h": L("Bul nege áhmiyetli?", "Why does it matter?", "Bu nega muhim?", "Почему это важно?"),
 "do_h": L("Búgin ne islenip atır", "What is being done today", "Bugun nima qilinmoqda", "Что делается сегодня"),
 "game_h": L("Oyın: qaysı jıl?", "Game: which year?", "O‘yin: qaysi yil?", "Игра: какой год?"),
 "game_p": L("Súwretke qarap jılın tap. 1960-jılǵı jaǵa sızıǵı hám suwdıń formaları kómeklesedi!", "Look at the picture and guess the year. The shape of the water helps!",
             "Suratga qarab yilini top. Suvning shakli yordam beradi!", "Посмотри на снимок и угадай год. Форма воды подскажет!"),
 "game_go": L("Baslaw", "Start", "Boshlash", "Начать"),
 "game_next": L("Keyingi", "Next", "Keyingi", "Дальше"),
 "right": L("Durıs!", "Right!", "To‘g‘ri!", "Верно!"),
 "wrong": L("Qáte — bul {y}-jıl.", "Not quite — it's {y}.", "Noto‘g‘ri — bu {y}-yil.", "Не совсем — это {y} год."),
 "score": L("Upay", "Score", "Ball", "Счёт"),
 "credit": L("Súwretler: NASA (MODIS Terra, GIBS/Worldview; 1989 — Landsat, NASA Earth Observatory). 1960-jılǵı jaǵa: Natural Earth. 1989-jılǵı súwret tek teńiz átirapın qamtıydı, qalǵan bólegi 2000-jılǵı súwretten (sur reńde).",
             "Pictures: NASA (MODIS Terra via GIBS/Worldview; 1989 — Landsat mosaic, NASA Earth Observatory). 1960 shoreline: Natural Earth. The 1989 picture only covers the sea area; around it is the 2000 picture, greyed out.",
             "Suratlar: NASA (MODIS Terra, GIBS/Worldview; 1989 — Landsat, NASA Earth Observatory). 1960-yilgi qirg‘oq: Natural Earth. 1989-yilgi surat faqat dengiz atrofini qamraydi, qolgan qismi 2000-yilgi suratdan (kulrang).",
             "Снимки: NASA (MODIS Terra, GIBS/Worldview; 1989 — мозаика Landsat, NASA Earth Observatory). Берег 1960 года: Natural Earth. Снимок 1989 года охватывает только море, вокруг — снимок 2000 года (серым)."),
 "nojs": L("Bul bet JavaScript penen isleydi.", "This page needs JavaScript.", "Bu sahifa JavaScript bilan ishlaydi.", "Для этой страницы нужен JavaScript."),
 "aug": L("avgust", "August", "avgust", "август"),
 "y89": L("1989 (iyul–sentyabr)", "1989 (Jul–Sep)", "1989 (iyul–sentabr)", "1989 (июль–сент.)"),
}
STORY = [
 ("1960", "🌊", L("Aral — dúnyadaǵı tórtinshi úlken kól (67 500 km²). Balıqshılar, Moynaq porttı, kemeler.", "The Aral is the world's 4th largest lake (67,500 km²). Fishermen, the port of Muynak, ships.",
                 "Orol — dunyodagi to‘rtinchi katta ko‘l (67 500 km²). Baliqchilar, Mo‘ynoq porti, kemalar.", "Арал — четвёртое по величине озеро мира (67 500 км²). Рыбаки, порт Муйнак, корабли.")),
 ("1960–80", "🌾", L("Ámiwdárya menen Sırdáryanıń suwı paxta hám basqa egislerdi suwǵarıwǵa burıladı — teńizge suw jetpey qaladı.",
                     "Water from the Amu Darya and Syr Darya is taken to irrigate cotton and other crops — too little reaches the sea.",
                     "Amudaryo va Sirdaryo suvi paxta va boshqa ekinlarni sug‘orishga buriladi — dengizga suv yetmay qoladi.",
                     "Воду Амударьи и Сырдарьи забирают на полив хлопка и других культур — до моря она почти не доходит.")),
 ("1987–89", "✂️", L("Teńiz ekige bólinedi: Arqa (Kishi) Aral hám Qubla (Úlken) Aral.", "The sea splits in two: the North (Small) Aral and the South (Large) Aral.",
                     "Dengiz ikkiga bo‘linadi: Shimoliy (Kichik) Orol va Janubiy (Katta) Orol.", "Море делится на две части: Северный (Малый) и Южный (Большой) Арал.")),
 ("1990", "📉", L("Maydanı 39 700 km²-ge túsedi.", "Its area falls to 39,700 km².", "Maydoni 39 700 km² gacha tushadi.", "Площадь падает до 39 700 км².")),
 ("2005", "🧱", L("Qazaqstan Kókaral bógetin quradı: Arqa Aral qayta tolıp, balıqlar qaytadı.", "Kazakhstan builds the Kok-Aral dam: the North Aral refills and fish come back.",
                  "Qozog‘iston Ko‘korol to‘g‘onini quradi: Shimoliy Orol qayta to‘lib, baliqlar qaytadi.", "Казахстан строит Кокаральскую плотину: Северный Арал наполняется, возвращается рыба.")),
 ("2009–10", "🔁", L("2009-jılı shıǵıs bólegi derlik qurıydı, 2010-jılı kóp suwlı jılda qayta toladı.", "In 2009 the eastern basin almost dries up; in the wet year 2010 it fills again.",
                     "2009-yilda sharqiy qism deyarli quriydi, 2010-yilgi serob yilda qayta to‘ladi.", "В 2009 году восточная часть почти пересыхает, в многоводном 2010-м снова наполняется.")),
 ("2014", "🏜️", L("Shıǵıs bólegi tolıq qurıydı — endi bul Aralqum shólı.", "The eastern basin dries up completely — it is now the Aralkum desert.",
                  "Sharqiy qism to‘liq quriydi — endi bu Orolqum cho‘li.", "Восточная часть полностью высыхает — теперь это пустыня Аралкум.")),
 ("2020", "💧", L("Qalǵan suw maydanı shama menen 9 300 km².", "About 9,300 km² of water is left.", "Qolgan suv maydoni taxminan 9 300 km².", "Остаётся около 9 300 км² воды.")),
]
WHY = [
 ("🌡️", L("Klimat ózgerdi: jazı ıssıraq, qısı uzaq hám suwıqıraq boldı.", "The climate changed: summers got hotter, winters longer and colder.", "Iqlim o‘zgardi: yozi issiqroq, qishi uzoqroq va sovuqroq bo‘ldi.", "Изменился климат: лето стало жарче, зима — длиннее и холоднее.")),
 ("🌪️", L("Qurǵaǵan teńiz túbinen samal tuz hám shańdı alıp keledi.", "Wind carries salt and dust from the dry sea floor.", "Qurigan dengiz tubidan shamol tuz va changni olib keladi.", "Ветер поднимает соль и пыль с высохшего дна.")),
 ("🐟", L("Balıq awlaw toqtadı, Moynaqtan teńiz 100 km-den artıq uzaqlap ketti — jaǵada kemeler qaldı.", "Fishing stopped; the sea is now more than 100 km from Muynak, where old ships still stand in the sand.",
          "Baliq ovlash to‘xtadi, dengiz Mo‘ynoqdan 100 km dan ortiq uzoqlashdi — qumda eski kemalar qoldi.", "Рыболовство прекратилось; море ушло от Муйнака дальше чем на 100 км — в песке остались корабли.")),
]
DO = [
 ("🌳", L("Qurǵaǵan teńiz túbine sekseuil hám basqa shól ósimlikleri egilip atır — olar qum menen tuzdı uslap turadı.", "Saxaul and other desert plants are being planted on the dry sea floor to hold the sand and salt in place.",
          "Qurigan dengiz tubiga saksovul va boshqa cho‘l o‘simliklari ekilmoqda — ular qum va tuzni ushlab turadi.", "На высохшем дне сажают саксаул и другие пустынные растения — они удерживают песок и соль.")),
 ("🇺🇳", L("2021-jılı BMSh Bas Assambleyası Aral boyı aymaǵın ekologiyalıq innovaciyalar hám texnologiyalar zonası dep járiyaladı.", "In 2021 the UN General Assembly declared the Aral Sea region a zone of ecological innovations and technologies.",
          "2021-yilda BMT Bosh Assambleyasi Orolbo‘yi hududini ekologik innovatsiyalar va texnologiyalar hududi deb e’lon qildi.", "В 2021 году Генассамблея ООН объявила Приаралье зоной экологических инноваций и технологий.")),
 ("💡", L("Suwdı únemlew: tamshılatıp suwǵarıw hám kanallardı jaqsılaw dáryadaǵı suwdı saqlap qaladı.", "Saving water: drip irrigation and better canals keep more water in the rivers.",
          "Suvni tejash: tomchilatib sug‘orish va kanallarni yaxshilash daryolarda ko‘proq suv qoldiradi.", "Экономия воды: капельный полив и лучшие каналы оставляют больше воды в реках.")),
]


# The school's own video about the sea (YouTube, English), opened in the window of heroplay.py
VIDEO = "wXw-b7ghkUk"
V_H = L("Aral teńiziniń tariyxı: video", "The story of the Aral Sea: video", "Orol dengizi tarixi: video", "История Аральского моря: видео")
V_P = L("Eki minutqa jetpeytuǵın qısqa video. Video inglis tilinde.", "A short video, less than two minutes long. It is in English.",
        "Ikki daqiqaga yetmaydigan qisqa video. Video ingliz tilida.", "Короткое видео, меньше двух минут. Видео на английском языке.")
V_B = L("Videonı kóriw", "Watch the video", "Videoni ko‘rish", "Смотреть видео")
V_CSS = """<style>.ar-vid{display:grid;grid-template-columns:1fr 1fr;gap:3px;margin:0;background:#fff}.ar-vid img{height:clamp(200px,30vw,340px);object-position:50% 45%}
.ar-vid i{position:absolute;top:12px;padding:5px 12px;border-radius:99px;background:rgba(2,6,23,.7);color:#fff;font:800 16px/1.2 Inter,sans-serif}.ar-vid i.a{left:12px}.ar-vid i.b{right:12px}</style>"""


def video(i, up):
    y = max(DATES)
    return (f'{V_CSS}<section class="spc-sec" id="video"><h2>🎬 {V_H[i]}</h2><p class="spc-soft">{V_P[i]}</p><div class="hpv-w ar-vid">'
            f'<img src="{up}photos/space/aral/2000.jpg" alt="" width="660" height="970"><img src="{up}photos/space/aral/{y}.jpg" alt="" width="660" height="970">'
            f'<i class="a">2000</i><i class="b">{y}</i>{HPV.button(i, VIDEO, V_B)}</div>{HPV.dialog(i, V_B)}</section>')


def body(i, lang, up, href, more):
    t = {k: v[i] for k, v in T.items()}
    years = sorted(DATES)
    img = lambda y: f"{up}photos/space/aral/{y}.jpg"
    lab = lambda y: t["y89"] if y == 1989 else str(y)
    opts = lambda sel: "".join(f'<option value="{y}"{" selected" if y == sel else ""}>{lab(y)}</option>' for y in years)
    places = "".join(f'<g class="ar-pl {k}" transform="translate({x} {y})"><circle r="{5 if k == "home" else 3.5 if k == "town" else 0}"/>'
                     + (f'<text x="0" y="5" text-anchor="middle">{n[i]}</text></g>' if k == "sea" and x > 300 else
                      f'<text x="{-8 if x > 500 else 8}" y="4"{" text-anchor=" + chr(34) + "end" + chr(34) if x > 500 else ""}>{n[i]}</text></g>') for x, y, n, k in PLACES)
    over = (f'<svg class="ar-ov" viewBox="0 0 660 970" aria-hidden="true"><path class="ar-l60" d="{OUTLINE}"/><g class="ar-pls">{places}</g></svg>')
    head = f'<div class="gmhero ar-hero"><span class="gmkick">🛰️ {t["kick"]}</span><h2>{t["h"]}</h2><p>{t["p"]}</p></div>'
    cmp = (f'<section class="spc-sec"><h2>↔️ {t["cmp_h"]}</h2><p class="spc-soft">{t["cmp_p"]}</p>{"<noscript><p>" + t["nojs"] + "</p></noscript>"}'
           f'<div class="ar-bar"><label>{t["before"]} <select id="arA">{opts(1989)}</select></label>'
           f'<button type="button" class="spc-b" id="arSwap" aria-label="{t["swap"]}">⇄</button>'
           f'<label>{t["after"]} <select id="arB">{opts(years[-1])}</select></label>'
           f'<span class="ar-tg"><label><input type="checkbox" id="arL60" checked> <i class="ar-k60"></i>{t["line60"]}</label>'
           f'<label><input type="checkbox" id="arLab" checked> {t["labels"]}</label></span></div>'
           f'<div class="ar-cmp" id="arCmp" style="--p:50%"><img id="arImgB" src="{img(years[-1])}" alt="{t["after"]}: {years[-1]}" width="660" height="970">'
           f'<div class="ar-clip"><img id="arImgA" src="{img(1989)}" alt="{t["before"]}: 1989" width="660" height="970"></div>{over}'
           f'<span class="ar-tag a" id="arTagA">1989</span><span class="ar-tag b" id="arTagB">{years[-1]}</span>'
           f'<div class="ar-hd" id="arHd" role="slider" tabindex="0" aria-label="{t["handle"]}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="50"><span>⇆</span></div></div></section>')
    tl = (f'<section class="spc-sec"><h2>⏯️ {t["tl_h"]}</h2><p class="spc-soft">{t["tl_p"]}</p>'
          f'<div class="ar-tl"><div class="ar-tv" id="arTv"><img id="arTi" src="{img(2000)}" alt="" width="660" height="970">'
          f'<svg class="ar-ov" viewBox="0 0 660 970" aria-hidden="true"><path class="ar-l60" d="{OUTLINE}"/></svg>'
          f'<div class="ar-big"><b id="arTy">2000</b><small id="arTd"></small></div></div>'
          f'<div class="ar-tc"><div class="ar-ctl"><button type="button" class="btn p" id="arPlay">▶ {t["play"]}</button>'
          f'<label class="ar-sp">{t["speed"]} <select id="arSpd"><option value="1400">×0.5</option><option value="700" selected>×1</option><option value="350">×2</option></select></label></div>'
          f'<input type="range" id="arRange" min="0" max="{len(years) - 1}" value="1" step="1" aria-label="{t["year"]}">'
          f'<div class="ar-meter"><span class="spc-lab">{t["water"]}</span><b id="arKm">—</b><div class="ar-mb"><i id="arMb"></i></div><small id="arPct"></small></div>'
          f'<div class="ar-chart"><h3>{t["chart_h"]}</h3><svg id="arChart" viewBox="0 0 560 220" role="img" aria-label="{t["chart_h"]}"></svg><p class="spc-soft">{t["chart_p"]}</p></div>'
          f'</div></div></section>')
    stats = (f'<div class="ar-stats">'
             f'<div><b>67 500 km²</b><span>{t["st1"]}</span><small>{t["st1s"]}</small></div>'
             f'<div><b>≈ 9 300 km²</b><span>{t["st2"]}</span><small>{t["st2s"]}</small></div>'
             f'<div><b>2014</b><span>{t["st3"]}</span><small>{t["st3s"]}</small></div>'
             f'<div><b>2005</b><span>{t["st4"]}</span><small>{t["st4s"]}</small></div></div>')
    story = "".join(f'<li><span class="ar-sy">{y}</span><span class="ar-si">{ic}</span><p>{tx[i]}</p></li>' for y, ic, tx in STORY)
    story = f'<section class="spc-sec"><h2>📖 {t["story_h"]}</h2>{stats}<ol class="ar-story">{story}</ol><p class="spc-soft">{t["src_n"]}</p></section>'
    why = "".join(f'<li><span>{ic}</span>{tx[i]}</li>' for ic, tx in WHY)
    do = "".join(f'<li><span>{ic}</span>{tx[i]}</li>' for ic, tx in DO)
    two = (f'<div class="spc-two"><section class="spc-box ar-list"><h3>⚠️ {t["why_h"]}</h3><ul>{why}</ul></section>'
           f'<section class="spc-box ar-list"><h3>🌱 {t["do_h"]}</h3><ul>{do}</ul></section></div>')
    game = (f'<section class="spc-sec"><h2>🎯 {t["game_h"]}</h2><p class="spc-soft">{t["game_p"]}</p><div class="ar-game" id="arGame">'
            f'<div class="ar-gv"><img id="arGi" alt="" width="660" height="970" hidden></div>'
            f'<div class="ar-gc"><div class="ar-gs">{t["score"]}: <b id="arGs">0 / 0</b></div><div class="ar-go" id="arGo"></div>'
            f'<p class="ar-gf" id="arGf" role="status" aria-live="polite"></p><button type="button" class="btn p" id="arGb">▶ {t["game_go"]}</button></div></div></section>')
    cred = f'<p class="spc-soft ar-cred">📷 {t["credit"]}</p>'
    data = json.dumps({"years": years, "dates": {str(k): v for k, v in DATES.items()}, "area": {str(k): v for k, v in AREA.items()},
                       "img": img(0)[:-5], "t": {k: t[k] for k in ("play", "pause", "right", "wrong", "game_next", "of60", "aug", "y89", "before", "after")}},
                      ensure_ascii=False, separators=(",", ":"))
    return head + video(i, up) + cmp + tl + story + two + game + cred + more + f'<script>var ARD={data};</script><script>{APP}</script>'


APP = r"""
(function () {
  var D = ARD, t = D.t, Y = D.years, A60 = 67500;
  function $(id) { return document.getElementById(id); }
  function src(y) { return D.img + y + ".jpg"; }
  function lab(y) { return y === 1989 ? t.y89 : String(y); }
  function nf(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, " "); }
  function dlab(y) { var d = D.dates[y]; return y === 1989 ? "Landsat · " + t.y89 : "MODIS Terra · " + (+d.slice(8, 10)) + " " + t.aug + " " + y; }
  var cache = {};
  function pre(y) { if (!cache[y]) { cache[y] = new Image(); cache[y].src = src(y); } return cache[y]; }

  // ---- compare slider
  var box = $("arCmp"), hd = $("arHd"), pos = 50;
  function setPos(p) { pos = Math.max(0, Math.min(100, p)); box.style.setProperty("--p", pos + "%"); hd.setAttribute("aria-valuenow", Math.round(pos)); }
  function fromX(x) { var r = box.getBoundingClientRect(); setPos((x - r.left) / r.width * 100); }
  var drag = false;
  box.addEventListener("pointerdown", function (e) { if (e.target.tagName === "SELECT") return; drag = true; box.setPointerCapture(e.pointerId); fromX(e.clientX); box.classList.add("drag"); });
  box.addEventListener("pointermove", function (e) { if (drag) fromX(e.clientX); });
  ["pointerup", "pointercancel"].forEach(function (k) { box.addEventListener(k, function () { drag = false; box.classList.remove("drag"); }); });
  hd.addEventListener("keydown", function (e) {
    var s = e.shiftKey ? 10 : 2;
    if (e.key === "ArrowLeft") { setPos(pos - s); e.preventDefault(); } else if (e.key === "ArrowRight") { setPos(pos + s); e.preventDefault(); }
    else if (e.key === "Home") setPos(0); else if (e.key === "End") setPos(100);
  });
  function setA() { var y = +$("arA").value; $("arImgA").src = src(y); $("arImgA").alt = t.before + ": " + lab(y); $("arTagA").textContent = y; }
  function setB() { var y = +$("arB").value; $("arImgB").src = src(y); $("arImgB").alt = t.after + ": " + lab(y); $("arTagB").textContent = y; }
  $("arA").onchange = setA; $("arB").onchange = setB;
  $("arSwap").onclick = function () { var a = $("arA").value; $("arA").value = $("arB").value; $("arB").value = a; setA(); setB(); };
  $("arL60").onchange = function () { document.body.classList.toggle("ar-no60", !this.checked); };
  $("arLab").onchange = function () { document.body.classList.toggle("ar-nolab", !this.checked); };
  // a little hint animation the first time the slider comes into view
  if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    new IntersectionObserver(function (es, o) {
      if (!es[0].isIntersecting) return; o.disconnect();
      var k = 0, seq = [50, 38, 62, 50], step = function () { if (drag || k >= seq.length) return; box.classList.add("anim"); setPos(seq[k++]); setTimeout(step, 450); };
      setTimeout(step, 400); setTimeout(function () { box.classList.remove("anim"); }, 2400);
    }, { threshold: 0.5 }).observe(box);
  }

  // ---- chart (2000–2026 measured water)
  var CY = Y.filter(function (y) { return D.area[y]; }), svg = $("arChart"), NS = "http://www.w3.org/2000/svg";
  var max = 26000, W = 560, H = 220, L0 = 44, B0 = 190, bw = (W - L0 - 6) / CY.length;
  var h = "";
  [0, 10000, 20000].forEach(function (v) { var y = B0 - v / max * (B0 - 14); h += '<line x1="' + L0 + '" x2="' + W + '" y1="' + y + '" y2="' + y + '" class="ar-gl"/><text x="' + (L0 - 6) + '" y="' + (y + 4) + '" class="ar-ax" text-anchor="end">' + (v / 1000) + 'k</text>'; });
  CY.forEach(function (y, k) {
    var v = D.area[y], x = L0 + k * bw + 1, bh = v / max * (B0 - 14);
    h += '<g class="ar-bg" data-y="' + y + '" tabindex="0" role="button" aria-label="' + y + ': ' + nf(v) + ' km²"><rect x="' + (x - 1) + '" y="8" width="' + bw + '" height="' + (B0 - 8) + '" class="ar-hit"/>' +
      '<rect x="' + x + '" y="' + (B0 - bh) + '" width="' + (bw - 2.5) + '" height="' + bh + '" rx="2" class="ar-col"/>' +
      ((y % 5 === 0 || (y === CY[CY.length - 1] && y % 5 > 2)) ? '<text x="' + (x + bw / 2 - 1) + '" y="' + (B0 + 16) + '" class="ar-ax" text-anchor="middle">' + y + '</text>' : '') + '</g>';
  });
  svg.innerHTML = h;
  Array.prototype.forEach.call(svg.querySelectorAll(".ar-bg"), function (g) {
    var go = function () { stop(); show(Y.indexOf(+g.dataset.y)); };
    g.addEventListener("click", go); g.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } });
  });

  // ---- time-lapse
  var idx = 1, timer = null;
  function show(k) {
    idx = k; var y = Y[k], v = D.area[y];
    $("arTi").src = pre(y).src; $("arTy").textContent = y; $("arTd").textContent = dlab(y); $("arRange").value = k;
    $("arKm").textContent = v ? nf(v) + " km²" : "—";
    $("arMb").style.width = v ? (v / A60 * 100).toFixed(1) + "%" : "0";
    $("arPct").textContent = v ? (v / A60 * 100).toFixed(0) + "% " + t.of60 : "";
    Array.prototype.forEach.call(svg.querySelectorAll(".ar-bg"), function (g) { g.classList.toggle("on", +g.dataset.y === y); });
    pre(Y[(k + 1) % Y.length]);
  }
  function stop() { if (timer) { clearInterval(timer); timer = null; } $("arPlay").textContent = "▶ " + t.play; }
  function play() {
    Y.forEach(pre);
    if (idx >= Y.length - 1) show(0);
    $("arPlay").textContent = "⏸ " + t.pause;
    timer = setInterval(function () { if (idx >= Y.length - 1) { stop(); return; } show(idx + 1); }, +$("arSpd").value);
  }
  $("arPlay").onclick = function () { if (timer) stop(); else play(); };
  $("arSpd").onchange = function () { if (timer) { stop(); play(); } };
  $("arRange").oninput = function () { stop(); show(+this.value); };
  show(1);

  // ---- game: which year?
  var score = 0, tries = 0, ans = null;
  function round() {
    ans = Y[Math.floor(Math.random() * Y.length)];
    var o = [ans], pool = Y.filter(function (y) { return y !== ans; });
    while (o.length < 4) { var c = pool.splice(Math.floor(Math.random() * pool.length), 1)[0]; o.push(c); }
    o.sort(function (a, b) { return a - b; });
    $("arGi").src = src(ans); $("arGi").hidden = false; $("arGf").textContent = ""; $("arGf").className = "ar-gf"; $("arGb").hidden = true;
    $("arGo").innerHTML = o.map(function (y) { return '<button type="button" class="spc-b" data-y="' + y + '">' + y + '</button>'; }).join("");
    Array.prototype.forEach.call($("arGo").children, function (b) {
      b.onclick = function () {
        var ok = +b.dataset.y === ans; tries++; if (ok) score++;
        Array.prototype.forEach.call($("arGo").children, function (x) { x.disabled = true; if (+x.dataset.y === ans) x.classList.add("ok"); else if (x === b) x.classList.add("bad"); });
        $("arGf").textContent = ok ? "🎉 " + t.right : t.wrong.replace("{y}", ans); $("arGf").className = "ar-gf " + (ok ? "ok" : "bad");
        $("arGs").textContent = score + " / " + tries; $("arGb").textContent = "→ " + t.game_next; $("arGb").hidden = false;
      };
    });
  }
  $("arGb").onclick = round;
})();
"""
