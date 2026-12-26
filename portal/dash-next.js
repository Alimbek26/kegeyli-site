// Dashboard card "Steps for this week" (dashboard.html, #nextCard): students of grades 9–11, switch FEATURES.nextstep.
// The same steps as the student page tab "Keyingi qádem": NXT.card() in student-next.js draws it, the rules are only in next-core.js.
// student-dtm.js and student-next.js were written for student.html and read these names from the page, so they are given here.
let S = null, CERTS = [], CLASSES_ALL = [];
const own = true, isAdmin = () => false, classById = (id) => CLASSES_ALL.find(c => c.id === id);

(async () => {
  const box = document.getElementById('nextCard');
  if (!box || !FEATURES.nextstep) return;
  const { data: { session } } = await sb.auth.getSession(); if (!session) return;
  const me = (typeof CURRENT_PROFILE !== 'undefined' && CURRENT_PROFILE) || (await getMe())?.profile;
  if (!me || me.role !== 'student') return;
  const s = await sb.from('students').select('id, full_name, status, current_class_id').eq('profile_id', session.user.id).maybeSingle();
  if (!s.data || !s.data.current_class_id) return;            // account not joined to a record yet: no card
  const [c, e] = await Promise.all([sb.from('classes').select('id, name, grade').eq('id', s.data.current_class_id),
    sb.from('student_exam_certificates').select('subject, cert_type, scope, level, result, valid_to').eq('student_id', s.data.id)]);
  if (c.error || e.error) return;
  S = s.data; CLASSES_ALL = c.data || []; CERTS = e.data || [];
  if (!NXT.show()) return;                                    // grades 9–11 only
  box.innerHTML = await NXT.card(); box.hidden = false;
})().catch(e => console.warn('next step card', e));
