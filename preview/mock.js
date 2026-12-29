/* Local preview harness: serves the archive dataset from files, no network. */
window.NEST_CONFIG = { supabaseUrl: "https://mock.local", supabaseAnonKey: "mock", preview: true };
(function () {
  var params = new URLSearchParams(location.search);
  if (params.get("login")) localStorage.removeItem("nest.session.v1");
  else localStorage.setItem("nest.session.v1", JSON.stringify({ access_token: "mock-token", refresh_token: "mock-refresh", expires_at: Date.now() + 3600000, email: "you@example.com" }));
  if (params.get("theme")) localStorage.setItem("nest.theme.v1", params.get("theme"));
  if (params.get("profile")) localStorage.setItem("nest.profile.v1", params.get("profile"));
  if (params.get("lang")) localStorage.setItem("nest.lang.v1", params.get("lang"));
  if (params.get("hash")) location.hash = params.get("hash");
  var cache = {};
  function load(name) {
    if (!cache[name]) cache[name] = fetch(name).then(function (r) { return r.json(); });
    return cache[name];
  }
  var realFetch = window.fetch.bind(window);
  function jsonResp(data) {
    return new Response(JSON.stringify(data), { status: 200, headers: { "Content-Type": "application/json" } });
  }
  window.fetch = async function (url, opts) {
    var u = String(url);
    if (u.indexOf("https://mock.local") !== 0) return realFetch(url, opts);
    if (u.indexOf("/auth/v1/token") >= 0) {
      return jsonResp({ access_token: "mock-token", refresh_token: "mock-refresh", expires_in: 3600, user: { email: "you@example.com" } });
    }
    var pf = /profile=eq\.([a-z0-9_-]+)/i.exec(u);
    if (pf && pf[1] !== "main" && /nest_(topics|conversations|messages|files)/.test(u)) return jsonResp([]);
    if (u.indexOf("nest_profiles") >= 0) {
      return jsonResp([
        { profile: "main", name_ar: "إنستنكت الأساسي", name_en: "Main Instinct",
          note_ar: "أرشيف الحساب ده.", note_en: "This account's archive.",
          source_ar: "بيتبعت من الحساب ده كل يوم 5 الصبح.", source_en: "Pushed from this account, every day at 5 AM.",
          last_refresh: new Date().toISOString(), sort: 1 },
        { profile: "egypt", name_ar: "إنستنكت - الرقم المصري", name_en: "Instinct - Egyptian number",
          note_ar: "لسه فاضي.", note_en: "Still empty.",
          source_ar: "بيتملّى لما الحساب التاني يبعت تصدير بنفسه.", source_en: "Filled when that account pushes its own export.",
          last_refresh: null, sort: 2 }
      ]);
    }
    if (u.indexOf("nest_files") >= 0) {
      try { return jsonResp(await load("data/files.json")); } catch (e) { return jsonResp([]); }
    }
    if (u.indexOf("nest_topics") >= 0) return jsonResp(await load("data/topics.json"));
    if (u.indexOf("nest_conversations") >= 0) return jsonResp(await load("data/convs.json"));
    if (u.indexOf("nest_meta") >= 0) return jsonResp([{ key: "last_refresh", value: new Date().toISOString() }, { key: "source", value: "preview" }]);
    if (u.indexOf("nest_messages") >= 0) {
      var all = await load("data/messages.json");
      var range = (opts && opts.headers && (opts.headers.Range || opts.headers.range)) || "0-999";
      var parts = String(range).split("-");
      var a = parseInt(parts[0], 10) || 0, b = parseInt(parts[1], 10) || 999;
      return jsonResp(all.slice(a, b + 1));
    }
    return new Response("{}", { status: 200 });
  };
  window.addEventListener("load", function () {
    setTimeout(function () {
      if (params.get("q")) {
        var si = document.getElementById("searchInput");
        si.value = params.get("q");
        si.dispatchEvent(new Event("input"));
      }
      if (params.get("seq")) {
        var el = document.getElementById("m" + params.get("seq"));
        if (el) el.scrollIntoView({ block: "center" });
      }
      if (params.get("drawer")) {
        var sb = document.getElementById("sidebar"), sc = document.getElementById("scrim");
        if (sb) sb.classList.add("open");
        if (sc) sc.classList.add("show");
      }
    }, 2200);
  });
})();
