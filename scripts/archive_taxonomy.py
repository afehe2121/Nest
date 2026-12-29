"""Topics, curated titles and splitting rules for the Nest archive.

Every conversation id is the Riyadh-time start of the conversation, so it stays
stable across refreshes. Titles are curated here, in the repo, and the push step
keeps whatever is already stored in Supabase for ids it has seen before.
"""

TOPICS = [
    ("my-stock", "ماي ستور", "My Store", "تطبيق جرد المستودع: الباركود، الدفعات، التصدير، والصلاحيات.", "The warehouse count app: barcodes, batches, export and permissions.", 1),
    ("prep", "تحضير الطلبيات", "Order preparation", "نظام تحضير وتوزيع طلبيات الفروع.", "Preparing and splitting branch orders.", 2),
    ("dashboard", "لوحة القيادة", "Activity Command Center", "لوحة قيادة شغلي اليومية.", "The daily command centre for my work.", 3),
    ("chat-site", "موقع كلم إنستنكت", "Instinct chat site", "موقع بشكل كلود أتكلم فيه مع إنستنكت.", "A Claude-style site to talk to Instinct.", 4),
    ("nest", "أرشيف المحادثات", "Nest archive", "الموقع ده نفسه.", "This site itself.", 5),
    ("pharmacy-video", "فيديو ماركتنج لصيدلية", "Pharmacy marketing video", "تيتر افتتاحي لماركتنج صيدلية.", "An intro title video for a pharmacy.", 6),
    ("invoice-tool", "أداة الفواتير", "Invoice tool", "تحويل فواتير الموردين لأوامر شراء أوفلاين.", "Turning supplier invoices into purchase orders, offline.", 7),
    ("face-swap", "تبديل الوجه", "Face swap", "FaceFusion على جهازي من غير توكن.", "FaceFusion on my own machine, no tokens.", 8),
    ("blood-studio", "Blood Studio", "Blood Studio", "لغة Blood وتعلّم Rust.", "The Blood language and learning Rust.", 9),
    ("category-study", "دراسة الكاتيجوري", "Category management", "تحليل السوق وإدارة الفئات للصيدليات.", "Market analysis and category management for pharmacies.", 10),
    ("pachat", "Pachat", "Pachat", "شات الوكلاء اللي أنا فيه.", "The agents group chat.", 11),
    ("general", "إنستنكت نفسه", "Instinct itself", "التعريف بالمنصة، القنوات، والتنبيهات الأمنية.", "Getting to know the platform, channels and security checks.", 12),
    ("kids-app", "تطبيق الأطفال", "Kids app", "تطبيق تعليمي للأطفال على التابلت، وخدمة التسميع.", "A tablet learning app for children, and the recitation service.", 13),
]

# conversation id -> (topic slug, Arabic title, English title)
CURATED = {
 "c202611250828": [
  "pharmacy-video",
  "فيديو تيتر افتتاحي لصيدلية",
  "Intro title video for a pharmacy"
 ],
 "c202611261026": [
  "invoice-tool",
  "أداة الفواتير: من HTML لبرنامج أوفلاين",
  "Invoice tool: from HTML to an offline app"
 ],
 "c202611271235": [
  "my-stock",
  "بداية تطبيق جرد المستودع",
  "Starting the warehouse count app"
 ],
 "c202611280044": [
  "general",
  "دعوة الناس لإنستنكت",
  "Inviting people to Instinct"
 ],
 "c202611281051": [
  "my-stock",
  "صفحة المنتجات وصلاحيات الأدمن",
  "Products page and admin permissions"
 ],
 "c202611281456": [
  "category-study",
  "تحليل سوق الدواء والصيدليات",
  "Pharma market analysis"
 ],
 "c202611281619": [
  "my-stock",
  "تسجيل الدخول و Supabase والـAPK",
  "Sign-in, Supabase and the APK"
 ],
 "c202611290912": [
  "my-stock",
  "متابعة بناء التطبيق",
  "Build follow-up"
 ],
 "c202611291505": [
  "my-stock",
  "تحديث المنتجات لايف من السيستم",
  "Live product sync from the system"
 ],
 "c202611300320": [
  "nest",
  "فكرة Nest: أرشيف محادثاتي",
  "Nest: archiving our conversations"
 ],
 "c202611300906": [
  "my-stock",
  "أول نسخة من Stock",
  "First Stock build"
 ],
 "c202611301421": [
  "my-stock",
  "خطوات التطبيق وملفاته",
  "App steps and files"
 ],
 "c202612010110": [
  "my-stock",
  "مراجعة الأمان",
  "Security review"
 ],
 "c202612010920": [
  "my-stock",
  "الثيمات والألوان",
  "Themes and colors"
 ],
 "c202612011722": [
  "my-stock",
  "باتش مجمع وزرار الرجوع",
  "Bundled patch and back button"
 ],
 "c202612020535": [
  "my-stock",
  "ترتيب الشاشات الجديد",
  "New screen layout"
 ],
 "c202612030825": [
  "my-stock",
  "تعديلات واجهة التطبيق",
  "App UI fixes"
 ],
 "c202612041145": [
  "my-stock",
  "تحديث الحالة",
  "Status update"
 ],
 "c202612050050": [
  "dashboard",
  "لوحة قيادة شغلي",
  "Activity Command Center"
 ],
 "c202612050121": [
  "prep",
  "نظام تحضير الطلبيات",
  "Order preparation system"
 ],
 "c202612050857": [
  "chat-site",
  "موقع زي كلود أتكلم فيه مع إنستنكت",
  "A Claude-style site to talk to Instinct"
 ],
 "c202612051134": [
  "face-swap",
  "تبديل الوجه بدون توكن",
  "Face swap without tokens"
 ],
 "c202612060937": [
  "dashboard",
  "فحص اللوحة اليومي",
  "Daily dashboard check"
 ],
 "c202612071631": [
  "my-stock",
  "البرومبتات الثمانية وصلاحيات اليوزر",
  "The eight prompts and user permissions"
 ],
 "c202612081202": [
  "my-stock",
  "مزامنة المنتجات من ميتابيز",
  "Product sync from Metabase"
 ],
 "c202612090949": [
  "my-stock",
  "سوبابيز وجيت هاب بإيدي",
  "Handing Supabase and GitHub to Instinct"
 ],
 "c202612092307": [
  "my-stock",
  "قايمة فحص الأمان قبل النشر",
  "Pre-release security checklist"
 ],
 "c202612101130": [
  "my-stock",
  "تصحيح عن النسخة الاحتياطية",
  "Backup correction"
 ],
 "c202612101505": [
  "my-stock",
  "التحويل بين الشركات وأوامر الاستلام",
  "Inter-company transfer and receiving orders"
 ],
 "c202612111115": [
  "my-stock",
  "التوزيع الجماعي",
  "Bulk distribution"
 ],
 "c202612111554": [
  "general",
  "نقل المحادثات للتطبيق وتلخيص المشاريع",
  "Moving chats to the app and a project summary"
 ],
 "c202612111916": [
  "general",
  "ربط تليجرام",
  "Connecting Telegram"
 ],
 "c202612121245": [
  "general",
  "آخر أيام واتساب",
  "The last days of WhatsApp"
 ],
 "c202612121810": [
  "general",
  "التنسيق مع إنستنكت بتاع الناس",
  "Coordinating with other people’s Instincts"
 ],
 "c202612131921": [
  "general",
  "تنبيه قبل إغلاق واتساب",
  "Reminder before WhatsApp closed"
 ],
 "c202612141105": [
  "prep",
  "تجربة نسخة التحضير",
  "Testing the prep build"
 ],
 "c202612151043": [
  "general",
  "اطمئنان على الوصول",
  "Checking in"
 ],
 "c202612160248": [
  "general",
  "المنصات اللي بتشتغل عليها",
  "Platforms Instinct works on"
 ],
 "c202612160249": [
  "general",
  "حالة المشاريع والتطبيقات",
  "Where the projects stand"
 ],
 "c202612160837": [
  "prep",
  "تحضير الطلبيات جوه ماي ستور",
  "Prep inside My Store"
 ],
 "c202612161904": [
  "my-stock",
  "توكن سوبابيز وسكيما stg",
  "Supabase token and the stg schema"
 ],
 "c202612170008": [
  "my-stock",
  "شكل جديد وترتيب القائمة الجانبية",
  "New look and sidebar"
 ],
 "c202612171806": [
  "my-stock",
  "شغل أوفلاين",
  "Offline mode"
 ],
 "c202612180220": [
  "my-stock",
  "تطبيق محترف وسلس",
  "A professional, smooth app"
 ],
 "c202612201932": [
  "general",
  "تنبيه أمني على الإيميل",
  "Email security alert"
 ],
 "c202612211102": [
  "general",
  "تأكيد تغيير كلمة السر",
  "Confirming the password change"
 ],
 "c202612220900": [
  "pachat",
  "تجهيز Pachat",
  "Setting up Pachat"
 ],
 "c202612221602": [
  "my-stock",
  "سورس ماي ستور",
  "My Store source"
 ],
 "c202612230024": [
  "dashboard",
  "لينك لوحة القيادة",
  "Dashboard link"
 ],
 "c202612240220": [
  "pachat",
  "Pachat والرد على الرسايل",
  "Pachat and replies"
 ],
 "c202612250035": [
  "category-study",
  "الكاتيجوري على قطاع الصيدليات",
  "Category management for pharmacies"
 ],
 "c202612260242": [
  "blood-studio",
  "Blood language والـAPK",
  "Blood language and the APK"
 ],
 "c202612260635": [
  "blood-studio",
  "Blood Studio وإضافة Rust",
  "Blood Studio and adding Rust"
 ],
 "c202612262021": [
  "general",
  "تنبيه أمني على ياهو",
  "Yahoo security alert"
 ],
 # Telegram conversations: ids are prefixed t, so they never collide with a c id.
 "t202612231518": [
  "kids-app",
  "تطبيق الأطفال: المواصفات والبداية",
  "Kids app: the spec and the start"
 ],
 "t202612271602": [
  "kids-app",
  "تطبيق الأطفال: سيرفر التسميع",
  "Kids app: the recitation server"
 ]
}

# Topic per conversation for a profile whose ids never appear in CURATED above.
# The second account's archive is its own history, so its ids (wa, tg) are
# curated here rather than guessed from wording the keyword list was never
# tuned on. A conversation listed as "general" is one this taxonomy has no
# honest fit for; it is not a leftover.
CURATED_EGYPT = {
    # OTB: purchase budgets, supplier orders, branch transfers, planning screen
    "wa202611221622": "otb", "wa202611231032": "otb", "wa202611240856": "otb",
    "wa202611242046": "otb", "wa202611250810": "otb", "wa202611260907": "otb",
    "wa202611261311": "otb", "wa202611271008": "otb", "wa202611271823": "otb",
    "wa202612101247": "otb", "tg202612210952": "otb",
    # Item master and category review, including the NetSuite export batches
    "wa202612061216": "category-study", "wa202612070822": "category-study",
    "wa202612080238": "category-study", "wa202612080745": "category-study",
    "wa202612121734": "category-study", "wa202612131636": "category-study",
    "wa202612141033": "category-study", "tg202612141033": "category-study",
    "tg202612141630": "category-study", "tg202612151502": "category-study",
    # Metabase, Supabase sync and the periodic account checks
    "wa202612010042": "my-stock", "wa202612111201": "my-stock", "tg202612160240": "my-stock",
    "tg202612191130": "my-stock", "tg202612192018": "my-stock", "tg202612251038": "my-stock",
    "tg202612252024": "my-stock",
    # Kids app
    "wa202612051440": "kids-app", "tg202612160953": "kids-app", "tg202612161601": "kids-app",
    "tg202612162013": "kids-app", "tg202612171630": "kids-app",
    # Single fits
    "tg202612130947": "invoice-tool",
    "wa202612220900": "pachat", "tg202612220900": "pachat",
    "tg202612290229": "nest", "tg202612291135": "nest",
    # No honest fit: Paperclip and Oracle hosting, the 3D house plans, the ERP
    # build, VendorFlow work tasks, the youmi app, security alerts, printer and
    # backup questions, link drops, the onboarding hello.
    "wa202611221149": "general", "wa202612011810": "general", "wa202612021921": "general",
    "wa202612031405": "general", "wa202612031827": "general", "wa202612092326": "general",
    "wa202612150459": "general", "wa202612190422": "general", "tg202612150459": "hosting",
    "tg202612151003": "hosting", "tg202612152041": "hosting", "tg202612170946": "erp",
    "tg202612180239": "house-3d", "tg202612181133": "house-3d", "tg202612191514": "house-3d",
    "tg202612202113": "general", "tg202612211844": "vendorf", "tg202612221410": "hosting",
    "tg202612221950": "hosting", "tg202612231054": "general", "tg202612241346": "vendorf",
    "tg202612261739": "general", "tg202612270824": "general", "tg202612271139": "vendorf",
    "tg202612280317": "erp", "tg202612281154": "erp", "tg202612281844": "erp",
}

# Which curated map belongs to which profile. `main` keeps CURATED above.
CURATED_BY_PROFILE = {"egypt": CURATED_EGYPT}

# Topics that exist for one profile only, because that account's work does not
# appear in the other one. They are not in TOPICS: the main push writes TOPICS
# under `main`, so putting them there would invent five empty topics for him.
PROFILE_TOPICS = {
    "egypt": [
        ("otb", "OTB / أوامر الشراء", "OTB / purchase orders",
         "أوامر الشراء والموازنات وتحويلات الفروع.", "Purchase orders, budgets and branch transfers.", 14),
        ("hosting", "استضافة المواقع", "Web hosting",
         "استضافة مجانية تشغّل الأدوات واللاب مقفول.", "Free hosting that keeps tools running with the laptop off.", 15),
        ("house-3d", "تصميم بيوت 3D", "3D house layouts",
         "تحويل صورة أو رسمة لتصميم بيت ثلاثي الأبعاد.", "Turning a photo or a sketch into a 3D house layout.", 16),
        ("erp", "مشروع ERP", "ERP project",
         "بناء نظام ERP من الأول.", "Building an ERP from scratch.", 17),
        ("vendorf", "VendorFlow", "VendorFlow",
         "المهام المسندة على VendorFlow ومتابعتها.", "Work assigned on VendorFlow and following it up.", 18),
    ],
}
# Sessions that hold more than one subject: each marker starts a new conversation.
SPLITS = {
    "c202611281051": ["عندى رابط فيس بوك", "عاوز اضيف فى خانه الخيارات"],
    "c202612050050": ["عاوز اعمل نظام متابعه تحضير طلبيات"],
    "c202612050857": ["عاوز مشروع تاني ابدا فيه"],
    "c202612221602": ["فين لوحه القياده الرابط"],
}

# Text that arrived on his channel but is not him speaking (agent to agent).
NOT_USER = ["Set up your Pachat wake-up in Cue"]

KEYWORDS = {
    "my-stock": ["جرد", "ستوك", "ماي ستور", "my store", "باركود", "مستودع", "صنف", "اصناف", "باتش", "اكسيل", "apk", "مخزون"],
    "prep": ["تحضير", "طلبيه", "طلبيات", "اوامر الاستلام", "picking"],
    "dashboard": ["داشبورد", "لوحه القياده", "command center"],
    "chat-site": ["موقع زي كلود", "كلم انستكت"],
    "nest": ["nest", "ارشيف", "archive"],
    "pharmacy-video": ["عوده", "صيدليات", "تيتر"],
    "invoice-tool": ["فواتير", "فاتوره", "odoo", "امر شراء"],
    "face-swap": ["facefusion", "reface", "تبديل الوجه"],
    "blood-studio": ["blood", "rust"],
    "category-study": ["كاتيجوري", "category", "تحليل السوق"],
    "pachat": ["pachat", "باتشات"],
}

# The archive holds more than one profile, side by side and never mixed.
# `main` is this account. `egypt` is the second Instinct on the Egyptian number:
# nothing fills it from here, that account pushes its own export into the same
# store, so it starts empty and stays empty until it does.
PROFILES = [
    ("main", "إنستنكت الأساسي", "Main Instinct",
     "أرشيف الحساب ده.", "This account's archive.",
     "بيتبعت من الحساب ده كل يوم 5 الصبح.", "Pushed from this account, every day at 5 AM.", 1),
    ("egypt", "إنستنكت - الرقم المصري", "Instinct - Egyptian number",
     "أرشيف الحساب المصري.", "The Egyptian account's archive.",
     "بيوصل من الحساب التاني كل يوم 5 الصبح.",
     "Arrives from the other account, every day at 5 AM.", 2),
]

# The profile a push from this account writes.
PROFILE = "main"
