/* 3학년부 연수 강의자료 공통: 복사 버튼, 진행 체크
   진행 저장 키는 <body data-key="…"> 값, 단계 목록은 .done-btn[data-done] 들 */
(() => {
  const $$ = (s) => [...document.querySelectorAll(s)];
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} }
  };

  document.addEventListener("click", (e) => {
    const b = e.target.closest(".copy"); if (!b) return;
    const pre = b.parentElement.querySelector("pre"); const text = pre.textContent;
    const done = (msg) => { b.textContent = msg; b.classList.add("ok"); setTimeout(() => { b.textContent = "복사"; b.classList.remove("ok"); }, 1600); };
    const selectIt = () => { const r = document.createRange(); r.selectNodeContents(pre); const s = getSelection(); s.removeAllRanges(); s.addRange(r); done("Ctrl+C"); };
    try { navigator.clipboard.writeText(text).then(() => done("복사됨 ✓"), selectIt); } catch { selectIt(); }
  });

  const KEY = document.body.dataset.key;
  if (!KEY) return;
  const STEPS = $$(".done-btn").map(b => b.dataset.done);
  let done = store.get(KEY, []);
  const progText = document.getElementById("progText"), progBar = document.getElementById("progBar");
  function paint() {
    $$(".done-btn").forEach(b => b.setAttribute("aria-pressed", done.includes(b.dataset.done) ? "true" : "false"));
    $$("#toc a").forEach(a => { const id = a.getAttribute("href").slice(1); a.classList.toggle("done", done.includes(id)); });
    const n = STEPS.filter(s => done.includes(s)).length;
    if (progText) progText.textContent = n + " / " + STEPS.length + " 완료";
    if (progBar) progBar.style.width = (n / STEPS.length * 100) + "%";
  }
  $$(".done-btn").forEach(b => b.addEventListener("click", () => {
    const id = b.dataset.done;
    done = done.includes(id) ? done.filter(x => x !== id) : done.concat(id);
    store.set(KEY, done); paint();
  }));
  paint();
})();
