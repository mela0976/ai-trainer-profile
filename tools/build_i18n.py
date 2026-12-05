"""由繁中 index.html 產生英文版 en/index.html 與日文版 ja/index.html。

用法：python3 tools/build_i18n.py
修改繁中內容後重跑一次。每組對照字串都必須在繁中原稿找得到；找不到代表原稿改過、譯文需要同步，
腳本會列出來並停止，不會產生半翻譯的頁面。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://mela0976.github.io/ai-trainer-profile/"
GAME = "https://mela0976.github.io/decision-city-play/"
EMAIL = "f901107@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/cheng-lin-tsai/"
GITHUB = "https://github.com/mela0976"
REPO = "https://github.com/mela0976/ai-trainer-profile/tree/main/projects/"
LANGS = {"zh": ("zh-Hant", BASE), "en": ("en", BASE + "en/"), "ja": ("ja", BASE + "ja/")}

# 繁中原稿裡的決策之城連結列，各語言換成自己的版本
ZH_PITCH = (
    f'<a class="scene-link" href="{GAME}" target="_blank" rel="noopener">開始遊戲 <i class="fi fi-rr-arrow-up-right" aria-hidden="true"></i></a>'
    f'<span class="scene-pitch"><a class="scene-link" href="{GAME}slides.html" target="_blank" rel="noopener">作品簡報</a>'
    f'<a class="scene-link scene-lang" href="{GAME}slides-en.html" hreflang="en" lang="en" target="_blank" rel="noopener" aria-label="Project pitch in English">EN</a>'
    f'<a class="scene-link scene-lang" href="{GAME}slides-ja.html" hreflang="ja" lang="ja" target="_blank" rel="noopener" aria-label="日本語の作品プレゼン">日</a></span>'
)


def pitch(lang, play, deck):
    own = {"en": "slides-en.html", "ja": "slides-ja.html"}[lang]
    others = {
        "en": [("slides.html", "zh-Hant", "中", "繁體中文作品簡報"), ("slides-ja.html", "ja", "日", "日本語の作品プレゼン")],
        "ja": [("slides.html", "zh-Hant", "中", "繁體中文作品簡報"), ("slides-en.html", "en", "EN", "Project pitch in English")],
    }[lang]
    alts = "".join(
        f'<a class="scene-link scene-lang" href="{GAME}{f}" hreflang="{h}" lang="{h}" target="_blank" rel="noopener" aria-label="{label}">{t}</a>'
        for f, h, t, label in others
    )
    return (
        f'<a class="scene-link" href="{GAME}?lang={lang}" target="_blank" rel="noopener">{play} <i class="fi fi-rr-arrow-up-right" aria-hidden="true"></i></a>'
        f'<span class="scene-pitch"><a class="scene-link" href="{GAME}{own}" target="_blank" rel="noopener">{deck}</a>{alts}</span>'
    )


EN = [
    # head
    ('蔡政霖 Cheng-Lin Tsai，Dentsu Staff AI Engineer、長庚醫院 IRB 獨立諮詢專家。設計 AI Agent、RAG 與 Agentic Workflow，並以企業內訓協助團隊導入生成式 AI；累積 72 場活動、7,308 參與人次。',
     'Cheng-Lin Tsai, Staff AI Engineer at Dentsu and independent IRB consultant at Chang Gung Memorial Hospital. Designs AI agents, RAG and agentic workflows, and helps teams adopt generative AI through corporate training: 72 events and 7,308 attendances so far.'),
    ('蔡政霖 Cheng-Lin Tsai｜AI Agent・企業應用與人才賦能', 'Cheng-Lin Tsai | AI Agents, Enterprise Applications and Team Enablement'),
    ('讓 AI Agent，走進真實工作。從問題定義、工作流程重設到 RAG 與 AI Agent 原型，連結技術與組織採用。',
     'Bringing AI agents into real work. From framing the problem and redesigning workflows to RAG and AI agent prototypes, connecting technology with how organizations adopt it.'),
    ('蔡政霖 Cheng-Lin Tsai：讓 AI Agent，走進真實工作。Dentsu Staff AI Engineer、長庚醫院 IRB 獨立諮詢專家',
     'Cheng-Lin Tsai: Bringing AI agents into real work. Staff AI Engineer at Dentsu, independent IRB consultant at Chang Gung Memorial Hospital'),
    ('<meta property="og:site_name" content="蔡政霖 Cheng-Lin Tsai">', '<meta property="og:site_name" content="Cheng-Lin Tsai">'),
    ('<meta name="author" content="蔡政霖 Cheng-Lin Tsai">', '<meta name="author" content="Cheng-Lin Tsai">'),
    ('<meta property="profile:first_name" content="政霖">', '<meta property="profile:first_name" content="Cheng-Lin">'),
    ('<meta property="profile:last_name" content="蔡">', '<meta property="profile:last_name" content="Tsai">'),
    # header
    ('跳至主要內容', 'Skip to main content'),
    ('aria-label="CL.T 蔡政霖首頁"', 'aria-label="CL.T Cheng-Lin Tsai home"'),
    ('aria-label="開啟選單"', 'aria-label="Open menu"'),
    ('aria-label="主要導覽"', 'aria-label="Main navigation"'),
    ('<a href="#expertise">專業領域</a>', '<a href="#expertise">Expertise</a>'),
    ('<a href="#training">教學成果</a>', '<a href="#training">Teaching</a>'),
    ('<a href="#experience">經歷</a>', '<a href="#experience">In the Room</a>'),
    ('<a href="#projects">作品</a>', '<a href="#projects">Work</a>'),
    ('<a href="#contact">聯絡</a>', '<a href="#contact">Contact</a>'),
    # hero
    ('<span class="hero-name-zh">蔡政霖</span>', '<span class="hero-name-zh">Cheng-Lin Tsai</span>'),
    ('讓 AI Agent，走進真實工作<span class="ice-period">。</span>', 'Bringing AI agents into real work<span class="ice-period">.</span>'),
    ('設計能運用知識、串接工具的 AI Agent，<br class="desktop-break">也讓團隊學會把 AI 用在自己的工作裡。',
     'I design AI agents that use knowledge and connect tools,<br class="desktop-break"> and help teams learn to use AI in their own work.'),
    ('<span>長庚醫院 IRB 獨立諮詢專家</span>', '<span>IRB Consultant, Chang Gung Memorial Hospital</span>'),
    ('聯絡我 <i class="fi fi-rr-arrow-up-right"', 'Get in touch <i class="fi fi-rr-arrow-up-right"'),
    ('探索我的工作方式', 'See how I work'),
    ('alt="蔡政霖，身穿藍色西裝的半身肖像"', 'alt="Half-length portrait of Cheng-Lin Tsai in a blue suit"'),
    ('aria-label="向下閱讀關於我"', 'aria-label="Scroll down to About"'),
    ('aria-label="工作理念"', 'aria-label="How I work"'),
    ('把技術做進流程，<em>把能力留在團隊。</em>', 'Build technology into the workflow, <em>and leave the capability with the team.</em>'),
    # about
    ('關於政霖', 'About'),
    ('工程、教學與治理，<br><span>一起看見全貌。</span>', 'Engineering, teaching and governance,<br><span>seen as one picture.</span>'),
    ('真正有用的 AI，始於一個被重新定義的問題。', 'Useful AI starts with a problem worth redefining.'),
    ('我在工程與組織之間工作。先理解人如何做事、流程在哪裡卡住，再把合適的 AI 能力放進去——從輕量的工作流程改造，到 RAG、Agentic Workflow 與可操作的原型。',
     'I work between engineering and the organization. First I learn how people actually work and where the process gets stuck, then I bring in the right AI capability, from light workflow changes to RAG, agentic workflows and working prototypes.'),
    ('從 Agentic AI 與 RAG，到 GCP、Okta 與 Microsoft 365 的企業整合，我重視技術、權限與資料邊界，也重視讓方法真正留在團隊裡。',
     'From agentic AI and RAG to enterprise integration with GCP, Okta and Microsoft 365, I care about the technology, permissions and data boundaries, and about making the method stay with the team.'),
    ('<strong>長庚醫院</strong><span>IRB 獨立諮詢專家</span>', '<strong>Chang Gung Memorial Hospital</strong><span>IRB Independent Consultant</span>'),
    ('<span class="fact-label">曾任</span><strong>台灣人工智慧學校基金會</strong><span>技術發展處技術總監</span>',
     '<span class="fact-label">PREVIOUSLY</span><strong>Taiwan AI Academy Foundation</strong><span>Technical Director, Technology Development</span>'),
    # expertise
    ('<span class="eyebrow-rule"></span> 專業領域 ', '<span class="eyebrow-rule"></span> Expertise '),
    ('從 AI Agent，<span>到團隊採用。</span>', 'From AI agents <span>to team adoption.</span>'),
    ('從方向判斷到落地原型，每一步都從真實的工作情境出發。', 'From choosing a direction to shipping a prototype, every step starts from real work.'),
    ('aria-label="AI Agent 工作流程示意"', 'aria-label="Illustrative AI agent workflow"'),
    ('<span class="agent-status">流程示意</span>', '<span class="agent-status">Illustration</span>'),
    ('aria-label="選擇工作情境"', 'aria-label="Choose a scenario"'),
    ('data-agent="knowledge">知識助理</button>', 'data-agent="knowledge">Knowledge assistant</button>'),
    ('data-agent="workflow" tabindex="-1">流程自動化</button>', 'data-agent="workflow" tabindex="-1">Workflow automation</button>'),
    ('data-agent="learning" tabindex="-1">團隊學習</button>', 'data-agent="learning" tabindex="-1">Team learning</button>'),
    ('把散落的企業知識，變成查得到依據的回答。', 'Turn scattered company knowledge into answers with sources you can check.'),
    ('<strong id="step-one-title">理解問題</strong><small id="step-one-copy">確認角色、情境與知識範圍</small>',
     '<strong id="step-one-title">Understand</strong><small id="step-one-copy">Confirm the role, context and knowledge scope</small>'),
    ('<strong id="step-two-title">檢索知識</strong><small id="step-two-copy">從授權資料中找到相關來源</small>',
     '<strong id="step-two-title">Retrieve</strong><small id="step-two-copy">Find relevant sources in authorized data</small>'),
    ('<strong id="step-three-title">組合回應</strong><small id="step-three-copy">整理重點，保留引用與依據</small>',
     '<strong id="step-three-title">Compose</strong><small id="step-three-copy">Summarize the key points, keep the citations</small>'),
    ('<strong id="step-four-title">人工確認</strong><small id="step-four-copy">檢查正確性與使用邊界</small>',
     '<strong id="step-four-title">Human check</strong><small id="step-four-copy">Check accuracy and the limits of use</small>'),
    ('設計目標：讓答案有來源，讓使用者能判斷。', 'Design goal: answers with sources, so people can judge for themselves.'),
    ('從需求、知識與工具，到可驗證的使用流程。', 'From needs, knowledge and tools to a workflow you can verify.'),
    ('AI Agent 機會與治理盤點', 'AI agent opportunities and governance'),
    ('盤點高價值情境、資料條件與導入風險，讓團隊先知道該從哪裡開始，以及如何負責任地推進。',
     'Map high-value scenarios, data readiness and adoption risks, so the team knows where to start and how to move forward responsibly.'),
    ('情境排序 / 準備度評估 / 治理原則', 'Scenario ranking / Readiness review / Governance principles'),
    ('<span class="service-title">Workflow 共創</span>', '<span class="service-title">Workflow co-design</span>'),
    ('和實際使用者一起拆解工作、重組人與 AI 的分工，讓新流程能融入日常，而不只是多一個工具。',
     'Break down the work with the people who do it and redraw the split between people and AI, so the new process fits daily work instead of becoming one more tool.'),
    ('流程拆解 / 人機協作 / 工作坊共創', 'Process mapping / Human–AI collaboration / Co-design workshops'),
    ('<span class="service-title">RAG 與 AI Agent 原型</span>', '<span class="service-title">RAG and AI agent prototypes</span>'),
    ('把知識檢索、任務規劃與工具使用組成可驗證的原型，快速看見能力邊界與下一步所需。',
     'Combine knowledge retrieval, task planning and tool use into a prototype you can test, to see quickly what it can do and what the next step needs.'),
    ('RAG / Agentic Workflow / 可用性驗證', 'RAG / Agentic workflows / Usability testing'),
    ('<span class="service-title">團隊賦能</span>', '<span class="service-title">Team enablement</span>'),
    ('以實作和具體任務帶領團隊練習，培養能持續探索、判斷與改善 AI 工作方式的能力。',
     'Hands-on practice with real tasks, building a team that can keep exploring, judging and improving how it works with AI.'),
    ('主管培育 / 情境實作 / 內部能力建立', 'Leadership training / Scenario practice / In-house capability'),
    ('聊聊你的下一步', "Let's talk about your next step"),
    # training
    ('<p class="eyebrow">教學與企業內訓</p>', '<p class="eyebrow">Teaching and corporate training</p>'),
    ('讓更多人，<br><span>把 AI 用成自己的能力。</span>', 'Helping more people<br><span>make AI their own skill.</span>'),
    ('從主管的決策視角，到工程師的實作現場；依角色與產業，把技術轉成可以練習、討論與採用的方法。',
     "From a manager's decisions to an engineer's hands-on work, I adapt to each role and industry, turning technology into methods people can practice, discuss and adopt."),
    ('<span>累積參與人次</span>', '<span>Total attendances</span>'),
    ('<span>累積授課小時</span>', '<span>Teaching hours</span>'),
    ('<span>累積活動場次</span>', '<span>Events</span>'),
    ('數據依原站累積紀錄（2026/11/04 讀取），非即時統計；人次不等於不重複參與人數。',
     'Figures from the cumulative record on my previous site (read 2026-11-04), not live statistics. Attendances are not unique participants. '),
    ('查看原站紀錄', 'View the original record'),
    ('<span class="case-category">主管與決策團隊</span><h3>從理解趨勢，<br>到判斷應用方向。</h3><p>以企業工作情境為起點，連結生成式 AI 的能力、限制與導入方法。</p>',
     '<span class="case-category">Leaders and decision-makers</span><h3>From understanding trends<br>to choosing where to apply them.</h3><p>Starting from real business situations, connecting what generative AI can do, where it falls short and how to adopt it.</p>'),
    ('<strong>玉山金控</strong><span>AI 主管培育、GCP Conversational Agents 與 Agentspace</span>',
     '<strong>E.SUN Financial Holding</strong><span>AI leadership training, GCP Conversational Agents and Agentspace</span>'),
    ('<strong>政大 EMBA 華山論劍社</strong><span>2025 年 AI 系列課程，連結管理與工作應用</span>',
     '<strong>NCCU EMBA Huashan Lunjian Club</strong><span>2025 AI course series linking management and everyday work</span>'),
    ('<strong>遠東集團</strong><span>AIGC 專班與生成式 AI 趨勢分享</span>',
     '<strong>Far Eastern Group</strong><span>AIGC program and generative AI trend talks</span>'),
    ('<span class="case-category">技術與應用實作</span><h3>從認識工具，<br>到親手組合工作流。</h3><p>用課程與練習拆解 LLM、RAG、AI Agent 與自動化，讓不同背景的人能開始動手。</p>',
     '<span class="case-category">Hands-on technology</span><h3>From meeting the tools<br>to building workflows yourself.</h3><p>Courses and exercises that unpack LLMs, RAG, AI agents and automation, so people from any background can start building.</p>'),
    ('<strong>廣達電腦</strong><span>AI Agentic Workflow 與實作課程</span>',
     '<strong>Quanta Computer</strong><span>AI agentic workflow course with hands-on practice</span>'),
    ('<strong>中華電信電信學院</strong><span>LangChain、LLM 微調、生成式 AI 與 RPA 設計實務</span>',
     '<strong>Chunghwa Telecom Academy</strong><span>LangChain, LLM fine-tuning, generative AI and RPA design</span>'),
    ('<strong>台灣人工智慧學校</strong><span>大型語言模型初階、中階與 GenAI 素養認證實作班</span>',
     '<strong>Taiwan AI Academy</strong><span>Beginner and intermediate LLM courses and a GenAI literacy certification workshop</span>'),
    ('<span class="case-category">跨產業與種子培育</span><h3>從課堂練習，<br>連回自己的專業現場。</h3><p>依部門、職能與產業調整內容，讓學習貼近參與者真正處理的任務。</p>',
     "<span class=\"case-category\">Across industries, training trainers</span><h3>From classroom practice<br>back to each person's own field.</h3><p>Content tailored to each department, role and industry, so learning stays close to the work participants really do.</p>"),
    ('<strong>統一超商</strong><span>ChatGPT 工作術與部門系列課程</span>',
     '<strong>President Chain Store (7-Eleven Taiwan)</strong><span>ChatGPT at work, with a course series for departments</span>'),
    ('<strong>國衛院</strong><span>智慧醫療專班，結合醫療應用情境</span>',
     '<strong>National Health Research Institutes</strong><span>Smart healthcare program built on medical use cases</span>'),
    ('<strong>Google 數位人才探索計畫 × AIA</strong><span>2024 年 AI 行銷應用：Gemini</span>',
     '<strong>Google Digital Talent Program × AIA</strong><span>2024 AI for marketing: Gemini</span>'),
    ('<strong>跨國種子師資培訓</strong><p>依 LinkedIn 公開分享，所設計的大型語言模型進階課程獲馬來西亞 AI Nusantara 採用，並協助 30 位大學教授來台進行四天種子師資培訓。</p>',
     "<strong>International train-the-trainer program</strong><p>As shared publicly on LinkedIn, my advanced LLM course was adopted by AI Nusantara in Malaysia, and I helped run a four-day train-the-trainer program in Taiwan for 30 university professors.</p>"),
    ('查看專業介紹', 'View LinkedIn profile'),
    ('以上為本人原站與公開專業介紹所列授課經歷，不代表相關機構推薦或背書。',
     'Teaching history as listed on my previous site and public profile. It does not imply endorsement by any of these organizations.'),
    # experience
    ('<span class="eyebrow-rule"></span> 授課現場 ', '<span class="eyebrow-rule"></span> In the room '),
    ('在真實情境裡，<br><span>一起練習新的可能。</span>', 'Practicing what is possible,<br><span>in real situations.</span>'),
    ('企業培訓與公開分享，讓 AI 從概念回到每個人的工作現場。', 'Corporate training and public talks that bring AI from concept back to everyday work.'),
    ('alt="蔡政霖於台灣人工智慧學校春季論壇分享開源模型議題"', 'alt="Cheng-Lin Tsai speaking about open-source models at the Taiwan AI Academy spring forum"'),
    ('把 AI 講清楚，<br>讓更多人敢開始。', 'Explain AI clearly,<br>so more people dare to start.'),
    ('從模型趨勢到實際應用，將快速變動的技術轉化為能討論、能嘗試的共同語言。',
     'From model trends to real applications, turning fast-moving technology into a shared language people can discuss and try.'),
    ('alt="蔡政霖於工作坊中分享生成式 AI 應用"', 'alt="Cheng-Lin Tsai sharing generative AI applications at a workshop"'),
    ('帶著真實任務，<br>一起把方法做出來。', 'Bring a real task,<br>and build the method together.'),
    ('以具體情境進行演練，讓參與者親手體驗生成式 AI 如何改變工作步驟與成果。',
     'Practice with concrete scenarios, so participants see first-hand how generative AI changes the steps and results of their work.'),
    # projects
    ('<span class="eyebrow-rule"></span> 產品與專案', '<span class="eyebrow-rule"></span> Products and projects'),
    ('把想法，<br><span>做成可使用的產品。</span>', 'Turning ideas<br><span>into products people can use.</span>'),
    ('從互動遊戲、現場問答到 LINE 客服與客戶關係管理，以真實使用情境為起點，設計可以體驗、理解與持續發展的工具。',
     'From an interactive game and live Q&amp;A to LINE customer service and CRM, tools designed from real use, to experience, understand and keep growing.'),
    ('aria-label="開始玩決策之城（另開視窗）"', 'aria-label="Play Decision City (opens in a new window)"'),
    ('alt="決策之城遊戲標題畫面：夜晚的台北信義區街道，霓虹直書標題與「開始新的一天」選單"',
     'alt="Decision City title screen: a Xinyi District street in Taipei at night, a vertical neon title and the Start a New Day menu"'),
    ('<h3>決策之城 Decision City</h3><p>瀏覽器互動遊戲。選一個代理商職能，騎機車在台北信義區過完一個工作天，一天走過九年。</p>',
     "<h3>Decision City</h3><p>A browser game. Pick an agency role, ride a scooter through one workday in Taipei's Xinyi District, and live nine years in a single day.</p>"),
    (ZH_PITCH, pitch("en", "Play", "Pitch deck")),
    ('aria-label="閱讀 EchoWall 圖文介紹（另開視窗）"', 'aria-label="Read the EchoWall overview, in Chinese (opens in a new window)"'),
    ('alt="EchoWall 回聲牆的活動首頁與主持人提問管理後台"', 'alt="EchoWall event home page and the host\'s question dashboard"'),
    ('<h3>EchoWall 回聲牆</h3><p>為演講、教學與工作坊設計的即時問答工具，連結主持人、聽眾與投影畫面。</p>',
     '<h3>EchoWall</h3><p>A live Q&amp;A tool for talks, classes and workshops that connects the host, the audience and the projected screen.</p>'),
    ('aria-label="閱讀 LINE AI 助理圖文介紹（另開視窗）"', 'aria-label="Read the LINE AI Assistant overview, in Chinese (opens in a new window)"'),
    ('alt="LINE AI 助理服務營運總覽，使用測試數據示範互動趨勢與待辦"', 'alt="LINE AI Assistant service overview, showing interaction trends and to-dos with test data"'),
    ('<h3>LINE AI 助理</h3><p>整合 LINE 對話、知識問答、真人接手與 CRM 看板，協助服務團隊追蹤需求與互動趨勢。</p>',
     '<h3>LINE AI Assistant</h3><p>Brings together LINE chats, knowledge Q&amp;A, human handoff and a CRM board, so service teams can track requests and interaction trends.</p>'),
    ('圖文介紹與使用手冊 <i', 'Overview and manual (Chinese) <i'),
    ('aria-label="前往授課現場"', 'aria-label="Go to In the Room"'),
    ('alt="蔡政霖於課堂中講解 Multimodal CoT Prompting"', 'alt="Cheng-Lin Tsai teaching Multimodal CoT Prompting in class"'),
    ('<h3>課堂裡的 AI 實作</h3><p>從 Multimodal CoT Prompting 到 AI Agent，把快速變動的技術，轉成能練習、能帶回工作的方法。</p>',
     '<h3>Hands-on AI in the classroom</h3><p>From Multimodal CoT Prompting to AI agents, turning fast-moving technology into methods people can practice and take back to work.</p>'),
    ('授課現場 <i class="fi fi-rr-arrow-down"', 'In the room <i class="fi fi-rr-arrow-down"'),
    ('aria-label="前往聯絡區"', 'aria-label="Go to Contact"'),
    ('下一部作品，<br>從你的問題開始。', 'The next project<br>starts with your question.'),
    ('<h3>一起拆解下一個問題</h3><p>從一次對話開始，找出 AI 進入團隊與日常工作的位置。</p>',
     "<h3>Let's take apart the next problem</h3><p>Start with one conversation and find where AI fits into your team and daily work.</p>"),
    ('聯絡我 <i class="fi fi-rr-arrow-down"', 'Contact me <i class="fi fi-rr-arrow-down"'),
    # faq
    ('<span class="eyebrow-rule"></span> 常見問題', '<span class="eyebrow-rule"></span> FAQ'),
    ('合作之前，<br><span>先回答幾個問題。</span>', 'Before we work together,<br><span>a few answers.</span>'),
    # contact
    ('<span class="eyebrow-rule"></span> 一起聊聊 ', "<span class=\"eyebrow-rule\"></span> Let's talk "),
    ('有個問題，<br><span>值得一起拆解。</span>', 'Got a problem<br><span>worth taking apart together?</span>'),
    ('如果你正在思考 AI 如何進入團隊與日常工作，<br class="desktop-break">歡迎從一次對話開始。',
     'If you are thinking about how AI fits into your team and daily work,<br class="desktop-break"> let\'s start with a conversation.'),
    ('aria-label="聯絡與社群連結"', 'aria-label="Contact and social links"'),
    ('aria-label="開啟蔡政霖的 LinkedIn（另開視窗）"', 'aria-label="Cheng-Lin Tsai on LinkedIn (opens in a new window)"'),
    ('aria-label="開啟 mela0976 的 GitHub（另開視窗）"', 'aria-label="mela0976 on GitHub (opens in a new window)"'),
    ('</i> 複製 Email</button>', '</i> Copy email</button>'),
    ('</i> 分享名片</button>', '</i> Share card</button>'),
    ('<span class="footer-note">蔡政霖 · CHENG-LIN TSAI</span>', '<span class="footer-note">CHENG-LIN TSAI · 蔡政霖</span>'),
    ('aria-label="快速聯絡"', 'aria-label="Quick contact"'),
]

JA = [
    ('蔡政霖 Cheng-Lin Tsai，Dentsu Staff AI Engineer、長庚醫院 IRB 獨立諮詢專家。設計 AI Agent、RAG 與 Agentic Workflow，並以企業內訓協助團隊導入生成式 AI；累積 72 場活動、7,308 參與人次。',
     '蔡政霖（Cheng-Lin Tsai）。Dentsu の Staff AI Engineer、長庚記念病院 IRB 独立諮問専門家。AI Agent、RAG、Agentic Workflow を設計し、企業研修でチームの生成AI導入を支援。累計 72 イベント、延べ 7,308 人が参加。'),
    ('蔡政霖 Cheng-Lin Tsai｜AI Agent・企業應用與人才賦能', '蔡政霖 Cheng-Lin Tsai｜AI Agent・企業活用・人材育成'),
    ('讓 AI Agent，走進真實工作。從問題定義、工作流程重設到 RAG 與 AI Agent 原型，連結技術與組織採用。',
     'AI Agent を、実際の仕事の中へ。課題の定義、業務フローの再設計から RAG と AI Agent のプロトタイプまで、技術と組織への定着をつなぎます。'),
    ('蔡政霖 Cheng-Lin Tsai：讓 AI Agent，走進真實工作。Dentsu Staff AI Engineer、長庚醫院 IRB 獨立諮詢專家',
     '蔡政霖 Cheng-Lin Tsai：AI Agent を、実際の仕事の中へ。Dentsu Staff AI Engineer、長庚記念病院 IRB 独立諮問専門家'),
    ('跳至主要內容', 'メインコンテンツへ移動'),
    ('aria-label="CL.T 蔡政霖首頁"', 'aria-label="CL.T 蔡政霖 ホーム"'),
    ('aria-label="開啟選單"', 'aria-label="メニューを開く"'),
    ('aria-label="主要導覽"', 'aria-label="メインナビゲーション"'),
    ('<a href="#expertise">專業領域</a>', '<a href="#expertise">専門分野</a>'),
    ('<a href="#training">教學成果</a>', '<a href="#training">研修実績</a>'),
    ('<a href="#experience">經歷</a>', '<a href="#experience">現場</a>'),
    ('<a href="#projects">作品</a>', '<a href="#projects">作品</a>'),
    ('<a href="#contact">聯絡</a>', '<a href="#contact">お問い合わせ</a>'),
    ('讓 AI Agent，走進真實工作<span class="ice-period">。</span>', 'AI Agent を、実際の仕事の中へ<span class="ice-period">。</span>'),
    ('設計能運用知識、串接工具的 AI Agent，<br class="desktop-break">也讓團隊學會把 AI 用在自己的工作裡。',
     '知識を活かし、ツールとつながる AI Agent を設計し、<br class="desktop-break">チームが自分の仕事で AI を使えるよう支援しています。'),
    ('<span>長庚醫院 IRB 獨立諮詢專家</span>', '<span>長庚記念病院 IRB 独立諮問専門家</span>'),
    ('聯絡我 <i class="fi fi-rr-arrow-up-right"', 'お問い合わせ <i class="fi fi-rr-arrow-up-right"'),
    ('探索我的工作方式', '仕事の進め方を見る'),
    ('alt="蔡政霖，身穿藍色西裝的半身肖像"', 'alt="青いスーツを着た蔡政霖の上半身の肖像"'),
    ('aria-label="向下閱讀關於我"', 'aria-label="プロフィールへスクロール"'),
    ('aria-label="工作理念"', 'aria-label="仕事の考え方"'),
    ('把技術做進流程，<em>把能力留在團隊。</em>', '技術は業務フローに組み込み、<em>力はチームに残す。</em>'),
    ('關於政霖', 'プロフィール'),
    ('工程、教學與治理，<br><span>一起看見全貌。</span>', 'エンジニアリング、教育、ガバナンス。<br><span>全体をひとつに見る。</span>'),
    ('真正有用的 AI，始於一個被重新定義的問題。', '本当に役立つ AI は、問い直された課題から始まります。'),
    ('我在工程與組織之間工作。先理解人如何做事、流程在哪裡卡住，再把合適的 AI 能力放進去——從輕量的工作流程改造，到 RAG、Agentic Workflow 與可操作的原型。',
     'エンジニアリングと組織のあいだで仕事をしています。まず人がどう働き、業務フローのどこで詰まっているかを理解し、そこに合った AI の力を組み込みます。軽い業務改善から、RAG、Agentic Workflow、実際に動くプロトタイプまで。'),
    ('從 Agentic AI 與 RAG，到 GCP、Okta 與 Microsoft 365 的企業整合，我重視技術、權限與資料邊界，也重視讓方法真正留在團隊裡。',
     'Agentic AI や RAG から、GCP・Okta・Microsoft 365 との企業統合まで。技術、権限、データの境界を大切にし、方法がきちんとチームに根づくことを重視しています。'),
    ('<strong>長庚醫院</strong><span>IRB 獨立諮詢專家</span>', '<strong>長庚記念病院</strong><span>IRB 独立諮問専門家</span>'),
    ('<span class="fact-label">曾任</span><strong>台灣人工智慧學校基金會</strong><span>技術發展處技術總監</span>',
     '<span class="fact-label">前職</span><strong>台湾人工知能学校基金会</strong><span>技術発展処 技術ディレクター</span>'),
    ('<span class="eyebrow-rule"></span> 專業領域 ', '<span class="eyebrow-rule"></span> 専門分野 '),
    ('從 AI Agent，<span>到團隊採用。</span>', 'AI Agent から、<br><span>チームへの定着まで。</span>'),
    ('從方向判斷到落地原型，每一步都從真實的工作情境出發。', '方向性の判断から実装プロトタイプまで、すべての段階を実際の業務から始めます。'),
    ('aria-label="AI Agent 工作流程示意"', 'aria-label="AI Agent のワークフロー例"'),
    ('<span class="agent-status">流程示意</span>', '<span class="agent-status">フロー例</span>'),
    ('aria-label="選擇工作情境"', 'aria-label="シナリオを選ぶ"'),
    ('data-agent="knowledge">知識助理</button>', 'data-agent="knowledge">ナレッジアシスタント</button>'),
    ('data-agent="workflow" tabindex="-1">流程自動化</button>', 'data-agent="workflow" tabindex="-1">業務の自動化</button>'),
    ('data-agent="learning" tabindex="-1">團隊學習</button>', 'data-agent="learning" tabindex="-1">チーム学習</button>'),
    ('把散落的企業知識，變成查得到依據的回答。', '散らばった社内の知識を、根拠をたどれる回答に。'),
    ('<strong id="step-one-title">理解問題</strong><small id="step-one-copy">確認角色、情境與知識範圍</small>',
     '<strong id="step-one-title">質問を理解</strong><small id="step-one-copy">役割、状況、知識の範囲を確認</small>'),
    ('<strong id="step-two-title">檢索知識</strong><small id="step-two-copy">從授權資料中找到相關來源</small>',
     '<strong id="step-two-title">知識を検索</strong><small id="step-two-copy">権限のあるデータから関連する出典を探す</small>'),
    ('<strong id="step-three-title">組合回應</strong><small id="step-three-copy">整理重點，保留引用與依據</small>',
     '<strong id="step-three-title">回答を組み立て</strong><small id="step-three-copy">要点を整理し、引用と根拠を残す</small>'),
    ('<strong id="step-four-title">人工確認</strong><small id="step-four-copy">檢查正確性與使用邊界</small>',
     '<strong id="step-four-title">人が確認</strong><small id="step-four-copy">正確さと利用範囲をチェック</small>'),
    ('設計目標：讓答案有來源，讓使用者能判斷。', '設計の目標：回答に出典があり、利用者が自分で判断できること。'),
    ('從需求、知識與工具，到可驗證的使用流程。', 'ニーズ、知識、ツールから、検証できる利用フローへ。'),
    ('AI Agent 機會與治理盤點', 'AI Agent の機会とガバナンスの棚卸し'),
    ('盤點高價值情境、資料條件與導入風險，讓團隊先知道該從哪裡開始，以及如何負責任地推進。',
     '価値の高いシナリオ、データの条件、導入リスクを洗い出し、どこから始め、どう責任をもって進めるかをチームが把握できるようにします。'),
    ('情境排序 / 準備度評估 / 治理原則', 'シナリオの優先順位 / 準備度の評価 / ガバナンス原則'),
    ('<span class="service-title">Workflow 共創</span>', '<span class="service-title">ワークフローの共創</span>'),
    ('和實際使用者一起拆解工作、重組人與 AI 的分工，讓新流程能融入日常，而不只是多一個工具。',
     '実際の利用者と一緒に仕事を分解し、人と AI の役割分担を組み直します。ツールが一つ増えるだけで終わらず、新しいフローが日常に溶け込むように。'),
    ('流程拆解 / 人機協作 / 工作坊共創', 'プロセス分解 / 人と AI の協働 / ワークショップでの共創'),
    ('<span class="service-title">RAG 與 AI Agent 原型</span>', '<span class="service-title">RAG と AI Agent のプロトタイプ</span>'),
    ('把知識檢索、任務規劃與工具使用組成可驗證的原型，快速看見能力邊界與下一步所需。',
     '知識検索、タスク計画、ツール利用を検証できるプロトタイプにまとめ、できることの範囲と次に必要なものを素早く見極めます。'),
    ('RAG / Agentic Workflow / 可用性驗證', 'RAG / Agentic Workflow / ユーザビリティ検証'),
    ('<span class="service-title">團隊賦能</span>', '<span class="service-title">チームの育成</span>'),
    ('以實作和具體任務帶領團隊練習，培養能持續探索、判斷與改善 AI 工作方式的能力。',
     '実践と具体的なタスクでチームと一緒に練習し、AI を使った働き方を探り、判断し、改善し続ける力を育てます。'),
    ('主管培育 / 情境實作 / 內部能力建立', '管理職研修 / シナリオ実践 / 社内の能力づくり'),
    ('聊聊你的下一步', '次の一歩を相談する'),
    ('<p class="eyebrow">教學與企業內訓</p>', '<p class="eyebrow">教育と企業研修</p>'),
    ('讓更多人，<br><span>把 AI 用成自己的能力。</span>', 'より多くの人が、<br><span>AI を自分の力にできるように。</span>'),
    ('從主管的決策視角，到工程師的實作現場；依角色與產業，把技術轉成可以練習、討論與採用的方法。',
     '管理職の意思決定の視点から、エンジニアの実装の現場まで。役割と業界に合わせて、技術を練習・議論・導入できる方法に変えます。'),
    ('<span>累積參與人次</span>', '<span>延べ参加者数</span>'),
    ('<span>累積授課小時</span>', '<span>累計講義時間</span>'),
    ('<span>累積活動場次</span>', '<span>累計イベント数</span>'),
    ('數據依原站累積紀錄（2026/11/04 讀取），非即時統計；人次不等於不重複參與人數。',
     '数値は旧サイトの累計記録（2026/11/04 時点）によるもので、リアルタイムの統計ではありません。延べ人数は実人数とは異なります。'),
    ('查看原站紀錄', '旧サイトの記録を見る'),
    ('<span class="case-category">主管與決策團隊</span><h3>從理解趨勢，<br>到判斷應用方向。</h3><p>以企業工作情境為起點，連結生成式 AI 的能力、限制與導入方法。</p>',
     '<span class="case-category">管理職と意思決定チーム</span><h3>トレンドの理解から、<br>活用の方向性の判断へ。</h3><p>企業の実際の業務を出発点に、生成AIの能力、限界、導入方法をつなげます。</p>'),
    ('<strong>玉山金控</strong><span>AI 主管培育、GCP Conversational Agents 與 Agentspace</span>',
     '<strong>玉山金融ホールディングス</strong><span>AI 管理職育成、GCP Conversational Agents と Agentspace</span>'),
    ('<strong>政大 EMBA 華山論劍社</strong><span>2025 年 AI 系列課程，連結管理與工作應用</span>',
     '<strong>国立政治大学 EMBA 華山論剣社</strong><span>2025 年 AI シリーズ講座、経営と実務の活用をつなぐ</span>'),
    ('<strong>遠東集團</strong><span>AIGC 專班與生成式 AI 趨勢分享</span>',
     '<strong>遠東グループ</strong><span>AIGC 特別クラスと生成AIトレンドの講演</span>'),
    ('<span class="case-category">技術與應用實作</span><h3>從認識工具，<br>到親手組合工作流。</h3><p>用課程與練習拆解 LLM、RAG、AI Agent 與自動化，讓不同背景的人能開始動手。</p>',
     '<span class="case-category">技術と実装の実践</span><h3>ツールを知ることから、<br>自分でワークフローを組むことへ。</h3><p>講義と演習で LLM、RAG、AI Agent、自動化を分解し、どんな経歴の人でも手を動かし始められるようにします。</p>'),
    ('<strong>廣達電腦</strong><span>AI Agentic Workflow 與實作課程</span>',
     '<strong>広達電脳（Quanta Computer）</strong><span>AI Agentic Workflow と実践講座</span>'),
    ('<strong>中華電信電信學院</strong><span>LangChain、LLM 微調、生成式 AI 與 RPA 設計實務</span>',
     '<strong>中華電信 電信学院</strong><span>LangChain、LLM ファインチューニング、生成AI と RPA 設計の実務</span>'),
    ('<strong>台灣人工智慧學校</strong><span>大型語言模型初階、中階與 GenAI 素養認證實作班</span>',
     '<strong>台湾人工知能学校</strong><span>大規模言語モデル初級・中級、GenAI リテラシー認定の実践クラス</span>'),
    ('<span class="case-category">跨產業與種子培育</span><h3>從課堂練習，<br>連回自己的專業現場。</h3><p>依部門、職能與產業調整內容，讓學習貼近參與者真正處理的任務。</p>',
     '<span class="case-category">業界横断と講師育成</span><h3>教室での練習を、<br>それぞれの現場へ持ち帰る。</h3><p>部署、職種、業界に合わせて内容を調整し、参加者が実際に扱う仕事に近い学びにします。</p>'),
    ('<strong>統一超商</strong><span>ChatGPT 工作術與部門系列課程</span>',
     '<strong>統一超商（台湾セブン-イレブン）</strong><span>ChatGPT 仕事術と部署別シリーズ講座</span>'),
    ('<strong>國衛院</strong><span>智慧醫療專班，結合醫療應用情境</span>',
     '<strong>国家衛生研究院</strong><span>スマート医療特別クラス、医療の活用シナリオと組み合わせて</span>'),
    ('<strong>Google 數位人才探索計畫 × AIA</strong><span>2024 年 AI 行銷應用：Gemini</span>',
     '<strong>Google デジタル人材探索プログラム × AIA</strong><span>2024 年 AI マーケティング活用：Gemini</span>'),
    ('<strong>跨國種子師資培訓</strong><p>依 LinkedIn 公開分享，所設計的大型語言模型進階課程獲馬來西亞 AI Nusantara 採用，並協助 30 位大學教授來台進行四天種子師資培訓。</p>',
     '<strong>国際的な講師育成研修</strong><p>LinkedIn で公開している内容のとおり、設計した大規模言語モデル上級講座がマレーシアの AI Nusantara に採用され、来台した大学教員 30 名の 4 日間の講師育成研修を支援しました。</p>'),
    ('查看專業介紹', 'LinkedIn プロフィールを見る'),
    ('以上為本人原站與公開專業介紹所列授課經歷，不代表相關機構推薦或背書。',
     '以上は旧サイトと公開プロフィールに記載した研修実績で、各機関による推薦や保証を意味するものではありません。'),
    ('<span class="eyebrow-rule"></span> 授課現場 ', '<span class="eyebrow-rule"></span> 研修の現場 '),
    ('在真實情境裡，<br><span>一起練習新的可能。</span>', '実際の状況の中で、<br><span>新しい可能性を一緒に練習する。</span>'),
    ('企業培訓與公開分享，讓 AI 從概念回到每個人的工作現場。', '企業研修と公開講演で、AI を概念から一人ひとりの仕事の現場へ。'),
    ('alt="蔡政霖於台灣人工智慧學校春季論壇分享開源模型議題"', 'alt="台湾人工知能学校の春季フォーラムでオープンソースモデルについて話す蔡政霖"'),
    ('把 AI 講清楚，<br>讓更多人敢開始。', 'AI をわかりやすく伝え、<br>始める勇気を。'),
    ('從模型趨勢到實際應用，將快速變動的技術轉化為能討論、能嘗試的共同語言。',
     'モデルのトレンドから実際の活用まで、変化の速い技術を、話し合い試せる共通言語に変えます。'),
    ('alt="蔡政霖於工作坊中分享生成式 AI 應用"', 'alt="ワークショップで生成AIの活用を紹介する蔡政霖"'),
    ('帶著真實任務，<br>一起把方法做出來。', '実際のタスクを持ち寄り、<br>一緒に方法をつくる。'),
    ('以具體情境進行演練，讓參與者親手體驗生成式 AI 如何改變工作步驟與成果。',
     '具体的なシナリオで演習し、生成AIが仕事の手順と成果をどう変えるかを参加者が自分の手で体験します。'),
    ('<span class="eyebrow-rule"></span> 產品與專案', '<span class="eyebrow-rule"></span> プロダクトとプロジェクト'),
    ('把想法，<br><span>做成可使用的產品。</span>', 'アイデアを、<br><span>使えるプロダクトに。</span>'),
    ('從互動遊戲、現場問答到 LINE 客服與客戶關係管理，以真實使用情境為起點，設計可以體驗、理解與持續發展的工具。',
     'インタラクティブなゲーム、会場でのQ&amp;Aから、LINE のカスタマーサポートと顧客管理まで。実際の利用シーンを出発点に、体験し、理解し、育て続けられるツールを設計しています。'),
    ('aria-label="開始玩決策之城（另開視窗）"', 'aria-label="ディシジョン・シティをプレイ（新しいウィンドウ）"'),
    ('alt="決策之城遊戲標題畫面：夜晚的台北信義區街道，霓虹直書標題與「開始新的一天」選單"',
     'alt="ディシジョン・シティのタイトル画面：夜の台北・信義区の通り、ネオンの縦書きタイトルと「新しい一日を始める」メニュー"'),
    ('<h3>決策之城 Decision City</h3><p>瀏覽器互動遊戲。選一個代理商職能，騎機車在台北信義區過完一個工作天，一天走過九年。</p>',
     '<h3>ディシジョン・シティ Decision City</h3><p>ブラウザで遊べるゲーム。代理店の職種をひとつ選び、スクーターで台北・信義区の一日を過ごす。一日で、九年を駆け抜ける。</p>'),
    (ZH_PITCH, pitch("ja", "プレイする", "作品プレゼン")),
    ('aria-label="閱讀 EchoWall 圖文介紹（另開視窗）"', 'aria-label="EchoWall の紹介を読む（中国語・新しいウィンドウ）"'),
    ('alt="EchoWall 回聲牆的活動首頁與主持人提問管理後台"', 'alt="EchoWall のイベントトップページと司会者向けの質問管理画面"'),
    ('<h3>EchoWall 回聲牆</h3><p>為演講、教學與工作坊設計的即時問答工具，連結主持人、聽眾與投影畫面。</p>',
     '<h3>EchoWall</h3><p>講演、授業、ワークショップのためのリアルタイム Q&amp;A ツール。司会者、聴衆、投影画面をつなぎます。</p>'),
    ('aria-label="閱讀 LINE AI 助理圖文介紹（另開視窗）"', 'aria-label="LINE AI アシスタントの紹介を読む（中国語・新しいウィンドウ）"'),
    ('alt="LINE AI 助理服務營運總覽，使用測試數據示範互動趨勢與待辦"', 'alt="LINE AI アシスタントの運用概要。テストデータでやり取りの推移とタスクを表示"'),
    ('<h3>LINE AI 助理</h3><p>整合 LINE 對話、知識問答、真人接手與 CRM 看板，協助服務團隊追蹤需求與互動趨勢。</p>',
     '<h3>LINE AI アシスタント</h3><p>LINE のトーク、ナレッジ Q&amp;A、有人対応への引き継ぎ、CRM ボードを統合し、サポートチームが要望とやり取りの推移を追えるようにします。</p>'),
    ('圖文介紹與使用手冊 <i', '紹介と使い方（中国語） <i'),
    ('aria-label="前往授課現場"', 'aria-label="研修の現場へ"'),
    ('alt="蔡政霖於課堂中講解 Multimodal CoT Prompting"', 'alt="授業で Multimodal CoT Prompting を解説する蔡政霖"'),
    ('<h3>課堂裡的 AI 實作</h3><p>從 Multimodal CoT Prompting 到 AI Agent，把快速變動的技術，轉成能練習、能帶回工作的方法。</p>',
     '<h3>教室での AI 実践</h3><p>Multimodal CoT Prompting から AI Agent まで、変化の速い技術を、練習でき仕事に持ち帰れる方法に変えます。</p>'),
    ('授課現場 <i class="fi fi-rr-arrow-down"', '研修の現場 <i class="fi fi-rr-arrow-down"'),
    ('aria-label="前往聯絡區"', 'aria-label="お問い合わせへ"'),
    ('下一部作品，<br>從你的問題開始。', '次の作品は、<br>あなたの課題から。'),
    ('<h3>一起拆解下一個問題</h3><p>從一次對話開始，找出 AI 進入團隊與日常工作的位置。</p>',
     '<h3>次の課題を一緒に分解する</h3><p>一度の対話から、チームと日々の仕事のどこに AI を取り入れるかを見つけます。</p>'),
    ('聯絡我 <i class="fi fi-rr-arrow-down"', 'お問い合わせ <i class="fi fi-rr-arrow-down"'),
    ('<span class="eyebrow-rule"></span> 常見問題', '<span class="eyebrow-rule"></span> よくある質問'),
    ('合作之前，<br><span>先回答幾個問題。</span>', 'ご相談の前に、<br><span>いくつかの質問にお答えします。</span>'),
    ('<span class="eyebrow-rule"></span> 一起聊聊 ', '<span class="eyebrow-rule"></span> ご相談 '),
    ('有個問題，<br><span>值得一起拆解。</span>', 'その課題、<br><span>一緒に分解してみませんか。</span>'),
    ('如果你正在思考 AI 如何進入團隊與日常工作，<br class="desktop-break">歡迎從一次對話開始。',
     'AI をチームと日々の仕事にどう取り入れるか考えているなら、<br class="desktop-break">まずは一度お話ししましょう。'),
    ('aria-label="聯絡與社群連結"', 'aria-label="連絡先とソーシャルリンク"'),
    ('aria-label="開啟蔡政霖的 LinkedIn（另開視窗）"', 'aria-label="蔡政霖の LinkedIn（新しいウィンドウ）"'),
    ('aria-label="開啟 mela0976 的 GitHub（另開視窗）"', 'aria-label="mela0976 の GitHub（新しいウィンドウ）"'),
    ('</i> 複製 Email</button>', '</i> メールをコピー</button>'),
    ('</i> 分享名片</button>', '</i> 名刺を共有</button>'),
    ('aria-label="快速聯絡"', 'aria-label="クイック連絡"'),
]

FAQ = {
    "en": [
        ("Who is Cheng-Lin Tsai?",
         "Cheng-Lin Tsai (蔡政霖) is a Staff AI Engineer at Dentsu and an independent IRB consultant at Chang Gung Memorial Hospital, and was previously Technical Director of the Technology Development Division at the Taiwan AI Academy Foundation. The work centers on designing AI agents that use knowledge and connect tools, and on helping teams bring AI into everyday work."),
        ("What AI adoption work can Cheng-Lin help companies with?",
         "Four areas: AI agent opportunities and governance, workflow co-design, RAG and AI agent prototypes, and team enablement. The scope covers agentic AI, RAG, and enterprise integration with GCP, Okta and Microsoft 365."),
        ("Which organizations has Cheng-Lin taught for?",
         "According to the cumulative record on the original site: 72 events, 606 hours and 7,308 attendances. Organizations include E.SUN Financial Holding, Quanta Computer, Chunghwa Telecom Academy, President Chain Store (7-Eleven Taiwan), Far Eastern Group, National Health Research Institutes, the NCCU EMBA Huashan Lunjian Club and Taiwan AI Academy."),
        ("What products has Cheng-Lin built?",
         "The interactive game Decision City, the live Q&A tool EchoWall, and LINE AI Assistant, which brings together LINE chats, knowledge Q&A and a CRM board."),
        ("How can I get in touch?", None),
    ],
    "ja": [
        ("蔡政霖とは？",
         "蔡政霖（Cheng-Lin Tsai）は Dentsu の Staff AI Engineer で、長庚記念病院の IRB 独立諮問専門家です。以前は台湾人工知能学校基金会の技術発展処で技術ディレクターを務めました。知識を活かしツールとつながる AI Agent の設計と、チームが日々の仕事に AI を取り入れる支援を中心に活動しています。"),
        ("企業の AI 導入でどんな支援ができますか？",
         "4つの領域です：AI Agent の機会とガバナンスの棚卸し、ワークフローの共創、RAG と AI Agent のプロトタイプ、チームの育成。Agentic AI、RAG、そして GCP・Okta・Microsoft 365 との企業統合までを扱います。"),
        ("どんな機関で研修を行ってきましたか？",
         "旧サイトの累計記録では、72 イベント、606 時間、延べ 7,308 人。玉山金融ホールディングス、広達電脳（Quanta Computer）、中華電信 電信学院、統一超商（台湾セブン-イレブン）、遠東グループ、国家衛生研究院、国立政治大学 EMBA 華山論剣社、台湾人工知能学校などです。"),
        ("どんなプロダクトを作ってきましたか？",
         "インタラクティブゲーム「ディシジョン・シティ Decision City」、会場向けリアルタイム Q&A ツール EchoWall、そして LINE のトーク、ナレッジ Q&A、CRM ボードを統合した LINE AI アシスタントなどです。"),
        ("連絡方法は？", None),
    ],
}
CONTACT = {
    "en": (f'Email <a href="mailto:{EMAIL}">{EMAIL}</a> or reach out on <a href="{LINKEDIN}" target="_blank" rel="noopener noreferrer">LinkedIn</a>.',
           f"Email {EMAIL} or reach out on LinkedIn ({LINKEDIN})."),
    "ja": (f'<a href="mailto:{EMAIL}">{EMAIL}</a> へメールいただくか、<a href="{LINKEDIN}" target="_blank" rel="noopener noreferrer">LinkedIn</a> からご連絡ください。',
           f"{EMAIL} へメールいただくか、LinkedIn（{LINKEDIN}）からご連絡ください。"),
}

META = {
    "en": {
        "name": "Cheng-Lin Tsai", "alt": ["蔡政霖", "Tsai Cheng-Lin"],
        "title": "Cheng-Lin Tsai | AI Agents, Enterprise Applications and Team Enablement",
        "person": "Staff AI Engineer at Dentsu, independent IRB consultant at Chang Gung Memorial Hospital, and former Technical Director of the Technology Development Division at the Taiwan AI Academy Foundation. Designs AI agents, RAG and agentic workflows, and helps teams adopt generative AI through corporate training.",
        "knows": ["AI Agent", "Agentic Workflow", "Retrieval-Augmented Generation (RAG)", "Large language models", "Enterprise generative AI adoption", "AI governance", "AI training", "Google Cloud Platform", "Microsoft 365", "Okta"],
        "projects": "Products and projects",
        "game": ("Decision City", "Pick an agency role, ride a scooter through one workday in Taipei's Xinyi District, and live nine years in a single day."),
        "echo": ("EchoWall", "A live Q&A tool for talks, classes and workshops that connects the host, the audience and the projected screen."),
        "line": ("LINE AI Assistant", "An AI customer service and CRM tool that brings together LINE chats, knowledge Q&A, human handoff and a CRM board."),
        "locale": "en_US", "ogimg": "assets/og-image-en.jpg", "font": "Google+Sans+Flex:wght@400;500;600;700&family=Noto+Sans+TC:wght@400;500;600;700",
    },
    "ja": {
        "name": "蔡政霖", "alt": ["Cheng-Lin Tsai", "Tsai Cheng-Lin", "ツァイ・チェンリン"],
        "title": "蔡政霖 Cheng-Lin Tsai｜AI Agent・企業活用・人材育成",
        "person": "Dentsu の Staff AI Engineer、長庚記念病院 IRB 独立諮問専門家。前職は台湾人工知能学校基金会 技術発展処 技術ディレクター。AI Agent、RAG、Agentic Workflow を設計し、企業研修でチームの生成AI導入を支援。",
        "knows": ["AI Agent", "Agentic Workflow", "Retrieval-Augmented Generation (RAG)", "大規模言語モデル", "生成AIの企業導入", "AI ガバナンス", "AI 研修", "Google Cloud Platform", "Microsoft 365", "Okta"],
        "projects": "プロダクトとプロジェクト",
        "game": ("ディシジョン・シティ Decision City", "代理店の職種をひとつ選び、スクーターで台北・信義区の一日を過ごす。一日で、九年を駆け抜ける。"),
        "echo": ("EchoWall", "講演、授業、ワークショップのためのリアルタイム Q&A ツール。司会者、聴衆、投影画面をつなぎます。"),
        "line": ("LINE AI アシスタント", "LINE のトーク、ナレッジ Q&A、有人対応への引き継ぎ、CRM ボードを統合した AI カスタマーサポート・顧客管理ツール。"),
        "locale": "ja_JP", "ogimg": "assets/og-image-ja.jpg", "font": "Google+Sans+Flex:wght@400;500;600;700&family=Noto+Sans+JP:wght@400;500;600;700",
    },
}


def jsonld(lang):
    tag, url = LANGS[lang]
    m = META[lang]
    person = BASE + "#person"
    slides = [("slides.html", "zh-Hant"), ("slides-en.html", "en"), ("slides-ja.html", "ja")]
    faq = []
    for q, a in FAQ[lang]:
        faq.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a or CONTACT[lang][1]}})
    graph = [
        {"@type": "ProfilePage", "@id": url + "#profile", "url": url, "name": m["title"], "inLanguage": tag,
         "isPartOf": {"@id": BASE + "#website"}, "mainEntity": {"@id": person}, "dateModified": "2026-12-05T09:00:00+08:00"},
        {"@type": "Person", "@id": person, "name": m["name"], "alternateName": m["alt"], "url": BASE,
         "image": BASE + "assets/portrait.jpg", "email": "mailto:" + EMAIL, "jobTitle": "Staff AI Engineer",
         "worksFor": {"@type": "Organization", "name": "Dentsu"}, "description": m["person"],
         "address": {"@type": "PostalAddress", "addressLocality": "Taipei", "addressCountry": "TW"},
         "knowsAbout": m["knows"], "knowsLanguage": ["zh-Hant", "en"], "sameAs": [LINKEDIN, GITHUB]},
        {"@type": "ItemList", "@id": url + "#projects", "name": m["projects"], "itemListElement": [
            {"@type": "ListItem", "position": 1, "item": {
                "@type": "VideoGame", "@id": GAME + "#game", "name": m["game"][0], "url": f"{GAME}?lang={lang}",
                "image": GAME + "assets/img/og.jpg", "description": m["game"][1], "gamePlatform": "Web browser",
                "playMode": "SinglePlayer", "inLanguage": ["zh-Hant", "en", "ja"], "author": {"@id": person},
                "subjectOf": [{"@type": "PresentationDigitalDocument", "@id": f"{GAME}{f}#presentation", "url": GAME + f, "inLanguage": h} for f, h in slides]}},
            {"@type": "ListItem", "position": 2, "item": {
                "@type": "SoftwareApplication", "name": m["echo"][0], "applicationCategory": "BusinessApplication", "operatingSystem": "Web",
                "url": REPO + "echowall", "image": BASE + "projects/echowall/images/scene.jpg", "description": m["echo"][1], "author": {"@id": person}}},
            {"@type": "ListItem", "position": 3, "item": {
                "@type": "SoftwareApplication", "name": m["line"][0], "applicationCategory": "BusinessApplication", "operatingSystem": "Web",
                "url": REPO + "line-crm", "image": BASE + "projects/line-crm/images/scene.jpg", "description": m["line"][1], "author": {"@id": person}}},
        ]},
        {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": tag, "mainEntity": faq},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)


def faq_html(lang):
    rows = []
    for i, (q, a) in enumerate(FAQ[lang]):
        body = a if a else CONTACT[lang][0]
        rows.append(f'          <details class="faq-item"{" open" if i == 0 else ""}><summary><h3>{q}</h3><i class="fi fi-rr-plus" aria-hidden="true"></i></summary><p>{body}</p></details>')
    return "\n".join(rows)


def hreflang_block():
    return "\n".join(
        [f'    <link rel="alternate" hreflang="{tag}" href="{url}">' for tag, url in LANGS.values()]
        + [f'    <link rel="alternate" hreflang="x-default" href="{BASE}">']
    )


def lang_nav(lang):
    items = [("zh", "中", "繁體中文"), ("en", "EN", "English"), ("ja", "日", "日本語")]
    links = []
    for code, text, label in items:
        tag, url = LANGS[code]
        href = {"zh": "../", "en": "../en/", "ja": "../ja/"}[code] if lang != "zh" else {"zh": "./", "en": "en/", "ja": "ja/"}[code]
        cur = ' aria-current="page"' if code == lang else ""
        links.append(f'<a href="{href}" hreflang="{tag}" lang="{tag}" aria-label="{label}"{cur}>{text}</a>')
    return '<span class="nav-lang">' + "".join(links) + "</span>"


ZH_FAQ = re.compile(r'(        <div class="faq-list">\n)(.*?)(\n        </div>)', re.S)
LD = re.compile(r'(<script type="application/ld\+json">\n)(.*?)(\n    </script>)', re.S)
HREFLANG = re.compile(r'(    <link rel="alternate" hreflang="[^"]+" href="[^"]+">\n)+')
NAV_END = '<a href="#contact">'
LOCAL = re.compile(r'((?:href|src)=")(?!https?:|#|mailto:|/|\.\./|data:)([^"]+")')


def sync_zh(src):
    """繁中頁：補齊 hreflang 與語言切換（可重複執行）。"""
    out = HREFLANG.sub(hreflang_block() + "\n", src, count=1)
    out = re.sub(r'\n[ \t]*<span class="nav-lang">.*?</span>', "", out)
    out = out.replace('<a href="#contact">聯絡</a>\n', '<a href="#contact">聯絡</a>\n          ' + lang_nav("zh") + "\n", 1)
    if '<meta property="og:locale:alternate"' not in out:
        out = out.replace('<meta property="og:locale" content="zh_TW">', '<meta property="og:locale" content="zh_TW">\n    <meta property="og:locale:alternate" content="en_US">\n    <meta property="og:locale:alternate" content="ja_JP">', 1)
    return out


def build(lang, src):
    tag, url = LANGS[lang]
    m = META[lang]
    missing = []
    out = src
    for zh, tr in (EN if lang == "en" else JA):
        if zh not in out:
            missing.append(zh)
            continue
        out = out.replace(zh, tr)
    if missing:
        sys.exit(f"[{lang}] 繁中原稿找不到以下字串，請更新 tools/build_i18n.py：\n- " + "\n- ".join(s[:80] for s in missing))
    out = out.replace('<html lang="zh-Hant">', f'<html lang="{tag}">', 1)
    out = out.replace(f'<link rel="canonical" href="{BASE}">', f'<link rel="canonical" href="{url}">', 1)
    out = out.replace(f'<meta property="og:url" content="{BASE}">', f'<meta property="og:url" content="{url}">', 1)
    out = out.replace('<meta property="og:locale" content="zh_TW">', f'<meta property="og:locale" content="{m["locale"]}">', 1)
    alts = [l for l in ("zh_TW", "en_US", "ja_JP") if l != m["locale"]]
    out = re.sub(r'(    <meta property="og:locale:alternate" content="[^"]+">\n)+',
                 "".join(f'    <meta property="og:locale:alternate" content="{a}">\n' for a in alts), out, count=1)
    out = out.replace(f"{BASE}assets/og-image.jpg", BASE + m["ogimg"])
    out = out.replace("Google+Sans+Flex:wght@400;500;600;700&family=Noto+Sans+TC:wght@400;500;600;700", m["font"], 1)
    out = LD.sub(lambda mt: mt[1] + jsonld(lang) + mt[3], out, count=1)
    out = ZH_FAQ.sub(lambda mt: mt[1] + faq_html(lang) + mt[3], out, count=1)
    out = re.sub(r'<span class="nav-lang">.*?</span>', lang_nav(lang), out, count=1)
    out = LOCAL.sub(lambda mt: mt[1] + "../" + mt[2], out)
    out = out.replace("<!doctype html>", f"<!doctype html>\n<!-- 由 tools/build_i18n.py 從 ../index.html 產生，請勿直接修改 -->", 1)
    return out


def main():
    index = ROOT / "index.html"
    src = sync_zh(index.read_text(encoding="utf-8"))
    index.write_text(src, encoding="utf-8")
    for lang in ("en", "ja"):
        page = build(lang, src)
        han = sorted(set(re.findall(r"[一-鿿]+", re.sub(r"<script.*?</script>", "", page, flags=re.S))))
        (ROOT / lang).mkdir(exist_ok=True)
        (ROOT / lang / "index.html").write_text(page, encoding="utf-8")
        print(f"{lang}/index.html 完成；頁面中的漢字詞：{'、'.join(han)}")


if __name__ == "__main__":
    main()
