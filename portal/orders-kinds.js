// Ready drafts for every kind of order except the class transfer (orders.html, sql/105). Always in Karakalpak; "____" = a place to fill in:
// the database gives no number while one is left. Plain data + a few functions, no page code (tests/unit/orders_kinds_test.js).
// ORK.LIST[kind] = { g: pupil | main | staff, who: pupil | staff (which list fills the table), head, widths, make(c) → {title, intro, points, basis, rows, ack} }
// c = { from: '2026-jıl 17-dekabrden', year: '2026/2027', classes: [{name, head}], dep(re) → [job, name] of a deputy, job(re) → [job, name] of an employee }
// A new kind: an entry here + the check in sql/105, 106 and 109 (the same list in all three) + or_k_* in orders-i18n.js + k_* in _src/orderverify.py.
const ORK = (() => {
  const B = '____', law = 'Ózbekstan Respublikası Miynet kodeksiniń ____-statyasına muwapıq';
  const watch = (c, who) => { const [job, name] = who; return `Buyrıqtıń orınlanıwın qadaǵalaw ${job.charAt(0).toLowerCase() + job.slice(1)} ${name || B} zimmesine júklensin.`; };
  const self = 'Buyrıqtıń orınlanıwın qadaǵalawdı óz juwapkershiligimde qaldıraman.';
  const STUDY = /oqıw is/i, MORAL = /ruwxıy/i, HOUSE = /xojalıq/i, HR = /^kadr/i, ACC = /buxgalter|esapshı/i;
  const LIST = {
    /* ---------- pupils ---------- */
    pupil_admit: { g: 'pupil', head: ['Oqıwshınıń F.A.Á.', 'Klası', 'Burınǵı mektebi'], widths: [46, 14, 40], make: (c) => ({ title: 'Oqıwshılardı mektepke qabıl etiw haqqında',
      intro: 'Qabıl etiw sınawlarınıń nátiyjeleri, ata-analardıń (nızamlı wákillerdiń) arzaları hám tapsırılǵan hújjetler tiykarında',
      points: [`Tómende kórsetilgen oqıwshılar ${c.from} baslap mektep oqıwshıları qatarına qabıl etilsin.`, 'Klass basshıları oqıwshılardı klass jurnalına hám oqıwshılar háreketi dápterine kirgizsin.', 'Oqıwshılardıń jeke hújjetleri toplamı rásmiylestirilsin hám elektron sistemaǵa (ERP) kirgizilsin.', watch(c, c.dep(STUDY))],
      basis: 'ata-analardıń arzaları hám oqıwshılardıń hújjetleri.', ack: [c.dep(STUDY)] }) },
    pupil_leave: { g: 'pupil', who: 'pupil', head: ['Oqıwshınıń F.A.Á.', 'Klası', 'Ketetuǵın oqıw ornı'], widths: [46, 14, 40], make: (c) => ({ title: 'Oqıwshılardı mektep oqıwshıları qatarınan shıǵarıw haqqında',
      intro: 'Ata-analardıń (nızamlı wákillerdiń) arzaları hám basqa oqıw ornınıń qabıl etiw haqqındaǵı maǵlıwmatı tiykarında',
      points: [`Tómende kórsetilgen oqıwshılar ${c.from} baslap mektep oqıwshıları qatarınan shıǵarılsın.`, 'Klass basshıları klass jurnalına hám oqıwshılar háreketi dápterine tiyisli jazıwlardı kirgizsin.', 'Oqıwshılardıń jeke hújjetleri belgilengen tártipte berilsin, elektron sistemadaǵı (ERP) maǵlıwmat jańalansın.', watch(c, c.dep(STUDY))],
      basis: 'ata-analardıń arzaları.', ack: [c.dep(STUDY)] }) },
    pupil_promote: { g: 'pupil', who: 'pupil', head: ['Oqıwshınıń F.A.Á.', 'Házirgi klası', 'Jańa klası'], widths: [56, 22, 22], make: (c) => ({ title: 'Oqıwshılardı keyingi klasqa ótkeriw haqqında',
      intro: `${c.year}-oqıw jılı juwmaqları hám Pedagogikalıq keńestiń 20__-jıl «__» ________ kúngi №____ bayanlaması tiykarında`,
      points: ['Oqıw jılı baǵdarlamasın ózlestirgen tómendegi oqıwshılar keyingi klasqa ótkerilsin.', 'Klass basshıları klass jurnalına, tabellerge hám jeke hújjetlerge tiyisli jazıwlardı kirgizsin.', 'Elektron sistemadaǵı (ERP) maǵlıwmatlar jańalansın.', watch(c, c.dep(STUDY))],
      basis: 'Pedagogikalıq keńes bayanlaması.', ack: [c.dep(STUDY)] }) },
    pupil_graduate: { g: 'pupil', who: 'pupil', head: ['Oqıwshınıń F.A.Á.', 'Klası', 'Hújjet nomeri'], widths: [56, 14, 30], make: (c) => ({ title: 'Oqıwshılardı mektepti pitkergen dep esaplaw haqqında',
      intro: `${c.year}-oqıw jılındaǵı juwmaqlawshı attestaciya nátiyjeleri hám Pedagogikalıq keńestiń 20__-jıl «__» ________ kúngi №____ bayanlaması tiykarında`,
      points: ['Tómende kórsetilgen oqıwshılar mektepti pitkergen dep esaplansın hám olarǵa belgilengen úlgidegi hújjet berilsin.', 'Berilgen hújjetler dizimge alıw kitabında hám elektron sistemada esapqa alınsın.', 'Oqıwshılar mektep oqıwshıları qatarınan shıǵarılsın.', watch(c, c.dep(STUDY))],
      basis: 'Pedagogikalıq keńes bayanlaması, juwmaqlawshı attestaciya bayanlamaları.', ack: [c.dep(STUDY)] }) },
    pupil_home: { g: 'pupil', who: 'pupil', head: ['Oqıwshınıń F.A.Á.', 'Klası', 'Sáneden', 'Sánege shekem'], widths: [46, 14, 20, 20], make: (c) => ({ title: 'Oqıwshını úyde jeke oqıtıwdı shólkemlestiriw haqqında',
      intro: 'Ata-ananıń (nızamlı wákildiń) arzası hám medicinalıq komissiyanıń 20__-jıl «__» ________ kúngi №____ juwmaǵı tiykarında',
      points: [`Tómende kórsetilgen oqıwshı ushın ${c.from} baslap úyde jeke oqıtıw shólkemlestirilsin.`, 'Jeke oqıw jobası hám sabaq kestesi dúzilsin, pán muǵallimleri bekitilsin hám ata-ana menen kelisilsin.', 'Klass basshısı ótilgen sabaqlardıń esabın júrgizsin hám oqıwshınıń ózlestiriwin turaqlı baqlap barsın.', 'Bas esapshı sabaq bergen muǵallimlerdiń miynet haqın belgilengen tártipte esaplasın.', watch(c, c.dep(STUDY))],
      basis: 'ata-ananıń arzası, medicinalıq komissiya juwmaǵı.', ack: [c.dep(STUDY), c.job(ACC, 'Bas esapshı')] }) },
    pupil_absence: { g: 'pupil', who: 'pupil', head: ['Oqıwshınıń F.A.Á.', 'Klası', 'Sáneden', 'Sánege shekem'], widths: [46, 14, 20, 20], make: (c) => ({ title: 'Oqıwshıǵa uzaq múddetli ruqsat beriw haqqında',
      intro: 'Ata-ananıń (nızamlı wákildiń) arzası hám tapsırılǵan hújjetler tiykarında',
      points: ['Tómende kórsetilgen oqıwshıǵa kórsetilgen múddetke sabaqlarǵa qatnaspawǵa ruqsat berilsin.', 'Klass basshısı klass jurnalına tiyisli jazıwdı kirgizsin hám oqıwshı menen baylanısta bolsın.', 'Pán muǵallimleri ótilmey qalǵan temalardı ózlestiriw ushın tapsırmalar bersin hám oqıwshı qaytqannan keyin bilimin tekserisin.', watch(c, c.dep(STUDY))],
      basis: 'ata-ananıń arzası.', ack: [c.dep(STUDY)] }) },
    pupil_award: { g: 'pupil', who: 'pupil', head: ['Oqıwshınıń F.A.Á.', 'Klası', 'Xoshametlew túri'], widths: [46, 14, 40], make: (c) => ({ title: 'Oqıwshılardı xoshametlew haqqında',
      intro: 'Oqıwda, pán olimpiadalarında hám jámiyetlik jumıslarda erisken jetiskenliklerin esapqa alıp',
      points: ['Tómende kórsetilgen oqıwshılar xoshametlensin.', 'Maqtaw qaǵazları (sertifikatlar) saltanatlı jaǵdayda tapsırılsın hám dizimge alınsın.', 'Klass basshıları ata-analarǵa xabar bersin.', watch(c, c.dep(MORAL))],
      basis: 'klass basshılarınıń usınısı.', ack: [c.dep(MORAL)] }) },
    pupil_discipline: { g: 'pupil', who: 'pupil', head: ['Oqıwshınıń F.A.Á.', 'Klası', 'Kóriletuǵın shara'], widths: [46, 14, 40], make: (c) => ({ title: 'Oqıwshıǵa qarata tártip sharasın kóriw haqqında',
      intro: 'Mekteptiń ishki tártip qaǵıydaları buzılǵanı (________) úyrenilip, oqıwshınıń hám ata-ananıń (nızamlı wákildiń) túsinigi tıńlanıp',
      points: ['Tómende kórsetilgen oqıwshıǵa qarata mektep ustavında názerde tutılǵan tártip sharası kórilsin.', 'Klass basshısı hám psixolog oqıwshı hám onıń ata-anası menen jeke islesiw jobasın dúzsin.', 'Buyrıq oqıwshınıń ata-anasına qol qoydırıp tanıstırılsın.', watch(c, c.dep(MORAL))],
      basis: 'klass basshısınıń bildiriw xatı, túsinik xatı, mektep ustavı.', ack: [c.dep(MORAL), c.job(/^psixolog/i, 'Psixolog'), ['Oqıwshınıń ata-anası (nızamlı wákili)', '']] }) },
    /* ---------- main activity ---------- */
    staffing: { g: 'main', make: (c) => ({ title: 'Mekteptiń shtat kestesin tastıyıqlaw haqqında',
      intro: 'Mekteptiń finanslıq-xojalıq jumısların durıs shólkemlestiriw, xızmetkerlerdiń lawazımlıq birliklerin tártipke salıw hám miynet haqı tólewdi belgilew maqsetinde, sonıń menen birge belgilengen tártipte dúzilgen shtat kestesine tiykarlanıp',
      points: [`Kegeyli rayonı qánigelestirilgen mektebiniń usı buyrıqqa qosımsha etilgen shtat kestesi ${c.from} baslap tastıyıqlansın.`, 'Tastıyıqlanǵan shtat kestesi boyınsha mekteptiń ulıwma shtat birlikleri ____ (________) birlik etip belgilensin.',
        'Bas esapshıǵa:\n– shtat kestesi tiykarında miynet haqı esaplaw;\n– ajıratılǵan qarjı sheńberinde tólemlerdi ámelge asırıw;\n– miynet haqı esaplawda tastıyıqlanǵan shtat kestesine ámel etiw tapsırılsın.',
        'Kadrlar boyınsha juwapker xızmetkerge xızmetkerlerdi jumısqa qabıllaw, basqa lawazımǵa ótkeriw hám miynet shártnamaların rásmiylestiriw jumısların tastıyıqlanǵan shtat kestesine muwapıq ámelge asırıw tapsırılsın.', self],
      basis: 'mekteptiń belgilengen tártipte dúzilgen hám tastıyıqlanǵan shtat kestesi.', ack: [c.job(ACC, 'Bas esapshı'), c.job(HR, 'Kadrlar boyınsha qánige')] }) },
    special_classes: { g: 'main', head: ['Klass', 'Baǵdarı', 'Oqıwshılar sanı', 'Klass basshısı'], widths: [14, 34, 18, 34], make: (c) => ({ title: `${c.year}-oqıw jılında qánigelestirilgen klasslardı shólkemlestiriw haqqında`,
      intro: 'Oqıwshılardıń qızıǵıwshılıǵı hám kirisiw sınawlarınıń nátiyjelerin esapqa alıp, pánlerdi tereńlestirip oqıtıw maqsetinde',
      points: [`Tómende kórsetilgen qánigelestirilgen klasslar ${c.from} baslap shólkemlestirilsin.`, 'Oqıw jobası hám sabaq kestesi klasslardıń baǵdarına sáykes dúzilsin.', 'Pán muǵallimleri oqıw baǵdarlamaları hám oqıw quralları menen támiyinlensin.', watch(c, c.dep(STUDY))],
      basis: 'kirisiw sınawları nátiyjeleri, Pedagogikalıq keńes bayanlaması.', ack: [c.dep(STUDY)] }) },
    lesson_time: { g: 'main', make: (c) => ({ title: 'Sabaqlardıń baslanıw waqtın ózgertiw haqqında',
      intro: 'Qısqı dáwirdegi hawa rayı hám oqıwshılardıń mektepke qatnaw sharayatın esapqa alıp, oqıwshılardıń qáwipsizligi hám salamatlıǵın támiyinlew maqsetinde',
      points: [`Mektepte sabaqlar ${c.from} baslap 20__-jıl «__» ________ ge shekem saat __:__ de baslansın.`, 'Jańa qońıraw kestesi dúzilsin hám mektep daǵaza taxtasına, saytına jaylastırılsın.', 'Klass basshıları oqıwshılardı hám ata-analardı jańa waqıt penen tanıstırsın.', 'Xızmetkerlerdiń jumıs waqtı jańa kestege sáykeslestirilsin.', watch(c, c.dep(STUDY))],
      basis: 'Pedagogikalıq keńes bayanlaması.', ack: [c.dep(STUDY), c.dep(MORAL), c.dep(HOUSE)] }) },
    class_heads: { g: 'main', who: 'staff', head: ['Klass', 'Klass basshısı (F.A.Á.)'], widths: [22, 78], make: (c) => ({ title: `${c.year}-oqıw jılına klass basshıların tayınlaw haqqında`,
      intro: 'Oqıw-tárbiya jumısların nátiyjeli shólkemlestiriw hám oqıwshılar menen jeke islesiwdi kúsheytiw maqsetinde',
      points: [`Tómende kórsetilgen muǵallimler ${c.from} baslap klass basshısı etip tayınlansın.`, 'Klass basshıları tárbiyalıq jumıslar jobasın dúzsin, oqıwshılardıń qatnasıwın hám ózlestiriwin turaqlı baqlap barsın, ata-analar menen islesiwdi jolǵa qoysın.', 'Bas esapshı klass basshılıǵı ushın qosımsha haqını belgilengen tártipte esaplasın.', watch(c, c.dep(MORAL))],
      basis: 'Pedagogikalıq keńes bayanlaması.', rows: c.classes.map(x => [x.name, x.head || '']), ack: [c.dep(MORAL), c.job(ACC, 'Bas esapshı')] }) },
    method_groups: { g: 'main', who: 'staff', head: ['Metodbirlespe', 'Basshısı (F.A.Á.)'], widths: [50, 50], make: (c) => ({ title: `${c.year}-oqıw jılına metodbirlespelerdi shólkemlestiriw hám olardıń basshıların tastıyıqlaw haqqında`,
      intro: 'Pán muǵallimleriniń kásiplik sheberligin arttırıw hám metodikalıq jumıslardı sistemalı alıp barıw maqsetinde',
      points: ['Mektepte metodbirlespeler shólkemlestirilsin hám olardıń basshıları tómendegi quramda tastıyıqlansın.', 'Metodbirlespe basshıları «__» ________ ge shekem jıllıq jumıs jobasın usınsın.', 'Metodbirlespe májilisleri jobaǵa muwapıq ótkerilsin hám bayanlama menen rásmiylestirilsin.', watch(c, c.dep(STUDY))],
      basis: 'Pedagogikalıq keńes bayanlaması.', rows: [], ack: [c.dep(STUDY)] }) },
    duty: { g: 'main', who: 'staff', head: ['Kúni', 'Náwbetshi (F.A.Á.)', 'Ornı'], widths: [24, 50, 26], make: (c) => ({ title: 'Mektepte náwbetshilikti shólkemlestiriw haqqında',
      intro: 'Mektepte tártipti saqlaw hám oqıwshılardıń qáwipsizligin támiyinlew maqsetinde',
      points: [`${c.from.charAt(0).toUpperCase() + c.from.slice(1)} baslap náwbetshilik tómendegi kestege muwapıq shólkemlestirilsin.`, 'Náwbetshi muǵallimler sabaq baslanǵanǵa shekem ____ minut aldın keliwi, úzilislerde tártipti baqlawı hám máseleler haqqında dárhal basshılıqqa xabar beriwi shárt.', 'Náwbetshilik dápteri júrgizilsin.', watch(c, c.dep(MORAL))],
      basis: '', rows: ['Dúyshembi', 'Siyshembi', 'Sárshembi', 'Piyshembi', 'Juma', 'Shembi'].map(d => [d, '', '']), ack: [c.dep(MORAL)] }) },
    workload: { g: 'main', who: 'staff', head: ['Muǵallimniń F.A.Á.', 'Páni', 'Háptelik saat'], widths: [50, 32, 18], make: (c) => ({ title: `${c.year}-oqıw jılına pedagoglardıń oqıw júklemesin (tarifikaciyanı) tastıyıqlaw haqqında`,
      intro: 'Tayanısh oqıw jobası, klasslar sanı hám pedagoglardıń qánigeligi menen kategoriyasın esapqa alıp',
      points: [`Pedagoglardıń oqıw júklemesi ${c.from} baslap tómendegi kólemde tastıyıqlansın.`, 'Bas esapshı miynet haqını tastıyıqlanǵan tarifikaciya dizimi tiykarında esaplasın.', 'Kadrlar boyınsha qánige pedagoglardı oqıw júklemesi menen qol qoydırıp tanıstırsın.', watch(c, c.dep(STUDY))],
      basis: 'tarifikaciya komissiyasınıń bayanlaması.', ack: [c.dep(STUDY), c.job(ACC, 'Bas esapshı'), c.job(HR, 'Kadrlar boyınsha qánige')] }) },
    commission: { g: 'main', who: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Komissiyadaǵı wazıypası'], widths: [40, 34, 26], make: () => ({ title: '________ komissiyasın dúziw haqqında',
      intro: '________ maqsetinde',
      points: ['Komissiya tómendegi quramda dúzilsin.', 'Komissiya óz jumısın ________ qaǵıydalarına muwapıq alıp barsın.', 'Komissiya jumısınıń nátiyjesi «__» ________ ge shekem bayanlama menen rásmiylestirilip, direktorǵa usınılsın.', self],
      basis: '', rows: [['', '', 'Baslıǵı'], ['', '', 'Aǵzası'], ['', '', 'Aǵzası']], ack: [] }) },
    clubs: { g: 'main', who: 'staff', head: ['Dógerek', 'Basshısı (F.A.Á.)', 'Kúni hám waqtı'], widths: [34, 40, 26], make: (c) => ({ title: `${c.year}-oqıw jılında dógereklerdi shólkemlestiriw haqqında`,
      intro: 'Oqıwshılardıń bos waqtın mazmunlı ótkeriw, olardıń qábiletin hám qızıǵıwshılıǵın rawajlandırıw maqsetinde',
      points: [`Tómende kórsetilgen dógerekler ${c.from} baslap shólkemlestirilsin.`, 'Dógerek basshıları jumıs jobasın dúzsin, oqıwshılar dizimin hám qatnasıw jurnalın júrgizsin.', 'Klass basshıları oqıwshılardı hám ata-analardı dógerekler kestesi menen tanıstırsın.', watch(c, c.dep(MORAL))],
      basis: 'dógereklerdiń jumıs jobaları.', ack: [c.dep(MORAL)] }) },
    olympiad: { g: 'main', who: 'staff', head: ['Pán', 'Sánesi', 'Juwapker (F.A.Á.)'], widths: [34, 22, 44], make: (c) => ({ title: `${c.year}-oqıw jılında pán olimpiadalarınıń mektep basqıshın ótkeriw haqqında`,
      intro: 'Talantlı oqıwshılardı anıqlaw hám olardı keyingi basqıshlarǵa tayarlaw maqsetinde',
      points: ['Pán olimpiadalarınıń mektep basqıshı tómendegi kestege muwapıq ótkerilsin.', 'Juwapker muǵallimler tapsırmalardıń qupıyalılıǵın hám bahalawdıń ádilligin támiyinlesin.', 'Jeńimpazlar dizimi bayanlama menen rásmiylestirilip, rayon basqıshına usınılsın.', watch(c, c.dep(STUDY))],
      basis: 'olimpiadalar haqqındaǵı Reje.', ack: [c.dep(STUDY)] }) },
    exam: { g: 'main', who: 'staff', head: ['Klass', 'Pán', 'Sánesi', 'Juwapker (F.A.Á.)'], widths: [14, 28, 18, 40], make: (c) => ({ title: `${c.year}-oqıw jılında imtixanlardı (juwmaqlawshı attestaciyanı) ótkeriw haqqında`,
      intro: 'Oqıwshılardıń bilimin obyektiv bahalaw hám imtixanlardı shólkemlesken túrde ótkeriw maqsetinde',
      points: ['Imtixanlar tómendegi kestege muwapıq ótkerilsin.', 'Imtixan materialları belgilengen tártipte tayarlansın hám qupıya saqlansın.', 'Imtixan bólmeleri sanitariya hám qáwipsizlik talaplarına sáykes tayarlansın.', 'Nátiyjeler bayanlama menen rásmiylestirilsin hám klass jurnalına jazılsın.', watch(c, c.dep(STUDY))],
      basis: '', ack: [c.dep(STUDY)] }) },
    event: { g: 'main', who: 'pupil', head: ['Oqıwshınıń F.A.Á.', 'Klası'], widths: [74, 26], make: (c) => ({ title: 'Oqıwshılardı sayaxatqa (ilajǵa) alıp barıw haqqında',
      intro: 'Oqıwshılardıń bilimin hám dúnyaǵa kózqarasın keńeytiw maqsetinde',
      points: ['Tómende kórsetilgen oqıwshılar 20__-jıl «__» ________ kúni ________ ǵa alıp barılsın. Jolǵa shıǵıw waqtı __:__, qaytıw waqtı __:__.', 'Oqıwshılardıń ómiri hám salamatlıǵı ushın juwapkershilik joldaǵı hám ilaj dawamında ________ zimmesine júklensin.', 'Juwapker xızmetkerler oqıwshılar menen qáwipsizlik qaǵıydaları boyınsha túsindiriw jumısların ótkersin hám ata-analardıń jazba razılıǵın alsın.', 'Transport quralınıń texnikalıq jaǵdayı hám aydawshınıń hújjetleri jolǵa shıǵıwdan aldın tekserilsin.', watch(c, c.dep(MORAL))],
      basis: 'ata-analardıń jazba razılıqları.', ack: [c.dep(MORAL)] }) },
    labour_safety: { g: 'main', who: 'staff', head: ['Bólme (orın)', 'Juwapker (F.A.Á.)'], widths: [44, 56], make: (c) => ({ title: 'Miynetti qorǵaw hám texnika qáwipsizligi boyınsha juwapkerlerdi tayınlaw haqqında',
      intro: 'Ózbekstan Respublikasınıń miynetti qorǵaw haqqındaǵı nızamshılıǵı talapların orınlaw, xızmetkerler hám oqıwshılardıń qáwipsizligin támiyinlew maqsetinde',
      points: [`Mektep boyınsha miynetti qorǵaw hám texnika qáwipsizligi ushın ulıwma juwapkershilik ${(c.dep(HOUSE)[1] || B)} zimmesine júklensin.`, 'Bólmeler hám laboratoriyalar boyınsha tómendegi juwapkerler tayınlansın.', 'Juwapkerler kórsetpe beriw (instruktaj) jurnalların júrgizsin hám qáwip-qáter anıqlansa, dárhal basshılıqqa xabar bersin.', self],
      basis: '', ack: [c.dep(HOUSE)] }) },
    fire_safety: { g: 'main', who: 'staff', head: ['Bólme (orın)', 'Juwapker (F.A.Á.)'], widths: [44, 56], make: (c) => ({ title: 'Órt qáwipsizligin támiyinlew haqqında',
      intro: 'Mektep imaratlarında órt qáwipsizligi talapların orınlaw hám órttiń aldın alıw maqsetinde',
      points: [`Mektep boyınsha órt qáwipsizligi ushın juwapkershilik ${(c.dep(HOUSE)[1] || B)} zimmesine júklensin.`, 'Imarat hám bólmeler boyınsha tómendegi juwapkerler tayınlansın.', 'Órt óshiriw quralları tekserilsin, evakuaciya jobaları kórinetuǵın orınlarǵa ilinsin hám shıǵıw jolları bos saqlansın.', 'Oqıwshılar hám xızmetkerler menen evakuaciya shınıǵıwı «__» ________ kúni ótkerilsin.', self],
      basis: '', ack: [c.dep(HOUSE)] }) },
    work_plan: { g: 'main', make: (c) => ({ title: `${c.year}-oqıw jılına mekteptiń jıllıq jumıs jobasın tastıyıqlaw haqqında`,
      intro: 'Mekteptiń oqıw-tárbiya jumısların jobalı shólkemlestiriw maqsetinde hám Pedagogikalıq keńestiń 20__-jıl «__» ________ kúngi №____ bayanlaması tiykarında',
      points: ['Mekteptiń jıllıq jumıs jobası usı buyrıqqa qosımshaǵa muwapıq tastıyıqlansın.', 'Direktordıń orınbasarları óz baǵdarları boyınsha jobanıń óz waqtında orınlanıwın támiyinlesin.', 'Jobanıń orınlanıwı Pedagogikalıq keńeste hár sherekte dodalansın.', self],
      basis: 'Pedagogikalıq keńes bayanlaması.', ack: [c.dep(STUDY), c.dep(MORAL), c.dep(HOUSE)] }) },
    timetable: { g: 'main', make: (c) => ({ title: 'Sabaq kestesin tastıyıqlaw haqqında',
      intro: 'Oqıw processin durıs shólkemlestiriw, oqıw jobası hám sanitariya talapların orınlaw maqsetinde',
      points: [`Mekteptiń sabaq kestesi usı buyrıqqa qosımshaǵa muwapıq ${c.from} baslap tastıyıqlansın.`, 'Sabaq kestesi mektep daǵaza taxtasına hám saytına jaylastırılsın.', 'Muǵallimler sabaqlardı tastıyıqlanǵan keste boyınsha ótsin; kesteni ruqsatsız ózgertiwge jol qoyılmasın.', watch(c, c.dep(STUDY))],
      basis: 'tayanısh oqıw jobası.', ack: [c.dep(STUDY)] }) },
    lesson_replace: { g: 'main', who: 'staff', head: ['Sánesi', 'Klass, pán', 'Ornına sabaq beretuǵın muǵallim (F.A.Á.)', 'Saat'], widths: [18, 28, 42, 12], make: (c) => ({ title: 'Joq muǵallimniń sabaqların almastırıw haqqında',
      intro: 'Muǵallim ________ niń 20__-jıl «__» ________ den «__» ________ ge shekem jumısta bolmawına baylanıslı, oqıw baǵdarlamasınıń tolıq orınlanıwın támiyinlew maqsetinde',
      points: ['Sabaqlar tómendegi kestege muwapıq almastırılsın.', 'Almastırıwshı muǵallimler ótilgen temalardı klass jurnalına óz waqtında jazsın.', 'Almastırılǵan sabaqlar esapqa alınsın hám bas esapshı olar ushın haqını belgilengen tártipte esaplasın.', watch(c, c.dep(STUDY))],
      basis: 'muǵallimniń jumısta bolmawın tastıyıqlaytuǵın hújjet.', ack: [c.dep(STUDY), c.job(ACC, 'Bas esapshı')] }) },
    admission: { g: 'main', who: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Komissiyadaǵı wazıypası'], widths: [40, 34, 26], make: (c) => ({ title: `${c.year}-oqıw jılına qabıl etiw komissiyasın dúziw haqqında`,
      intro: 'Mektepke oqıwshılardı qabıl etiwdi ashıq, ádil hám belgilengen tártipte ótkeriw maqsetinde',
      points: ['Qabıl etiw komissiyası tómendegi quramda dúzilsin.', 'Komissiya hújjetlerdi qabıl etiw múddetleri hám tártibin mektep saytında hám daǵaza taxtasında járiyalasın.', 'Komissiya arzalardı dizimge alsın hám hár bir májilisin bayanlama menen rásmiylestirsin.', self],
      basis: 'oqıwshılardı qabıl etiw tártibi haqqındaǵı Reje.', rows: [['', '', 'Baslıǵı'], ['', '', 'Xatkeri'], ['', '', 'Aǵzası']], ack: [] }) },
    attestation: { g: 'main', who: 'staff', head: ['Pedagogtıń F.A.Á.', 'Lawazımı', 'Talap etip atırǵan kategoriyası'], widths: [42, 26, 32], make: (c) => ({ title: `${c.year}-oqıw jılında pedagog xızmetkerler attestaciyasın shólkemlestiriw haqqında`,
      intro: 'Pedagog xızmetkerlerdiń kásiplik dárejesin anıqlaw hám olardı attestaciyaǵa shólkemlesken túrde tayarlaw maqsetinde',
      points: ['Attestaciyadan ótetuǵın pedagoglar dizimi tastıyıqlansın (tómende keltirilgen).', 'Pedagoglar kerekli hújjetlerdi 20__-jıl «__» ________ ge shekem tapsırsın.', 'Metodbirlespe basshıları pedagoglarǵa metodikalıq járdem kórsetsin.', 'Kadrlar boyınsha qánige hújjetlerdi tekserip, belgilengen tártipte usınsın.', watch(c, c.dep(STUDY))],
      basis: 'pedagoglardıń arzaları, attestaciya tártibi haqqındaǵı Reje.', ack: [c.dep(STUDY), c.job(HR, 'Kadrlar boyınsha qánige')] }) },
    canteen: { g: 'main', who: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Komissiyadaǵı wazıypası'], widths: [40, 34, 26], make: (c) => ({ title: 'Oqıwshılardıń awqatlanıwın shólkemlestiriw hám baqlaw haqqında',
      intro: 'Oqıwshılardı sapalı hám qáwipsiz awqat penen támiyinlew, sanitariya qaǵıydalarınıń orınlanıwın baqlaw maqsetinde',
      points: [`${c.from.charAt(0).toUpperCase() + c.from.slice(1)} baslap oqıwshılardıń awqatlanıwın baqlaw komissiyası tómendegi quramda dúzilsin.`, 'Komissiya azıq-awqat ónimleriniń sapasın, saqlaw múddetin hám tayar awqattı hár kúni tekserip, nátiyjesin jurnalǵa jazsın.', 'Oqıwshılardıń awqatlanıw kestesi dúzilsin, náwbetshi muǵallimler asxanada tártipti baqlasın.', 'Asxana xızmetkerleriniń medicinalıq tekseriwden ótkeni qadaǵalansın.', watch(c, c.dep(HOUSE))],
      basis: 'sanitariya qaǵıydaları hám normaları.', rows: [['', '', 'Baslıǵı'], ['', '', 'Aǵzası'], ['', '', 'Aǵzası']], ack: [c.dep(HOUSE)] }) },
    inventory: { g: 'main', who: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Komissiyadaǵı wazıypası'], widths: [40, 34, 26], make: (c) => ({ title: 'Mektep múlkin inventarizaciyadan ótkeriw haqqında',
      intro: 'Mekteptiń tiykarǵı quralları hám materiallıq baylıqlarınıń saqlanıwın hám esabınıń durıslıǵın tekseriw maqsetinde',
      points: ['Inventarizaciya ótkeriw ushın komissiya tómendegi quramda dúzilsin.', 'Inventarizaciya 20__-jıl «__» ________ den «__» ________ ge shekem, 20__-jıl «__» ________ jaǵdayı boyınsha ótkerilsin.', 'Materiallıq juwapker xızmetkerler barlıq hújjetlerdi komissiyaǵa usınsın.', 'Komissiya nátiyjelerdi inventarizaciya dizimi hám akt penen rásmiylestirip, direktorǵa usınsın.', self],
      basis: '', rows: [['', '', 'Baslıǵı'], ['', '', 'Aǵzası'], ['', '', 'Aǵzası']], ack: [c.dep(HOUSE), c.job(ACC, 'Bas esapshı')] }) },
    seal_archive: { g: 'main', who: 'staff', head: ['Wazıypası', 'Juwapker (F.A.Á.)', 'Lawazımı'], widths: [38, 36, 26], make: (c) => ({ title: 'Mór, blankalar hám arxiv ushın juwapkerlerdi tayınlaw haqqında',
      intro: 'Mekteptiń móri, shtampı, gerbli blankaları hám arxiv hújjetleriniń durıs paydalanılıwın hám saqlanıwın támiyinlew maqsetinde',
      points: [`Tómende kórsetilgen xızmetkerler ${c.from} baslap juwapker etip tayınlansın.`, 'Mór hám blankalar qulıplanatuǵın metall shkafta (seyfte) saqlansın hám arnawlı jurnalda esapqa alınsın.', 'Mórdi direktordıń qolı qoyılmaǵan yamasa toltırılmaǵan hújjetke basıw qadaǵan etilsin.', 'Juwapker almasqanda mór, blankalar hám arxiv hújjetleri akt boyınsha tapsırılsın.', self],
      basis: '', rows: [['Mór hám shtamp', '', ''], ['Gerbli blankalar', '', ''], ['Arxiv hújjetleri', '', '']], ack: [] }) },
    civil_protection: { g: 'main', who: 'staff', head: ['Wazıypası (toparı)', 'Juwapker (F.A.Á.)'], widths: [46, 54], make: (c) => ({ title: 'Mektepte puqara qorǵanısın shólkemlestiriw haqqında',
      intro: 'Oqıwshılardı hám xızmetkerlerdi ayrıqsha jaǵdaylardan qorǵaw hám olardı durıs háreket etiwge úyretiw maqsetinde',
      points: ['Mekteptiń puqara qorǵanısı toparları dúzilsin hám olarǵa tómendegi juwapkerler bekitilsin.', 'Puqara qorǵanısı boyınsha jıllıq joba hám evakuaciya jobası dúzilsin yamasa jańalansın.', 'Oqıwshılar hám xızmetkerler menen shınıǵıw sabaqları jobaǵa muwapıq ótkerilsin.', self],
      basis: '', rows: [['Puqara qorǵanısı shtabı baslıǵı', ''], ['Evakuaciya', ''], ['Baylanıs hám xabar beriw', ''], ['Birinshi medicinalıq járdem', ''], ['Órtke qarsı gúres', '']], ack: [] }) },
    prof_day: { g: 'main', who: 'staff', head: ['Sánesi', 'Seminar-trener (F.A.Á.)', 'Seminar teması'], widths: [16, 34, 50], make: (c) => {
      const on = (who) => `${who[0].charAt(0).toLowerCase() + who[0].slice(1)} ${who[1] || B} zimmesine júklensin`;
      return { title: 'Kásiplik rawajlanıw kúnin shólkemlestiriw haqqında',
      intro: 'Ózbekstan Respublikası Prezidentiniń «Mektepke shekemgi hám mektep bilimlendiriw shólkemleri xızmetkerlerin úzliksiz kásiplik rawajlandırıw sistemasın jetilistiriw boyınsha qosımsha ilajlar haqqında» 2024-jıl 21-iyundaǵı PQ-231-sanlı qararın, Mektepke shekemgi hám mektep bilimlendiriw ministriniń 2024-jıl 7-avgusttaǵı 246-sanlı buyrıǵın hám Qánigelestirilgen bilimlendiriw mákemeleri agentliginiń 2025-jıl 14-oktyabrdegi 160-AF sanlı buyrıǵın orınlaw maqsetinde',
      points: [`${c.from} baslap mektep oqıtıwshıları ushın «Kásiplik rawajlanıw kúni» (keyingi orınlarda – KRK) hár hápteniń shembi kúni saat 10:00 de ótkerilsin. Oqıwshılardıń kanikulı waqtında KRK hápteniń basqa jumıs kúnlerinde de ótkeriliwi múmkin.`,
        'KRK seminarları tómendegi kestege muwapıq ótkerilsin. Seminar-trenerler seminar materialların hám tapsırmaların aldın ala tayarlasın.',
        'Mekteptiń barlıq oqıtıwshıları KRK ilajların ótkeriw tártibi menen tanıstırılsın hám olardıń KRK ilajlarına qatnasıwı támiyinlensin.',
        `KRK ushın klass xanaların ajıratıw, olardı kompyuter, elektron doska, proektor hám úzliksiz internet penen támiyinlew ${on(c.dep(HOUSE))}.`,
        `KRK oqıw jobaların tastıyıqlaw, pedagoglardıń KRK ilajlarına qatnasıwın hám belsendiligin qadaǵalaw, KRK ilajların oqıtıwshılardıń háptelik sabaq júklemesin esapqa alıp rejelestiriw ${on(c.dep(STUDY))}.`,
        'KRK qatnasıwı hám seminar temaları mektep portalınıń «Kásiplik rawajlanıw kúni» betinde júritilsin.', self],
      basis: 'Ózbekstan Respublikası Prezidentiniń 2024-jıl 21-iyundaǵı PQ-231-sanlı qararı, Mektepke shekemgi hám mektep bilimlendiriw ministriniń 2024-jıl 7-avgusttaǵı 246-sanlı buyrıǵı, Qánigelestirilgen bilimlendiriw mákemeleri agentliginiń 2025-jıl 14-oktyabrdegi 160-AF sanlı buyrıǵı.',
      ack: [c.dep(STUDY), c.dep(HOUSE)] }; } },
    general: { g: 'main', make: () => ({ title: '________ haqqında', intro: '________ maqsetinde', points: ['________', '________', self], basis: '', ack: [] }) },
    /* ---------- staff: only the writer, the director and the HR specialist see these ---------- */
    staff_hire: { g: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Stavka', 'Jumıs baslaw sánesi'], widths: [42, 26, 12, 20], make: (c) => ({ title: 'Jumısqa qabıl etiw haqqında', intro: law,
      points: ['Tómende kórsetilgen xızmetker miynet shártnaması tiykarında jumısqa qabıl etilsin.', 'Sınaw múddeti: ________.', 'Bas esapshı miynet haqını shtat kestesi tiykarında esaplasın.', 'Kadrlar boyınsha qánige xızmetkerdi usı buyrıq, ishki tártip qaǵıydaları hám lawazım kórsetpesi menen qol qoydırıp tanıstırsın.'],
      basis: 'xızmetkerdiń arzası, 20__-jıl «__» ________ kúngi №____ miynet shártnaması.', ack: [['', ''], c.job(HR, 'Kadrlar boyınsha qánige'), c.job(ACC, 'Bas esapshı')] }) },
    staff_move: { g: 'staff', who: 'staff', head: ['F.A.Á.', 'Házirgi lawazımı', 'Jańa lawazımı', 'Sánesi'], widths: [36, 24, 24, 16], make: (c) => ({ title: 'Xızmetkerdi basqa jumısqa ótkeriw haqqında', intro: law,
      points: ['Tómende kórsetilgen xızmetker óz razılıǵı menen basqa jumısqa ótkerilsin.', 'Miynet shártnamasına tiyisli ózgeris kirgizilsin.', 'Bas esapshı miynet haqını jańa lawazım boyınsha esaplasın.'],
      basis: 'xızmetkerdiń arzası (razılıǵı), miynet shártnamasına qosımsha kelisim.', ack: [c.job(HR, 'Kadrlar boyınsha qánige'), c.job(ACC, 'Bas esapshı')] }) },
    staff_dismiss: { g: 'staff', who: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Sońǵı jumıs kúni'], widths: [46, 32, 22], make: (c) => ({ title: 'Miynet shártnamasın biykar etiw haqqında', intro: law,
      points: ['Tómende kórsetilgen xızmetker menen dúzilgen miynet shártnaması biykar etilsin.', 'Bas esapshı xızmetker menen tolıq esap-kitap etsin, paydalanılmaǵan miynet demalısınıń ____ kúni ushın kompensaciya tólesin.', 'Kadrlar boyınsha qánige miynet dáptershesin (elektron miynet dápteri maǵlıwmatın) hám buyrıq nusqasın sońǵı jumıs kúni bersin.'],
      basis: 'xızmetkerdiń arzası.', ack: [c.job(HR, 'Kadrlar boyınsha qánige'), c.job(ACC, 'Bas esapshı')] }) },
    staff_leave: { g: 'staff', who: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Sáneden', 'Sánege shekem', 'Kún'], widths: [36, 26, 14, 14, 10], make: (c) => ({ title: 'Miynet demalısın beriw haqqında', intro: law,
      points: ['Tómende kórsetilgen xızmetkerlerge miynet demalısı berilsin.', 'Bas esapshı demalıs haqın demalıs baslanǵanǵa shekem belgilengen múddette tólesin.', 'Demalıs dáwirinde xızmetkerdiń wazıypası ________ ǵa júklensin.'],
      basis: 'demalıslar kestesi, xızmetkerdiń arzası.', ack: [c.job(HR, 'Kadrlar boyınsha qánige'), c.job(ACC, 'Bas esapshı')] }) },
    staff_trip: { g: 'staff', who: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Baratuǵın jeri', 'Múddeti'], widths: [34, 24, 22, 20], make: (c) => ({ title: 'Xızmetkerdi xızmet saparına jiberiw haqqında', intro: '________ ǵa qatnasıw maqsetinde',
      points: ['Tómende kórsetilgen xızmetkerler xızmet saparına jiberilsin.', 'Bas esapshı sapar qárejetlerin belgilengen tártipte tólesin.', 'Xızmetkerler sapardan qaytqannan keyin ____ kún ishinde esabat tapsırsın.', 'Sapar dáwirindegi sabaqlardı almastırıw shólkemlestirilsin.'],
      basis: 'shaqırıw xatı.', ack: [c.dep(STUDY), c.job(ACC, 'Bas esapshı')] }) },
    staff_reward: { g: 'staff', who: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Xoshametlew túri'], widths: [42, 30, 28], make: (c) => ({ title: 'Xızmetkerlerdi xoshametlew haqqında', intro: '________ ushın hám jumıstaǵı jetiskenliklerin esapqa alıp',
      points: ['Tómende kórsetilgen xızmetkerler xoshametlensin.', 'Bas esapshı tólemlerdi ajıratılǵan qarjı sheńberinde ámelge asırsın.', 'Kadrlar boyınsha qánige xoshametlew haqqındaǵı jazıwdı tiyisli hújjetlerge kirgizsin.'],
      basis: 'usınıs xatı.', ack: [c.job(HR, 'Kadrlar boyınsha qánige'), c.job(ACC, 'Bas esapshı')] }) },
    staff_discipline: { g: 'staff', who: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Intizamıy jaza túri'], widths: [42, 30, 28], make: (c) => ({ title: 'Intizamıy jaza qollanıw haqqında', intro: `${law}, miynet intizamı buzılǵanı (________) hám xızmetkerdiń jazba túsinigi úyrenilip`,
      points: ['Tómende kórsetilgen xızmetkerge intizamıy jaza qollanılsın.', 'Kadrlar boyınsha qánige xızmetkerdi usı buyrıq penen belgilengen múddette qol qoydırıp tanıstırsın.', self],
      basis: 'xızmetkerdiń 20__-jıl «__» ________ kúngi túsinik xatı, bildiriw xatı.', ack: [c.job(HR, 'Kadrlar boyınsha qánige')] }) },
    staff_acting: { g: 'staff', who: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Sáneden', 'Sánege shekem'], widths: [40, 28, 16, 16], make: (c) => ({ title: 'Direktor wazıypasın waqtınsha atqarıwdı júklew haqqında', intro: 'Mektep direktorınıń ________ sebepli jumısta bolmawına baylanıslı',
      points: ['Direktor wazıypasın waqtınsha atqarıw tómende kórsetilgen xızmetkerge júklensin.', 'Oǵan usı múddette mektep hújjetlerine qol qoyıw huqıqı ________ sheńberinde berilsin.', 'Bas esapshı qosımsha haqını belgilengen tártipte esaplasın.'],
      basis: 'direktordıń demalısı (xızmet saparı) haqqındaǵı hújjet.', ack: [c.job(HR, 'Kadrlar boyınsha qánige'), c.job(ACC, 'Bas esapshı')] }) },
    staff_bonus: { g: 'staff', who: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Túri', 'Muǵdarı'], widths: [38, 26, 18, 18], make: (c) => ({ title: 'Xızmetkerlerge ústeme haqı hám sıylıq beriw haqqında', intro: 'Xızmetkerlerdiń jumıstaǵı nátiyjelerin esapqa alıp hám komissiyanıń 20__-jıl «__» ________ kúngi №____ bayanlaması tiykarında',
      points: ['Tómende kórsetilgen xızmetkerlerge ústeme haqı (sıylıq) berilsin.', 'Bas esapshı tólemlerdi ajıratılǵan qarjı sheńberinde ámelge asırsın.'],
      basis: 'komissiya bayanlaması.', ack: [c.job(ACC, 'Bas esapshı')] }) },
    staff_aid: { g: 'staff', who: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Muǵdarı'], widths: [48, 30, 22], make: (c) => ({ title: 'Xızmetkerge materiallıq járdem kórsetiw haqqında', intro: 'Xızmetkerdiń arzası hám tapsırılǵan hújjetler tiykarında',
      points: ['Tómende kórsetilgen xızmetkerge materiallıq járdem kórsetilsin.', 'Bas esapshı tólemdi ajıratılǵan qarjı sheńberinde ámelge asırsın.'],
      basis: 'xızmetkerdiń arzası.', ack: [c.job(ACC, 'Bas esapshı')] }) },
    staff_combine: { g: 'staff', who: 'staff', head: ['F.A.Á.', 'Tiykarǵı lawazımı', 'Qosımsha lawazımı', 'Haqısı', 'Múddeti'], widths: [30, 20, 20, 14, 16], make: (c) => ({ title: 'Lawazımlardı qosıp alıp barıw haqqında', intro: law,
      points: ['Tómende kórsetilgen xızmetkerge óz razılıǵı menen qosımsha lawazım wazıypaların atqarıwǵa ruqsat berilsin.', 'Miynet shártnamasına qosımsha kelisim dúzilsin.', 'Bas esapshı qosımsha haqını kelisimge muwapıq esaplasın.'],
      basis: 'xızmetkerdiń arzası, miynet shártnamasına qosımsha kelisim.', ack: [c.job(HR, 'Kadrlar boyınsha qánige'), c.job(ACC, 'Bas esapshı')] }) },
    staff_maternity: { g: 'staff', who: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Demalıs túri', 'Sáneden', 'Sánege shekem'], widths: [32, 20, 20, 14, 14], make: (c) => ({ title: 'Hámiledarlıq hám tuwıw yamasa bala kútimi demalısın beriw haqqında', intro: law,
      points: ['Tómende kórsetilgen xızmetkerge demalıs berilsin.', 'Bas esapshı tiyisli napaqanı belgilengen tártipte hám múddette esaplasın.', 'Demalıs dáwirinde xızmetkerdiń jumıs ornı saqlansın, onıń wazıypası ________ ǵa waqtınsha júklensin.'],
      basis: 'xızmetkerdiń arzası, tiyisli hújjet.', ack: [c.job(HR, 'Kadrlar boyınsha qánige'), c.job(ACC, 'Bas esapshı')] }) },
    staff_unpaid: { g: 'staff', who: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Sáneden', 'Sánege shekem', 'Kún'], widths: [36, 26, 14, 14, 10], make: (c) => ({ title: 'Miynet haqı saqlanbaytuǵın demalıs beriw haqqında', intro: law,
      points: ['Tómende kórsetilgen xızmetkerge miynet haqı saqlanbaytuǵın demalıs berilsin.', 'Demalıs dáwirinde xızmetkerdiń wazıypası ________ ǵa júklensin.', 'Bas esapshı tiyisli esap-kitaptı ámelge asırsın.'],
      basis: 'xızmetkerdiń arzası.', ack: [c.job(HR, 'Kadrlar boyınsha qánige'), c.job(ACC, 'Bas esapshı')] }) },
    staff_dayoff: { g: 'staff', who: 'staff', head: ['F.A.Á.', 'Lawazımı', 'Jumıs kúni', 'Ornın toltırıw (haqı yamasa basqa demalıs kúni)'], widths: [34, 22, 16, 28], make: (c) => ({ title: 'Dem alıs (bayram) kúni jumısqa tartıw haqqında', intro: `${law}, ________ jumısın orınlaw zárúrligine baylanıslı`,
      points: ['Tómende kórsetilgen xızmetkerler óz razılıǵı menen kórsetilgen kúni jumısqa tartılsın.', 'Dem alıs kúngi jumıs ushın haqı tólensin yamasa kestede kórsetilgendey basqa demalıs kúni berilsin.', 'Bas esapshı hám kadrlar boyınsha qánige jumıs waqtın tabelde durıs kórsetsin.'],
      basis: 'xızmetkerlerdiń jazba razılıǵı.', ack: [c.job(HR, 'Kadrlar boyınsha qánige'), c.job(ACC, 'Bas esapshı')] }) }
  };
  // what the page knows → what a draft needs
  const ctx = (home, from, day) => { const [y, m] = String(day).split('-').map(Number), a = m >= 7 ? y : y - 1;
    const find = (l, re, job) => { const p = (l || []).find(x => re.test(x.job || '')); return [p?.job || job, p?.name || '']; };
    return { from, year: `${a}/${a + 1}`, classes: home.classes || [], dep: (re) => find(home.deputies, re, 'Direktordıń orınbasarı'), job: (re, name) => [name, find(home.staff, re, name)[1]] }; };
  const draft = (kind, c) => { const k = LIST[kind], d = k.make(c); return { rows: [], ...d, kind, head: k.head || [], widths: k.widths || [] }; };
  const blanks = (d) => JSON.stringify([d.title, d.intro, d.points, d.basis, d.rows, d.ack]).split(/_{2,}/).length - 1;
  // A new draft from an earlier order. o = { from, to, date, data }: from/to = its "in force" date and today's, both written out (ORD.from); date = its own day (ISO); today = ISO.
  // "In force from" becomes today, school years move on by as many years as have passed, every other date near the old order becomes an empty place
  // (so no number is given until it is filled in). Dates from other years stay: they belong to laws. Names stay: staffGone() lists those no longer on the staff list.
  const MON = 'yanvar|fevral|mart|aprel|may|iyun|iyul|avgust|sentyabr|oktyabr|noyabr|dekabr', SP = '[\\s\\u00a0]+', HOLE = '\u0001';
  const school = (d) => { const [y, m] = String(d).split('-').map(Number); return m >= 7 ? y : y - 1; };
  const DATE = new RegExp(`(?:(20\\d\\d)-jıl(?:dıń)?${SP})?(?:«\\s*(\\d{1,2})\\s*»[\\s\\u00a0]*|(?<![\\d.-])(\\d{1,2})-)(${MON})(\\p{L}*)(?:${SP}(20\\d\\d)-jıl)?`, 'giu');
  const DAY_HEAD = /^(sánesi|sáneden|sánege shekem|múddeti|kún|jumıs kúni|sońǵı jumıs kúni|jumıs baslaw sánesi)$/i;
  const copy = ({ from, to, date, today, data }) => {
    const step = school(today) - school(date), y0 = +String(date).slice(0, 4), near = (y) => !y || Math.abs(+y - y0) <= 1;
    const old = from ? new RegExp(from.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/[\s\u00a0]+/g, SP), 'g') : null;
    const text = (v) => { let s = String(v ?? ''); if (old) s = s.replace(old, HOLE);
      s = s.replace(/(20\d\d)([\/–-])(20\d\d)/g, (m, a, x, b) => (+b === +a + 1 ? `${+a + step}${x}${+b + step}` : m));
      // a date followed by a document number ("… 14-oktyabrdegi 160-AF sanlı buyrıǵı") belongs to a law or an order above: it stays
      const law = (str, at) => /^\s+\d[\w\/-]*[- ]sanlı/u.test(str.slice(at, at + 40));
      s = s.replace(DATE, (m, ya, q, d, mon, end, yb, at, str) => (!near(ya || yb) || law(str, at + m.length) ? m : `${ya ? '20__-jıl ' : ''}«__» ________${end ? ' ' + end : ''}${yb ? ' 20__-jıl' : ''}`));
      s = s.replace(/(?<!\d)\d{1,2}\.\d{1,2}\.(20\d\d)(?!\d)/g, (m, y) => (near(y) ? '____' : m));
      s = s.replace(/(«__» ________(?: \p{L}+)? )№\s*\d[\w\/-]*/gu, '$1№____');   // the number of the minutes of that day
      return s.split(HOLE).join(to); };
    const head = [...(data.head || [])], isDay = head.map(h => DAY_HEAD.test(h));
    return { title: text(data.title), intro: text(data.intro), basis: text(data.basis), points: (data.points || []).map(text), head, widths: data.widths ? [...data.widths] : null,
      rows: (data.rows || []).map(r => r.map((c, i) => (isDay[i] && String(c).trim() && /\d/.test(c) ? '____' : text(c)))), ack: (data.ack || []).map(a => [...a]) };
  };
  // names in the tables of a copied order that are not on today's staff list (teachers who left, or a different spelling)
  const staffGone = (kind, d, staff) => { const key = (n) => String(n || '').toLowerCase().replace(/[^\p{L}]+/gu, ' ').trim().split(' ').slice(0, 2).sort().join(' '), have = new Set((staff || []).map(p => key(p.name)));
    const i = LIST[kind]?.who === 'staff' ? d.head.findIndex(h => /F\.A\.Á\./.test(h)) : -1, l = [...(i < 0 ? [] : d.rows.map(r => r[i])), ...d.ack.map(a => a[1])];
    return [...new Set(l.filter(n => /\p{L}/u.test(n || '') && !have.has(key(n))))]; };
  return { LIST, copy, staffGone, GROUPS: ['pupil', 'main', 'staff'], ctx, draft, blanks, group: (k) => (k === 'class_transfer' ? 'pupil' : LIST[k]?.g) };
})();
if (typeof module !== 'undefined') module.exports = ORK;
