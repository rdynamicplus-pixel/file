# سكربت الليدات المجاني (بديل زابير)

السكربت `meta-leads.gs` يشتغل كل 5 دقايق، ويسحب الليدات الجديدة من كل فورمات صفحة **Rent a car in dubai-تأجير سيارات**. بعدها يضيف صف في تاب **Meta** في شيت *R DYNAMIC CAR - by T Leads - MET*، ويرسل نفس إيميل الليد على `rdynamicplus@gmail.com`.
- **التكلفة:** مجاني بالكامل.
- **أول تشغيل:** يسحب كل الليدات من بعد 7 ديسمبر، الساعة 11:13 بالليل بتوقيت دبي. يعني الليدات اللي فاتتك بتوصل كلها.

## الخطوة 1: طلّع Page Access Token من ميتا

1. **اعطِ نفسك صلاحية الليدات:** افتح https://business.facebook.com/settings، ثم **Integrations ← Leads Access**. اختار الصفحة، وتأكد إن حسابك عنده صلاحية الوصول للليدات.
2. **سوّ App، إذا ما عندك واحد:** افتح https://developers.facebook.com/apps، ثم **Create App**. اختار نوع **Business**، وسمّه مثلاً `RDP Leads`.
3. **طلّع توكن المستخدم:** افتح https://developers.facebook.com/tools/explorer، واختار الـ App من فوق. من **Permissions** ضيف:
   `pages_show_list`, `pages_read_engagement`, `pages_manage_ads`, `leads_retrieval`, `ads_management`, `business_management`
   بعدها اضغط **Generate Access Token** ووافق.
4. **طوّل عمر التوكن:** انسخ التوكن وافتح https://developers.facebook.com/tools/debug/accesstoken. الصقه واضغط **Debug**، ثم **Extend Access Token**، وانسخ التوكن الطويل اللي يطلع لك.
5. **طلّع توكن الصفحة:** ارجع للـ Explorer، وحط التوكن الطويل في خانة **Access Token**. اكتب في الطلب `me/accounts` واضغط **Submit**. انسخ قيمة `access_token` اللي جنب صفحة **Rent a car in dubai-تأجير سيارات**.
   هذا توكن الصفحة، وما ينتهي.

⚠️ التوكن مثل كلمة السر. لا ترسله لأحد، وحطه بس في الخطوة 2.

## الخطوة 2: حط السكربت في الشيت

1. **افتح محرر السكربت:** افتح الشيت *R DYNAMIC CAR - by T Leads - MET*، ثم **Extensions ← Apps Script**.
2. **الصق الكود:** امسح الكود اللي موجود، والصق محتوى `meta-leads.gs` كامل. اضغط 💾 للحفظ.
3. **حط التوكن:** من القائمة على اليسار اختار ⚙️ **Project Settings**. انزل لـ **Script properties ← Add script property**:
   - **Property:** `META_PAGE_TOKEN`
   - **Value:** توكن الصفحة من الخطوة 1
4. **جرّب الاتصال:** ارجع لـ **Editor**، واختار `testConnection` من فوق، واضغط **Run**.
   - أول مرة بيطلب منك صلاحيات. اضغط **Review permissions**، ثم **Advanced**، ثم **Go to project**، ثم **Allow**.
   - إذا طلع في الـ Log `OK — X lead forms found`، معناها التوكن شغّال.
5. **شغّل السكربت:** اختار `setup` واضغط **Run**. هذا يشغّل السكربت كل 5 دقايق، ويسحب الليدات اللي فاتتك على طول.

## الخطوة 3: وقّف زابير

بعد ما تتأكد إن الإيميلات صارت توصل، وقّف أوتوميشن **Meta Lead Ads → Google Sheet + Gmail** في زابير. لازم توقفه عشان لما يتجدد رصيد المهام، ما توصلك كل ليد مرتين.

## ملاحظات

- **الواتساب:** تنبيه الواتساب والتذكير بعد ساعة ما بيشتغلون، لأن واتساب API مو مجاني. شغّل إشعارات Gmail على تلفونك عشان توصلك الليدات فوراً.
- **التنبيه عند الخطأ:** إذا وقف السكربت، مثلاً انتهى التوكن، يوصلك إيميل "⚠️ سكربت الليدات وقف". ما يتكرر أكثر من مرة كل 6 ساعات.
- **إذا ميتا قالت إن نسخة الـ API قديمة:** غيّر `GRAPH_VERSION` فوق في الكود لآخر نسخة.
