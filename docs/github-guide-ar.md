# دليل GitHub لفريق كراكان

## الفكرة في 3 مستويات

| الـ Branch | بيتعمل فيه إيه | مين يدخّل فيه شغل |
| --- | --- | --- |
| `main` | النسخة المستقرة اللي بتتعرض في المناقشة | القائد بس |
| `develop` | تجميع شغل الفريق وتجربته مع بعض | القائد بس |
| `name/task` | مهمة واحدة لشخص واحد، زي `omar/find-customer` | صاحبها |

ليه branch لكل مهمة مش branch دايم لكل شخص؟ لأن الـ branch اللي يعيش شهور بيبعد عن شغل الباقيين، والدمج بيبقى صعب ومليان تعارضات. المهمة الصغيرة بتتراجع في دقايق.

---

## الجزء الأول: للقائد (مرة واحدة في البداية)

### 1. ارفع المشروع

الريبو موجود بالفعل: <https://github.com/hassenmohamed-mezr/kraken>، والفولدر ده مربوط بيه.

1. نزّل [GitHub Desktop](https://desktop.github.com) وسجّل دخول بحساب `hassenmohamed-mezr`.
2. **File ← Add local repository** واختار فولدر `kraken`.
3. اتأكد إن **Current branch** هو `main` واضغط **Publish branch** (أو **Push origin**).

### 2. اعمل branch اسمه develop

1. في GitHub Desktop: من **Current branch** اختار `develop` (موجود جاهز) واضغط **Publish branch**.
2. على موقع GitHub: **Settings ← General ← Default branch** وخليه `develop`. كده أي Pull request هيروح له تلقائي.
3. افتح تبويب **Actions** وتأكد إن `Tests` ظهرت بعلامة خضرا.

### 3. حط الصلاحيات

اعمل الخطوة دي بعد رفع المشروع، مش قبله.

القاعدة 1 متظبطة على الريبو بالفعل. الباقي القاعدة 2:

1. **Settings ← Rules ← Rulesets**.
2. **New ruleset ← Import a ruleset** واختار `.github/rulesets/2-safety.json` واضغط **Create**.

| القاعدة | بتعمل إيه | بتنطبق على مين |
| --- | --- | --- |
| 1 - Leader only | محدش يدخّل حاجة في `main` أو `develop` | الكل ما عدا القائد |
| 2 - Tests must pass | لازم Pull request والاختبارات تنجح | الكل، حتى القائد |

مفيش أي قاعدة بتطلب موافقة شخص تاني، فإنت مش هتستنى حد. هتستنى الاختبارات بس.

### 4. ضيف الفريق

**Settings ← Collaborators ← Add people**. كل عضو لازم يقبل الدعوة من الإيميل.

الأعضاء يقدروا يرفعوا على الـ branches بتاعتهم، وميقدروش يغيروا إعدادات الريبو. أي حد برة الفريق يقدر يشوف الكود بس.

### 5. اختبر الصلاحيات قبل ما تعتمد عليها

- [ ] عضو يفتح Pull request على `develop`: المفروض زرار الـ Merge يبقى مقفول عنده.
- [ ] إنت تفتح نفس الـ Pull request: المفروض تقدر تعمل Merge بعد ما الاختبارات تنجح.
- [ ] إنت تفتح Pull request من شغلك: المفروض تعمله Merge من غير موافقة حد.

---

## الجزء الثاني: لكل عضو (كل مهمة)

1. في GitHub Desktop اختار `develop` واضغط **Fetch origin** ثم **Pull origin**.
2. **Branch ← New branch** باسمك واسم المهمة: `ziad/bridge-snapshot`. اتأكد إنه من `develop`.
3. اشتغل، وكل جزء يخلص اعمله **Commit** برسالة واضحة.
4. اضغط **Publish branch** (أو **Push origin** بعد أول مرة).
5. اضغط **Create Pull Request**، وتأكد إن الـ base هو `develop`، واملا الخانات.
6. لو الاختبارات حمرا، صلّح وارفع تاني على نفس الـ branch.
7. القائد يراجع ويعمل Merge. بعدها امسح الـ branch وابدأ من الخطوة 1.

**لو ظهر تعارض (conflict):** في GitHub Desktop اختار الـ branch بتاعك، وبعدين **Branch ← Update from develop**، وحل التعارض، وارفع تاني.

---

## الجزء الثالث: مراجعة القائد

1. افتح الـ Pull request وشوف تبويب **Files changed**.
2. اتأكد من 4 حاجات: الاختبارات خضرا، والمتطلب مكتوب، ومفيش مفاتيح أو باسوردات، و`packages/contracts` متغيرش من غير ما الفريقين يعرفوا.
3. لو فيه ملاحظات: **Review changes ← Request changes**.
4. لو تمام: **Squash and merge**. لو GitHub طلب منك علامة على تخطي القواعد (bypass)، علّمها، لأن القاعدة 1 مستثنياك.

### لما develop يبقى جاهز

1. جرّب المشروع كامل من `develop`.
2. افتح Pull request من `develop` إلى `main`.
3. المرة دي اختار **Create a merge commit** مش Squash، عشان الاتنين يفضلوا متطابقين.

---

## قواعد متتكسرش

- ممنوع رفع `.env` أو أي مفتاح أو باسورد. الريبو public، ولو مفتاح اترفع لازم يتلغي فوراً حتى لو اتمسح.
- ممنوع رفع بيانات شركة حقيقية.
- الـ Pull request صغير: مهمة واحدة.
