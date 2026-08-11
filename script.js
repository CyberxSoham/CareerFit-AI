// script.js — AI CareerFit frontend logic

const form = document.getElementById('analyze-form');
const resumeInput = document.getElementById('resume-input');
const dropzone = document.getElementById('dropzone');
const dropzoneInner = document.getElementById('dropzone-inner');
const jdInput = document.getElementById('jd-input');
const analyzeBtn = document.getElementById('analyze-btn');
const btnLabel = document.getElementById('btn-label');
const formError = document.getElementById('form-error');
const resultsSection = document.getElementById('results');

const GAUGE_CIRCUMFERENCE = 2 * Math.PI * 60; // r=60

// ---------- Dropzone interactions ----------
dropzone.addEventListener('click', () => resumeInput.click());
dropzone.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' || e.key === ' ') resumeInput.click();
});
dropzone.setAttribute('tabindex', '0');
dropzone.setAttribute('role', 'button');

resumeInput.addEventListener('change', () => {
  if (resumeInput.files.length) showFileName(resumeInput.files[0].name);
});

['dragenter', 'dragover'].forEach(evt => {
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.add('drag-over');
  });
});
['dragleave', 'drop'].forEach(evt => {
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.remove('drag-over');
  });
});
dropzone.addEventListener('drop', (e) => {
  const file = e.dataTransfer.files[0];
  if (file) {
    resumeInput.files = e.dataTransfer.files;
    showFileName(file.name);
  }
});

function showFileName(name) {
  dropzoneInner.innerHTML = `
    <span class="dz-icon">✓</span>
    <span class="dz-filename">${escapeHtml(name)}</span>
    <span class="dz-hint">Click to change file</span>
  `;
}

// ---------- Form submit ----------
form.addEventListener('submit', async (e) => {
  e.preventDefault();
  formError.textContent = '';

  if (!resumeInput.files.length) {
    formError.textContent = 'Please upload a resume file.';
    return;
  }
  if (!jdInput.value.trim()) {
    formError.textContent = 'Please paste a job description.';
    return;
  }

  const formData = new FormData();
  formData.append('resume', resumeInput.files[0]);
  formData.append('job_description', jdInput.value.trim());

  setLoading(true);

  try {
    const res = await fetch('/api/analyze', { method: 'POST', body: formData });
    const data = await res.json();

    if (!res.ok) {
      formError.textContent = data.error || 'Something went wrong. Please try again.';
      setLoading(false);
      return;
    }

    renderResults(data);
    setLoading(false);
  } catch (err) {
    formError.textContent = 'Could not reach the server. Is the Flask backend running?';
    setLoading(false);
  }
});

function setLoading(isLoading) {
  analyzeBtn.disabled = isLoading;
  btnLabel.textContent = isLoading ? 'Analyzing…' : 'Run analysis';
}

// ---------- Render results ----------
function renderResults(data) {
  resultsSection.hidden = false;

  const score = data.match_score;
  const gaugeFill = document.getElementById('gauge-fill');
  const offset = GAUGE_CIRCUMFERENCE - (score / 100) * GAUGE_CIRCUMFERENCE;
  gaugeFill.style.stroke = scoreColor(score);
  requestAnimationFrame(() => {
    gaugeFill.style.strokeDashoffset = offset;
  });
  document.getElementById('score-number').textContent = score;
  document.getElementById('score-headline').textContent = scoreHeadline(score, data.missing_required);

  renderChips('matched-chips', data.matched_skills, 'matched');
  renderChips('missing-required-chips', data.missing_required, 'missing-req');
  renderChips('missing-preferred-chips', data.missing_preferred, 'missing-pref');

  const planList = document.getElementById('plan-list');
  planList.innerHTML = '';
  if (data.learning_plan.length === 0) {
    planList.innerHTML = '<p class="section-sub">No gaps found — your resume already covers everything detected in this job description.</p>';
  } else {
    data.learning_plan.forEach((item, i) => {
      const li = document.createElement('li');
      li.className = 'plan-item';
      li.innerHTML = `
        <span class="plan-num">${String(i + 1).padStart(2, '0')}</span>
        <div>
          <p class="plan-skill">${escapeHtml(item.skill)}</p>
          <p class="plan-advice">${escapeHtml(item.advice)}</p>
        </div>
      `;
      planList.appendChild(li);
    });
  }

  const qaAccordion = document.getElementById('qa-accordion');
  qaAccordion.innerHTML = '';
  const qEntries = Object.entries(data.interview_questions || {});
  if (qEntries.length === 0) {
    qaAccordion.innerHTML = '<p class="section-sub">No skill gaps to prep for right now.</p>';
  } else {
    qEntries.forEach(([skill, questions], i) => {
      const details = document.createElement('details');
      details.className = 'qa-group';
      if (i === 0) details.open = true;
      const qItems = questions.map(q => `<li>${escapeHtml(q)}</li>`).join('');
      details.innerHTML = `<summary>${escapeHtml(skill)}</summary><ul class="qa-list">${qItems}</ul>`;
      qaAccordion.appendChild(details);
    });
  }

  resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function renderChips(containerId, items, cssClass) {
  const el = document.getElementById(containerId);
  el.innerHTML = '';
  if (!items || items.length === 0) {
    el.innerHTML = '<span class="chip-empty">none</span>';
    return;
  }
  items.forEach(skill => {
    const span = document.createElement('span');
    span.className = `chip ${cssClass}`;
    span.textContent = skill;
    el.appendChild(span);
  });
}

function scoreColor(score) {
  if (score >= 75) return '#1F9D63';
  if (score >= 45) return '#C97A17';
  return '#D64545';
}

function scoreHeadline(score, missingRequired) {
  if (score >= 85) return `Strong match — you cover almost everything this role asks for.`;
  if (score >= 60) return `Solid match — a few required skills are worth closing before you apply.`;
  if (missingRequired && missingRequired.length > 0) {
    return `Your biggest gaps are ${missingRequired.slice(0, 3).join(', ')}.`;
  }
  return `There's a meaningful gap between your resume and this role — see the plan below.`;
}

// ---------- Bullet rewrite ----------
const bulletBtn = document.getElementById('bullet-btn');
const bulletInput = document.getElementById('bullet-input');
const bulletOutput = document.getElementById('bullet-output');
const bulletImproved = document.getElementById('bullet-improved');

bulletBtn.addEventListener('click', async () => {
  const text = bulletInput.value.trim();
  if (!text) return;

  bulletBtn.disabled = true;
  bulletBtn.textContent = 'Rewriting…';

  try {
    const res = await fetch('/api/improve-bullet', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ bullet: text }),
    });
    const data = await res.json();
    if (res.ok) {
      bulletImproved.textContent = data.improved;
      bulletOutput.hidden = false;
    }
  } catch (err) {
    bulletImproved.textContent = 'Could not reach the server.';
    bulletOutput.hidden = false;
  } finally {
    bulletBtn.disabled = false;
    bulletBtn.textContent = 'Rewrite';
  }
});

// ---------- ATS score ----------
const atsBtn = document.getElementById('ats-btn');
const atsBtnLabel = document.getElementById('ats-btn-label');
const atsResults = document.getElementById('ats-results');

atsBtn.addEventListener('click', async () => {
  formError.textContent = '';

  if (!resumeInput.files.length) {
    formError.textContent = 'Please upload a resume file first.';
    return;
  }

  const formData = new FormData();
  formData.append('resume', resumeInput.files[0]);

  atsBtn.disabled = true;
  atsBtnLabel.textContent = 'Checking…';

  try {
    const res = await fetch('/api/ats-score', { method: 'POST', body: formData });
    const data = await res.json();

    if (!res.ok) {
      formError.textContent = data.error || 'Could not compute ATS score.';
      return;
    }

    renderAtsResults(data);
  } catch (err) {
    formError.textContent = 'Could not reach the server. Is the Flask backend running?';
  } finally {
    atsBtn.disabled = false;
    atsBtnLabel.textContent = 'Check ATS score';
  }
});

function renderAtsResults(data) {
  atsResults.hidden = false;

  const score = data.ats_score || 0;
  const gaugeFill = document.getElementById('ats-gauge-fill');
  const offset = GAUGE_CIRCUMFERENCE - (score / 100) * GAUGE_CIRCUMFERENCE;
  gaugeFill.style.stroke = scoreColor(score);
  requestAnimationFrame(() => {
    gaugeFill.style.strokeDashoffset = offset;
  });
  document.getElementById('ats-score-number').textContent = score;

  const breakdownEl = document.getElementById('ats-breakdown');
  breakdownEl.innerHTML = '';
  const breakdown = data.breakdown || {};
  Object.entries(breakdown).forEach(([category, value]) => {
    const row = document.createElement('div');
    row.className = 'breakdown-row';
    row.innerHTML = `
      <div class="breakdown-label">
        <span>${escapeHtml(category)}</span>
        <span>${value}%</span>
      </div>
      <div class="breakdown-track">
        <div class="breakdown-fill" style="width:${value}%; background:${scoreColor(value)}"></div>
      </div>
    `;
    breakdownEl.appendChild(row);
  });

  const strengthsEl = document.getElementById('ats-strengths');
  strengthsEl.innerHTML = '';
  (data.strengths || []).forEach(s => {
    const li = document.createElement('li');
    li.textContent = s;
    strengthsEl.appendChild(li);
  });
  if ((data.strengths || []).length === 0) {
    strengthsEl.innerHTML = '<li class="chip-empty">none detected</li>';
  }

  const issuesEl = document.getElementById('ats-issues');
  issuesEl.innerHTML = '';
  (data.issues || []).forEach(s => {
    const li = document.createElement('li');
    li.textContent = s;
    issuesEl.appendChild(li);
  });
  if ((data.issues || []).length === 0) {
    issuesEl.innerHTML = '<li class="chip-empty">none — looks clean</li>';
  }

  atsResults.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}