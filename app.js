(() => {
  const menuButton = document.querySelector('.menu-toggle');
  const nav = document.getElementById('primary-nav');
  const toast = document.getElementById('toast');
  const canonical = document.querySelector('link[rel="canonical"]');
  const pageUrl = canonical ? canonical.href : 'https://mela0976.github.io/ai-trainer-profile/';
  const email = 'f901107@gmail.com';
  let toastTimer;

  const I18N = {
    zh: {
      menuOpen: '開啟選單', menuClose: '關閉選單',
      copied: 'Email 已複製：', copyFail: '無法複製 Email，請直接選取文字。',
      shareTitle: '蔡政霖 Cheng-Lin Tsai', shareText: 'AI Agent、企業應用與人才賦能。',
      shared: '名片已開啟分享。', linkCopied: '名片連結已複製。', shareFail: '分享失敗，請稍後再試或複製網址：',
      scenarios: {
        knowledge: { task: '把散落的企業知識，變成查得到依據的回答。', steps: [['理解問題','確認角色、情境與知識範圍'],['檢索知識','從授權資料中找到相關來源'],['組合回應','整理重點，保留引用與依據'],['人工確認','檢查正確性與使用邊界']], result: '設計目標：讓答案有來源，讓使用者能判斷。' },
        workflow: { task: '把重複的資訊整理，串成可追蹤的工作流程。', steps: [['定義任務','釐清輸入、責任與成功條件'],['連接工具','在既定權限內串接資料與服務'],['組織步驟','拆解生成、查核與交付流程'],['人工驗收','檢查結果，再決定後續動作']], result: '設計目標：流程可追蹤，重要決策有人確認。' },
        learning: { task: '讓團隊帶著自己的工作問題，練習新的 AI 方法。', steps: [['理解角色','確認職能、任務與學習起點'],['示範方法','以產業情境拆解工具與流程'],['動手實作','用任務練習並討論成果'],['移轉能力','保留範本、查核方法與下一步']], result: '教學目標：從看懂示範，走向能自行應用。' }
      }
    },
    en: {
      menuOpen: 'Open menu', menuClose: 'Close menu',
      copied: 'Email copied: ', copyFail: "Couldn't copy the email. Please select it manually.",
      shareTitle: 'Cheng-Lin Tsai', shareText: 'AI agents, enterprise applications and team enablement.',
      shared: 'Share sheet opened.', linkCopied: 'Card link copied.', shareFail: "Couldn't share. Try again later, or copy the link: ",
      scenarios: {
        knowledge: { task: 'Turn scattered company knowledge into answers with sources you can check.', steps: [['Understand','Confirm the role, context and knowledge scope'],['Retrieve','Find relevant sources in authorized data'],['Compose','Summarize the key points, keep the citations'],['Human check','Check accuracy and the limits of use']], result: 'Design goal: answers with sources, so people can judge for themselves.' },
        workflow: { task: 'Turn repetitive information work into a workflow you can trace.', steps: [['Define the task','Clarify inputs, ownership and what success means'],['Connect tools','Link data and services within set permissions'],['Organize steps','Split generation, checking and delivery'],['Human sign-off','Review the result, then decide what comes next']], result: 'Design goal: a traceable process, with people confirming key decisions.' },
        learning: { task: 'Let teams bring their own work problems and practice new AI methods.', steps: [['Know the role','Confirm the job, tasks and starting point'],['Show the method','Unpack tools and steps through industry cases'],['Practice','Work through tasks and discuss results'],['Hand over','Keep templates, checks and next steps']], result: 'Teaching goal: from following a demo to applying it on your own.' }
      }
    },
    ja: {
      menuOpen: 'メニューを開く', menuClose: 'メニューを閉じる',
      copied: 'メールアドレスをコピーしました：', copyFail: 'コピーできませんでした。メールアドレスを直接選択してください。',
      shareTitle: '蔡政霖 Cheng-Lin Tsai', shareText: 'AI Agent・企業活用・人材育成。',
      shared: '共有メニューを開きました。', linkCopied: '名刺のリンクをコピーしました。', shareFail: '共有できませんでした。時間をおいて再度お試しいただくか、URL をコピーしてください：',
      scenarios: {
        knowledge: { task: '散らばった社内の知識を、根拠をたどれる回答に。', steps: [['質問を理解','役割、状況、知識の範囲を確認'],['知識を検索','権限のあるデータから関連する出典を探す'],['回答を組み立て','要点を整理し、引用と根拠を残す'],['人が確認','正確さと利用範囲をチェック']], result: '設計の目標：回答に出典があり、利用者が自分で判断できること。' },
        workflow: { task: '繰り返しの情報整理を、追跡できるワークフローに。', steps: [['タスクを定義','入力、責任、成功の条件を明確に'],['ツールを接続','決められた権限の中でデータとサービスをつなぐ'],['手順を整理','生成、チェック、納品の流れに分ける'],['人が検収','結果を確認してから次の動きを決める']], result: '設計の目標：流れを追跡でき、重要な判断は人が確認すること。' },
        learning: { task: 'チームが自分の仕事の課題を持ち寄り、新しい AI の方法を練習する。', steps: [['役割を理解','職種、タスク、学習の出発点を確認'],['方法を示す','業界のシナリオでツールと手順を分解'],['手を動かす','タスクで練習し、成果を話し合う'],['力を引き継ぐ','テンプレート、確認方法、次の一歩を残す']], result: '教育の目標：デモを理解する段階から、自分で応用できる段階へ。' }
      }
    }
  };
  const t = I18N[(document.documentElement.lang || 'zh').slice(0, 2)] || I18N.zh;

  function showToast(message) {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add('is-visible');
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => toast.classList.remove('is-visible'), 3200);
  }

  const scenarios = t.scenarios;
  const agentTabs = [...document.querySelectorAll('[data-agent]')];
  function selectAgent(tab) {
    const scenario = scenarios[tab.dataset.agent];
    agentTabs.forEach(button => { button.setAttribute('aria-selected', String(button === tab)); button.tabIndex = button === tab ? 0 : -1; });
    document.getElementById('agent-panel').setAttribute('aria-labelledby', tab.id);
    document.getElementById('agent-task').textContent = scenario.task;
    ['one','two','three','four'].forEach((key,index) => { document.getElementById('step-'+key+'-title').textContent = scenario.steps[index][0]; document.getElementById('step-'+key+'-copy').textContent = scenario.steps[index][1]; });
    document.getElementById('agent-result').textContent = scenario.result;
  }
  agentTabs.forEach((tab,index) => {
    tab.addEventListener('click', () => selectAgent(tab));
    tab.addEventListener('keydown', event => {
      let next;
      if (event.key === 'ArrowRight') next = (index+1)%agentTabs.length;
      if (event.key === 'ArrowLeft') next = (index+agentTabs.length-1)%agentTabs.length;
      if (event.key === 'Home') next = 0;
      if (event.key === 'End') next = agentTabs.length-1;
      if (next !== undefined) { event.preventDefault(); selectAgent(agentTabs[next]); agentTabs[next].focus(); }
    });
  });

  function closeMenu(returnFocus) {
    if (!menuButton || !nav) return;
    menuButton.setAttribute('aria-expanded', 'false');
    menuButton.setAttribute('aria-label', t.menuOpen);
    nav.classList.remove('is-open');
    if (returnFocus) menuButton.focus();
  }

  if (menuButton && nav) {
    menuButton.addEventListener('click', () => {
      const open = menuButton.getAttribute('aria-expanded') !== 'true';
      menuButton.setAttribute('aria-expanded', String(open));
      menuButton.setAttribute('aria-label', open ? t.menuClose : t.menuOpen);
      nav.classList.toggle('is-open', open);
      if (open) {
        const firstLink = nav.querySelector('a');
        if (firstLink) firstLink.focus();
      }
    });
    nav.addEventListener('click', (event) => {
      if (event.target.closest('a')) closeMenu(false);
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && menuButton.getAttribute('aria-expanded') === 'true') closeMenu(true);
    });
    document.addEventListener('click', (event) => {
      if (menuButton.getAttribute('aria-expanded') === 'true' && !nav.contains(event.target) && !menuButton.contains(event.target)) closeMenu(false);
    });
    window.addEventListener('resize', () => {
      if (window.innerWidth > 760 && menuButton.getAttribute('aria-expanded') === 'true') closeMenu(false);
    });
  }

  async function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return true;
    }
    const field = document.createElement('textarea');
    field.value = text;
    field.setAttribute('readonly', '');
    field.style.position = 'fixed';
    field.style.opacity = '0';
    document.body.appendChild(field);
    field.select();
    let copied = false;
    try { copied = document.execCommand('copy'); } catch (error) { copied = false; }
    field.remove();
    return copied;
  }

  const copyButton = document.getElementById('copy-email');
  if (copyButton) {
    copyButton.addEventListener('click', async () => {
      try {
        if (await copyText(email)) showToast(t.copied + email);
        else showToast(t.copyFail);
      } catch (error) {
        showToast(t.copyFail);
      }
    });
  }

  const shareButton = document.getElementById('share-card');
  if (shareButton) {
    shareButton.addEventListener('click', async () => {
      const shareData = { title: t.shareTitle, text: t.shareText, url: pageUrl };
      if (navigator.share) {
        try {
          await navigator.share(shareData);
          showToast(t.shared);
          return;
        } catch (error) {
          if (error && error.name === 'AbortError') return;
        }
      }
      try {
        if (await copyText(pageUrl)) showToast(t.linkCopied);
        else showToast(t.shareFail + pageUrl);
      } catch (error) {
        showToast(t.shareFail + pageUrl);
      }
    });
  }

  const year = document.getElementById('year');
  if (year) year.textContent = String(new Date().getFullYear());
})();
