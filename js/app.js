// js/app.js

// ==========================================
// GLOBAL STATE VARIABLES
// ==========================================
let currentTab = 'dashboard';
let userStats = {
  answeredCount: 0,
  correctCount: 0,
  mistakes: [] // Array of question objects
};

// Practice State
let practiceQuestions = [];
let currentPracticeIndex = 0;
let practiceAnswers = {}; // Map of index -> selected option

// Exam State
let examQuestions = [];
let currentExamIndex = 0;
let examAnswers = {}; // Map of index -> selected option
let examTimer = null;
let examTimeRemaining = 45 * 60; // 45 minutes in seconds

// Mistakes State
let currentMistakeIndex = 0;

// ==========================================
// INITIALIZATION
// ==========================================
document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  loadUserData();
  setupNavigation();
  initDashboard();
  initTheoryTab();
  setupPracticeEvents();
  setupExamEvents();
  setupMistakesTab();
  setupDrawerEvents();
  setupMobileMenu();
  updateStatsUI();
});

// ==========================================
// THEME & STORAGE MANAGEMENT
// ==========================================
function initTheme() {
  const savedTheme = localStorage.getItem('theme') || 'dark';
  const body = document.body;
  const themeToggleText = document.querySelector('#theme-toggle span');
  const themeToggleIcon = document.querySelector('#theme-toggle i');

  if (savedTheme === 'light') {
    body.classList.remove('dark-theme');
    body.classList.add('light-theme');
    if (themeToggleText) themeToggleText.textContent = 'Giao diện Tối';
    if (themeToggleIcon) {
      themeToggleIcon.className = 'fa-solid fa-moon';
    }
  } else {
    body.classList.add('dark-theme');
    body.classList.remove('light-theme');
    if (themeToggleText) themeToggleText.textContent = 'Giao diện Sáng';
    if (themeToggleIcon) {
      themeToggleIcon.className = 'fa-solid fa-sun';
    }
  }

  document.getElementById('theme-toggle').addEventListener('click', () => {
    if (body.classList.contains('dark-theme')) {
      body.classList.remove('dark-theme');
      body.classList.add('light-theme');
      localStorage.setItem('theme', 'light');
      themeToggleText.textContent = 'Giao diện Tối';
      themeToggleIcon.className = 'fa-solid fa-moon';
    } else {
      body.classList.add('dark-theme');
      body.classList.remove('light-theme');
      localStorage.setItem('theme', 'dark');
      themeToggleText.textContent = 'Giao diện Sáng';
      themeToggleIcon.className = 'fa-solid fa-sun';
    }
  });
}

function loadUserData() {
  const stats = localStorage.getItem('philosophia_stats');
  if (stats) {
    try {
      userStats = JSON.parse(stats);
      if (!userStats.mistakes) userStats.mistakes = [];
    } catch (e) {
      console.error("Error parsing user stats from localStorage:", e);
    }
  } else {
    saveUserData();
  }
}

function saveUserData() {
  localStorage.setItem('philosophia_stats', JSON.stringify(userStats));
}

// ==========================================
// NAVIGATION (TAB CONTROLLER)
// ==========================================
function setupNavigation() {
  const navButtons = document.querySelectorAll('.sidebar-nav .nav-btn');
  navButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      const tabId = btn.getAttribute('data-tab');
      switchTab(tabId);
    });
  });
}

function switchTab(tabId) {
  // Clear any running timers or unfinished states when leaving tabs
  if (currentTab === 'exam' && tabId !== 'exam') {
    if (examTimer && confirm("Bạn có chắc muốn rời trang thi? Tiến trình thi sẽ bị hủy bỏ.")) {
      clearInterval(examTimer);
      examTimer = null;
      document.getElementById('exam-quiz-container').style.display = 'none';
      document.getElementById('exam-setup').style.display = 'block';
    } else if (examTimer) {
      return; // Cancel transition if user wants to stay
    }
  }

  currentTab = tabId;

  // Update nav buttons active state
  const navButtons = document.querySelectorAll('.sidebar-nav .nav-btn');
  navButtons.forEach(btn => {
    if (btn.getAttribute('data-tab') === tabId) {
      btn.classList.add('active');
    } else {
      btn.classList.remove('active');
    }
  });

  // Update page title
  const pageTitle = document.getElementById('page-title');
  const titleMap = {
    'dashboard': 'Dashboard',
    'theory': 'Học Lý Thuyết',
    'practice': 'Luyện Tập Trắc Nghiệm',
    'exam': 'Thi Thử Trắc Nghiệm',
    'mistakes': 'Sổ Tay Câu Sai'
  };
  pageTitle.textContent = titleMap[tabId] || 'Philosophia';

  // Toggle tab contents
  const tabContents = document.querySelectorAll('.tab-content');
  tabContents.forEach(content => {
    if (content.getAttribute('id') === `tab-${tabId}`) {
      content.classList.add('active');
    } else {
      content.classList.remove('active');
    }
  });

  // Specific tab initializations
  if (tabId === 'dashboard') {
    initDashboard();
  } else if (tabId === 'mistakes') {
    setupMistakesTab();
  }

  // Close theory drawer when switching tabs
  closeTheoryDrawer();
  // Close mobile sidebar menu
  closeMobileMenu();
}

function setupMobileMenu() {
  const toggleBtn = document.getElementById('btn-menu-toggle');
  const closeBtn = document.getElementById('btn-close-menu');
  const overlay = document.getElementById('sidebar-overlay');
  const sidebar = document.getElementById('app-sidebar');

  if (toggleBtn && sidebar && overlay) {
    toggleBtn.addEventListener('click', () => {
      sidebar.classList.add('open');
      overlay.classList.add('active');
    });
  }

  if (closeBtn && sidebar && overlay) {
    closeBtn.addEventListener('click', () => {
      closeMobileMenu();
    });
  }

  if (overlay) {
    overlay.addEventListener('click', () => {
      closeMobileMenu();
      closeTheoryDrawer();
    });
  }
}

function closeMobileMenu() {
  const sidebar = document.getElementById('app-sidebar');
  const overlay = document.getElementById('sidebar-overlay');
  if (sidebar) sidebar.classList.remove('open');
  if (overlay) overlay.classList.remove('active');
}

// Expose switchTab to global window scope so HTML inline onclick works
window.switchTab = switchTab;

// ==========================================
// DASHBOARD LOGIC
// ==========================================
function initDashboard() {
  document.getElementById('stat-total-q').textContent = questionsData.length;
  document.getElementById('stat-answered-q').textContent = userStats.answeredCount;
  document.getElementById('stat-mistakes-q').textContent = userStats.mistakes.length;
  document.getElementById('mistake-count-badge').textContent = userStats.mistakes.length;

  let accuracy = 0;
  if (userStats.answeredCount > 0) {
    accuracy = Math.round((userStats.correctCount / userStats.answeredCount) * 100);
  }
  document.getElementById('stat-accuracy').textContent = `${accuracy}%`;
}

function updateStatsUI() {
  document.getElementById('mistake-count-badge').textContent = userStats.mistakes.length;
  const mistakesBadgeCount = document.getElementById('mistakes-badge-count');
  if (mistakesBadgeCount) {
    mistakesBadgeCount.textContent = `${userStats.mistakes.length} Câu làm sai`;
  }
}

// ==========================================
// THEORY TAB LOGIC
// ==========================================
function initTheoryTab() {
  const chapterList = document.getElementById('theory-chapter-list');
  chapterList.innerHTML = '';

  Object.keys(theoryData).forEach(key => {
    const chapter = theoryData[key];
    const li = document.createElement('li');
    li.className = 'chapter-item';
    li.innerHTML = `
      <button class="chapter-link-btn" data-ch-id="${key}">
        ${chapter.title.split(':')[0]}: ${chapter.title.split(':').slice(1).join(':').trim()}
      </button>
    `;
    chapterList.appendChild(li);
  });

  // Handle Chapter click
  chapterList.addEventListener('click', (e) => {
    const btn = e.target.closest('.chapter-link-btn');
    if (!btn) return;

    // Set active link
    document.querySelectorAll('.chapter-link-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');

    const chId = btn.getAttribute('data-ch-id');
    renderTheoryChapter(chId);
  });
}

function renderTheoryChapter(chId) {
  const chapter = theoryData[chId];
  if (!chapter) return;

  document.getElementById('theory-chapter-title').textContent = chapter.title;
  
  // Show practice button for this chapter
  const practiceBtn = document.getElementById('btn-practice-this-chapter');
  practiceBtn.style.display = 'inline-flex';
  practiceBtn.onclick = () => {
    switchTab('practice');
    document.getElementById('practice-chapter-select').value = chId;
    document.getElementById('practice-limit-select').value = '50';
    startPractice();
  };

  const contentBody = document.getElementById('theory-content-body');
  contentBody.innerHTML = '';

  chapter.sections.forEach(sec => {
    const secDiv = document.createElement('section');
    secDiv.className = 'theory-section';
    secDiv.innerHTML = `
      <h3 style="margin-top: 1.5rem; margin-bottom: 0.75rem; color: var(--color-primary-light);" id="${sec.id}">${sec.title}</h3>
      <div class="sec-content">${sec.content}</div>
      <hr class="divider" style="margin: 2rem 0;">
    `;
    contentBody.appendChild(secDiv);
  });
}

// ==========================================
// PRACTICE TAB LOGIC
// ==========================================
function setupPracticeEvents() {
  document.getElementById('btn-start-practice').addEventListener('click', startPractice);
  document.getElementById('btn-practice-prev').addEventListener('click', showPrevPracticeQuestion);
  document.getElementById('btn-practice-next').addEventListener('click', showNextPracticeQuestion);
  document.getElementById('btn-practice-quit').addEventListener('click', quitPractice);
  document.getElementById('btn-practice-add-mistake').addEventListener('click', toggleManualMistake);
  document.getElementById('btn-view-theory-ref').addEventListener('click', () => {
    const currentQ = practiceQuestions[currentPracticeIndex];
    if (currentQ) openTheoryDrawer(currentQ.chapter);
  });
}

function startPractice() {
  const chapter = document.getElementById('practice-chapter-select').value;
  const limitVal = document.getElementById('practice-limit-select').value;

  // Filter questions
  let filtered = [];
  if (chapter === 'all') {
    filtered = [...questionsData];
  } else {
    filtered = questionsData.filter(q => q.chapter === chapter);
  }

  if (filtered.length === 0) {
    alert("Không tìm thấy câu hỏi nào cho chương này!");
    return;
  }

  // Shuffle questions
  filtered = shuffleArray(filtered);

  // Apply limit
  if (limitVal !== 'all') {
    const limit = parseInt(limitVal);
    filtered = filtered.slice(0, limit);
  }

  practiceQuestions = filtered;
  currentPracticeIndex = 0;
  practiceAnswers = {};

  // Toggle Views
  document.getElementById('practice-setup').style.display = 'none';
  document.getElementById('practice-quiz-container').style.display = 'block';

  showPracticeQuestion();
}

function showPracticeQuestion() {
  if (practiceQuestions.length === 0) return;
  const q = practiceQuestions[currentPracticeIndex];
  
  // Set meta info
  document.getElementById('practice-chapter-indicator').innerHTML = `<i class="fa-solid fa-tag"></i> ${getChapterShortName(q.chapter)}`;
  document.getElementById('practice-question-counter').textContent = `Câu hỏi ${currentPracticeIndex + 1}/${practiceQuestions.length}`;
  
  // Update progress bar
  const progressPercent = ((currentPracticeIndex + 1) / practiceQuestions.length) * 100;
  document.getElementById('practice-progress-bar').style.width = `${progressPercent}%`;

  // Render text
  document.getElementById('practice-question-text').textContent = q.question;

  // Render options
  const optionsContainer = document.getElementById('practice-options-container');
  optionsContainer.innerHTML = '';

  const letters = ['a', 'b', 'c', 'd'];
  letters.forEach(letter => {
    if (!q.options[letter]) return; // Skip if option doesn't exist (e.g. some only have a,b,c)
    
    const btn = document.createElement('button');
    btn.className = 'option-btn';
    btn.setAttribute('data-option', letter);
    btn.innerHTML = `
      <span class="option-letter">${letter.toUpperCase()}</span>
      <span class="option-text">${q.options[letter]}</span>
    `;

    optionsContainer.appendChild(btn);
    btn.addEventListener('click', () => selectPracticeOption(letter));
  });

  // Handle manual mistake save button text
  const addMistakeBtn = document.getElementById('btn-practice-add-mistake');
  if (isQuestionInMistakes(q)) {
    addMistakeBtn.innerHTML = '<i class="fa-solid fa-star text-purple"></i> Đã lưu câu sai';
    addMistakeBtn.classList.remove('btn-outline-danger');
    addMistakeBtn.classList.add('btn-outline');
  } else {
    addMistakeBtn.innerHTML = '<i class="fa-regular fa-star"></i> Lưu câu sai';
    addMistakeBtn.classList.add('btn-outline-danger');
    addMistakeBtn.classList.remove('btn-outline');
  }

  // Restore state if answered previously
  if (practiceAnswers[currentPracticeIndex] !== undefined) {
    revealPracticeAnswer(practiceAnswers[currentPracticeIndex]);
  } else {
    document.getElementById('practice-explanation-box').style.display = 'none';
  }

  // Disable/enable prev button
  document.getElementById('btn-practice-prev').disabled = currentPracticeIndex === 0;
}

function selectPracticeOption(selectedLetter) {
  if (practiceAnswers[currentPracticeIndex] !== undefined) return; // Already answered

  practiceAnswers[currentPracticeIndex] = selectedLetter;
  const q = practiceQuestions[currentPracticeIndex];

  // Update user statistics
  userStats.answeredCount++;
  if (selectedLetter === q.answer) {
    userStats.correctCount++;
  } else {
    // Automatically add to mistakes if answered incorrectly
    addQuestionToMistakes(q);
  }
  saveUserData();
  initDashboard();

  revealPracticeAnswer(selectedLetter);
}

function revealPracticeAnswer(selectedLetter) {
  const q = practiceQuestions[currentPracticeIndex];
  const optionButtons = document.querySelectorAll('#practice-options-container .option-btn');
  
  optionButtons.forEach(btn => {
    btn.classList.add('disabled');
    const optLetter = btn.getAttribute('data-option');
    
    if (optLetter === q.answer) {
      btn.classList.add('correct-reveal');
    }
    
    if (optLetter === selectedLetter) {
      if (selectedLetter === q.answer) {
        btn.classList.add('selected-correct');
      } else {
        btn.classList.add('selected-incorrect');
      }
    }
  });

  // Display explanation box
  const expBox = document.getElementById('practice-explanation-box');
  const expContent = document.getElementById('practice-explanation-content');
  const refContent = document.getElementById('practice-ref-content');

  expContent.innerHTML = q.explanation;
  refContent.textContent = `Tham chiếu: ${q.reference}`;
  expBox.style.display = 'block';

  // Scroll to show explanation if screen is small
  setTimeout(() => {
    expBox.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }, 100);
}

function showPrevPracticeQuestion() {
  if (currentPracticeIndex > 0) {
    currentPracticeIndex--;
    showPracticeQuestion();
    closeTheoryDrawer();
  }
}

function showNextPracticeQuestion() {
  if (currentPracticeIndex < practiceQuestions.length - 1) {
    currentPracticeIndex++;
    showPracticeQuestion();
    closeTheoryDrawer();
  } else {
    alert("Bạn đã hoàn thành hết các câu hỏi luyện tập trong lượt này!");
    quitPractice();
  }
}

function toggleManualMistake() {
  const q = practiceQuestions[currentPracticeIndex];
  if (!q) return;

  const btn = document.getElementById('btn-practice-add-mistake');
  if (isQuestionInMistakes(q)) {
    removeQuestionFromMistakes(q);
    btn.innerHTML = '<i class="fa-regular fa-star"></i> Lưu câu sai';
    btn.classList.add('btn-outline-danger');
    btn.classList.remove('btn-outline');
  } else {
    addQuestionToMistakes(q);
    btn.innerHTML = '<i class="fa-solid fa-star text-purple"></i> Đã lưu câu sai';
    btn.classList.remove('btn-outline-danger');
    btn.classList.add('btn-outline');
  }
  saveUserData();
  updateStatsUI();
}

function quitPractice() {
  if (practiceAnswers[currentPracticeIndex] === undefined && currentPracticeIndex > 0) {
    if (!confirm("Bạn có chắc muốn thoát buổi luyện tập này?")) return;
  }
  document.getElementById('practice-quiz-container').style.display = 'none';
  document.getElementById('practice-setup').style.display = 'block';
  closeTheoryDrawer();
}

// ==========================================
// EXAM TAB LOGIC
// ==========================================
function setupExamEvents() {
  document.getElementById('btn-start-exam').addEventListener('click', startExam);
  document.getElementById('btn-exam-prev').addEventListener('click', showPrevExamQuestion);
  document.getElementById('btn-exam-next').addEventListener('click', showNextExamQuestion);
  document.getElementById('btn-exam-submit').addEventListener('click', () => submitExam(false));
  document.getElementById('btn-exam-retry').addEventListener('click', retryExam);
}

function startExam() {
  // Select 40 random questions from all chapters
  if (questionsData.length < 40) {
    alert("Cơ sở dữ liệu không đủ 40 câu hỏi để tạo đề thi!");
    return;
  }

  const shuffled = shuffleArray([...questionsData]);
  examQuestions = shuffled.slice(0, 40);
  currentExamIndex = 0;
  examAnswers = {};
  examTimeRemaining = 45 * 60; // 45 mins

  // Setup Views
  document.getElementById('exam-setup').style.display = 'none';
  document.getElementById('exam-quiz-container').style.display = 'block';
  document.getElementById('exam-results').style.display = 'none';

  // Build Palette Grid
  buildExamPalette();

  // Show first question
  showExamQuestion();

  // Start Timer
  if (examTimer) clearInterval(examTimer);
  updateExamTimerUI();
  examTimer = setInterval(() => {
    examTimeRemaining--;
    updateExamTimerUI();
    if (examTimeRemaining <= 0) {
      clearInterval(examTimer);
      examTimer = null;
      alert("Đã hết thời gian làm bài! Hệ thống tự động nộp bài thi.");
      submitExam(true);
    }
  }, 1000);
}

function buildExamPalette() {
  const palette = document.getElementById('exam-palette-grid');
  palette.innerHTML = '';

  for (let i = 0; i < examQuestions.length; i++) {
    const btn = document.createElement('button');
    btn.className = 'palette-btn';
    btn.id = `palette-btn-${i}`;
    btn.textContent = i + 1;
    btn.addEventListener('click', () => {
      currentExamIndex = i;
      showExamQuestion();
    });
    palette.appendChild(btn);
  }
}

function showExamQuestion() {
  if (examQuestions.length === 0) return;
  const q = examQuestions[currentExamIndex];

  document.getElementById('exam-question-counter').textContent = `Câu hỏi ${currentExamIndex + 1}/${examQuestions.length}`;
  
  // Count answered
  const answeredCount = Object.keys(examAnswers).length;
  document.getElementById('exam-answered-counter').textContent = `Đã làm: ${answeredCount}/${examQuestions.length}`;

  // Update progress bar
  const progressPercent = (answeredCount / examQuestions.length) * 100;
  document.getElementById('exam-progress-bar').style.width = `${progressPercent}%`;

  // Render question text
  document.getElementById('exam-question-text').textContent = q.question;

  // Highlight Palette Item
  document.querySelectorAll('.palette-btn').forEach(btn => btn.classList.remove('active'));
  const activePaletteBtn = document.getElementById(`palette-btn-${currentExamIndex}`);
  if (activePaletteBtn) activePaletteBtn.classList.add('active');

  // Render options
  const optionsContainer = document.getElementById('exam-options-container');
  optionsContainer.innerHTML = '';

  const letters = ['a', 'b', 'c', 'd'];
  letters.forEach(letter => {
    if (!q.options[letter]) return;
    
    const btn = document.createElement('button');
    btn.className = 'option-btn';
    btn.setAttribute('data-option', letter);
    btn.innerHTML = `
      <span class="option-letter">${letter.toUpperCase()}</span>
      <span class="option-text">${q.options[letter]}</span>
    `;

    // Highlight if previously selected
    if (examAnswers[currentExamIndex] === letter) {
      btn.style.borderColor = 'var(--color-primary)';
      btn.querySelector('.option-letter').style.backgroundColor = 'var(--color-primary)';
      btn.querySelector('.option-letter').style.color = 'white';
    }

    btn.addEventListener('click', () => selectExamOption(letter));
    optionsContainer.appendChild(btn);
  });

  // Action states
  document.getElementById('btn-exam-prev').disabled = currentExamIndex === 0;
  const nextBtn = document.getElementById('btn-exam-next');
  if (currentExamIndex === examQuestions.length - 1) {
    nextBtn.innerHTML = 'Nộp bài <i class="fa-solid fa-square-check"></i>';
    nextBtn.className = 'btn btn-green';
    nextBtn.onclick = () => submitExam(false);
  } else {
    nextBtn.innerHTML = 'Câu Tiếp <i class="fa-solid fa-chevron-right"></i>';
    nextBtn.className = 'btn btn-primary';
    nextBtn.onclick = showNextExamQuestion;
  }
}

function selectExamOption(selectedLetter) {
  examAnswers[currentExamIndex] = selectedLetter;
  
  // Highlight palette button
  const paletteBtn = document.getElementById(`palette-btn-${currentExamIndex}`);
  if (paletteBtn) paletteBtn.classList.add('answered');

  // Update choices display immediately
  const optionButtons = document.querySelectorAll('#exam-options-container .option-btn');
  optionButtons.forEach(btn => {
    const optLetter = btn.getAttribute('data-option');
    const optCircle = btn.querySelector('.option-letter');
    if (optLetter === selectedLetter) {
      btn.style.borderColor = 'var(--color-primary)';
      optCircle.style.backgroundColor = 'var(--color-primary)';
      optCircle.style.color = 'white';
    } else {
      btn.style.borderColor = '';
      optCircle.style.backgroundColor = '';
      optCircle.style.color = '';
    }
  });

  // Auto transition to next question after short delay (500ms) for smoother experience
  setTimeout(() => {
    if (currentExamIndex < examQuestions.length - 1) {
      showNextExamQuestion();
    }
  }, 400);
}

function showPrevExamQuestion() {
  if (currentExamIndex > 0) {
    currentExamIndex--;
    showExamQuestion();
  }
}

function showNextExamQuestion() {
  if (currentExamIndex < examQuestions.length - 1) {
    currentExamIndex++;
    showExamQuestion();
  }
}

function updateExamTimerUI() {
  const minutes = Math.floor(examTimeRemaining / 60);
  const seconds = examTimeRemaining % 60;
  const displayStr = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
  document.getElementById('exam-timer-display').innerHTML = `<i class="fa-solid fa-clock"></i> ${displayStr}`;
}

function submitExam(force = false) {
  if (!force) {
    const unansweredCount = examQuestions.length - Object.keys(examAnswers).length;
    let confirmMsg = "Bạn có chắc chắn muốn nộp bài thi?";
    if (unansweredCount > 0) {
      confirmMsg = `Bạn còn ${unansweredCount} câu hỏi chưa trả lời. Bạn vẫn muốn nộp bài chứ?`;
    }
    if (!confirm(confirmMsg)) return;
  }

  if (examTimer) {
    clearInterval(examTimer);
    examTimer = null;
  }

  // Calculate Score
  let scoreCorrect = 0;
  const mistakesList = [];

  for (let i = 0; i < examQuestions.length; i++) {
    const q = examQuestions[i];
    const userAns = examAnswers[i];
    
    userStats.answeredCount++;
    if (userAns === q.answer) {
      scoreCorrect++;
      userStats.correctCount++;
    } else {
      mistakesList.push(q);
      addQuestionToMistakes(q);
    }
  }

  saveUserData();
  initDashboard();

  const finalScore = Math.round((scoreCorrect / examQuestions.length) * 10 * 10) / 10; // Round to 1 decimal place

  // Toggle Views
  document.getElementById('exam-quiz-container').style.display = 'none';
  document.getElementById('exam-results').style.display = 'block';

  // Render results
  const scoreVal = document.getElementById('result-score-val');
  const resultCircle = document.getElementById('result-score-circle');
  const resultTitle = document.getElementById('result-title');
  const resultSummary = document.getElementById('result-summary');

  scoreVal.textContent = finalScore;

  // Grade styling
  if (finalScore >= 4.0) {
    resultCircle.style.background = 'linear-gradient(135deg, var(--color-success), #34d399)';
    resultCircle.style.boxShadow = '0 8px 32px rgba(16, 185, 129, 0.4)';
    resultTitle.textContent = "Chúc mừng! Bạn đã đạt yêu cầu (Đạt)";
  } else {
    resultCircle.style.background = 'linear-gradient(135deg, var(--color-danger), #f87171)';
    resultCircle.style.boxShadow = '0 8px 32px rgba(239, 68, 68, 0.4)';
    resultTitle.textContent = "Không đạt! Hãy rèn luyện thêm lý thuyết";
  }

  const timeUsedSeconds = (45 * 60) - examTimeRemaining;
  const timeUsedMin = Math.floor(timeUsedSeconds / 60);
  const timeUsedSec = timeUsedSeconds % 60;
  resultSummary.textContent = `Đúng ${scoreCorrect}/40 câu | Thời gian làm bài: ${timeUsedMin}:${timeUsedSec.toString().padStart(2, '0')}`;

  // Populate Review Details
  const reviewContainer = document.getElementById('exam-result-details');
  reviewContainer.innerHTML = '';

  for (let i = 0; i < examQuestions.length; i++) {
    const q = examQuestions[i];
    const userAns = examAnswers[i];
    const isCorrect = userAns === q.answer;
    
    const card = document.createElement('div');
    card.className = `result-item-card ${isCorrect ? 'correct' : 'incorrect'}`;
    
    // Set left border indicator
    card.style.borderLeft = `4px solid ${isCorrect ? 'var(--color-success)' : 'var(--color-danger)'}`;

    card.innerHTML = `
      <div class="result-item-header" style="color: ${isCorrect ? 'var(--color-success)' : 'var(--color-danger)'};">
        <i class="fa-solid ${isCorrect ? 'fa-circle-check' : 'fa-circle-xmark'}"></i>
        <span>Câu ${i + 1}: ${isCorrect ? 'ĐÚNG' : 'SAI'} (${getChapterShortName(q.chapter)})</span>
      </div>
      <div class="result-item-q-text">${q.question}</div>
      <div class="result-item-ans-line">
        <strong>Lựa chọn của bạn:</strong> ${userAns ? `${userAns.toUpperCase()}. ${q.options[userAns] || ''}` : 'Chưa trả lời'}
      </div>
      <div class="result-item-ans-line" style="color: var(--color-success);">
        <strong>Đáp án đúng:</strong> ${q.answer.toUpperCase()}. ${q.options[q.answer]}
      </div>
      <details style="margin-top: 0.75rem; font-size: 0.9rem;">
        <summary style="cursor: pointer; color: var(--color-primary-light); font-weight: 600; outline: none; margin-bottom: 0.5rem;">Xem giải thích & lý thuyết tham chiếu</summary>
        <div style="background-color: rgba(0,0,0,0.1); padding: 1rem; border-radius: 8px; margin-top: 0.5rem; line-height: 1.5;">
          <p>${q.explanation}</p>
          <div style="font-size: 0.8rem; color: var(--text-muted); border-top: 1px solid var(--border-color); padding-top: 0.5rem; margin-top: 0.5rem;">
            <strong>Tham chiếu:</strong> ${q.reference}
          </div>
        </div>
      </details>
    `;
    
    reviewContainer.appendChild(card);
  }
}

function retryExam() {
  document.getElementById('exam-results').style.display = 'none';
  document.getElementById('exam-setup').style.display = 'block';
}

// ==========================================
// MISTAKES TAB LOGIC (SỔ TAY CÂU SAI)
// ==========================================
function setupMistakesTab() {
  const emptyState = document.getElementById('mistakes-empty-state');
  const quizContainer = document.getElementById('mistakes-quiz-container');
  const clearAllBtn = document.getElementById('btn-clear-all-mistakes');

  // Load latest data
  loadUserData();

  if (userStats.mistakes.length === 0) {
    emptyState.style.display = 'flex';
    quizContainer.style.display = 'none';
    clearAllBtn.style.display = 'none';
    return;
  }

  emptyState.style.display = 'none';
  quizContainer.style.display = 'block';
  clearAllBtn.style.display = 'inline-flex';
  
  clearAllBtn.onclick = () => {
    if (confirm("Bạn có chắc chắn muốn xóa toàn bộ Sổ tay câu sai? Thao tác này không thể hoàn tác.")) {
      userStats.mistakes = [];
      saveUserData();
      setupMistakesTab();
      initDashboard();
    }
  };

  // Adjust index if out of bounds
  if (currentMistakeIndex >= userStats.mistakes.length) {
    currentMistakeIndex = userStats.mistakes.length - 1;
  }
  if (currentMistakeIndex < 0) currentMistakeIndex = 0;

  showMistakeQuestion();

  // Setup buttons
  document.getElementById('btn-mistakes-prev').onclick = showPrevMistakeQuestion;
  document.getElementById('btn-mistakes-next').onclick = showNextMistakeQuestion;
  document.getElementById('btn-mistakes-remove').onclick = removeCurrentFromMistakes;
  document.getElementById('btn-view-theory-ref-mistakes').onclick = () => {
    const q = userStats.mistakes[currentMistakeIndex];
    if (q) openTheoryDrawer(q.chapter);
  };
}

function showMistakeQuestion() {
  const mistakes = userStats.mistakes;
  if (mistakes.length === 0) return;
  
  const q = mistakes[currentMistakeIndex];
  
  document.getElementById('mistake-item-counter').textContent = `Câu hỏi ${currentMistakeIndex + 1}/${mistakes.length} trong Sổ tay (${getChapterShortName(q.chapter)})`;
  document.getElementById('mistakes-question-text').textContent = q.question;

  // Render options
  const optionsContainer = document.getElementById('mistakes-options-container');
  optionsContainer.innerHTML = '';

  const letters = ['a', 'b', 'c', 'd'];
  letters.forEach(letter => {
    if (!q.options[letter]) return;
    
    const btn = document.createElement('button');
    btn.className = 'option-btn';
    btn.setAttribute('data-option', letter);
    btn.innerHTML = `
      <span class="option-letter">${letter.toUpperCase()}</span>
      <span class="option-text">${q.options[letter]}</span>
    `;

    optionsContainer.appendChild(btn);
    btn.addEventListener('click', () => selectMistakeOption(letter));
  });

  // Hide explanation initially
  document.getElementById('mistakes-explanation-box').style.display = 'none';

  // Disable/enable prev button
  document.getElementById('btn-mistakes-prev').disabled = currentMistakeIndex === 0;
}

function selectMistakeOption(selectedLetter) {
  const q = userStats.mistakes[currentMistakeIndex];
  const optionButtons = document.querySelectorAll('#mistakes-options-container .option-btn');
  
  optionButtons.forEach(btn => {
    btn.classList.add('disabled');
    const optLetter = btn.getAttribute('data-option');
    
    if (optLetter === q.answer) {
      btn.classList.add('correct-reveal');
    }
    
    if (optLetter === selectedLetter) {
      if (selectedLetter === q.answer) {
        btn.classList.add('selected-correct');
      } else {
        btn.classList.add('selected-incorrect');
      }
    }
  });

  // Display explanation box
  const expBox = document.getElementById('mistakes-explanation-box');
  const expContent = document.getElementById('mistakes-explanation-content');
  const refContent = document.getElementById('mistakes-ref-content');

  expContent.innerHTML = q.explanation;
  refContent.textContent = `Tham chiếu: ${q.reference}`;
  expBox.style.display = 'block';
}

function showPrevMistakeQuestion() {
  if (currentMistakeIndex > 0) {
    currentMistakeIndex--;
    showMistakeQuestion();
    closeTheoryDrawer();
  }
}

function showNextMistakeQuestion() {
  if (currentMistakeIndex < userStats.mistakes.length - 1) {
    currentMistakeIndex++;
    showMistakeQuestion();
    closeTheoryDrawer();
  } else {
    alert("Bạn đã luyện tập xong câu cuối cùng trong Sổ tay!");
  }
}

function removeCurrentFromMistakes() {
  const q = userStats.mistakes[currentMistakeIndex];
  if (!q) return;

  removeQuestionFromMistakes(q);
  saveUserData();
  initDashboard();

  // Load next or previous or empty state
  if (userStats.mistakes.length === 0) {
    setupMistakesTab();
    closeTheoryDrawer();
  } else {
    if (currentMistakeIndex >= userStats.mistakes.length) {
      currentMistakeIndex = userStats.mistakes.length - 1;
    }
    showMistakeQuestion();
    closeTheoryDrawer();
  }
}

// ==========================================
// RIGHT THEORY DRAWER LOGIC [CRITICAL]
// ==========================================
function setupDrawerEvents() {
  document.getElementById('btn-close-drawer').addEventListener('click', closeTheoryDrawer);
}

function openTheoryDrawer(chapterId) {
  const drawer = document.getElementById('theory-drawer');
  const titleEl = document.getElementById('drawer-title');
  const bodyEl = document.getElementById('drawer-content-body');

  const chapter = theoryData[chapterId];
  if (!chapter) return;

  titleEl.innerHTML = `<i class="fa-solid fa-book-open"></i> Lý Thuyết: ${chapter.title.split(':')[0]}`;
  bodyEl.innerHTML = '';

  // Render the entire chapter details inside the drawer
  chapter.sections.forEach(sec => {
    const secDiv = document.createElement('section');
    secDiv.style.marginBottom = '2rem';
    secDiv.innerHTML = `
      <h4 style="color: var(--color-primary-light); font-weight: 700; border-bottom: 1px solid var(--border-color); padding-bottom: 0.5rem; margin-bottom: 0.75rem;">${sec.title}</h4>
      <div>${sec.content}</div>
    `;
    bodyEl.appendChild(secDiv);
  });

  drawer.classList.add('open');
}

function closeTheoryDrawer() {
  const drawer = document.getElementById('theory-drawer');
  if (drawer) drawer.classList.remove('open');
}

// ==========================================
// UTILITY FUNCTIONS
// ==========================================
function shuffleArray(array) {
  const arr = [...array];
  for (let i = arr.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
  return arr;
}

function getChapterShortName(chId) {
  const names = {
    'ch1': 'Chương 1',
    'ch2': 'Chương 2',
    'ch3': 'Chương 3',
    'ch4': 'Chương 4',
    'ch5': 'Chương 5',
    'ch6': 'Chương 6',
    'other': 'Kiến thức bổ trợ'
  };
  return names[chId] || 'MLN122';
}

function isQuestionInMistakes(q) {
  // Compare normalized question texts to ensure match
  const qTextNorm = q.question.trim().toLowerCase();
  return userStats.mistakes.some(m => m.question.trim().toLowerCase() === qTextNorm);
}

function addQuestionToMistakes(q) {
  if (!isQuestionInMistakes(q)) {
    userStats.mistakes.push(q);
    saveUserData();
  }
}

function removeQuestionFromMistakes(q) {
  const qTextNorm = q.question.trim().toLowerCase();
  userStats.mistakes = userStats.mistakes.filter(m => m.question.trim().toLowerCase() !== qTextNorm);
  saveUserData();
}
