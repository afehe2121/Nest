/* Nest — private archive of conversations with Instinct.
   No third-party scripts, no analytics, no external requests except your own Supabase project. */

(function () {
  "use strict";

  var CFG = window.NEST_CONFIG || {};
  var SB = (CFG.supabaseUrl || "").replace(/\/$/, "");
  var KEY = CFG.supabaseAnonKey || "";
  var SCHEMA = (window.NEST_CONFIG && window.NEST_CONFIG.dataSchema) || "";
  var SESSION_KEY = "nest.session.v1";
  var LANG_KEY = "nest.lang.v1";
  var THEME_KEY = "nest.theme.v1";
  var PROFILE_KEY = "nest.profile.v1";
  var TZ = "Asia/Riyadh";

  /* ---------------- i18n ---------------- */
  var STR = {
    ar: {
      brand: "Nest", brandSub: "أرشيف محادثاتي",
      loginHeadline: "كل محادثة بيني وبين إنستنكت، محفوظة ومرتّبة.",
      loginLead: "محادثاتنا من أول يوم، مقسّمة على المشاريع والمواضيع، قابلة للبحث والتصدير. الموقع ده خاص بيك وبيفتح بكلمة سر.",
      credit: "قالب الأرشيف الأصلي: Aly EL Hawary",
      loginFoot: "مفيش تحليلات ولا تتبّع، ومفيش أي حد بيشوف المحتوى غيرك.",
      signIn: "تسجيل الدخول", signInSub: "بالإيميل وكلمة السر اللي في حسابك.",
      email: "الإيميل", password: "كلمة السر", enter: "دخول",
      theme: "الوضع الفاتح", themeDark: "الوضع الغامق",
      searchPh: "ابحث في كل المحادثات…",
      home: "الرئيسية", allConvs: "كل المحادثات", topics: "المواضيع", about: "حول",
      logout: "خروج",
      archive: "أرشيف", archiveTitle: "محادثاتي مع إنستنكت",
      statConvs: "محادثة", statMsgs: "رسالة", statTopics: "موضوع",
      lastRefresh: "آخر تحديث للبيانات", recent: "آخر المحادثات",
      topicsTitle: "المواضيع والمشاريع",
      convCount: function (n) { return n + " محادثة"; },
      msgCount: function (n) { return n + " رسالة"; },
      noResults: "مفيش نتائج", noResultsP: "جرّب كلمة تانية أو جزء منها.",
      resultsFor: "نتائج البحث عن",
      resultCount: function (n) { return n + " نتيجة"; },
      exportConv: "تصدير المحادثة", exportAll: "تصدير كل المحادثات", exportJson: "نسخة JSON كاملة",
      exportMd: "ماركداون", exportTxt: "نص عادي", copyLink: "نسخ لينك المحادثة",
      copied: "اتنسخ", conversation: "محادثة", messages: "رسائل",
      you: "فوزي", assistant: "Instinct",
      all: "كل المحادثات",
      emptyTopic: "مفيش محادثات في الموضوع ده",
      loading: "بجيب المحادثات…", loginError: "الإيميل أو كلمة السر غلط.",
      netError: "مش قادر أوصل للسيرفر. جرّب تاني.",
      sessionExpired: "الجلسة خلصت، سجّل دخول تاني.",
      aboutTitle: "عن Nest",
      aboutLead: "أرشيف خاص بكل اللي اتكلمناه أنا وإنستنكت، من أول يوم.",
      aWhat: "إيه ده", aWhatP: "كل محادثة بيني وبين إنستنكت على واتساب وتطبيق إنستنكت، متجمّعة في مكان واحد، مقسّمة على المشاريع والمواضيع، وبتبحث فيها وتصدّرها في أي وقت.",
      aWhere: "البيانات فين", aWhereP: "المحادثات متخزنة في قاعدة بيانات Supabase على حسابك انت، والموقع نفسه على GitHub Pages بتاعك. مفيش سيرفر تاني ولا شركة تالتة بتشوف حاجة.",
      aPrivacy: "الخصوصية", aPrivacyP: "مفيش تحليلات ولا تتبّع ولا أي سكربت من برّه. الموقع مش ظاهر لمحركات البحث، ومحتاجه تسجيل دخول قبل ما يفتح أي حاجة.",
      aRefresh: "التحديث", aRefreshP: "المحادثات بتتحدّث تلقائيًا كل يوم 5 الصبح.",
      aCredit: "القالب", aCreditP: "فكرة وبنية قالب الأرشيف الأصلي من Aly EL Hawary.",
      aAccount: "الحساب", aAccountP: "لو عايز تغيّر كلمة السر أو تضيف حد تاني، قولي وأنا أعملهالك.",
      back: "رجوع", jumpTo: "افتح المحادثة",
      msgsIn: "في", on: "في",
      notFound: "الصفحة مش موجودة", notFoundP: "اللينك غلط أو المحادثة اتشالت.",
      goHome: "الرئيسية",
      mediaImage: "صورة", mediaVideo: "فيديو", mediaFile: "ملف", mediaVoice: "رسالة صوتية",
      mediaAttachment: "مرفق", showMore: "عرض المزيد", showLess: "عرض أقل",
      files: "الملفات", filesTitle: "الملفات اللي ظهرت في كلامنا",
      fileCount: function (n) { return n + " ملف"; },
      chatFiles: function (n) { return n + " من المحادثات"; },
      mailFiles: function (n) { return n + " من الإيميل"; },
      filterAll: "الكل", sourceChat: "من المحادثات", sourceEmail: "من الإيميل",
      typeAll: "كل الأنواع", typeDoc: "مستندات", typeImage: "صور", typeVideo: "فيديو",
      typeVoice: "صوت", typeOther: "تانية",
      filesSearchPh: "ابحث باسم الملف أو موضوع الإيميل…",
      noFiles: "مفيش ملفات هنا", noFilesP: "جرّب فلتر تاني أو كلمة تانية.",
      filesNote: "ده فهرس: الاسم والنوع والتاريخ والمكان اللي الملف ظهر فيه. الملفات نفسها مش متخزنة هنا.",
      signatureNote: "صور التوقيع الصغيرة اللي بتيجي جوه الإيميلات مش محسوبة.",
      jumpToMsg: "افتح مكان الملف في المحادثة",
      tgOneSided: "ردود إنستنكت على تليجرام مش متسجلة هنا، فاللي موجود رسايلك انت بس.",
      profileLabel: "البروفايل", profileSwitch: "غيّر البروفايل",
      profileEmptyTitle: "البروفايل ده لسه فاضي",
      profileEmptyP: "محادثات الحساب التاني مش متخزنة هنا. البروفايل بيتملّى لما الحساب ده يبعت تصديره بنفسه.",
      aProfiles: "البروفايلات", aFiles: "الملفات",
      aFilesP: "صفحة الملفات فهرس لكل ملف ظهر في محادثة أو جالك على الإيميل: اسمه ونوعه وحجمه وتاريخه والمكان اللي ظهر فيه. الملفات نفسها مش متخزنة في الموقع، فمفيش زرار تنزيل وهمي.",
      telegramGap: "الأرشيف بيتبني من محادثات الواتساب وتطبيق إنستنكت. رسايل تليجرام لسه مش داخلة فيه.",
      gapEgypt: "الأرشيف ده بيتبني من محادثات واتساب وتليجرام بتاعة الحساب التاني. مفيش رسايل من الحساب ده هنا."
    },
    en: {
      brand: "Nest", brandSub: "Conversation archive",
      loginHeadline: "Every conversation between me and Instinct, kept and organised.",
      loginLead: "Our chats from day one, grouped by project and topic, searchable and exportable. This site is yours, and it opens with a password.",
      credit: "Original archive template: Aly EL Hawary",
      loginFoot: "No analytics, no tracking, and nobody else sees the content.",
      signIn: "Sign in", signInSub: "With the email and password on your account.",
      email: "Email", password: "Password", enter: "Sign in",
      theme: "Light mode", themeDark: "Dark mode",
      searchPh: "Search every conversation…",
      home: "Home", allConvs: "All conversations", topics: "Topics", about: "About",
      logout: "Sign out",
      archive: "Archive", archiveTitle: "My conversations with Instinct",
      statConvs: "conversations", statMsgs: "messages", statTopics: "topics",
      lastRefresh: "Last data refresh", recent: "Latest conversations",
      topicsTitle: "Topics and projects",
      convCount: function (n) { return n + " conversations"; },
      msgCount: function (n) { return n + " messages"; },
      noResults: "No results", noResultsP: "Try another word or part of one.",
      resultsFor: "Results for",
      resultCount: function (n) { return n + " results"; },
      exportConv: "Export conversation", exportAll: "Export all conversations", exportJson: "Full JSON copy",
      exportMd: "Markdown", exportTxt: "Plain text", copyLink: "Copy conversation link",
      copied: "Copied", conversation: "Conversation", messages: "messages",
      you: "Fawzy", assistant: "Instinct",
      all: "All conversations",
      emptyTopic: "No conversations in this topic",
      loading: "Loading conversations…", loginError: "Wrong email or password.",
      netError: "Cannot reach the server. Try again.",
      sessionExpired: "Session expired, sign in again.",
      aboutTitle: "About Nest",
      aboutLead: "A private archive of everything Instinct and I have talked about, from day one.",
      aWhat: "What this is", aWhatP: "Every conversation between me and Instinct on WhatsApp and in the Instinct app, gathered in one place, grouped by project and topic, searchable and exportable at any time.",
      aWhere: "Where the data lives", aWhereP: "Conversations are stored in a Supabase database on your own account, and the site itself on your own GitHub Pages. No other server and no third company sees anything.",
      aPrivacy: "Privacy", aPrivacyP: "No analytics, no trackers, no outside scripts. The site is hidden from search engines and asks for a sign-in before anything opens.",
      aRefresh: "Refresh", aRefreshP: "Conversations are refreshed automatically every day at 5 AM.",
      aCredit: "Template", aCreditP: "The original archive template's idea and structure is by Aly EL Hawary.",
      aAccount: "Account", aAccountP: "Want a different password, or another person added? Ask me and I'll set it up.",
      back: "Back", jumpTo: "Open conversation",
      msgsIn: "in", on: "on",
      notFound: "Page not found", notFoundP: "The link is wrong or the conversation is gone.",
      goHome: "Home",
      mediaImage: "Image", mediaVideo: "Video", mediaFile: "File", mediaVoice: "Voice note",
      mediaAttachment: "Attachment", showMore: "Show more", showLess: "Show less",
      files: "Files", filesTitle: "Files that came up along the way",
      fileCount: function (n) { return n + (n === 1 ? " file" : " files"); },
      chatFiles: function (n) { return n + " from conversations"; },
      mailFiles: function (n) { return n + " from email"; },
      filterAll: "All", sourceChat: "From conversations", sourceEmail: "From email",
      typeAll: "Every type", typeDoc: "Documents", typeImage: "Images", typeVideo: "Video",
      typeVoice: "Audio", typeOther: "Other",
      filesSearchPh: "Search a file name or an email subject…",
      noFiles: "No files here", noFilesP: "Try another filter or another word.",
      filesNote: "This is an index: name, type, date and where the file appeared. The files themselves are not stored here.",
      signatureNote: "Small signature images that come inside emails are left out.",
      jumpToMsg: "Open where it appeared",
      tgOneSided: "Instinct's replies on Telegram are not recorded here yet, so these are your messages only.",
      profileLabel: "Profile", profileSwitch: "Switch profile",
      profileEmptyTitle: "This profile is still empty",
      profileEmptyP: "The other account's conversations are not stored here. It fills when that account pushes its own export.",
      aProfiles: "Profiles", aFiles: "Files",
      aFilesP: "The Files page indexes every file that appeared in a conversation or arrived by email: name, type, size, date and where it showed up. The files themselves are not stored on the site, so there is no download button that would not work.",
      telegramGap: "The archive is built from WhatsApp and the Instinct app chat. Telegram messages are not included yet.",
      gapEgypt: "This archive is built from the other account's WhatsApp and Telegram conversations. None of this account's messages are here."
    }
  };

  var state = {
    lang: localStorage.getItem(LANG_KEY) === "en" ? "en" : "ar",
    theme: localStorage.getItem(THEME_KEY) || "dark",
    session: null,
    topics: [],
    convs: [],
    msgsByConv: {},
    loaded: false,
    query: "",
    meta: null,
    profile: localStorage.getItem(PROFILE_KEY) || "main",
    profiles: [],
    files: [],
    filesFilter: { source: "all", type: "all", q: "" }
  };

  function t(k) { return STR[state.lang][k]; }
  function isRTL() { return state.lang === "ar"; }
  function title(c) { return isRTL() ? c.title_ar : (c.title_en || c.title_ar); }
  function topicName(tp) { return isRTL() ? tp.name_ar : (tp.name_en || tp.name_ar); }
  function topicDesc(tp) { return isRTL() ? tp.description_ar : (tp.description_en || tp.description_ar); }

  /* ---------------- DOM helpers ---------------- */
  function h(tag, props) {
    var node = document.createElement(tag);
    if (props) {
      Object.keys(props).forEach(function (k) {
        var v = props[k];
        if (v === null || v === undefined) return;
        if (k === "class") node.className = v;
        else if (k === "text") node.textContent = v;
        else if (k === "html") node.innerHTML = v;
        else if (k.slice(0, 2) === "on") node.addEventListener(k.slice(2), v);
        else if (k === "dataset") Object.keys(v).forEach(function (d) { node.dataset[d] = v[d]; });
        else node.setAttribute(k, v);
      });
    }
    for (var i = 2; i < arguments.length; i++) add(node, arguments[i]);
    return node;
  }
  function add(node, kid) {
    if (kid === null || kid === undefined || kid === false) return;
    if (Array.isArray(kid)) { kid.forEach(function (k) { add(node, k); }); return; }
    node.appendChild(typeof kid === "string" ? document.createTextNode(kid) : kid);
  }
  function $(sel) { return document.querySelector(sel); }
  function clear(node) { while (node.firstChild) node.removeChild(node.firstChild); }

  /* ---------------- formatting ---------------- */
  var locale = function () { return isRTL() ? "ar-u-nu-latn" : "en-GB"; };
  function fmtDate(iso) {
    var d = new Date(iso);
    return new Intl.DateTimeFormat(locale(), { timeZone: TZ, day: "numeric", month: "long", year: "numeric" }).format(d);
  }
  function fmtShort(iso) {
    var d = new Date(iso);
    return new Intl.DateTimeFormat(locale(), { timeZone: TZ, day: "numeric", month: "short" }).format(d);
  }
  function fmtTime(iso) {
    var d = new Date(iso);
    return new Intl.DateTimeFormat(locale(), { timeZone: TZ, hour: "2-digit", minute: "2-digit", hour12: true }).format(d);
  }
  function fmtDateTime(iso) {
    var d = new Date(iso);
    return new Intl.DateTimeFormat(locale(), { timeZone: TZ, year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hour12: false }).format(d);
  }
  function dayKey(iso) {
    return new Intl.DateTimeFormat("en-CA", { timeZone: TZ, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date(iso));
  }
  function channelLabel(ch) {
    var map = { WhatsApp: "WhatsApp", agent_chat: isRTL() ? "تطبيق إنستنكت" : "Instinct app", mobile_chat: isRTL() ? "تطبيق إنستنكت" : "Instinct app", iMessage: "iMessage", SMS: "SMS", RCS: "RCS" };
    return map[ch] || ch;
  }
  function speaker(role) { return role === "user" ? t("you") : t("assistant"); }

  /* ---------------- Supabase ---------------- */
  function sbFetch(path, opts) {
    opts = opts || {};
    var headers = Object.assign({ apikey: KEY, "Content-Type": "application/json" }, opts.headers || {});
    if (SCHEMA) headers["Accept-Profile"] = SCHEMA;
    if (opts.token) headers.Authorization = "Bearer " + opts.token;
    return fetch(SB + path, {
      method: opts.method || "GET",
      headers: headers,
      body: opts.body ? JSON.stringify(opts.body) : undefined
    });
  }

  function saveSession(s) {
    state.session = s;
    if (s) localStorage.setItem(SESSION_KEY, JSON.stringify(s));
    else localStorage.removeItem(SESSION_KEY);
  }

  function loadSession() {
    try {
      var raw = localStorage.getItem(SESSION_KEY);
      if (!raw) return null;
      var s = JSON.parse(raw);
      if (!s || !s.access_token) return null;
      return s;
    } catch (e) { return null; }
  }

  async function signIn(email, password) {
    var res = await sbFetch("/auth/v1/token?grant_type=password", {
      method: "POST",
      body: { email: email, password: password }
    });
    if (!res.ok) throw new Error("auth");
    var data = await res.json();
    saveSession({
      access_token: data.access_token,
      refresh_token: data.refresh_token,
      expires_at: Date.now() + (data.expires_in || 3600) * 1000,
      email: (data.user && data.user.email) || email
    });
    return state.session;
  }

  async function refreshSession() {
    var s = state.session;
    if (!s || !s.refresh_token) return null;
    try {
      var res = await sbFetch("/auth/v1/token?grant_type=refresh_token", {
        method: "POST",
        body: { refresh_token: s.refresh_token }
      });
      if (!res.ok) return null;
      var data = await res.json();
      saveSession({
        access_token: data.access_token,
        refresh_token: data.refresh_token,
        expires_at: Date.now() + (data.expires_in || 3600) * 1000,
        email: s.email
      });
      return state.session;
    } catch (e) { return null; }
  }

  async function api(path, opts) {
    opts = opts || {};
    if (state.session && state.session.expires_at && Date.now() > state.session.expires_at - 60000) {
      await refreshSession();
    }
    var res = await sbFetch(path, Object.assign({}, opts, { token: state.session && state.session.access_token }));
    if (res.status === 401) {
      var refreshed = await refreshSession();
      if (refreshed) {
        res = await sbFetch(path, Object.assign({}, opts, { token: state.session.access_token }));
      }
      if (res.status === 401) { saveSession(null); showLogin(t("sessionExpired")); throw new Error("expired"); }
    }
    if (!res.ok) throw new Error("api " + res.status);
    return res;
  }

  async function getJSON(path) {
    var res = await api(path);
    return res.json();
  }

  /* ---------------- data ---------------- */
  async function pageAll(path, pageSize) {
    var out = [], offset = 0;
    pageSize = pageSize || 1000;
    for (;;) {
      var res = await api(path, {
        headers: { Range: offset + "-" + (offset + pageSize - 1), "Range-Unit": "items" }
      });
      var chunk = await res.json();
      out = out.concat(chunk);
      if (chunk.length < pageSize) break;
      offset += pageSize;
      if (offset > 60000) break;
    }
    return out;
  }

  /* Everything below is read for one profile at a time: the two archives never
     mix, and a profile with nothing pushed yet simply comes back empty. */
  async function loadAll() {
    var pf = encodeURIComponent(state.profile);
    state.profiles = await getJSON("/rest/v1/nest_profiles?select=profile,name_ar,name_en,note_ar,note_en,source_ar,source_en,last_refresh,sort&order=sort.asc");
    state.topics = await getJSON("/rest/v1/nest_topics?select=slug,name_ar,name_en,description_ar,description_en,sort&profile=eq." + pf + "&order=sort.asc");
    state.convs = await getJSON("/rest/v1/nest_conversations?select=id,topic_slug,title_ar,title_en,channel,started_at,ended_at,message_count,preview&profile=eq." + pf + "&order=started_at.asc");

    var msgs = await pageAll("/rest/v1/nest_messages?select=conversation_id,seq,role,body,ts,has_media&profile=eq." + pf + "&order=conversation_id.asc,seq.asc");
    state.msgsByConv = {};
    msgs.forEach(function (m) {
      (state.msgsByConv[m.conversation_id] = state.msgsByConv[m.conversation_id] || []).push(m);
    });

    try {
      state.files = await pageAll("/rest/v1/nest_files?select=name,kind,ext,mime,size_bytes,ts,source,conversation_id,message_seq,subject,sender&profile=eq." + pf + "&order=ts.desc");
    } catch (e) {
      state.files = [];
    }
    try {
      var meta = await getJSON("/rest/v1/nest_meta?select=key,value");
      state.meta = {};
      (meta || []).forEach(function (r) { state.meta[r.key] = r.value; });
    } catch (e) { state.meta = null; }
    state.loaded = true;
  }

  function profileInfo(slug) {
    var found = state.profiles.filter(function (p) { return p.profile === slug; })[0];
    return found || { profile: slug, name_ar: slug, name_en: slug };
  }
  function profileName(p) { return isRTL() ? p.name_ar : (p.name_en || p.name_ar); }
  function profileNote(p) { return isRTL() ? p.note_ar : (p.note_en || p.note_ar); }
  function profileSource(p) { return isRTL() ? p.source_ar : (p.source_en || p.source_ar); }
  function currentProfile() { return profileInfo(state.profile); }

  function convById(id) { return state.convs.filter(function (c) { return c.id === id; })[0] || null; }
  function topicBySlug(slug) { return state.topics.filter(function (x) { return x.slug === slug; })[0] || null; }
  function convsOfTopic(slug) { return state.convs.filter(function (c) { return c.topic_slug === slug; }); }
  function msgsOf(id) { return state.msgsByConv[id] || []; }
  function totalMessages() { return state.convs.reduce(function (a, c) { return a + (c.message_count || 0); }, 0); }

  /* ---------------- views ---------------- */
  function setDir() {
    var html = document.documentElement;
    html.lang = state.lang;
    html.dir = isRTL() ? "rtl" : "ltr";
    html.setAttribute("data-theme", state.theme);
    document.title = "Nest · " + (isRTL() ? "أرشيف المحادثات" : "Conversation archive");
    var tt = $("#themeToggle"); if (tt) tt.title = state.theme === "dark" ? t("theme") : t("themeDark");
    var tl = $("#themeToggleLogin"); if (tl) tl.textContent = state.theme === "dark" ? t("theme") : t("themeDark");
    var ll = $("#langToggleLogin"); if (ll) ll.textContent = isRTL() ? "English" : "العربية";
    var si = $("#searchInput"); if (si) si.placeholder = t("searchPh");
    document.querySelectorAll("[data-i18n]").forEach(function (n) {
      var k = n.getAttribute("data-i18n");
      if (STR[state.lang][k] && typeof STR[state.lang][k] === "string") n.textContent = STR[state.lang][k];
    });
    document.querySelectorAll("[data-i18n-ph]").forEach(function (n) {
      var k = n.getAttribute("data-i18n-ph");
      if (STR[state.lang][k]) n.placeholder = STR[state.lang][k];
    });
  }

  function showLogin(errorMsg) {
    $("#app").classList.add("hidden");
    $("#login").classList.remove("hidden");
    var err = $("#loginError");
    if (errorMsg) { err.textContent = errorMsg; err.classList.add("show"); }
    else { err.classList.remove("show"); }
    var e = $("#email");
    if (e && state.session && state.session.email) e.value = state.session.email;
  }

  function showApp() {
    $("#login").classList.add("hidden");
    $("#app").classList.remove("hidden");
    var u = $("#sideUser");
    u.textContent = (state.session && state.session.email) || "";
    renderProfileStrip();
  }

  /* Which archive is on screen, stated on every page rather than implied. */
  function renderProfileStrip() {
    var box = $("#profileStrip");
    if (!box) return;
    if (!state.profiles.length) { box.classList.add("hidden"); return; }
    box.classList.remove("hidden");
    clear(box);
    var cur = currentProfile();
    var many = state.profiles.length > 1;
    var btn = h("button", {
      class: "profile-chip" + (many ? " switchable" : ""),
      id: "profileChip",
      title: many ? t("profileSwitch") : "",
      onclick: function (e) { if (many) openProfileMenu(e); }
    },
      h("span", { class: "p-dot" }),
      h("span", { class: "p-label", text: t("profileLabel") }),
      h("span", { class: "p-name", text: profileName(cur) }),
      many ? h("span", { class: "p-chev", html: '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M6 9l6 6 6-6"/></svg>' }) : null
    );
    box.appendChild(btn);
    if (!state.convs.length && state.profiles.length) {
      box.appendChild(h("span", { class: "p-hint", text: t("profileEmptyTitle") }));
    }
  }

  function openProfileMenu(ev) {
    ev.stopPropagation();
    closeMenu();
    var menu = h("div", { class: "menu", id: "menu" });
    state.profiles.forEach(function (p) {
      var on = p.profile === state.profile;
      menu.appendChild(h("button", {
        class: on ? "on" : "",
        onclick: function () { closeMenu(); switchProfile(p.profile); }
      },
        h("span", { class: "mi-name", text: profileName(p) }),
        h("span", { class: "mi-note", text: profileNote(p) || "" })
      ));
    });
    document.body.appendChild(menu);
    var r = ev.currentTarget.getBoundingClientRect();
    menu.style.top = (r.bottom + 6) + "px";
    menu.style.left = Math.min(window.innerWidth - 300, Math.max(8, isRTL() ? r.left : r.right - 280)) + "px";
  }

  async function switchProfile(slug) {
    if (!slug || slug === state.profile) return;
    state.profile = slug;
    localStorage.setItem(PROFILE_KEY, slug);
    state.loaded = false;
    var inner = $("#viewInner");
    clear(inner);
    inner.appendChild(h("div", { class: "empty" }, h("h3", { text: t("loading") })));
    try {
      await loadAll();
    } catch (e) {
      showLogin(t("netError"));
      return;
    }
    renderProfileStrip();
    if (location.hash === "#/") route(); else location.hash = "#/";
  }

  function renderSidebar(activeTopic) {
    var box = $("#sideScroll");
    clear(box);
    var nav = h("div", { class: "side-section" },
      navItem("home", t("home"), null, location.hash === "" || location.hash === "#/" || location.hash === "#"),
      navItem("all", t("allConvs"), state.convs.length, /^#\/all/.test(location.hash)),
      navItem("files", t("files"), state.files.length, /^#\/files/.test(location.hash)),
      navItem("about", t("about"), null, /^#\/about/.test(location.hash))
    );
    box.appendChild(nav);

    var tp = h("div", { class: "side-section" });
    tp.appendChild(h("div", { class: "side-label" }, t("topics")));
    state.topics.forEach(function (x, i) {
      var n = convsOfTopic(x.slug).length;
      var btn = h("button", {
        class: "nav-item" + (activeTopic === x.slug ? " active" : ""),
        onclick: function () { go("#/t/" + x.slug); }
      },
        h("span", { class: "dot", style: "background:" + dotColor(i) }),
        h("span", { text: topicName(x) }),
        h("span", { class: "count", text: String(n) })
      );
      tp.appendChild(btn);
    });
    box.appendChild(tp);

    /* The refresh stamp belongs to the profile on screen, not to the store. */
    var cur = currentProfile();
    var stamp = cur.last_refresh ? fmtShort(cur.last_refresh) : (isRTL() ? "لسه محدّثش" : "not yet");
    var foot = h("div", { class: "side-label", style: "padding:6px 8px;line-height:1.6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis" },
      h("span", { text: t("lastRefresh") + " · " + stamp }));
    box.appendChild(foot);
  }

  function navItem(kind, label, count, active) {
    var routes = { home: "#/", all: "#/all", files: "#/files", about: "#/about" };
    return h("button", { class: "nav-item" + (active ? " active" : ""), onclick: function () { go(routes[kind]); } },
      h("span", { text: label }),
      count === null || count === undefined ? null : h("span", { class: "count", text: String(count) })
    );
  }

  function dotColor(i) {
    var palette = ["#c9a25b", "#7fa8a0", "#a58bc4", "#cf8f6d", "#8fae6b", "#7f9cc9", "#c78ca6", "#b0a06a", "#8ab0c9", "#b58f8f", "#9cae8f", "#a9a2c7"];
    return palette[i % palette.length];
  }

  function pageHead(eyebrow, titleText, lead) {
    return h("div", { class: "page-head" },
      eyebrow ? h("div", { class: "eyebrow", text: eyebrow }) : null,
      h("h1", { text: titleText }),
      lead ? h("p", { text: lead }) : null
    );
  }

  function convRow(c) {
    var tp = topicBySlug(c.topic_slug);
    return h("button", { class: "conv-row", onclick: function () { go("#/c/" + c.id); } },
      h("div", { class: "c-main" },
        h("div", { class: "c-title", text: title(c) }),
        h("div", { class: "c-preview", text: c.preview || "" })
      ),
      h("div", { class: "c-side" },
        h("span", { text: fmtShort(c.started_at) }),
        h("span", { text: (c.message_count || 0) + " " + (isRTL() ? "رسالة" : "msg") })
      )
    );
  }

  function viewHome() {
    var inner = $("#viewInner");
    clear(inner);
    inner.className = "view-inner wide";
    $("#convHead").innerHTML = "";

    if (!state.convs.length) {
      inner.appendChild(pageHead(t("archive"), profileName(currentProfile()), profileSource(currentProfile()) || null));
      inner.appendChild(h("div", { class: "empty" },
        h("h3", { text: t("profileEmptyTitle") }),
        h("p", { text: t("profileEmptyP") })
      ));
      return;
    }

    inner.appendChild(pageHead(t("archive") + " · " + profileName(currentProfile()), t("archiveTitle"),
      isRTL()
        ? state.convs.length + " محادثة · " + totalMessages() + " رسالة · من " + fmtDate(state.convs[0] ? state.convs[0].started_at : Date.now()) + " لـ " + fmtDate(state.convs.length ? state.convs[state.convs.length - 1].ended_at : Date.now())
        : state.convs.length + " conversations · " + totalMessages() + " messages · from " + fmtDate(state.convs[0] ? state.convs[0].started_at : Date.now()) + " to " + fmtDate(state.convs.length ? state.convs[state.convs.length - 1].ended_at : Date.now())
    ));

    var grid = h("div", { class: "topic-grid" });
    state.topics.forEach(function (x, i) {
      var cs = convsOfTopic(x.slug);
      if (!cs.length) return;
      var msgs = cs.reduce(function (a, c) { return a + (c.message_count || 0); }, 0);
      grid.appendChild(h("button", { class: "topic-card", onclick: function () { go("#/t/" + x.slug); } },
        h("div", { class: "t-name" }, h("span", { class: "dot", style: "width:7px;height:7px;border-radius:50%;background:" + dotColor(i) }), h("span", { text: topicName(x) })),
        h("div", { class: "t-desc", text: topicDesc(x) || "" }),
        h("div", { class: "t-meta", text: t("convCount")(cs.length) + " · " + t("msgCount")(msgs) })
      ));
    });
    inner.appendChild(grid);

    inner.appendChild(h("div", { class: "side-label", style: "padding:0;margin-bottom:10px" }, t("recent")));
    var list = h("div", { class: "conv-list" });
    state.convs.slice().reverse().slice(0, 10).forEach(function (c) { list.appendChild(convRow(c)); });
    inner.appendChild(list);
  }

  function viewTopic(slug) {
    var inner = $("#viewInner");
    clear(inner);
    inner.className = "view-inner";
    $("#convHead").innerHTML = "";
    var tp = topicBySlug(slug);
    if (!tp) return viewNotFound();
    var cs = convsOfTopic(slug).slice().reverse();
    inner.appendChild(pageHead(t("topics"), topicName(tp), topicDesc(tp) || null));
    var list = h("div", { class: "conv-list" });
    if (!cs.length) inner.appendChild(h("div", { class: "empty" }, h("h3", { text: t("emptyTopic") })));
    cs.forEach(function (c) { list.appendChild(convRow(c)); });
    inner.appendChild(list);
  }

  function viewAll() {
    var inner = $("#viewInner");
    clear(inner);
    inner.className = "view-inner";
    $("#convHead").innerHTML = "";
    inner.appendChild(pageHead(t("archive"), t("allConvs"), t("convCount")(state.convs.length) + " · " + t("msgCount")(totalMessages())));
    var list = h("div", { class: "conv-list" });
    state.convs.slice().reverse().forEach(function (c) { list.appendChild(convRow(c)); });
    inner.appendChild(list);
  }

  /* The agent side names what it sent ("[image: shot.png]"); WhatsApp sends the
     bare kind. Both forms are read here, plus documents, voice notes and the
     batched "Sent N attachment(s)" line. */
  var MEDIA_RE = /^\[(image|video)(?::\s*([^\]]+))?\]\s*|^\[document:\s*([^\]]+)\]\s*|^\[voice note\]\s*|^\[(?:Sent|Received) (\d+) (?:Telegram )?attachment(?:\(s\))?\]\s*/;

  function splitMedia(body) {
    var m = MEDIA_RE.exec(body || "");
    if (!m) return { media: null, text: body || "" };
    var kind, name = "", count = "";
    if (m[1]) { kind = m[1]; name = (m[2] || "").trim(); }
    else if (m[3]) { kind = "document"; name = m[3].trim(); }
    else if (m[4]) { kind = "sent"; count = m[4]; }
    else { kind = "voice note"; }
    return { media: { kind: kind, name: name, count: count }, text: (body || "").slice(m[0].length) };
  }

  function mediaLabel(media) {
    var base;
    if (media.kind === "image") base = t("mediaImage");
    else if (media.kind === "video") base = t("mediaVideo");
    else if (media.kind === "voice note") base = t("mediaVoice");
    else if (media.kind === "document") base = t("mediaFile");
    else return t("mediaAttachment") + (media.count ? " · " + media.count : "");
    return base + (media.name ? " · " + media.name : "");
  }

  function mediaChip(media) {
    return h("span", { class: "media-chip" },
      h("span", { html: '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M21 11.5a8.4 8.4 0 0 1-9 8.4 8.9 8.9 0 0 1-4-.9L3 21l1.9-4.6A8.4 8.4 0 0 1 12 3a8.4 8.4 0 0 1 9 8.5z"/></svg>' }),
      h("span", { text: mediaLabel(media) })
    );
  }

  function linkify(text) {
    var out = document.createDocumentFragment();
    var re = /(https?:\/\/[^\s<>"')\]]+)/g;
    var last = 0, m;
    while ((m = re.exec(text)) !== null) {
      if (m.index > last) out.appendChild(document.createTextNode(text.slice(last, m.index)));
      var url = m[1];
      if (/^https?:\/\/app\.instinct\.com\/session\//.test(url)) {
        out.appendChild(h("span", { class: "muted", text: url }));
      } else {
        out.appendChild(h("a", { href: url, target: "_blank", rel: "noopener noreferrer nofollow", text: url }));
      }
      last = m.index + url.length;
    }
    if (last < text.length) out.appendChild(document.createTextNode(text.slice(last)));
    return out;
  }

  function viewConv(id, jumpSeq) {
    var c = convById(id);
    var inner = $("#viewInner");
    var head = $("#convHead");
    clear(inner); clear(head);
    inner.className = "plain";
    if (!c) return viewNotFound();
    var tp = topicBySlug(c.topic_slug);
    var msgs = msgsOf(id);

    head.appendChild(h("div", { class: "inner" },
      h("div", { class: "row" },
        h("h1", { text: title(c) }),
        h("div", { class: "actions" },
          h("button", { class: "icon-btn", title: t("copyLink"), onclick: function (e) { copyLink(e); } },
            h("span", { html: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M10 13a5 5 0 0 0 7 0l2-2a5 5 0 0 0-7-7l-1 1"/><path d="M14 11a5 5 0 0 0-7 0l-2 2a5 5 0 0 0 7 7l1-1"/></svg>' })
          ),
          h("button", { class: "icon-btn", title: t("exportConv"), onclick: function (e) { exportMenu(e, c); } },
            h("span", { html: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M12 3v12M7 10l5 5 5-5"/><path d="M5 21h14"/></svg>' })
          )
        )
      ),
      h("div", { class: "meta" },
        tp ? h("button", { class: "chip", onclick: function () { go("#/t/" + tp.slug); } }, h("span", { class: "dot", style: "width:6px;height:6px;border-radius:50%;background:var(--accent)" }), topicName(tp)) : null,
        h("span", { class: "chip", text: channelLabel(c.channel) }),
        h("span", { class: "chip", text: t("msgCount")(msgs.length) }),
        h("span", { class: "chip", text: fmtDate(c.started_at) + (dayKey(c.started_at) !== dayKey(c.ended_at) ? " → " + fmtDate(c.ended_at) : "") })
      ),
      c.channel === "Telegram" ? h("div", { class: "conv-note", text: t("tgOneSided") }) : null
    ));

    var thread = h("div", { class: "thread" });
    var ti = h("div", { class: "thread-inner" });
    var lastDay = null;
    msgs.forEach(function (m) {
      var dk = dayKey(m.ts);
      if (dk !== lastDay) {
        ti.appendChild(h("div", { class: "day-sep" }, h("span", { text: fmtDate(m.ts) })));
        lastDay = dk;
      }
      var parsed = splitMedia(m.body);
      var bubble = h("div", { class: "bubble" });
      if (parsed.media) bubble.appendChild(mediaChip(parsed.media));
      var fullText = (parsed.text || "").replace(/\r\n/g, "\n").replace(/\n{3,}/g, "\n\n").trim();
      var clipped = fullText.length > 700;
      var bodyBox = null;
      if (fullText) {
        bodyBox = parsed.media ? h("div", { class: "bubble-text" }) : bubble;
        if (parsed.media) bubble.appendChild(bodyBox);
      }
      function paint(text, more) {
        if (!bodyBox) return;
        clear(bodyBox);
        add(bodyBox, linkify(more ? text + " …" : text));
      }
      if (bodyBox) paint(clipped ? fullText.slice(0, 420) : fullText, clipped);
      var wrap = h("div", {
        class: "msg " + m.role + (parsed.media ? " media" : "") + (parsed.media && !fullText ? " media-only" : ""),
        dataset: { seq: String(m.seq) },
        id: "m" + m.seq
      },
        h("div", { class: "who" }, h("span", { text: speaker(m.role) }), h("span", { text: fmtTime(m.ts) })),
        bubble
      );
      if (clipped) {
        var toggle = h("button", { class: "more-btn", text: t("showMore") });
        toggle.addEventListener("click", function () {
          var open = bubble.classList.toggle("expanded");
          paint(open ? fullText : fullText.slice(0, 420), !open);
          toggle.textContent = open ? t("showLess") : t("showMore");
        });
        wrap.appendChild(toggle);
      }
      ti.appendChild(wrap);
    });
    thread.appendChild(ti);
    inner.appendChild(thread);

    if (jumpSeq !== null && jumpSeq !== undefined) {
      setTimeout(function () {
        var el = document.getElementById("m" + jumpSeq);
        if (el) {
          el.scrollIntoView({ block: "center", behavior: "smooth" });
          el.classList.add("flash");
          setTimeout(function () { el.classList.remove("flash"); }, 1800);
        }
      }, 60);
    } else {
      $("#view").scrollTop = 0;
    }
  }

  function viewAbout() {
    var inner = $("#viewInner");
    clear(inner);
    inner.className = "view-inner";
    $("#convHead").innerHTML = "";
    inner.appendChild(pageHead(t("about"), t("aboutTitle"), t("aboutLead")));
    var grid = h("div", { class: "about-grid" });
    [["aWhat", "aWhatP"], ["aWhere", "aWhereP"], ["aFiles", "aFilesP"], ["aPrivacy", "aPrivacyP"], ["aRefresh", "aRefreshP"], ["aAccount", "aAccountP"]].forEach(function (p) {
      grid.appendChild(h("div", { class: "card" }, h("h3", { text: t(p[0]) }), h("p", { text: t(p[1]) })));
    });
    inner.appendChild(grid);

    /* Where each profile's data comes from, in one short line each. */
    var profCard = h("div", { class: "card", style: "margin-top:14px" }, h("h3", { text: t("aProfiles") }));
    state.profiles.forEach(function (p) {
      profCard.appendChild(h("div", { class: "prof-line" },
        h("strong", { text: profileName(p) }),
        h("span", { text: profileSource(p) || "" }),
        h("span", { class: "tiny muted", text: p.last_refresh ? t("lastRefresh") + ": " + fmtDateTime(p.last_refresh) : (isRTL() ? "لسه محدّثش" : "never refreshed") })
      ));
    });
    inner.appendChild(profCard);
    inner.appendChild(h("div", { class: "credit-card" },
      h("div", { class: "seal", text: "AH" }),
      h("div", { class: "txt" },
        h("strong", { text: isRTL() ? "القالب الأصلي: Aly EL Hawary" : "Original template: Aly EL Hawary" }),
        h("span", { text: isRTL() ? "فكرة وبنية الأرشيف الأساسية." : "The archive's original idea and structure." })
      )
    ));
    /* Both of these describe the profile on screen, not the main archive: the
       other profile holds another account's Telegram and WhatsApp, so main's
       wording would be false there. */
    var curProf = currentProfile();
    var gapKey = curProf && curProf.profile === "egypt" ? "gapEgypt" : "telegramGap";
    inner.appendChild(h("p", { class: "tiny muted", style: "margin:14px 2px 0", text: t(gapKey) }));
    var stamp = curProf && curProf.last_refresh ? curProf.last_refresh : (state.meta ? state.meta.last_refresh : null);
    inner.appendChild(h("div", { class: "card", style: "margin-top:14px" },
      h("h3", { text: t("lastRefresh") }),
      h("p", { text: stamp ? fmtDateTime(stamp) : "—" }),
      h("p", { class: "tiny", style: "margin-top:6px", text: curProf ? (profileSource(curProf) || "") : "" })
    ));
  }

  function viewNotFound() {
    var inner = $("#viewInner");
    clear(inner);
    inner.className = "view-inner";
    $("#convHead").innerHTML = "";
    inner.appendChild(h("div", { class: "empty", style: "margin-top:40px" },
      h("h3", { text: t("notFound") }),
      h("p", { text: t("notFoundP") }),
      h("button", { class: "btn", style: "margin-top:16px", onclick: function () { go("#/"); } }, t("goHome"))
    ));
  }

  /* ---------------- files ---------------- */
  function fileKindLabel(kind) {
    var map = { image: "mediaImage", video: "mediaVideo", voice: "mediaVoice", document: "mediaFile", attachment: "mediaAttachment" };
    return t(map[kind] || "mediaFile");
  }

  function fmtSize(bytes) {
    if (bytes === null || bytes === undefined || bytes === "") return "";
    var b = Number(bytes);
    if (!b || isNaN(b)) return "";
    if (b < 1024) return b + " B";
    if (b < 1024 * 1024) return Math.round(b / 1024) + " KB";
    return (b / (1024 * 1024)).toFixed(b < 10 * 1024 * 1024 ? 1 : 0) + " MB";
  }

  var DOC_EXT = ["xlsx", "xls", "csv", "pdf", "doc", "docx", "md", "txt", "sql", "html", "ts", "zip", "apk", "json"];

  function fileTypeGroup(f) {
    if (f.kind === "image") return "image";
    if (f.kind === "video") return "video";
    if (f.kind === "voice") return "voice";
    if (DOC_EXT.indexOf((f.ext || "").toLowerCase()) >= 0) return "doc";
    if (f.kind === "document") return "doc";
    return "other";
  }

  function fileTitle(f) { return f.name || fileKindLabel(f.kind); }

  function fileRow(f) {
    var conv = f.conversation_id ? convById(f.conversation_id) : null;
    var meta = [];
    var size = fmtSize(f.size_bytes);
    if (size) meta.push(size);
    meta.push(fmtShort(f.ts));
    /* The type column shows an extension, and nothing at all when there is
       none: a file with no extension already says its kind in the title. */
    var tag = f.ext ? f.ext.toUpperCase() : "";
    var ctx;
    if (f.source === "chat" && conv) {
      ctx = h("div", { class: "f-ctx" },
        h("span", { class: "f-src chat", text: t("sourceChat") }),
        h("span", { class: "f-conv", text: title(conv) })
      );
    } else {
      ctx = h("div", { class: "f-ctx" },
        h("span", { class: "f-src mail", text: t("sourceEmail") }),
        h("span", { class: "f-conv", text: [f.subject || "", f.sender || ""].filter(Boolean).join(" · ") })
      );
    }
    var row = h("div", {
      class: "file-row" + (conv ? " linked" : ""),
      title: conv ? t("jumpToMsg") : null,
      onclick: conv ? function () { go("#/c/" + conv.id + "/m/" + f.message_seq); } : null
    },
      tag ? h("div", { class: "f-type" }, h("span", { text: tag })) : null,
      h("div", { class: "f-main" },
        h("div", { class: "f-name", text: fileTitle(f) }),
        ctx
      ),
      h("div", { class: "f-meta" }, h("span", { text: meta.join(" · ") })),
      conv ? h("div", { class: "f-go", html: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 6l6 6-6 6"/></svg>' }) : null
    );
    return row;
  }

  function viewFiles() {
    var inner = $("#viewInner");
    clear(inner);
    inner.className = "view-inner";
    $("#convHead").innerHTML = "";
    var chat = state.files.filter(function (f) { return f.source === "chat"; }).length;
    var mail = state.files.length - chat;
    inner.appendChild(pageHead(t("files"), t("filesTitle"),
      t("fileCount")(state.files.length) + " · " + t("chatFiles")(chat) + " · " + t("mailFiles")(mail)));

    var bar = h("div", { class: "files-bar" });
    var seg = h("div", { class: "seg" });
    [["all", t("filterAll")], ["chat", t("sourceChat")], ["email", t("sourceEmail")]].forEach(function (o) {
      seg.appendChild(h("button", {
        class: "seg-btn" + (state.filesFilter.source === o[0] ? " on" : ""),
        onclick: function () { state.filesFilter.source = o[0]; viewFiles(); }
      }, o[1]));
    });
    bar.appendChild(seg);

    var seg2 = h("div", { class: "seg" });
    [["all", t("typeAll")], ["doc", t("typeDoc")], ["image", t("typeImage")], ["video", t("typeVideo")], ["voice", t("typeVoice")], ["other", t("typeOther")]].forEach(function (o) {
      seg2.appendChild(h("button", {
        class: "seg-btn" + (state.filesFilter.type === o[0] ? " on" : ""),
        onclick: function () { state.filesFilter.type = o[0]; viewFiles(); }
      }, o[1]));
    });
    bar.appendChild(seg2);

    var input = h("input", { class: "files-search", type: "search", placeholder: t("filesSearchPh"), value: state.filesFilter.q, autocomplete: "off" });
    input.addEventListener("input", function () { state.filesFilter.q = input.value; paintFiles(); });
    bar.appendChild(input);
    inner.appendChild(bar);

    inner.appendChild(h("div", { id: "filesList" }));
    inner.appendChild(h("p", { class: "tiny muted files-note", text: t("filesNote") }));
    inner.appendChild(h("p", { class: "tiny muted files-note", text: t("signatureNote") }));
    paintFiles();
  }

  function paintFiles() {
    var box = $("#filesList");
    if (!box) return;
    clear(box);
    var q = norm(state.filesFilter.q).trim();
    var words = q ? q.split(/\s+/).filter(Boolean) : [];
    var list = state.files.filter(function (f) {
      if (state.filesFilter.source !== "all" && f.source !== state.filesFilter.source) return false;
      if (state.filesFilter.type !== "all" && fileTypeGroup(f) !== state.filesFilter.type) return false;
      if (words.length) {
        var conv = f.conversation_id ? convById(f.conversation_id) : null;
        var hay = norm([f.name, f.subject, f.sender, f.ext, conv ? title(conv) : ""].join(" "));
        if (!words.every(function (w) { return hay.indexOf(w) >= 0; })) return false;
      }
      return true;
    });
    if (!list.length) {
      box.appendChild(h("div", { class: "empty" }, h("h3", { text: t("noFiles") }), h("p", { text: t("noFilesP") })));
      return;
    }

    var groups = [], byKey = {};
    state.topics.forEach(function (tp) {
      var g = { key: tp.slug, name: topicName(tp), items: [] };
      byKey[tp.slug] = g;
      groups.push(g);
    });
    var mailGroup = { key: "__email", name: t("sourceEmail"), items: [] };
    list.forEach(function (f) {
      if (f.source === "email") { mailGroup.items.push(f); return; }
      var conv = f.conversation_id ? convById(f.conversation_id) : null;
      var g = byKey[conv ? conv.topic_slug : "general"] || byKey.general || groups[0];
      if (g) g.items.push(f);
    });
    if (mailGroup.items.length) groups.push(mailGroup);

    groups.forEach(function (g) {
      if (!g.items.length) return;
      g.items.sort(function (a, b) { return new Date(b.ts) - new Date(a.ts); });
      box.appendChild(h("div", { class: "files-group-head" },
        h("span", { class: "fg-name", text: g.name }),
        h("span", { class: "count", text: String(g.items.length) })
      ));
      var rows = h("div", { class: "file-rows" });
      g.items.forEach(function (f) { rows.appendChild(fileRow(f)); });
      box.appendChild(rows);
    });
  }

  /* ---------------- search ---------------- */
  function norm(s) { return (s || "").toLowerCase(); }

  function searchResults(q) {
    var query = norm(q).trim();
    if (!query) return [];
    var words = query.split(/\s+/).filter(Boolean);
    var out = [];
    state.convs.forEach(function (c) {
      var hayTitle = norm(c.title_ar + " " + (c.title_en || ""));
      var msgs = msgsOf(c.id);
      var hitTitle = words.every(function (w) { return hayTitle.indexOf(w) >= 0; });
      msgs.forEach(function (m) {
        var body = norm(m.body);
        var all = words.every(function (w) { return body.indexOf(w) >= 0; });
        if (all) out.push({ conv: c, msg: m, score: hitTitle ? 2 : 1 });
      });
      if (hitTitle && !msgs.some(function (m) { return words.every(function (w) { return norm(m.body).indexOf(w) >= 0; }); })) {
        out.push({ conv: c, msg: msgs[0] || null, score: 3 });
      }
    });
    return out;
  }

  function snippet(text, q) {
    var low = norm(text), words = norm(q).split(/\s+/).filter(Boolean);
    var at = -1;
    for (var i = 0; i < words.length; i++) {
      var p = low.indexOf(words[i]);
      if (p >= 0 && (at < 0 || p < at)) at = p;
    }
    if (at < 0) at = 0;
    var start = Math.max(0, at - 70);
    var end = Math.min(text.length, at + 190);
    var s = (start > 0 ? "…" : "") + text.slice(start, end) + (end < text.length ? "…" : "");
    return s;
  }

  function highlightInto(node, text, q) {
    var words = norm(q).split(/\s+/).filter(Boolean).map(function (w) { return w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); });
    if (!words.length) { node.appendChild(document.createTextNode(text)); return; }
    var re = new RegExp("(" + words.join("|") + ")", "gi");
    var last = 0, m;
    while ((m = re.exec(text)) !== null) {
      if (m.index > last) node.appendChild(document.createTextNode(text.slice(last, m.index)));
      node.appendChild(h("mark", { text: m[0] }));
      last = m.index + m[0].length;
      if (m.index === re.lastIndex) re.lastIndex++;
    }
    if (last < text.length) node.appendChild(document.createTextNode(text.slice(last)));
  }

  function viewSearch(q) {
    var inner = $("#viewInner");
    clear(inner);
    inner.className = "view-inner";
    $("#convHead").innerHTML = "";
    var results = searchResults(q);
    inner.appendChild(pageHead(t("archive"), t("resultsFor") + " «" + q + "»", t("resultCount")(results.length)));
    if (!results.length) {
      inner.appendChild(h("div", { class: "empty" }, h("h3", { text: t("noResults") }), h("p", { text: t("noResultsP") })));
      return;
    }
    results.slice(0, 80).forEach(function (r) {
      var snip = h("div", { class: "r-snippet" });
      highlightInto(snip, snippet(r.msg ? r.msg.body : r.conv.preview || "", q), q);
      inner.appendChild(h("button", {
        class: "result",
        onclick: function () { go("#/c/" + r.conv.id + (r.msg ? "/m/" + r.msg.seq : "")); }
      },
        h("div", { class: "r-head" },
          h("span", { class: "r-title", text: title(r.conv) }),
          h("span", { class: "r-meta", text: (r.msg ? speaker(r.msg.role) + " · " : "") + fmtShort(r.conv.started_at) })
        ),
        snip
      ));
    });
  }

  /* ---------------- export ---------------- */
  function download(name, text, type) {
    var blob = new Blob([text], { type: type || "text/plain;charset=utf-8" });
    var url = URL.createObjectURL(blob);
    var a = h("a", { href: url, download: name });
    document.body.appendChild(a);
    a.click();
    setTimeout(function () { URL.revokeObjectURL(url); a.remove(); }, 500);
  }

  function convToMarkdown(c) {
    var tp = topicBySlug(c.topic_slug);
    var lines = [];
    lines.push("# " + title(c));
    lines.push("");
    lines.push("- " + (isRTL() ? "الموضوع" : "Topic") + ": " + (tp ? topicName(tp) : c.topic_slug));
    lines.push("- " + (isRTL() ? "القناة" : "Channel") + ": " + channelLabel(c.channel));
    lines.push("- " + (isRTL() ? "من" : "From") + ": " + fmtDateTime(c.started_at) + "  →  " + fmtDateTime(c.ended_at));
    lines.push("- " + t("msgCount")(msgsOf(c.id).length));
    lines.push("");
    lines.push("---");
    lines.push("");
    msgsOf(c.id).forEach(function (m) {
      lines.push("**" + speaker(m.role) + "** · " + fmtDateTime(m.ts));
      lines.push("");
      lines.push(m.body);
      lines.push("");
    });
    return lines.join("\n");
  }

  function convToText(c) {
    var lines = [title(c), fmtDateTime(c.started_at) + " → " + fmtDateTime(c.ended_at), ""];
    msgsOf(c.id).forEach(function (m) {
      lines.push(speaker(m.role) + " · " + fmtDateTime(m.ts));
      lines.push(m.body);
      lines.push("");
    });
    return lines.join("\n");
  }

  function allToMarkdown() {
    var lines = ["# Nest — " + t("archiveTitle"), "", fmtDateTime(new Date().toISOString()), ""];
    state.topics.forEach(function (tp) {
      var cs = convsOfTopic(tp.slug);
      if (!cs.length) return;
      lines.push("## " + topicName(tp));
      lines.push("");
      cs.forEach(function (c) {
        lines.push(convToMarkdown(c));
        lines.push("");
        lines.push("***");
        lines.push("");
      });
    });
    return lines.join("\n");
  }

  function allToJson() {
    return JSON.stringify({
      exported_at: new Date().toISOString(),
      topics: state.topics,
      conversations: state.convs.map(function (c) {
        return Object.assign({}, c, { messages: msgsOf(c.id) });
      })
    }, null, 2);
  }

  function exportMenu(ev, conv) {
    ev.stopPropagation();
    closeMenu();
    var items = [];
    if (conv) {
      items = [
        [t("exportMd"), function () { download("nest-" + conv.id + ".md", convToMarkdown(conv), "text/markdown;charset=utf-8"); }],
        [t("exportTxt"), function () { download("nest-" + conv.id + ".txt", convToText(conv)); }],
        [t("exportJson"), function () { download("nest-" + conv.id + ".json", JSON.stringify(Object.assign({}, conv, { messages: msgsOf(conv.id) }), null, 2), "application/json"); }]
      ];
    } else {
      items = [
        [t("exportAll") + " · " + t("exportMd"), function () { download("nest-archive.md", allToMarkdown(), "text/markdown;charset=utf-8"); }],
        [t("exportAll") + " · " + t("exportJson"), function () { download("nest-archive.json", allToJson(), "application/json"); }]
      ];
    }
    var r = ev.currentTarget.getBoundingClientRect();
    var menu = h("div", { class: "menu", id: "menu" });
    items.forEach(function (it) {
      menu.appendChild(h("button", { onclick: function () { closeMenu(); it[1](); } }, it[0]));
    });
    document.body.appendChild(menu);
    var left = Math.min(window.innerWidth - 232, Math.max(8, isRTL() ? r.left : r.right - 208));
    menu.style.top = (r.bottom + 8) + "px";
    menu.style.left = left + "px";
  }

  function closeMenu() { var m = $("#menu"); if (m) m.remove(); }
  document.addEventListener("click", closeMenu);

  function copyLink(ev) {
    ev.stopPropagation();
    var url = location.href;
    var done = function () {
      var btn = ev.currentTarget;
      var old = btn.getAttribute("title");
      btn.setAttribute("title", t("copied"));
      btn.style.color = "var(--accent)";
      setTimeout(function () { btn.setAttribute("title", old); btn.style.color = ""; }, 1400);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, done);
    else done();
  }

  /* ---------------- router ---------------- */
  function go(hash) {
    if (location.hash === hash) route();
    else location.hash = hash;
  }

  function route() {
    if (!state.loaded) return;
    var hash = location.hash.replace(/^#/, "");
    closeSidebar();
    var m;
    if ((m = hash.match(/^\/c\/([^/]+)(?:\/m\/(\d+))?$/))) {
      viewConv(m[1], m[2] !== undefined ? parseInt(m[2], 10) : null);
      renderSidebar((convById(m[1]) || {}).topic_slug);
    } else if ((m = hash.match(/^\/t\/([^/]+)$/))) {
      viewTopic(m[1]);
      renderSidebar(m[1]);
    } else if (/^\/search/.test(hash)) {
      viewSearch(state.query);
      renderSidebar(null);
    } else if (/^\/all/.test(hash)) {
      viewAll();
      renderSidebar(null);
    } else if (/^\/files/.test(hash)) {
      viewFiles();
      renderSidebar(null);
    } else if (/^\/about/.test(hash)) {
      viewAbout();
      renderSidebar(null);
    } else {
      viewHome();
      renderSidebar(null);
    }
  }

  /* ---------------- mobile sidebar ---------------- */
  function openSidebar() { $("#sidebar").classList.add("open"); $("#scrim").classList.add("show"); }
  function closeSidebar() { $("#sidebar").classList.remove("open"); $("#scrim").classList.remove("show"); }

  /* ---------------- boot ---------------- */
  async function boot() {
    setDir();
    state.session = loadSession();

    $("#loginForm").addEventListener("submit", async function (e) {
      e.preventDefault();
      var btn = $("#loginBtn");
      var err = $("#loginError");
      err.classList.remove("show");
      btn.disabled = true;
      try {
        await signIn($("#email").value.trim(), $("#password").value);
        await enterApp();
      } catch (ex) {
        err.textContent = (ex && ex.message === "auth") ? t("loginError") : t("netError");
        err.classList.add("show");
      } finally {
        btn.disabled = false;
      }
    });

    $("#langToggleLogin").addEventListener("click", toggleLang);
    $("#themeToggleLogin").addEventListener("click", toggleTheme);
    $("#langToggle").addEventListener("click", toggleLang);
    $("#themeToggle").addEventListener("click", toggleTheme);
    $("#menuBtn").addEventListener("click", openSidebar);
    $("#scrim").addEventListener("click", closeSidebar);
    $("#aboutBtn").addEventListener("click", function () { go("#/about"); });
    $("#exportBtn").addEventListener("click", function (e) { exportMenu(e, null); });
    $("#logoutBtn").addEventListener("click", function () {
      saveSession(null);
      state.loaded = false;
      showLogin();
    });

    var si = $("#searchInput");
    var timer = null;
    si.addEventListener("input", function () {
      state.query = si.value;
      clearTimeout(timer);
      timer = setTimeout(function () {
        if (!state.query.trim()) { go("#/"); return; }
        if (!/^#\/search/.test(location.hash)) location.hash = "#/search";
        else route();
      }, 200);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "/" && document.activeElement !== si) { e.preventDefault(); si.focus(); }
      if (e.key === "Escape") { closeMenu(); closeSidebar(); if (document.activeElement === si) si.blur(); }
    });
    window.addEventListener("hashchange", route);

    if (!state.session) { showLogin(); return; }
    try {
      await enterApp();
    } catch (e) {
      showLogin();
    }
  }

  async function enterApp() {
    showApp();
    var inner = $("#viewInner");
    clear(inner);
    inner.appendChild(h("div", { class: "empty" }, h("h3", { text: t("loading") })));
    try {
      await loadAll();
    } catch (e) {
      if (!state.session) { showLogin(t("sessionExpired")); return; }
      inner.innerHTML = "";
      inner.appendChild(h("div", { class: "empty" }, h("h3", { text: t("netError") })));
      return;
    }
    renderProfileStrip();
    if (!location.hash) location.hash = "#/";
    route();
  }

  function toggleLang() {
    state.lang = state.lang === "ar" ? "en" : "ar";
    localStorage.setItem(LANG_KEY, state.lang);
    setDir();
    if (state.loaded) { route(); } else { showLogin(); }
    var si = $("#searchInput"); if (si) si.placeholder = t("searchPh");
  }

  function toggleTheme() {
    state.theme = state.theme === "dark" ? "light" : "dark";
    localStorage.setItem(THEME_KEY, state.theme);
    setDir();
  }

  document.addEventListener("DOMContentLoaded", boot);
})();
